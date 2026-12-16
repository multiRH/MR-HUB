"""Shared fixtures: a small group, sample publications, fake HTTP responses and a temporary repository copy."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
import requests
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from mr_hub.core.config import Settings
from mr_hub.data.models import Area, Group, Member, Publication

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _offline(monkeypatch) -> None:
    """No test reaches the network or a real language model: no API key, no .env, no HTTP."""
    for name in ("OPENROUTER_API_KEY", "OPENALEX_MAILTO", "MRHUB_SUMMARY_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr("mr_hub.core.config.load_dotenv", lambda *args, **kwargs: False)

    def no_network(*args, **kwargs):
        raise requests.ConnectionError("network disabled in tests")

    monkeypatch.setattr(requests, "get", no_network)


def fake_model(*answers: str, cost: float | None = 0.001) -> GenericFakeChatModel:
    """A chat model that returns ``answers`` in order, each with token usage and an OpenRouter-style cost."""
    token_usage = {"cost": cost} if cost is not None else {}
    messages = [
        AIMessage(
            content=answer,
            usage_metadata={"input_tokens": 100, "output_tokens": 20, "total_tokens": 120},
            response_metadata={"model_name": "fake/model", "token_usage": token_usage},
        )
        for answer in answers
    ]
    return GenericFakeChatModel(messages=iter(messages))


@pytest.fixture
def group() -> Group:
    return Group(
        members=(
            Member(name="Ana Lopez", orcid="0000-0000-0000-0001", name_pattern=r"A\.\s?Lopez"),
            Member(name="Ben Ruiz", orcid="0000-0000-0000-0002", name_pattern=r"B\.\s?Ruiz"),
        ),
        areas=(
            Area(
                key="air",
                title="Air",
                page="research/air.md",
                description="Air pollution.",
                image="air.jpg",
                keywords=("air quality", "particulate matter", "calidad del aire"),
            ),
            Area(key="water", title="Water", page="research/water.md", description="Water quality.", image="w.png"),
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

    def __init__(
        self,
        payload: Any = None,
        status_code: int = 200,
        invalid_json: bool = False,
        text: str = "",
        headers: dict[str, str] | None = None,
    ) -> None:
        self.payload = payload
        self.status_code = status_code
        self.invalid_json = invalid_json
        self.text = text
        self.content = text.encode("utf-8")
        self.headers = headers or {}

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
    for folder in ("docs", "devdocs", "content", "src", "prompts"):
        shutil.copytree(REPO_ROOT / folder, tmp_path / folder, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("mkdocs.yml", "mkdocs.dev.yml", "CHANGELOG.md"):
        shutil.copy2(REPO_ROOT / name, tmp_path / name)
    return Settings(root=tmp_path)
