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
    entries = {"10.1/a": {"doi": "10.1/A", "source": "manual", "abstract": "Text."}}
    save_abstracts(path, entries)
    assert load_abstracts(path) == entries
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
    get = openalex_get([{"doi": "https://doi.org/10.1/A", "abstract_inverted_index": {"Hi": [0]}}])
    found = fetch_openalex_abstracts([f"10.1/{i}" for i in range(60)], get=get, mailto="me@example.org")
    assert len(get.calls) == 2  # 50 + 10
    assert get.calls[0]["filter"].startswith("doi:https://doi.org/")
    assert found == {"10.1/a": "Hi"}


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


def test_complete_abstracts_uses_both_sources_and_keeps_manual() -> None:
    def get(url, params=None, timeout=None):
        if "openalex" in url:
            return FakeResponse(
                {"results": [{"doi": "https://doi.org/10.1/oa", "abstract_inverted_index": {"OA": [0]}}]}
            )
        if url.endswith("10.1/CR"):
            return FakeResponse({"message": {"abstract": "CR text"}})
        return FakeResponse(status_code=404)

    abstracts = {"10.1/manual": {"doi": "10.1/manual", "source": "manual", "abstract": "Mine."}}
    missing = complete_abstracts(abstracts, ["10.1/manual", "10.1/oa", "10.1/CR", "10.1/none"], get=get)

    assert missing == ["10.1/none"]
    assert abstracts["10.1/manual"]["abstract"] == "Mine."
    assert abstracts["10.1/oa"]["source"] == "openalex"
    assert abstracts["10.1/cr"] == {"doi": "10.1/CR", "source": "crossref", "abstract": "CR text"}
    assert complete_abstracts(abstracts, ["10.1/oa"], get=get) == []
