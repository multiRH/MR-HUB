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


def test_publication_page_has_year_and_type_tabs(publications, group) -> None:
    page = render_publication_page(publications, group)
    assert "3 publications" in page and "**A. Lopez**" in page
    by_year, by_type = page.split('=== "By year"')[1].split('=== "By type"')
    assert by_year.index(">2025</h3>") < by_year.index(">2022</h3>") < by_year.index("10.1/old")
    assert by_type.index(">Journals</h3>") < by_type.index(">Chapters</h3>") < by_type.index(">Conference papers</h3>")
    assert "<span>" not in by_year + by_type  # no counts next to the headings
    entries = [line for line in by_type.splitlines() if line.strip() and "<h3" not in line]
    assert all(line.startswith("    ") for line in entries)  # tab content must be indented
    assert by_year.count("[doi:") == by_type.count("[doi:") == 3
    # every entry is tagged with its type on the line after it, for the type filter
    assert '10.1/new)\n    { .mrh-pub data-kind="proceedings" }' in by_year
    assert by_type.count('{ .mrh-pub data-kind="journal" }') == 1


def test_publication_page_has_type_filter(publications, group) -> None:
    page = render_publication_page(publications, group)
    assert page.index('<div class="mrh-filter"') < page.index('<div class="mrh-pubs-chart"') < page.index("=== ")
    assert 'data-kind="all" aria-pressed="true">All</button>' in page
    assert 'data-kind="proceedings" aria-pressed="false">Conference papers</button>' in page
    assert " hidden>" in page.split('\n\n<div class="mrh-pubs-chart')[0]  # shown by JavaScript only


def test_publication_page_skips_empty_kinds(group) -> None:
    page = render_publication_page([make_publication()], group)
    assert ">Journals</h3>" in page and ">Chapters</h3>" not in page


def test_year_chart(publications, group) -> None:
    import html
    import json
    import re

    from mr_hub.website.sections import render_year_chart

    chart = render_year_chart(publications, group.since)
    data = json.loads(html.unescape(re.search(r'data-chart="([^"]*)"', chart).group(1)))
    assert data["years"] == [2020, 2021, 2022, 2023, 2024, 2025]  # from the founding year, empty years shown
    assert [k["key"] for k in data["kinds"]] == ["journal", "chapter", "proceedings"]
    assert data["counts"] == {
        "journal": [0, 0, 1, 0, 0, 0],
        "chapter": [0, 0, 0, 0, 1, 0],
        "proceedings": [0, 0, 0, 0, 0, 1],
    }
    assert "| Year | Journals | Chapters | Conference papers | Total |" in chart
    assert "| 2025 | 0 | 0 | 1 | 1 |" in chart  # table view, also without JavaScript
    assert render_year_chart([], 2020) == ""


def test_chart_script_and_vendored_plotly() -> None:
    import hashlib

    config = (REPO_ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    assert "extra_javascript:\n  - javascripts/publications.js" in config
    script = (REPO_ROOT / "docs" / "javascripts" / "publications.js").read_text(encoding="utf-8")
    assert '"vendor/plotly-basic-4.3.1.min.js"' in script and "document$" in script
    plotly = (REPO_ROOT / "docs" / "javascripts" / "vendor" / "plotly-basic-4.3.1.min.js").read_bytes()
    # plotly.js-basic-dist-min 4.3.1 from npm (package integrity checked when it was added); keep it byte-identical
    assert hashlib.sha256(plotly).hexdigest() == "ca71d82704e1e7fbc7cd0b8813845b048bbb0f56e4dae66188d2be2dc3f1f9aa"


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
    assert len(outdated(pages)) == 6  # 5 English pages and the Spanish publication list
    assert len(write_pages(pages)) == 6
    assert "# Publicaciones" in (docs / "publication_list.es.md").read_text(encoding="utf-8")
    assert outdated(render_pages(docs, publications, group)) == []
    assert "10.1/new" in (docs / "research" / "water.md").read_text(encoding="utf-8")


def test_render_names_page_without_markers(tmp_path: Path, publications, group) -> None:
    docs = _site(tmp_path)
    (docs / "research" / "water.md").write_text("# no markers\n", encoding="utf-8")
    with pytest.raises(MarkerError, match=r"water\.md"):
        render_pages(docs, publications, group)


def test_committed_pages_are_up_to_date() -> None:
    """The pages in docs/ (both languages) match the content files (else run `main.py render`)."""
    from mr_hub.website.i18n import load_area_translations

    group = load_group(REPO_ROOT / "content" / "group.yaml")
    publications = load_publications(REPO_ROOT / "content" / "publications.yaml")
    translations = {"es": load_area_translations(REPO_ROOT / "content" / "group.es.yaml")}
    assert outdated(render_pages(REPO_ROOT / "docs", publications, group, translations)) == []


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


def test_cache_busting_versions_local_files(tmp_path: Path) -> None:
    from mkdocs.config.config_options import ExtraScriptValue

    from mr_hub.website.cache_busting import on_config, versioned

    (tmp_path / "css").mkdir()
    (tmp_path / "css" / "a.css").write_text("a {}", encoding="utf-8")
    (tmp_path / "b.js").write_text("1", encoding="utf-8")
    first = versioned(tmp_path, "css/a.css")
    assert first.startswith("css/a.css?v=") and len(first) == len("css/a.css?v=") + 8
    assert versioned(tmp_path, "missing.css") == "missing.css"
    assert versioned(tmp_path, "https://cdn.example/x.js") == "https://cdn.example/x.js"
    assert versioned(tmp_path, "css/a.css?v=1") == "css/a.css?v=1"
    (tmp_path / "css" / "a.css").write_text("a { color: red }", encoding="utf-8")
    assert versioned(tmp_path, "css/a.css") != first  # new content, new URL

    script = ExtraScriptValue("b.js")
    config = {"docs_dir": str(tmp_path), "extra_css": ["css/a.css"], "extra_javascript": [script, "b.js"]}
    on_config(config)
    assert config["extra_css"][0].startswith("css/a.css?v=")
    assert script.path.startswith("b.js?v=") and config["extra_javascript"][1].startswith("b.js?v=")


def test_site_uses_cache_busting() -> None:
    assert "hooks:\n  - src/mr_hub/website/cache_busting.py" in (REPO_ROOT / "mkdocs.yml").read_text(encoding="utf-8")
