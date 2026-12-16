"""Writing the introduction of a research-area page from the abstracts of its publications.

The text has four paragraphs: motivation, methods, implementation and results. It is written on demand
(``main.py summarize``) into the ``summary`` section of the area page, between markers, and can be edited by hand
afterwards; running ``summarize`` again replaces it.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field, field_validator

from mr_hub.core.llm import UsageTracker, ask_json
from mr_hub.data.models import Area, Publication
from mr_hub.publications.formatting import newest_first

PROMPT_NAME = "summarize_area"
PROMPT_VARIABLES = frozenset({"area_title", "area_description", "publications"})
MAX_PUBLICATIONS = 30
MAX_ABSTRACT_CHARS = 2500
MAX_PARAGRAPH_CHARS = 1500


class AreaText(BaseModel):
    """The model's answer: exactly four paragraphs of bounded length."""

    paragraphs: list[str] = Field(min_length=4, max_length=4)

    @field_validator("paragraphs")
    @classmethod
    def _plain_paragraphs(cls, paragraphs: list[str]) -> list[str]:
        cleaned = [" ".join(p.split()) for p in paragraphs]
        for paragraph in cleaned:
            if not paragraph or len(paragraph) > MAX_PARAGRAPH_CHARS:
                raise ValueError("each paragraph must have text and be at most 1500 characters")
            if paragraph.startswith(("#", "-", "*", "<")):
                raise ValueError("paragraphs must be plain prose, without headings, lists or HTML")
        return cleaned


def describe_publications(publications: list[Publication], abstracts: Mapping[str, Mapping[str, Any]]) -> str:
    """The publication list given to the model, newest first, with keywords and abstracts."""
    blocks = []
    for publication in newest_first(publications)[:MAX_PUBLICATIONS]:
        entry = abstracts.get(publication.key) or {}
        abstract = entry.get("abstract") or ""
        body = abstract[:MAX_ABSTRACT_CHARS] if abstract else "(no abstract available: use the title and keywords only)"
        lines = [f"### {publication.year}: {publication.title}", f"Venue: {publication.venue}"]
        if entry.get("keywords"):
            lines.append("Keywords: " + ", ".join(entry["keywords"]))
        blocks.append("\n".join([*lines, f"Abstract: {body}"]))
    return "\n\n".join(blocks)


def summarize_area(
    area: Area,
    publications: list[Publication],
    abstracts: Mapping[str, Mapping[str, Any]],
    *,
    model: BaseChatModel,
    prompt: ChatPromptTemplate,
    tracker: UsageTracker,
) -> list[str]:
    """Ask the model for the four paragraphs of an area's introduction.

    Raises:
        ValueError: If the area has no publications.
        LLMError: If the model fails or gives no valid answer.
    """
    members = [p for p in publications if area.key in p.areas]
    if not members:
        raise ValueError(f"{area.title}: no publications to write about")
    answer = ask_json(
        model,
        prompt,
        {
            "area_title": area.title,
            "area_description": area.description,
            "publications": describe_publications(members, abstracts),
        },
        AreaText,
        tracker,
        feature="summarize",
    )
    return answer.paragraphs


def summary_block(paragraphs: list[str], *, sources: int, with_abstract: int, model: str, on: date) -> str:
    """The Markdown written between the summary markers, with a note on how it was made."""
    note = (
        f"<!-- Written by `main.py summarize` on {on.isoformat()} with {model} from {sources} publications "
        f"({with_abstract} with abstract). Edit freely; running summarize again replaces this text. -->"
    )
    return note + "\n\n" + "\n\n".join(paragraphs)
