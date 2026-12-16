"""Languages of the public site: the labels of the generated sections, and the Spanish area names.

The site is written in English (``docs/<page>.md``); the Spanish version (``docs/<page>.es.md``) is translated by a
language model on demand (``main.py translate``) and served under ``/es/`` by the ``i18n`` plugin, with a language
switch in the header. Pages without a Spanish file fall back to English.

The labels of the generated sections (tabs, buttons, figures) are fixed and listed here, so ``render`` writes the
same Spanish every time. Area titles, descriptions and photo descriptions are translated by the language model into
``content/group.es.yaml``, which people can review and correct.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import yaml

from mr_hub.data.models import Area, Group, Kind
from mr_hub.data.store import ContentError

LANGUAGES = ("en", "es")
DEFAULT_LANGUAGE = "en"


@dataclass(frozen=True)
class Labels:
    """Text of the generated sections in one language."""

    publications: str
    intro: str  # format with n=<number of publications>
    show_type: str
    all_types: str
    kind_titles: dict[Kind, str]
    kind_labels: dict[Kind, str]
    chart: str
    show_table: str
    year: str
    total: str
    by_year: str
    by_type: str
    no_publications: str
    stats: tuple[str, str, str, str]


LABELS: dict[str, Labels] = {
    "en": Labels(
        publications="Publications",
        intro=(
            "{n} publications co-authored by the MR-HUB members. "
            "Members are in **bold**; titles link to the full text where available."
        ),
        show_type="Show publication type",
        all_types="All",
        kind_titles={"journal": "Journals", "chapter": "Chapters", "proceedings": "Conference papers"},
        kind_labels={"journal": "Journal article", "chapter": "Book chapter", "proceedings": "Conference paper"},
        chart="Publications per year and type; the numbers are in the table below.",
        show_table="Show as a table",
        year="Year",
        total="Total",
        by_year="By year",
        by_type="By type",
        no_publications="*Publications on this topic will be listed here.*",
        stats=("research areas", "publications", "core members, many researchers", "working together since"),
    ),
    "es": Labels(
        publications="Publicaciones",
        intro=(
            "{n} publicaciones en coautoría de los miembros de MR-HUB. Los miembros aparecen en **negrita**; "
            "los títulos enlazan al texto completo cuando está disponible."
        ),
        show_type="Mostrar tipo de publicación",
        all_types="Todas",
        kind_titles={"journal": "Revistas", "chapter": "Capítulos de libro", "proceedings": "Congresos"},
        kind_labels={"journal": "Artículo de revista", "chapter": "Capítulo de libro", "proceedings": "Ponencia"},
        chart="Publicaciones por año y tipo; las cifras están en la tabla de abajo.",
        show_table="Mostrar como tabla",
        year="Año",
        total="Total",
        by_year="Por año",
        by_type="Por tipo",
        no_publications="*Las publicaciones de esta área aparecerán aquí.*",
        stats=(
            "áreas de investigación",
            "publicaciones",
            "miembros principales y numerosos investigadores",
            "trabajando juntos desde",
        ),
    ),
}

AREA_FIELDS = ("title", "description", "image_alt")


def localized_path(page: str, language: str) -> str:
    """``research/air.md`` → ``research/air.es.md`` (the English path is unchanged)."""
    if language == DEFAULT_LANGUAGE:
        return page
    stem, _, suffix = page.rpartition(".")
    return f"{stem}.{language}.{suffix}"


def load_area_translations(path: Path) -> dict[str, dict[str, str]]:
    """Translated area fields keyed by area key, from ``content/group.<lang>.yaml`` (missing file: none)."""
    if not path.exists():
        return {}
    try:
        data: Any = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as error:
        raise ContentError(f"{path} is not valid YAML: {error}") from error
    areas = data.get("areas", {}) if isinstance(data, dict) else {}
    if not isinstance(areas, dict):
        raise ContentError(f"{path}: 'areas' must map area keys to their fields")
    return {str(key): {f: str(v[f]) for f in AREA_FIELDS if v and v.get(f)} for key, v in areas.items()}


def save_area_translations(path: Path, areas: dict[str, dict[str, str]], *, source: str, note: str) -> None:
    """Write translated area fields, with the hash of the English areas they were made from."""
    header = (
        "# Spanish area titles, descriptions and photo descriptions, written by `main.py translate` (language model).\n"
        "# Correct them by hand if needed; `translate` rewrites them only when the English areas change.\n"
    )
    body = yaml.safe_dump(
        {"source": source, "note": note, "areas": areas}, allow_unicode=True, sort_keys=False, width=1000
    )
    path.write_text(header + body, encoding="utf-8", newline="\n")


def stored_source(path: Path) -> str:
    """The source hash stored in ``content/group.<lang>.yaml``, or ``""``."""
    if not path.exists():
        return ""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return str(data.get("source", "")) if isinstance(data, dict) else ""


def localized_group(group: Group, translations: dict[str, dict[str, str]]) -> Group:
    """The group with area titles, descriptions and photo descriptions replaced where a translation exists."""
    areas: list[Area] = []
    for area in group.areas:
        fields = translations.get(area.key, {})
        areas.append(replace(area, **{name: fields[name] for name in AREA_FIELDS if fields.get(name)}))
    return replace(group, areas=tuple(areas))
