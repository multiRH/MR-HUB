"""Shared fixtures: a small group, sample publications, fake HTTP responses and a temporary repository copy."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest

from mr_hub.core.config import Settings
from mr_hub.data.models import Area, Group, Member, Publication

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def group() -> Group:
    return Group(
        members=(
            Member(name="Ana Lopez", orcid="0000-0000-0000-0001", name_pattern=r"A\.\s?Lopez"),
            Member(name="Ben Ruiz", orcid="0000-0000-0000-0002", name_pattern=r"B\.\s?Ruiz"),
        ),
        areas=(
            Area(key="air", title="Air", page="research/air.md"),
            Area(key="water", title="Water", page="research/water.md"),
        ),
        since=2020,
    )


def make_publication(doi: str = "10.1/a", year: int = 2024, **overrides: Any) -> Publication:
    values: dict[str, Any] = {
        "doi": doi,
        "title": f"Paper {doi}",
        "authors": "A. Lopez, C. Other, and B. Ruiz",
        "year": year,
        "venue": "Journal of Tests, 1(2), 3-4",
        "kind": "journal",
    }
    values.update(overrides)
    return Publication(**values)


@pytest.fixture
def publications() -> list[Publication]:
    return [
        make_publication("10.1/old", 2022, areas=["air"]),
        make_publication("10.1/new", 2025, kind="proceedings", areas=["air", "water"], url="https://example.org/p"),
        make_publication("10.1/mid", 2024, kind="chapter"),
    ]


class FakeResponse:
    """Stands in for ``requests.Response``."""

    def __init__(self, payload: Any = None, status_code: int = 200, invalid_json: bool = False) -> None:
        self.payload = payload
        self.status_code = status_code
        self.invalid_json = invalid_json

    def json(self) -> Any:
        if self.invalid_json:
            raise ValueError("not JSON")
        return self.payload


def openalex_work(doi: str = "https://doi.org/10.9/NEW", year: int = 2026, **overrides: Any) -> dict[str, Any]:
    work: dict[str, Any] = {
        "doi": doi,
        "title": "A <i>new</i> paper",
        "publication_year": year,
        "type": "article",
        "primary_location": {"source": {"display_name": "Sensors", "type": "journal"}},
        "authorships": [
            {"author": {"display_name": "Ana Maria Lopez"}},
            {"author": {"display_name": "Ben Ruiz"}},
        ],
        "biblio": {"volume": "12", "issue": "3", "first_page": "10", "last_page": "20"},
    }
    work.update(overrides)
    return work


@pytest.fixture
def repo(tmp_path: Path) -> Settings:
    """A copy of the repository files the tools read and write, in a temporary folder."""
    for folder in ("docs", "devdocs", "content", "src"):
        shutil.copytree(REPO_ROOT / folder, tmp_path / folder, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("mkdocs.yml", "mkdocs.dev.yml", "CHANGELOG.md"):
        shutil.copy2(REPO_ROOT / name, tmp_path / name)
    return Settings(root=tmp_path)
