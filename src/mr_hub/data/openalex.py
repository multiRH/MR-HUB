"""Finding the group's works on OpenAlex (https://openalex.org), a free, open index of scholarly works.

Works are searched by the members' ORCID iDs, so a work is found when all members are among its authors. This is
more reliable than OpenAlex author IDs, which sometimes split one person into several records.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from typing import Any

import requests

from mr_hub.core.config import OPENALEX_WORKS_URL
from mr_hub.data.models import Kind, Publication, normalize_doi

MAX_PAGES = 20
_FIELDS = "doi,title,publication_year,type,primary_location,authorships,biblio"

Getter = Callable[..., Any]


class OpenAlexError(RuntimeError):
    """OpenAlex could not be reached or returned an unexpected answer."""


def fetch_works(
    orcids: Iterable[str],
    *,
    get: Getter | None = None,
    mailto: str | None = None,
    timeout: float = 30.0,
) -> list[dict[str, Any]]:
    """Return the raw OpenAlex works that list every ORCID iD among their authors.

    Args:
        orcids: ORCID iDs of the members.
        get: Function with the signature of ``requests.get`` (default: ``requests.get``); a fake in tests.
        mailto: Optional contact e-mail for OpenAlex's polite pool.
        timeout: Seconds to wait per request.

    Raises:
        OpenAlexError: On a network error, an HTTP error or an unexpected response.
    """
    get = get or requests.get
    orcids = list(orcids)
    if not orcids:
        raise ValueError("at least one ORCID iD is needed")
    params: dict[str, Any] = {
        "filter": ",".join(f"author.orcid:{orcid}" for orcid in orcids),
        "select": _FIELDS,
        "per-page": 200,
        "cursor": "*",
    }
    if mailto:
        params["mailto"] = mailto

    works: list[dict[str, Any]] = []
    for _ in range(MAX_PAGES):
        try:
            response = get(OPENALEX_WORKS_URL, params=params, timeout=timeout)
        except requests.RequestException as error:
            raise OpenAlexError(f"OpenAlex could not be reached: {error}") from error
        if response.status_code != 200:
            raise OpenAlexError(f"OpenAlex answered HTTP {response.status_code}")
        try:
            data = response.json()
            results = data["results"]
            cursor = data["meta"].get("next_cursor")
        except (ValueError, KeyError, TypeError) as error:
            raise OpenAlexError(f"unexpected OpenAlex response: {error}") from error
        works.extend(results)
        if not cursor or not results:
            break
        params["cursor"] = cursor
    return works


def short_name(full_name: str) -> str:
    """Abbreviate given names to initials: ``"Omar Otoniel Flores-Cortez"`` → ``"O. O. Flores-Cortez"``."""
    parts = full_name.split()
    if len(parts) < 2:
        return full_name
    initials = " ".join(f"{part[0].upper()}." for part in parts[:-1])
    return f"{initials} {parts[-1]}"


def join_authors(names: list[str]) -> str:
    """Join names as ``"A, B, and C"``."""
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + ", and " + names[-1]


def _kind(work: dict[str, Any], source: dict[str, Any]) -> Kind:
    if work.get("type") == "book-chapter":
        return "chapter"
    if source.get("type") == "conference" or work.get("type") in {"conference-paper", "proceedings-article"}:
        return "proceedings"
    return "journal"


def _venue(source: dict[str, Any], biblio: dict[str, Any]) -> str:
    venue = source.get("display_name") or ""
    volume, issue = biblio.get("volume"), biblio.get("issue")
    first, last = biblio.get("first_page"), biblio.get("last_page")
    if volume:
        venue += f", {volume}" + (f"({issue})" if issue else "")
    if first:
        venue += f", pp. {first}" + (f"\u2013{last}" if last and last != first else "")
    return venue


def to_publication(work: dict[str, Any]) -> Publication | None:
    """Convert an OpenAlex work to a ``Publication``; returns ``None`` for works without DOI or year."""
    doi = work.get("doi")
    year = work.get("publication_year")
    if not doi or not year:
        return None
    location = work.get("primary_location") or {}
    source = location.get("source") or {}
    title = re.sub(r"<[^>]+>", "", work.get("title") or "").strip()
    names = [
        short_name(authorship["author"]["display_name"])
        for authorship in work.get("authorships") or []
        if (authorship.get("author") or {}).get("display_name")
    ]
    return Publication(
        doi=normalize_doi(doi),
        title=title,
        authors=join_authors(names),
        year=int(year),
        venue=_venue(source, work.get("biblio") or {}),
        kind=_kind(work, source),
    )
