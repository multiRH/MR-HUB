"""Sorting publications into areas and writing area texts, with fake language models."""

from __future__ import annotations

import json
from datetime import date

import pytest
from langchain_core.prompts import ChatPromptTemplate

from mr_hub.core.llm import LLMError, UsageTracker
from mr_hub.research.classify import classify_publications, describe_areas
from mr_hub.research.summarize import describe_publications, summarize_area, summary_block
from tests.conftest import fake_model, make_publication

PROMPT = ChatPromptTemplate.from_messages([("system", "s"), ("human", "{areas}{title}{venue}{abstract}")])
SUMMARY_PROMPT = ChatPromptTemplate.from_messages(
    [("system", "s"), ("human", "{area_title}{area_description}{publications}")]
)
PARAGRAPHS = {"paragraphs": ["Why it matters.", "How we work.", "What we built.", "What we found."]}


def answer(areas, new_area="", reason="r") -> str:
    return json.dumps({"areas": areas, "new_area": new_area, "reason": reason})


def test_describe_areas_lists_examples(group, publications) -> None:
    text = describe_areas(group, publications)
    assert "- air: Air. Air pollution." in text
    assert "    - Paper 10.1/new" in text


def test_classify_adds_areas_and_reports(group, publications) -> None:
    new = make_publication("10.9/x", 2026, areas=["water"])
    other = make_publication("10.9/y", 2026)
    unfit = make_publication("10.9/z", 2026)
    broken = make_publication("10.9/b", 2026)
    model = fake_model(
        answer(["air", "water", "fire", "air"]),  # duplicate and unknown keys are dropped; existing kept
        answer(["water", "air", "air"]),
        answer([], new_area="Radiation monitoring"),
        "not json",
        "still not json",
    )
    tracker = UsageTracker()
    report = classify_publications(
        [*publications, new, other, unfit, broken],
        [new, other, unfit, broken],
        {"10.9/x": {"abstract": "About air."}},
        group=group,
        model=model,
        prompt=PROMPT,
        tracker=tracker,
    )

    assert new.areas == ["water", "air"]
    assert other.areas == ["water", "air"]
    assert unfit.areas == [] and report.new_areas == [(unfit, "Radiation monitoring")]
    assert report.failed[0][0] is broken
    assert report.ignored_keys == {"fire"}
    assert len(tracker.records) == 5
    text = report.to_markdown(group)
    assert "Paper 10.9/x → Air" in text
    assert "*Radiation monitoring*" in text and "Not classified:** 1" in text and "fire" in text


def test_classify_caps_areas(group, publications) -> None:
    from mr_hub.data.models import Area, Group

    many = Group(members=group.members, areas=tuple(Area(key=k, title=k, page=f"{k}.md") for k in "abcd"), since=2020)
    target = make_publication("10.9/m")
    classify_publications(
        [target],
        [target],
        {},
        group=many,
        model=fake_model(answer(list("abcd"))),
        prompt=PROMPT,
        tracker=UsageTracker(),
    )
    assert target.areas == ["a", "b", "c"]


def test_describe_publications_marks_missing_abstracts(publications) -> None:
    text = describe_publications(publications, {"10.1/new": {"abstract": "Real abstract."}})
    assert text.index("2025: Paper 10.1/new") < text.index("2022: Paper 10.1/old")
    assert "Abstract: Real abstract." in text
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
