"""Merging and formatting publications."""

from __future__ import annotations

from mr_hub.publications.formatting import bold_members, format_entry, format_short, newest_first
from mr_hub.publications.update import merge
from tests.conftest import make_publication


def test_merge_appends_only_new_dois(publications) -> None:
    edited = publications[0]
    found = [
        make_publication("10.1/OLD", 2022, title="OpenAlex title"),  # same DOI, other case: keep the stored entry
        make_publication("10.1/x", 2023),
        make_publication("10.1/y", 2026),
    ]
    merged, report = merge(publications, found)

    assert merged[: len(publications)] == publications
    assert merged[0] is edited and merged[0].title == "Paper 10.1/old"
    assert [p.doi for p in report.added] == ["10.1/y", "10.1/x"]
    assert {p.doi for p in report.not_in_source} == {"10.1/new", "10.1/mid"}
    assert report.changed


def test_merge_with_nothing_new(publications) -> None:
    merged, report = merge(publications, list(publications))
    assert merged == publications
    assert not report.changed
    assert report.to_markdown().startswith("**New publications:** 0")


def test_report_markdown_lists_new_and_missing(publications) -> None:
    _, report = merge(publications[:1], [make_publication("10.1/z", 2026, title="Fresh")])
    text = report.to_markdown()
    assert "[Fresh](https://doi.org/10.1/z)" in text
    assert "no research area yet" in text
    assert "not found on OpenAlex:** 1" in text


def test_bold_members(group) -> None:
    assert bold_members("A. Lopez, C. Other, and B.Ruiz", group.members) == "**A. Lopez**, C. Other, and **B.Ruiz**"


def test_format_entry(group) -> None:
    text = format_entry(make_publication("10.1/a", 2024, url="https://rg.example/a"), group.members)
    assert text == (
        "**A. Lopez**, C. Other, and **B. Ruiz** (2024). [Paper 10.1/a](https://rg.example/a). "
        "Journal of Tests, 1(2), 3-4. [doi: 10.1/a](https://doi.org/10.1/a)"
    )


def test_format_entry_without_venue_links_doi(group) -> None:
    text = format_entry(make_publication("10.1/b", venue="", title="Why?"), group.members)
    assert "[Why?](https://doi.org/10.1/b). [doi: 10.1/b]" in text


def test_format_short() -> None:
    assert format_short(make_publication("10.1/c", 2025, kind="chapter")) == (
        "[Paper 10.1/c](https://doi.org/10.1/c) · Book chapter, 2025"
    )


def test_newest_first_is_stable(publications) -> None:
    same_year = [make_publication("10.1/p", 2024), make_publication("10.1/q", 2024)]
    ordered = newest_first([*publications, *same_year])
    assert [p.year for p in ordered] == [2025, 2024, 2024, 2024, 2022]
    assert [p.doi for p in ordered[1:4]] == ["10.1/mid", "10.1/p", "10.1/q"]
