"""Reading and writing the YAML content files."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

import yaml

from mr_hub.data.models import Area, Group, Member, Publication

_FIELD_ORDER = ("doi", "title", "authors", "year", "venue", "kind", "url", "areas")


class ContentError(ValueError):
    """A content file is missing, unreadable or has an invalid entry."""


def _read_yaml(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ContentError(f"{path} not found") from error
    except yaml.YAMLError as error:
        raise ContentError(f"{path} is not valid YAML: {error}") from error


def load_group(path: Path) -> Group:
    """Load members, research areas and the founding year from ``group.yaml``."""
    data = _read_yaml(path) or {}
    try:
        return Group(
            members=tuple(Member(**member) for member in data["members"]),
            areas=tuple(Area(**{**area, "keywords": tuple(area.get("keywords") or ())}) for area in data["areas"]),
            since=int(data["since"]),
        )
    except (KeyError, TypeError) as error:
        raise ContentError(f"{path}: invalid group file ({error})") from error


def load_publications(path: Path) -> list[Publication]:
    """Load the publications, in file order, and check that DOIs are unique."""
    data = _read_yaml(path) or []
    publications: list[Publication] = []
    seen: set[str] = set()
    for index, entry in enumerate(data, start=1):
        try:
            publication = Publication(**entry)
        except (TypeError, ValueError) as error:
            raise ContentError(f"{path}, entry {index}: {error}") from error
        if publication.key in seen:
            raise ContentError(f"{path}, entry {index}: duplicate DOI {publication.doi}")
        seen.add(publication.key)
        publications.append(publication)
    return publications


def check_areas(publications: list[Publication], group: Group) -> None:
    """Raise ``ContentError`` if a publication names a research area that does not exist."""
    known = {area.key for area in group.areas}
    for publication in publications:
        unknown = sorted(set(publication.areas) - known)
        if unknown:
            raise ContentError(f"{publication.doi}: unknown research area(s) {', '.join(unknown)}")


def dump_publications(publications: list[Publication]) -> str:
    """Serialize publications as YAML with a fixed field order, so diffs stay small."""
    entries = []
    for publication in publications:
        values = asdict(publication)
        entries.append({name: values[name] for name in _FIELD_ORDER})
    header = (
        "# MR-HUB publications: the source of the publication list, the research-page lists and the home page.\n"
        "# `uv run python main.py update` adds new works from OpenAlex; edit entries by hand freely.\n"
        "# kind: journal | chapter | proceedings. areas: keys from group.yaml.\n\n"
    )
    return header + yaml.safe_dump(entries, allow_unicode=True, sort_keys=False, width=1000)


def save_publications(path: Path, publications: list[Publication]) -> None:
    """Write publications to ``path`` (UTF-8, LF line endings)."""
    path.write_text(dump_publications(publications), encoding="utf-8", newline="\n")
