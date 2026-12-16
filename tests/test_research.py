"""Sorting publications into areas (keyword rules) and writing area texts (fake language model)."""

from __future__ import annotations

import json
from datetime import date

import pytest
from langchain_core.prompts import ChatPromptTemplate

from mr_hub.core.llm import LLMError, UsageTracker
from mr_hub.data.abstracts import load_abstracts
from mr_hub.data.store import load_group, load_publications
from mr_hub.research.classify import (
    MIN_SCORE,
    AreaScore,
    check_rules,
    choose_areas,
    classify_publications,
    normalize,
    score_publication,
)
from mr_hub.research.summarize import describe_publications, summarize_area, summary_block
from tests.conftest import REPO_ROOT, fake_model, make_publication

SUMMARY_PROMPT = ChatPromptTemplate.from_messages(
    [("system", "s"), ("human", "{area_title}{area_description}{publications}")]
)
PARAGRAPHS = {"paragraphs": ["Why it matters.", "How we work.", "What we built.", "What we found."]}


def test_normalize_folds_accents_symbols_and_case() -> None:
    assert normalize("Estación de CO₂ — Calidad del Aire!") == "estacion de co2 calidad del aire"


def test_scores_weigh_title_keywords_and_abstract(group) -> None:
    paper = make_publication("10.9/x", title="Air Quality maps")
    entry = {
        "keywords": ["Particulate Matter", "water"],
        "abstract": "We measured air quality and particulate matters.",
    }
    scores = {s.key: s for s in score_publication(paper, entry, group)}
    assert scores["air"].score == 3 * 1 + 2 * 1 + 1 * 2  # title, keywords, abstract (plural matched)
    assert scores["air"].terms() == ["air quality", "particulate matter"]
    assert scores["water"].score == 2  # no keywords: the title "Water" is the term
    assert [s.key for s in choose_areas(list(scores.values()))] == ["air"]  # water is below MIN_SCORE


def test_words_match_whole_and_spanish_without_accents(group) -> None:
    assert not score_publication(make_publication(title="Repair quality of chairs"), None, group)
    spanish = score_publication(make_publication(title="Estudio de la calidad del aire"), None, group)
    assert spanish[0].key == "air" and spanish[0].score == 3


def test_choose_areas_relative_floor_and_cap() -> None:
    scores = [AreaScore("a", 20), AreaScore("b", 10), AreaScore("c", 9), AreaScore("d", 12)]
    scores.sort(key=lambda s: -s.score)
    assert [s.key for s in choose_areas(scores)] == ["a", "d", "b"]  # c is below half of 20; at most three
    assert choose_areas([AreaScore("a", MIN_SCORE - 1)]) == []


def test_classify_only_adds_and_reports(group) -> None:
    both = make_publication("10.9/both", title="Air quality and water sensors", areas=["water"])
    new = make_publication("10.9/new", title="Particulate matter in the air quality network")
    nothing = make_publication("10.9/none", title="A blockchain network")
    abstracts = {
        "10.9/both": {"abstract": "Low-cost air quality sensors."},  # title alone (3 points) is below MIN_SCORE
        "10.9/none": {"keywords": ["Web3", "smart contracts", "staking", "governance", "extra"]},
    }
    report = classify_publications([both, new, nothing], abstracts, group=group)

    assert both.areas == ["water", "air"]
    assert new.areas == ["air"]
    assert nothing.areas == []
    text = report.to_markdown(group)
    assert "Particulate matter in the air quality network → Air (air quality, particulate matter)" in text
    assert "A blockchain network (keywords: Web3, smart contracts, staking, governance)" in text
    assert classify_publications([new], abstracts, group=group).assigned == []  # nothing new to add


def test_check_rules_compares_with_hand_curated(group) -> None:
    agreed = make_publication("10.9/a", title="Air quality", areas=["air"])
    missed = make_publication("10.9/b", title="Lakes", areas=["water", "air"])
    extra = make_publication("10.9/c", title="Air quality of water", areas=["water"])
    open_ = make_publication("10.9/d", title="Particulate matter")
    abstracts = {key: {"abstract": "air quality and water"} for key in ("10.9/a", "10.9/c", "10.9/d")}
    report = check_rules([agreed, missed, extra, open_], abstracts, group=group)
    assert report.checked == 3 and report.exact == 1
    assert report.counts["air"] == [1, 1, 1] and report.counts["water"] == [1, 0, 1]
    text = report.to_markdown(group)
    assert "1 of 3 publications identical" in text and "| Air | 1 | 1 | 1 |" in text
    assert "- Particulate matter: air" in text
    assert "- Lakes: by hand ['water', 'air'], rules —" in text


def test_rules_never_contradict_the_site() -> None:
    """The keyword lists in group.yaml must not add an area people did not choose (``classify --all`` would)."""
    group = load_group(REPO_ROOT / "content" / "group.yaml")
    publications = load_publications(REPO_ROOT / "content" / "publications.yaml")
    abstracts = load_abstracts(REPO_ROOT / "content" / "abstracts.yaml")
    report = check_rules(publications, abstracts, group=group)
    extra = [(p.title, by_rules) for p, by_hand, by_rules in report.differences if set(by_rules) - set(by_hand)]
    assert extra == [], "narrow the keywords in content/group.yaml (see `main.py classify --check`)"
    assert report.exact >= 0.9 * report.checked


def test_describe_publications_marks_missing_abstracts(publications) -> None:
    text = describe_publications(publications, {"10.1/new": {"abstract": "Real abstract.", "keywords": ["k1", "k2"]}})
    assert text.index("2025: Paper 10.1/new") < text.index("2022: Paper 10.1/old")
    assert "Keywords: k1, k2\nAbstract: Real abstract." in text
    assert "no abstract available" in text


def test_summarize_area(group, publications) -> None:
    tracker = UsageTracker()
    paragraphs = summarize_area(
        group.areas[0],
        publications,
        {},
        model=fake_model(json.dumps(PARAGRAPHS)),
        prompt=SUMMARY_PROMPT,
        tracker=tracker,
    )
    assert paragraphs == PARAGRAPHS["paragraphs"]
    assert tracker.records[0].feature == "summarize"


@pytest.mark.parametrize(
    "bad",
    [
        {"paragraphs": ["only", "three", "paragraphs"]},
        {"paragraphs": ["# Heading", "b", "c", "d"]},
        {"paragraphs": ["x" * 1501, "b", "c", "d"]},
    ],
)
def test_summarize_rejects_bad_answers(group, publications, bad) -> None:
    with pytest.raises(LLMError):
        summarize_area(
            group.areas[0],
            publications,
            {},
            model=fake_model(json.dumps(bad), json.dumps(bad)),
            prompt=SUMMARY_PROMPT,
            tracker=UsageTracker(),
        )


def test_summarize_needs_publications(group) -> None:
    with pytest.raises(ValueError, match="no publications"):
        summarize_area(group.areas[1], [], {}, model=fake_model(), prompt=SUMMARY_PROMPT, tracker=UsageTracker())


def test_summary_block() -> None:
    block = summary_block(["A.", "B."], sources=3, with_abstract=2, model="m/x", on=date(2026, 12, 16))
    assert block.startswith("<!-- Written by `main.py summarize` on 2026-12-16 with m/x from 3 publications (2 with")
    assert block.endswith("-->\n\nA.\n\nB.")
