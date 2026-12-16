"""Abstracts from OpenAlex and Crossref, with fake HTTP responses."""

from __future__ import annotations

from pathlib import Path

import pytest
import requests

from mr_hub.data.abstracts import (
    clean_abstract,
    complete_abstracts,
    fetch_crossref_abstract,
    fetch_openalex_abstracts,
    from_inverted_index,
    load_abstracts,
    save_abstracts,
)
from mr_hub.data.openalex import OpenAlexError
from mr_hub.data.store import ContentError
from mr_hub.data.web import PageInfo
from tests.conftest import FakeResponse


def test_from_inverted_index() -> None:
    assert from_inverted_index({"sensors": [1, 4], "Low-cost": [0], "and": [2], "maps": [3]}) == (
        "Low-cost sensors and maps sensors"
    )
    assert from_inverted_index(None) == ""


def test_clean_abstract() -> None:
    assert clean_abstract("<jats:title>Abstract</jats:title><jats:p>Air &amp; noise\n  maps.</jats:p>") == (
        "Air & noise maps."
    )
    assert len(clean_abstract("word " * 2000)) == 4000


def test_round_trip_and_validation(tmp_path: Path) -> None:
    path = tmp_path / "abstracts.yaml"
    assert load_abstracts(path) == {}
    entries = {
        "10.1/a": {"doi": "10.1/A", "source": "manual", "abstract": "Text.", "keywords": ["IoT", "air"]},
        "10.1/b": {"doi": "10.1/b", "source": "", "abstract": "", "keywords": ["only keywords"]},
    }
    save_abstracts(path, entries)
    assert "source: ''" not in path.read_text(encoding="utf-8")  # empty fields are left out
    assert load_abstracts(path) == entries
    path.write_text("- doi: 10.1/c\n  abstract: Text\n  keywords: a; b\n", encoding="utf-8")
    assert load_abstracts(path)["10.1/c"]["keywords"] == ["a", "b"]
    path.write_text("- doi: 10.1/a\n", encoding="utf-8")
    with pytest.raises(ContentError, match="needs"):
        load_abstracts(path)
    path.write_text("- [unclosed", encoding="utf-8")
    with pytest.raises(ContentError, match="not valid YAML"):
        load_abstracts(path)


def openalex_get(results):
    calls = []

    def get(url, params=None, timeout=None):
        calls.append(params)
        if "openalex" in url:
            return FakeResponse({"results": results})
        return FakeResponse(status_code=404)

    get.calls = calls
    return get


def test_fetch_openalex_abstracts_in_batches() -> None:
    get = openalex_get(
        [
            {
                "doi": "https://doi.org/10.1/A",
                "abstract_inverted_index": {"Hi": [0]},
                "keywords": [{"display_name": "K"}],
            },
            {"doi": "https://doi.org/10.1/B", "abstract_inverted_index": None, "keywords": []},
        ]
    )
    found = fetch_openalex_abstracts([f"10.1/{i}" for i in range(60)], get=get, mailto="me@example.org")
    assert len(get.calls) == 2  # 50 + 10
    assert get.calls[0]["filter"].startswith("doi:https://doi.org/")
    assert found == {"10.1/a": ("Hi", ["K"])}


@pytest.mark.parametrize(
    "response", [FakeResponse(status_code=500), FakeResponse(invalid_json=True), FakeResponse({"no": 1})]
)
def test_fetch_openalex_abstracts_errors(response) -> None:
    with pytest.raises(OpenAlexError):
        fetch_openalex_abstracts(["10.1/a"], get=lambda *a, **k: response)


def test_fetch_openalex_abstracts_network_error() -> None:
    with pytest.raises(OpenAlexError, match="could not be reached"):
        fetch_openalex_abstracts(["10.1/a"])  # requests.get is disabled in tests


def test_crossref_abstract() -> None:
    ok = FakeResponse({"message": {"abstract": "<jats:p>From Crossref.</jats:p>"}})
    assert fetch_crossref_abstract("10.1/a", get=lambda *a, **k: ok, mailto="x@y.z") == "From Crossref."
    assert fetch_crossref_abstract("10.1/a", get=lambda *a, **k: FakeResponse(status_code=404)) == ""
    assert fetch_crossref_abstract("10.1/a") == ""  # network error -> empty

    def raising(*args, **kwargs):
        raise requests.Timeout("slow")

    assert fetch_crossref_abstract("10.1/a", get=raising) == ""


class FakePages:
    """Stands in for LandingPages: a page per DOI."""

    def __init__(self, pages: dict[str, PageInfo]) -> None:
        self.pages = pages
        self.asked: list[str] = []

    def fetch(self, doi: str) -> PageInfo:
        self.asked.append(doi)
        return self.pages.get(doi, PageInfo("blocked"))


def test_complete_abstracts_uses_every_source_and_keeps_manual() -> None:
    def get(url, params=None, timeout=None, **kwargs):
        if "openalex" in url:
            return FakeResponse(
                {
                    "results": [
                        {"doi": "https://doi.org/10.1/oa", "abstract_inverted_index": {"OA": [0]}, "keywords": []},
                        {"doi": "https://doi.org/10.1/manual", "keywords": [{"display_name": "manual kw"}]},
                        {"doi": "https://doi.org/10.1/kw", "keywords": [{"display_name": "IoT"}]},
                    ]
                }
            )
        if url.endswith("10.1/CR"):
            return FakeResponse({"message": {"abstract": "CR text"}})
        return FakeResponse(status_code=404)

    pages = FakePages(
        {"10.1/web": PageInfo("ok", "<p>Web text.</p>", ["web kw"]), "10.1/oa": PageInfo("ok", "", ["x"])}
    )
    abstracts = {"10.1/manual": {"doi": "10.1/manual", "source": "manual", "abstract": "Mine.", "keywords": []}}
    dois = ["10.1/manual", "10.1/oa", "10.1/CR", "10.1/web", "10.1/kw", "10.1/none"]
    report = complete_abstracts(abstracts, dois, get=get, pages=pages)

    assert report.missing == ["10.1/kw", "10.1/none"]
    assert report.added == {"openalex": 1, "crossref": 1, "web": 1}
    assert abstracts["10.1/manual"] == {
        "doi": "10.1/manual",
        "source": "manual",
        "abstract": "Mine.",
        "keywords": ["manual kw"],
    }
    assert abstracts["10.1/oa"]["keywords"] == ["x"]
    assert abstracts["10.1/cr"]["source"] == "crossref"
    assert abstracts["10.1/web"] == {
        "doi": "10.1/web",
        "source": "web",
        "abstract": "Web text.",
        "keywords": ["web kw"],
    }
    assert abstracts["10.1/kw"] == {"doi": "10.1/kw", "source": "", "abstract": "", "keywords": ["IoT"]}
    assert "10.1/none" not in abstracts  # nothing found: no empty entry is stored
    text = report.to_markdown()
    assert "1 from crossref, 1 from openalex, 1 from web" in text and "blocked" in text and "- 10.1/none" in text

    pages.asked.clear()
    again = complete_abstracts(abstracts, ["10.1/oa", "10.1/web"], get=get, pages=pages)
    assert again.missing == [] and pages.asked == [] and "all available" in again.to_markdown()


def test_complete_abstracts_cleans_up_when_openalex_fails() -> None:
    abstracts: dict = {}
    with pytest.raises(OpenAlexError):
        complete_abstracts(abstracts, ["10.1/a"], get=lambda *a, **k: FakeResponse(status_code=503))
    assert abstracts == {}
