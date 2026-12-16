"""Abstracts of the publications, from OpenAlex, Crossref, or pasted by hand.

They are stored in ``content/abstracts.yaml`` (one entry per DOI with its source), so the language model can sort new
publications into research areas and write the area texts. Sources: ``openalex``, ``crossref``, ``manual`` (pasted
by hand) and ``site-text`` (the group's earlier description of the paper on the website). Stored entries are never
replaced. Some publishers (e.g. Springer book chapters) share no abstracts; paste those by hand with
``source: manual``.
"""

from __future__ import annotations

import html
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import requests
import yaml

from mr_hub.core.config import CROSSREF_WORKS_URL, OPENALEX_WORKS_URL
from mr_hub.data.models import normalize_doi
from mr_hub.data.openalex import Getter, OpenAlexError
from mr_hub.data.store import ContentError

BATCH = 50
MAX_ABSTRACT_CHARS = 4000


def from_inverted_index(index: dict[str, list[int]] | None) -> str:
    """Rebuild an abstract from OpenAlex's inverted index (word → positions)."""
    if not index:
        return ""
    words: dict[int, str] = {}
    for word, positions in index.items():
        for position in positions:
            words[position] = word
    return " ".join(words[i] for i in sorted(words))


def clean_abstract(text: str) -> str:
    """Remove JATS/HTML tags, a leading "Abstract" label, and extra whitespace; cap the length."""
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"^\s*abstract[:.\s]+", "", text, flags=re.IGNORECASE)
    return " ".join(text.split())[:MAX_ABSTRACT_CHARS]


def load_abstracts(path: Path) -> dict[str, dict[str, str]]:
    """Load abstracts keyed by normalized DOI: ``{doi: {"doi", "source", "abstract"}}``."""
    if not path.exists():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    except yaml.YAMLError as error:
        raise ContentError(f"{path} is not valid YAML: {error}") from error
    abstracts: dict[str, dict[str, str]] = {}
    for index, entry in enumerate(data, start=1):
        if not isinstance(entry, dict) or not entry.get("doi") or not entry.get("abstract"):
            raise ContentError(f"{path}, entry {index}: needs 'doi' and 'abstract'")
        abstracts[normalize_doi(entry["doi"])] = {
            "doi": str(entry["doi"]),
            "source": str(entry.get("source", "manual")),
            "abstract": " ".join(str(entry["abstract"]).split()),
        }
    return abstracts


def save_abstracts(path: Path, abstracts: dict[str, dict[str, str]]) -> None:
    """Write abstracts sorted by DOI (UTF-8, LF)."""
    header = (
        "# Abstracts used to sort publications into research areas and to write the area texts.\n"
        "# `uv run python main.py abstracts` fills them from OpenAlex and Crossref. Paste missing ones by hand with\n"
        "# `source: manual`; those are never replaced.\n\n"
    )
    entries = [abstracts[key] for key in sorted(abstracts)]
    text = yaml.safe_dump(entries, allow_unicode=True, sort_keys=False, width=1000)
    path.write_text(header + text, encoding="utf-8", newline="\n")


def fetch_openalex_abstracts(
    dois: Iterable[str], *, get: Getter | None = None, mailto: str | None = None, timeout: float = 30.0
) -> dict[str, str]:
    """Return ``{normalized DOI: abstract}`` for the DOIs OpenAlex has an abstract for.

    Raises:
        OpenAlexError: On a network or HTTP error.
    """
    get = get or requests.get
    keys = sorted({normalize_doi(doi) for doi in dois})
    found: dict[str, str] = {}
    for start in range(0, len(keys), BATCH):
        batch = keys[start : start + BATCH]
        params: dict[str, Any] = {
            "filter": "doi:" + "|".join(f"https://doi.org/{doi}" for doi in batch),
            "select": "doi,abstract_inverted_index",
            "per-page": BATCH,
        }
        if mailto:
            params["mailto"] = mailto
        try:
            response = get(OPENALEX_WORKS_URL, params=params, timeout=timeout)
        except requests.RequestException as error:
            raise OpenAlexError(f"OpenAlex could not be reached: {error}") from error
        if response.status_code != 200:
            raise OpenAlexError(f"OpenAlex answered HTTP {response.status_code}")
        try:
            results = response.json()["results"]
        except (ValueError, KeyError, TypeError) as error:
            raise OpenAlexError(f"unexpected OpenAlex response: {error}") from error
        for work in results:
            text = clean_abstract(from_inverted_index(work.get("abstract_inverted_index")))
            if work.get("doi") and text:
                found[normalize_doi(work["doi"])] = text
    return found


def fetch_crossref_abstract(
    doi: str, *, get: Getter | None = None, mailto: str | None = None, timeout: float = 30.0
) -> str:
    """Return the abstract Crossref has for ``doi``, or ``""`` (also when Crossref cannot be reached)."""
    get = get or requests.get
    params = {"mailto": mailto} if mailto else None
    try:
        response = get(f"{CROSSREF_WORKS_URL}/{doi}", params=params, timeout=timeout)
        if response.status_code != 200:
            return ""
        return clean_abstract(response.json()["message"].get("abstract", ""))
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return ""


def complete_abstracts(
    abstracts: dict[str, dict[str, str]],
    dois: Iterable[str],
    *,
    get: Getter | None = None,
    mailto: str | None = None,
    timeout: float = 30.0,
) -> list[str]:
    """Add the missing abstracts for ``dois`` in place: OpenAlex first, then Crossref.

    Returns:
        The DOIs that still have no abstract.

    Raises:
        OpenAlexError: If OpenAlex cannot be reached (Crossref failures only leave the abstract missing).
    """
    wanted = {normalize_doi(doi): doi for doi in dois}
    missing = [key for key in wanted if key not in abstracts]
    if not missing:
        return []
    for key, text in fetch_openalex_abstracts(missing, get=get, mailto=mailto, timeout=timeout).items():
        abstracts[key] = {"doi": wanted.get(key, key), "source": "openalex", "abstract": text}
    still_missing = []
    for key in missing:
        if key in abstracts:
            continue
        text = fetch_crossref_abstract(wanted[key], get=get, mailto=mailto, timeout=timeout)
        if text:
            abstracts[key] = {"doi": wanted[key], "source": "crossref", "abstract": text}
        else:
            still_missing.append(wanted[key])
    return still_missing
