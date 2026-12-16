"""Sorting publications into research areas.

The language model sees every area (key, title, description and a few publication titles already in it) and the
publication's title, venue and abstract, and answers with the matching area keys. A publication can belong to several
areas. Suggested areas are only ever added to a publication: areas assigned by people are never removed.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from mr_hub.core.llm import LLMError, UsageTracker, ask_json
from mr_hub.data.models import Group, Publication

PROMPT_NAME = "classify_publication"
PROMPT_VARIABLES = frozenset({"areas", "title", "venue", "abstract"})
MAX_AREAS = 3
EXAMPLES_PER_AREA = 6
MAX_TITLE_CHARS = 300
MAX_ABSTRACT_CHARS = 3000
NO_ABSTRACT = "(no abstract available: classify from the title and venue)"


class Classification(BaseModel):
    """The model's answer. Lengths are bounded, because the text it reads could try to steer it."""

    areas: list[str] = Field(default_factory=list, max_length=10)
    new_area: str = Field(default="", max_length=80)
    reason: str = Field(default="", max_length=400)


@dataclass
class ClassifyReport:
    """What a classification run changed or suggested.

    Attributes:
        assigned: ``(publication, areas added)`` for every publication that gained areas.
        new_areas: ``(publication, suggested new area)`` when no existing area fits.
        failed: ``(publication, error message)``.
        ignored_keys: Area keys the model invented (dropped).
    """

    assigned: list[tuple[Publication, list[str]]] = field(default_factory=list)
    new_areas: list[tuple[Publication, str]] = field(default_factory=list)
    failed: list[tuple[Publication, str]] = field(default_factory=list)
    ignored_keys: set[str] = field(default_factory=set)

    def to_markdown(self, group: Group) -> str:
        """Summary for the console and the pull request."""
        titles = {area.key: area.title for area in group.areas}
        lines = [f"**Research areas assigned:** {len(self.assigned)} publication(s)", ""]
        for publication, added in self.assigned:
            names = ", ".join(titles.get(key, key) for key in added)
            lines.append(f"- {publication.title} → {names}")
        if self.new_areas:
            lines += ["", "**No area fits; suggested new areas** (add them to `content/group.yaml` if useful):", ""]
            lines += [f"- {publication.title} → *{name}*" for publication, name in self.new_areas]
        if self.failed:
            lines += ["", f"**Not classified:** {len(self.failed)}", ""]
            lines += [f"- {publication.title}: {error}" for publication, error in self.failed]
        if self.ignored_keys:
            lines += ["", f"Ignored unknown area keys from the model: {', '.join(sorted(self.ignored_keys))}"]
        return "\n".join(lines) + "\n"


def describe_areas(group: Group, publications: list[Publication]) -> str:
    """The area list given to the model, with a few example titles per area."""
    blocks = []
    for area in group.areas:
        examples = [p.title for p in publications if area.key in p.areas][:EXAMPLES_PER_AREA]
        lines = [f"- {area.key}: {area.title}. {area.description}"]
        lines += [f"    - {title[:MAX_TITLE_CHARS]}" for title in examples]
        blocks.append("\n".join(lines))
    return "\n".join(blocks)


def classify_publication(
    publication: Publication,
    abstract: str,
    *,
    group: Group,
    areas_text: str,
    model: BaseChatModel,
    prompt: ChatPromptTemplate,
    tracker: UsageTracker,
) -> tuple[list[str], str, set[str]]:
    """Ask the model for the areas of one publication.

    Returns:
        Valid area keys (at most ``MAX_AREAS``, in the model's order), a suggested new area (or ``""``), and the
        unknown keys the model returned.
    """
    answer = ask_json(
        model,
        prompt,
        {
            "areas": areas_text,
            "title": publication.title[:MAX_TITLE_CHARS],
            "venue": publication.venue[:MAX_TITLE_CHARS],
            "abstract": abstract[:MAX_ABSTRACT_CHARS] or NO_ABSTRACT,
        },
        Classification,
        tracker,
        feature="classify",
    )
    known = {area.key for area in group.areas}
    keys = list(dict.fromkeys(key.strip() for key in answer.areas))
    valid = [key for key in keys if key in known][:MAX_AREAS]
    return valid, ("" if valid else answer.new_area.strip()), {key for key in keys if key not in known}


def classify_publications(
    publications: list[Publication],
    targets: list[Publication],
    abstracts: dict[str, dict[str, str]],
    *,
    group: Group,
    model: BaseChatModel,
    prompt: ChatPromptTemplate,
    tracker: UsageTracker,
) -> ClassifyReport:
    """Classify ``targets`` (a subset of ``publications``) and add the suggested areas to them in place.

    A failure on one publication is reported and does not stop the others.
    """
    report = ClassifyReport()
    areas_text = describe_areas(group, publications)
    for publication in targets:
        abstract = abstracts.get(publication.key, {}).get("abstract", "")
        try:
            keys, new_area, unknown = classify_publication(
                publication,
                abstract,
                group=group,
                areas_text=areas_text,
                model=model,
                prompt=prompt,
                tracker=tracker,
            )
        except LLMError as error:
            report.failed.append((publication, str(error)))
            continue
        report.ignored_keys |= unknown
        added = [key for key in keys if key not in publication.areas]
        if added:
            publication.areas.extend(added)
            report.assigned.append((publication, added))
        if new_area:
            report.new_areas.append((publication, new_area))
    return report
