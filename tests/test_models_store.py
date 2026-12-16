"""Data models and the YAML store."""

from __future__ import annotations

from pathlib import Path

import pytest

from mr_hub.core.config import load_settings
from mr_hub.data.models import Publication, normalize_doi
from mr_hub.data.store import (
    ContentError,
    check_areas,
    load_group,
    load_publications,
    save_publications,
)
from tests.conftest import REPO_ROOT, make_publication


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("10.1109/ABC.1", "10.1109/abc.1"),
        ("https://doi.org/10.1109/ABC.1", "10.1109/abc.1"),
        ("http://dx.doi.org/10.1/X", "10.1/x"),
        ("doi: 10.1/X ", "10.1/x"),
    ],
)
def test_normalize_doi(raw: str, expected: str) -> None:
    assert normalize_doi(raw) == expected


def test_publication_links() -> None:
    publication = make_publication("10.1/A")
    assert publication.key == "10.1/a"
    assert publication.link == publication.doi_url == "https://doi.org/10.1/A"
    assert make_publication(url="https://rg.example/x").link == "https://rg.example/x"


def test_publication_rejects_unknown_kind() -> None:
    with pytest.raises(ValueError, match="kind must be one of"):
        make_publication(kind="poster")


def test_group_area_lookup(group) -> None:
    assert group.area("water").title == "Water"
    with pytest.raises(KeyError):
        group.area("fire")


def test_publications_round_trip(tmp_path: Path, publications: list[Publication]) -> None:
    path = tmp_path / "publications.yaml"
    save_publications(path, publications)
    assert load_publications(path) == publications
    assert path.read_bytes().count(b"\r\n") == 0


def test_load_publications_rejects_duplicate_doi(tmp_path: Path) -> None:
    path = tmp_path / "publications.yaml"
    save_publications(path, [make_publication("10.1/A"), make_publication("10.1/a")])
    with pytest.raises(ContentError, match="duplicate DOI"):
        load_publications(path)


def test_load_publications_reports_bad_entry(tmp_path: Path) -> None:
    path = tmp_path / "publications.yaml"
    path.write_text("- doi: 10.1/a\n  title: Missing fields\n", encoding="utf-8")
    with pytest.raises(ContentError, match="entry 1"):
        load_publications(path)


def test_missing_and_invalid_files(tmp_path: Path) -> None:
    with pytest.raises(ContentError, match="not found"):
        load_publications(tmp_path / "missing.yaml")
    bad = tmp_path / "bad.yaml"
    bad.write_text("a: [unclosed", encoding="utf-8")
    with pytest.raises(ContentError, match="not valid YAML"):
        load_group(bad)
    incomplete = tmp_path / "group.yaml"
    incomplete.write_text("since: 2020\n", encoding="utf-8")
    with pytest.raises(ContentError, match="invalid group file"):
        load_group(incomplete)


def test_check_areas(group, publications) -> None:
    check_areas(publications, group)
    with pytest.raises(ContentError, match="unknown research area"):
        check_areas([make_publication(areas=["fire"])], group)


def test_repository_content_is_valid() -> None:
    """The committed content files load, and every area points at an existing page."""
    settings = load_settings(REPO_ROOT)
    group = load_group(settings.group_file)
    publications = load_publications(settings.publications_file)
    check_areas(publications, group)
    assert len(group.members) == 3
    for area in group.areas:
        assert (settings.docs_dir / area.page).is_file(), area.page


def test_settings_read_mailto_from_environment(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("OPENALEX_MAILTO", "someone@example.org")
    settings = load_settings(tmp_path)
    assert settings.openalex_mailto == "someone@example.org"
    assert settings.publications_file == tmp_path.resolve() / "content" / "publications.yaml"
    monkeypatch.delenv("OPENALEX_MAILTO")
    assert load_settings(tmp_path).openalex_mailto is None
