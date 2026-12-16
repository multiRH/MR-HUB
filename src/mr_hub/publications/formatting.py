"""Formatting publications as Markdown."""

from __future__ import annotations

import re
from collections.abc import Iterable

from mr_hub.data.models import Kind, Member, Publication

KIND_TITLES: dict[Kind, str] = {
    "journal": "Journals",
    "chapter": "Chapters",
    "proceedings": "Conference papers",
}


def newest_first(publications: Iterable[Publication]) -> list[Publication]:
    """Sort by year, newest first; publications of the same year keep their stored order."""
    return sorted(publications, key=lambda p: -p.year)


def bold_members(authors: str, members: Iterable[Member]) -> str:
    """Put the members' names in bold in an author list."""
    for member in members:
        authors = re.sub(f"({member.name_pattern})", r"**\1**", authors)
    return authors


def _sentence(text: str) -> str:
    text = text.strip()
    return text if text.endswith((".", "?", "!")) else text + "."


def format_entry(publication: Publication, members: Iterable[Member]) -> str:
    """Full reference: authors (members in bold), year, linked title, venue and DOI link."""
    authors = bold_members(publication.authors, members)
    title = _sentence(f"[{publication.title}]({publication.link})")
    parts = [f"{authors} ({publication.year}).", title]
    if publication.venue:
        parts.append(_sentence(publication.venue))
    parts.append(f"[doi: {publication.doi}]({publication.doi_url})")
    return " ".join(parts)


KIND_LABELS: dict[Kind, str] = {
    "journal": "Journal article",
    "chapter": "Book chapter",
    "proceedings": "Conference paper",
}


def format_short(publication: Publication, kind_labels: dict[Kind, str] | None = None) -> str:
    """Short reference for the home page: linked title, then type and year (type in ``kind_labels``' language)."""
    label = (kind_labels or KIND_LABELS)[publication.kind]
    return f"[{publication.title}]({publication.link}) · {label}, {publication.year}"
