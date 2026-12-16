"""OpenAlex client, with a fake HTTP function instead of the network."""

from __future__ import annotations

import pytest
import requests

from mr_hub.data.openalex import (
    OpenAlexError,
    fetch_works,
    join_authors,
    short_name,
    to_publication,
)
from tests.conftest import FakeResponse, openalex_work


def test_fetch_follows_cursor_and_sends_filters() -> None:
    calls = []
    pages = [
        FakeResponse({"results": [openalex_work("https://doi.org/10.9/a")], "meta": {"next_cursor": "c2"}}),
        FakeResponse({"results": [openalex_work("https://doi.org/10.9/b")], "meta": {"next_cursor": None}}),
    ]

    def fake_get(url, params, timeout):
        calls.append(dict(params))
        return pages[len(calls) - 1]

    works = fetch_works(["1", "2"], get=fake_get, mailto="me@example.org", timeout=5)

    assert [w["doi"] for w in works] == ["https://doi.org/10.9/a", "https://doi.org/10.9/b"]
    assert calls[0]["filter"] == "author.orcid:1,author.orcid:2"
    assert calls[0]["mailto"] == "me@example.org"
    assert [c["cursor"] for c in calls] == ["*", "c2"]


def test_fetch_stops_on_empty_page() -> None:
    def fake_get(url, params, timeout):
        return FakeResponse({"results": [], "meta": {"next_cursor": "again"}})

    assert fetch_works(["1"], get=fake_get) == []


def test_fetch_needs_orcids() -> None:
    with pytest.raises(ValueError):
        fetch_works([])


@pytest.mark.parametrize(
    ("response", "message"),
    [
        (FakeResponse(status_code=503), "HTTP 503"),
        (FakeResponse(invalid_json=True), "unexpected OpenAlex response"),
        (FakeResponse({"no": "results"}), "unexpected OpenAlex response"),
    ],
)
def test_fetch_errors(response: FakeResponse, message: str) -> None:
    with pytest.raises(OpenAlexError, match=message):
        fetch_works(["1"], get=lambda *a, **k: response)


def test_fetch_network_error() -> None:
    def failing_get(*args, **kwargs):
        raise requests.ConnectionError("offline")

    with pytest.raises(OpenAlexError, match="could not be reached"):
        fetch_works(["1"], get=failing_get)


def test_names() -> None:
    assert short_name("Omar Otoniel Flores-Cortez") == "O. O. Flores-Cortez"
    assert short_name("Plato") == "Plato"
    assert join_authors(["A"]) == "A"
    assert join_authors(["A", "B"]) == "A and B"
    assert join_authors(["A", "B", "C"]) == "A, B, and C"


def test_to_publication_journal() -> None:
    publication = to_publication(openalex_work())
    assert publication is not None
    assert publication.doi == "10.9/new"
    assert publication.title == "A new paper"
    assert publication.authors == "A. M. Lopez and B. Ruiz"
    assert publication.venue == "Sensors, 12(3), pp. 10\u201320"
    assert publication.kind == "journal"
    assert publication.areas == []


def test_to_publication_kinds() -> None:
    chapter = to_publication(openalex_work(type="book-chapter"))
    conference = to_publication(
        openalex_work(type="article", primary_location={"source": {"display_name": "Conf", "type": "conference"}})
    )
    paper = to_publication(openalex_work(type="conference-paper", primary_location=None, biblio={}))
    assert chapter is not None and chapter.kind == "chapter"
    assert conference is not None and conference.kind == "proceedings"
    assert paper is not None and paper.kind == "proceedings" and paper.venue == ""


def test_to_publication_skips_incomplete_works() -> None:
    assert to_publication(openalex_work(doi=None)) is None
    assert to_publication(openalex_work(publication_year=None)) is None
