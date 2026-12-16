"""Abstracts and keywords of the publications, from OpenAlex, Crossref, publisher pages, or pasted by hand.

They are stored in ``content/abstracts.yaml`` (one entry per DOI), used to sort publications into research areas
(keyword rules, no language model) and to write the area texts. Abstract sources: ``openalex``, ``crossref``, ``web``
(the publisher's page, see :mod:`mr_hub.data.web`), ``manual`` (pasted by hand) and ``site-text`` (the group's earlier
description of the paper on the website). Keywords come from OpenAlex and publisher pages.

A stored abstract is never replaced, and keywords are only filled when an entry has none. Some publishers (e.g.
Springer) block automatic readers; paste those abstracts by hand with ``source: manual``.
"""

from __future__ import annotations

import html
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import requests
import yaml

from mr_hub.core.config import CROSSREF_WORKS_URL, OPENALEX_WORKS_URL
from mr_hub.data.models import normalize_doi
from mr_hub.data.openalex import Getter, OpenAlexError
from mr_hub.data.store import ContentError
from mr_hub.data.web import LandingPages

Entry = dict[str, Any]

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


def _keywords(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, str):
        value = value.split(";")
    return [" ".join(str(item).split()) for item in value if str(item).strip()]


def load_abstracts(path: Path) -> dict[str, Entry]:
    """Load entries keyed by normalized DOI: ``{doi: {"doi", "source", "abstract", "keywords"}}``."""
    if not path.exists():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    except yaml.YAMLError as error:
        raise ContentError(f"{path} is not valid YAML: {error}") from error
    abstracts: dict[str, Entry] = {}
    for index, entry in enumerate(data, start=1):
        if not isinstance(entry, dict) or not entry.get("doi") or not (entry.get("abstract") or entry.get("keywords")):
            raise ContentError(f"{path}, entry {index}: needs 'doi' and an 'abstract' or 'keywords'")
        abstract = " ".join(str(entry.get("abstract") or "").split())
        abstracts[normalize_doi(entry["doi"])] = {
            "doi": str(entry["doi"]),
            "source": str(entry.get("source") or "manual") if abstract else "",
            "abstract": abstract,
            "keywords": _keywords(entry.get("keywords")),
        }
    return abstracts


def save_abstracts(path: Path, abstracts: dict[str, Entry]) -> None:
    """Write the entries sorted by DOI (UTF-8, LF), leaving out empty fields."""
    header = (
        "# Abstracts and keywords, used to sort publications into research areas and to write the area texts.\n"
        "# `uv run python main.py abstracts` fills them from OpenAlex, Crossref and publisher pages. Paste missing\n"
        "# abstracts by hand with `source: manual`; stored abstracts are never replaced.\n\n"
    )
    entries = [
        {name: abstracts[key][name] for name in ("doi", "source", "abstract", "keywords") if abstracts[key].get(name)}
        for key in sorted(abstracts)
    ]
    text = yaml.safe_dump(entries, allow_unicode=True, sort_keys=False, width=1000)
    path.write_text(header + text, encoding="utf-8", newline="\n")


def fetch_openalex_abstracts(
    dois: Iterable[str], *, get: Getter | None = None, mailto: str | None = None, timeout: float = 30.0
) -> dict[str, tuple[str, list[str]]]:
    """Return ``{normalized DOI: (abstract, keywords)}`` for the DOIs OpenAlex knows (either may be empty).

    Raises:
        OpenAlexError: On a network or HTTP error.
    """
    get = get or requests.get
    keys = sorted({normalize_doi(doi) for doi in dois})
    found: dict[str, tuple[str, list[str]]] = {}
    for start in range(0, len(keys), BATCH):
        batch = keys[start : start + BATCH]
        params: dict[str, Any] = {
            "filter": "doi:" + "|".join(f"https://doi.org/{doi}" for doi in batch),
            "select": "doi,abstract_inverted_index,keywords",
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
            keywords = [k.get("display_name", "") for k in work.get("keywords") or [] if isinstance(k, dict)]
            if work.get("doi") and (text or keywords):
                found[normalize_doi(work["doi"])] = (text, _keywords(keywords))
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


@dataclass
class AbstractsReport:
    """What :func:`complete_abstracts` found.

    Attributes:
        missing: DOIs that still have no abstract.
        added: Number of abstracts added, by source.
        pages: Publisher pages read, by result (``ok``, ``blocked``, ``robots``, ``error``).
    """

    missing: list[str] = field(default_factory=list)
    added: dict[str, int] = field(default_factory=dict)
    pages: dict[str, int] = field(default_factory=dict)

    def to_markdown(self) -> str:
        """Summary for the console and the pull request."""
        lines = []
        if self.added:
            found = ", ".join(f"{count} from {source}" for source, count in sorted(self.added.items()))
            lines.append(f"**Abstracts added:** {found}")
        if self.pages:
            lines.append("**Publisher pages read:** " + ", ".join(f"{n} {r}" for r, n in sorted(self.pages.items())))
        if self.missing:
            listed = "\n".join(f"- {doi}" for doi in self.missing)
            lines.append(
                "**Abstracts missing** (paste them into `content/abstracts.yaml` with `source: manual`):\n\n" + listed
            )
        else:
            lines.append("**Abstracts:** all available")
        return "\n\n".join(lines) + "\n"


def complete_abstracts(
    abstracts: dict[str, Entry],
    dois: Iterable[str],
    *,
    get: Getter | None = None,
    mailto: str | None = None,
    timeout: float = 30.0,
    pages: LandingPages | None = None,
) -> AbstractsReport:
    """Fill missing abstracts and keywords for ``dois`` in place: OpenAlex, then Crossref, then the publisher's page.

    Raises:
        OpenAlexError: If OpenAlex cannot be reached (Crossref and page failures only leave fields empty).
    """
    report = AbstractsReport()
    wanted = {normalize_doi(doi): doi for doi in dois}
    for key, doi in wanted.items():
        abstracts.setdefault(key, {"doi": doi, "source": "", "abstract": "", "keywords": []})

    def incomplete() -> list[str]:
        return [key for key in wanted if not abstracts[key]["abstract"] or not abstracts[key]["keywords"]]

    def add(key: str, source: str, text: str, keywords: list[str]) -> None:
        entry = abstracts[key]
        if text and not entry["abstract"]:
            entry.update(source=source, abstract=clean_abstract(text))
            report.added[source] = report.added.get(source, 0) + 1
        if keywords and not entry["keywords"]:
            entry["keywords"] = keywords

    try:
        if incomplete():
            found = fetch_openalex_abstracts(incomplete(), get=get, mailto=mailto, timeout=timeout)
            for key, (text, keywords) in found.items():
                if key in wanted:
                    add(key, "openalex", text, keywords)
        for key in [k for k in wanted if not abstracts[k]["abstract"]]:
            add(key, "crossref", fetch_crossref_abstract(wanted[key], get=get, mailto=mailto, timeout=timeout), [])
        pages = pages or LandingPages(get=get, timeout=timeout)
        for key in incomplete():
            page = pages.fetch(wanted[key])
            report.pages[page.status] = report.pages.get(page.status, 0) + 1
            add(key, "web", page.abstract, page.keywords)
    finally:
        for key in wanted:  # drop placeholders that found nothing, so the file only holds real data
            if not abstracts[key]["abstract"] and not abstracts[key]["keywords"]:
                del abstracts[key]
    report.missing = [doi for key, doi in wanted.items() if not abstracts.get(key, {}).get("abstract")]
    return report
