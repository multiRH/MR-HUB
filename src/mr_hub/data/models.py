"""Data models: publications, members, research areas and the group."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal, get_args

Kind = Literal["journal", "chapter", "proceedings"]
KINDS: tuple[str, ...] = get_args(Kind)


def normalize_doi(doi: str) -> str:
    """Return a DOI without URL prefix, in lower case, for comparing DOIs."""
    doi = doi.strip()
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", doi, flags=re.IGNORECASE)
    return doi.lower()


@dataclass
class Publication:
    """One publication, as stored in ``content/publications.yaml``.

    Attributes:
        doi: DOI without the ``https://doi.org/`` prefix.
        title: Title without quotes.
        authors: Author list as displayed, e.g. ``"O. O. Flores-Cortez, C. Pocasangre, and F. Arévalo"``.
        year: Publication year.
        venue: Journal, book or conference, with volume and pages where known.
        kind: ``journal``, ``chapter`` or ``proceedings``: the section of the publication list.
        url: Preferred link for the title (e.g. ResearchGate); empty to link the DOI.
        areas: Keys of the research areas whose pages list this publication.
    """

    doi: str
    title: str
    authors: str
    year: int
    venue: str
    kind: Kind
    url: str = ""
    areas: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(f"{self.doi}: kind must be one of {', '.join(KINDS)}, not {self.kind!r}")

    @property
    def key(self) -> str:
        """Normalized DOI, used to recognise the same publication from different sources."""
        return normalize_doi(self.doi)

    @property
    def doi_url(self) -> str:
        """Resolvable DOI link."""
        return f"https://doi.org/{self.doi}"

    @property
    def link(self) -> str:
        """Link for the title: the stored URL, or the DOI link."""
        return self.url or self.doi_url


@dataclass(frozen=True)
class Member:
    """A core member of the group.

    Attributes:
        name: Full name.
        orcid: ORCID iD (``0000-0000-0000-0000``), used to find the member's works on OpenAlex.
        name_pattern: Regular expression matching how the name appears in author lists, for bolding.
    """

    name: str
    orcid: str
    name_pattern: str


@dataclass(frozen=True)
class Area:
    """A research area with its own page.

    Attributes:
        key: Identifier used in ``Publication.areas``.
        title: Display name.
        page: Page path relative to ``docs/``.
        description: One sentence: the card text, also given to the language model that writes the area text.
        image: Photo file name in ``docs/images_index/`` (its thumbnail is used on the home page card).
        image_alt: Description of the photo, read aloud to blind visitors.
        icon: Material icon for the research overview, e.g. ``material-volcano-outline``.
        keywords: Words and phrases (English and Spanish) that sort publications into this area; see
            :mod:`mr_hub.research.classify`.
    """

    key: str
    title: str
    page: str
    description: str = ""
    image: str = ""
    image_alt: str = ""
    icon: str = "material-flask-outline"
    keywords: tuple[str, ...] = ()


@dataclass(frozen=True)
class Group:
    """The group: members, research areas and the year it started."""

    members: tuple[Member, ...]
    areas: tuple[Area, ...]
    since: int

    def area(self, key: str) -> Area:
        """Return the area with this key; raises ``KeyError`` if it does not exist."""
        for area in self.areas:
            if area.key == key:
                return area
        raise KeyError(key)
