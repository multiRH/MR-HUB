"""Sorting publications into research areas with keyword rules (no language model).

Each area in ``content/group.yaml`` lists ``keywords``: words and phrases, in English and Spanish, that show a
publication belongs to it. They are searched in the publication's title, its keywords (from OpenAlex and the
publisher's page) and its abstract, ignoring case, accents, hyphens and a plural ``s``/``es``. A match counts more in
the title than in the keywords, and more there than in the abstract::

    score(area) = 3 * terms found in the title + 2 * terms in the keywords + 1 * terms in the abstract

An area is assigned when its score reaches ``MIN_SCORE`` and at least ``RELATIVE`` of the best area's score; at most
``MAX_AREAS`` areas. Areas are only added, never removed. The report shows which terms matched, so a wrong match is
fixed by editing the keyword list, and ``main.py classify --check`` compares the rules with the areas set by hand.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import cache
from typing import Any

from mr_hub.data.models import Area, Group, Publication

WEIGHTS = {"title": 3, "keywords": 2, "abstract": 1}
MIN_SCORE = 4  # a title match plus one more, or two keyword matches; one keyword plus one passing mention is not enough
RELATIVE = 0.5
MAX_AREAS = 3
HINT_KEYWORDS = 4


def normalize(text: str) -> str:
    """Lower case without accents; other characters become single spaces (``CO₂-sensor`` → ``co2 sensor``)."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char)).lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


@cache
def _pattern(term: str) -> re.Pattern[str]:
    words = normalize(term).split()
    return re.compile(r"(?<![a-z0-9])" + " ".join(map(re.escape, words)) + r"(?:es|s)?(?![a-z0-9])")


def area_terms(area: Area) -> tuple[str, ...]:
    """The terms of an area: its ``keywords``, or its title when it has none."""
    return area.keywords or (area.title,)


@dataclass
class AreaScore:
    """How well a publication matches one area."""

    key: str
    score: int
    matched: dict[str, list[str]] = field(default_factory=dict)

    def terms(self) -> list[str]:
        """Matched terms, title first, without repeats."""
        return list(dict.fromkeys(term for field_terms in self.matched.values() for term in field_terms))


def publication_fields(publication: Publication, entry: Mapping[str, Any] | None) -> dict[str, str]:
    """The normalized text searched in each field."""
    entry = entry or {}
    return {
        "title": normalize(publication.title),
        "keywords": " | ".join(normalize(k) for k in entry.get("keywords") or []),
        "abstract": normalize(entry.get("abstract") or ""),
    }


def score_publication(publication: Publication, entry: Mapping[str, Any] | None, group: Group) -> list[AreaScore]:
    """Scores of all areas with at least one match, best first."""
    fields = publication_fields(publication, entry)
    scores = []
    for area in group.areas:
        result = AreaScore(area.key, 0)
        for name, text in fields.items():
            found = [term for term in area_terms(area) if text and _pattern(term).search(text)]
            if found:
                result.matched[name] = found
                result.score += WEIGHTS[name] * len(found)
        if result.score:
            scores.append(result)
    return sorted(scores, key=lambda s: -s.score)


def choose_areas(scores: list[AreaScore]) -> list[AreaScore]:
    """The areas to assign: score ≥ ``MIN_SCORE`` and ≥ ``RELATIVE`` times the best score, at most ``MAX_AREAS``."""
    if not scores:
        return []
    floor = max(MIN_SCORE, RELATIVE * scores[0].score)
    return [score for score in scores if score.score >= floor][:MAX_AREAS]


def suggest_areas(publication: Publication, entry: Mapping[str, Any] | None, group: Group) -> list[AreaScore]:
    """The areas the rules give a publication."""
    return choose_areas(score_publication(publication, entry, group))


