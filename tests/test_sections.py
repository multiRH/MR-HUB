"""Generated page sections."""

from __future__ import annotations

from pathlib import Path

import pytest

from mr_hub.data.store import load_group, load_publications
from mr_hub.website.sections import (
    MarkerError,
    outdated,
    render_area_block,
    render_home_stats,
    render_latest,
    render_pages,
    render_publication_page,
    replace_block,
    write_pages,
)
from tests.conftest import REPO_ROOT, make_publication

PAGE = "intro\n<!-- BEGIN generated:x -->\nold\n<!-- END generated:x -->\noutro\n"


def test_replace_block_keeps_surrounding_text() -> None:
    assert (
        replace_block(PAGE, "x", "new\n") == "intro\n<!-- BEGIN generated:x -->\nnew\n<!-- END generated:x -->\noutro\n"
    )


@pytest.mark.parametrize("text", ["no markers", PAGE + PAGE])
def test_replace_block_needs_exactly_one_pair(text: str) -> None:
    with pytest.raises(MarkerError):
        replace_block(text, "x", "new")


def test_publication_page_groups_by_kind(publications, group) -> None:
    page = render_publication_page(publications, group)
    assert "3 publications" in page
    assert page.index("## Journals") < page.index("## Chapters") < page.index("## Proceedings")
    assert "**A. Lopez**" in page


def test_publication_page_skips_empty_kinds(group) -> None:
    page = render_publication_page([make_publication()], group)
    assert "## Journals" in page and "## Chapters" not in page


def test_area_block(publications, group) -> None:
    block = render_area_block(publications, "air", group)
    assert block.index("10.1/new") < block.index("10.1/old")
    assert "10.1/mid" not in block
    assert render_area_block(publications, "nothing", group).startswith("*Publications on this topic")


def test_home_sections(publications, group) -> None:
    stats = render_home_stats(publications, group)
    assert "<strong>3</strong><span>publications" in stats
    assert "<strong>2020</strong>" in stats
    latest = render_latest(publications * 3)
    assert latest.count("\n- ") == 4  # five items


def _site(tmp_path: Path) -> Path:
    docs = tmp_path / "docs"
    (docs / "research").mkdir(parents=True)
    (docs / "index.md").write_text(
        "<!-- BEGIN generated:stats -->\n<!-- END generated:stats -->\n"
        "<!-- BEGIN generated:areas -->\n<!-- END generated:areas -->\n"
        "<!-- BEGIN generated:latest -->\n<!-- END generated:latest -->\n",
        encoding="utf-8",
    )
    (docs / "research" / "index.md").write_text(
        "# Research\n<!-- BEGIN generated:areas -->\n<!-- END generated:areas -->\n", encoding="utf-8"
    )
    for name in ("air", "water"):
        (docs / "research" / f"{name}.md").write_text(
            "# T\n<!-- BEGIN generated:publications -->\n<!-- END generated:publications -->\n", encoding="utf-8"
        )
    return docs


def test_render_write_and_check(tmp_path: Path, publications, group) -> None:
    docs = _site(tmp_path)
    pages = render_pages(docs, publications, group)
    assert len(outdated(pages)) == 5
    assert len(write_pages(pages)) == 5
    assert outdated(render_pages(docs, publications, group)) == []
    assert "10.1/new" in (docs / "research" / "water.md").read_text(encoding="utf-8")


def test_render_names_page_without_markers(tmp_path: Path, publications, group) -> None:
    docs = _site(tmp_path)
    (docs / "research" / "water.md").write_text("# no markers\n", encoding="utf-8")
    with pytest.raises(MarkerError, match=r"water\.md"):
        render_pages(docs, publications, group)


def test_committed_pages_are_up_to_date() -> None:
    """The pages in docs/ match content/publications.yaml (else run `main.py render`)."""
    group = load_group(REPO_ROOT / "content" / "group.yaml")
    publications = load_publications(REPO_ROOT / "content" / "publications.yaml")
    assert outdated(render_pages(REPO_ROOT / "docs", publications, group)) == []


def test_area_cards(group) -> None:
    from mr_hub.website.sections import render_home_areas, render_research_areas

    home = render_home_areas(group)
    assert "images_index/thumbs/w.jpg){ loading=lazy width=800 height=450 }](research/water.md)" in home
    assert "**[Air](research/air.md)**\n\n    Air pollution." in home
    research = render_research_areas(group)
    assert ":material-flask-outline:{ .lg } **[Water](water.md)**" in research


def test_new_area_gets_a_page(tmp_path: Path, publications, group) -> None:
    from mr_hub.website.sections import write_summary

    docs = _site(tmp_path)
    (docs / "research" / "water.md").unlink()
    pages = render_pages(docs, publications, group)
    page = docs / "research" / "water.md"
    assert pages[page].startswith("# Water\n\n<!-- BEGIN generated:summary -->")
    write_pages(pages)
    write_summary(page, "New text.")
    text = page.read_text(encoding="utf-8")
    assert "<!-- BEGIN generated:summary -->\nNew text.\n<!-- END generated:summary -->" in text
    assert outdated(render_pages(docs, publications, group)) == []  # render keeps the summary


def test_every_area_page_is_in_the_menu() -> None:
    """A new area needs its page in the `nav` of mkdocs.yml, or visitors cannot find it."""
    nav = (REPO_ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    for area in load_group(REPO_ROOT / "content" / "group.yaml").areas:
        assert f": {area.page}" in nav, f"add {area.page} to the nav in mkdocs.yml"