@dataclass
class ClassifyReport:
    """What a classification run changed.

    Attributes:
        assigned: ``(publication, chosen areas)`` for every publication that gained areas.
        unmatched: ``(publication, its own keywords)`` when no area matched: candidates for a new area.
    """

    assigned: list[tuple[Publication, list[AreaScore]]] = field(default_factory=list)
    unmatched: list[tuple[Publication, list[str]]] = field(default_factory=list)

    def to_markdown(self, group: Group) -> str:
        """Summary for the console and the pull request, with the terms that matched."""
        titles = {area.key: area.title for area in group.areas}
        lines = [f"**Research areas assigned:** {len(self.assigned)} publication(s)", ""]
        for publication, chosen in self.assigned:
            names = "; ".join(f"{titles[s.key]} ({', '.join(s.terms())})" for s in chosen)
            lines.append(f"- {publication.title} → {names}")
        if self.unmatched:
            lines += ["", "**No area matched** (add keywords to an area in `content/group.yaml`, or a new area):", ""]
            for publication, keywords in self.unmatched:
                hint = f" (keywords: {', '.join(keywords)})" if keywords else ""
                lines.append(f"- {publication.title}{hint}")
        return "\n".join(lines) + "\n"


def classify_publications(
    targets: list[Publication], abstracts: Mapping[str, Mapping[str, Any]], *, group: Group
) -> ClassifyReport:
    """Add the areas the rules suggest to ``targets``, in place (areas are never removed)."""
    report = ClassifyReport()
    for publication in targets:
        entry = abstracts.get(publication.key)
        chosen = suggest_areas(publication, entry, group)
        new = [score for score in chosen if score.key not in publication.areas]
        if new:
            publication.areas.extend(score.key for score in new)
            report.assigned.append((publication, new))
        elif not chosen and not publication.areas:
            report.unmatched.append((publication, list((entry or {}).get("keywords") or [])[:HINT_KEYWORDS]))
    return report


@dataclass
class CheckReport:
    """The rules compared with the areas set by hand (publications without areas are skipped).

    Attributes:
        counts: Per area key: ``[agreed, extra (rules only), missed (hand only)]``.
        differences: ``(publication, areas by hand, areas by the rules)`` where they differ.
        checked: Number of publications compared.
        without_areas: ``(publication, areas by the rules)`` for publications that have no area yet.
    """

    counts: dict[str, list[int]] = field(default_factory=dict)
    differences: list[tuple[Publication, list[str], list[str]]] = field(default_factory=list)
    checked: int = 0
    without_areas: list[tuple[Publication, list[str]]] = field(default_factory=list)

    @property
    def exact(self) -> int:
        """Publications where the rules give exactly the areas set by hand."""
        return self.checked - len(self.differences)

    def to_markdown(self, group: Group) -> str:
        """A table per area and the list of differences."""
        lines = [
            f"**Rules vs. areas set by hand:** {self.exact} of {self.checked} publications identical",
            "",
            "| Area | Agreed | Extra (rules only) | Missed (hand only) |",
            "|---|---|---|---|",
        ]
        for area in group.areas:
            agreed, extra, missed = self.counts.get(area.key, [0, 0, 0])
            lines.append(f"| {area.title} | {agreed} | {extra} | {missed} |")
        if self.differences:
            lines += ["", "**Differences:**", ""]
            for publication, by_hand, by_rules in self.differences:
                lines.append(f"- {publication.title}: by hand {by_hand or '—'}, rules {by_rules or '—'}")
        if self.without_areas:
            lines += ["", "**Without an area yet** (what `classify` would add):", ""]
            for publication, by_rules in self.without_areas:
                lines.append(f"- {publication.title}: {', '.join(by_rules) or 'no area matches'}")
        return "\n".join(lines) + "\n"


def check_rules(
    publications: list[Publication], abstracts: Mapping[str, Mapping[str, Any]], *, group: Group
) -> CheckReport:
    """Compare the rules with the areas set by hand, without changing anything."""
    report = CheckReport()
    for publication in publications:
        by_rules = [s.key for s in suggest_areas(publication, abstracts.get(publication.key), group)]
        if not publication.areas:
            report.without_areas.append((publication, by_rules))
            continue
        report.checked += 1
        for key in {*publication.areas, *by_rules}:
            counts = report.counts.setdefault(key, [0, 0, 0])
            counts[0 if key in publication.areas and key in by_rules else 1 if key in by_rules else 2] += 1
        if set(by_rules) != set(publication.areas):
            report.differences.append((publication, list(publication.areas), by_rules))
    return report
