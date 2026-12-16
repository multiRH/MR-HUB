"""Translating the website's pages and area names with a language model (on demand, ``main.py translate``).

Each English page ``docs/<page>.md`` becomes ``docs/<page>.<lang>.md``. Before translation the generated sections are
emptied (except the area ``summary`` texts, which are prose): ``main.py render`` fills them in the target language
from the content files, so publication titles and references stay exactly as published. The publication list page
is generated as a whole and is not translated here.

The model must keep the page's structure. A translation is accepted only when its generated-section markers, link
and image targets, attribute lists, icons, headings and front-matter keys match the original; otherwise it is asked
once more, then the page is reported as not translated.

Each translation ends with a note recording a hash of the English text it came from, so ``translate`` only redoes
pages whose English changed (``--all`` redoes every page).
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from mr_hub.core.llm import MAX_ATTEMPTS, LLMError, UsageTracker, ask_json
from mr_hub.data.models import Group
from mr_hub.website.i18n import AREA_FIELDS, LANGUAGES
from mr_hub.website.sections import PUBLICATION_PAGE

PAGE_PROMPT = "translate_page"
PAGE_VARIABLES = frozenset({"language", "page"})
AREAS_PROMPT = "translate_areas"
AREAS_VARIABLES = frozenset({"language", "areas"})
LANGUAGE_NAMES = {"es": "Spanish (formal, Latin American, as used in El Salvador)"}
KEEP_GENERATED = frozenset({"summary"})  # prose sections that are translated, not regenerated
MAX_PAGE_CHARS = 40_000
MAX_AREA_FIELD_CHARS = 400

_GENERATED = re.compile(r"(<!-- BEGIN generated:(?P<name>[\w-]+) -->)\n.*?\n?(<!-- END generated:(?P=name) -->)", re.S)
_NOTE = re.compile(r"\n*<!-- Translated by `main\.py translate` from \S+ \(source (?P<hash>[0-9a-f]{8})\)[^>]*-->\s*$")
_FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def source_pages(docs_dir: Path) -> list[Path]:
    """English pages to translate: every ``*.md`` except translations and the generated publication list."""
    suffixes = tuple(f".{language}.md" for language in LANGUAGES)
    return sorted(
        path
        for path in docs_dir.rglob("*.md")
        if not path.name.endswith(suffixes) and path.relative_to(docs_dir).as_posix() != PUBLICATION_PAGE
    )


def prepare(text: str) -> str:
    """The text sent for translation: generated sections emptied, except the prose ones in ``KEEP_GENERATED``."""

    def empty(match: re.Match[str]) -> str:
        return match.group(0) if match.group("name") in KEEP_GENERATED else f"{match.group(1)}\n{match.group(3)}"

    return _GENERATED.sub(empty, text)


def source_hash(prepared: str) -> str:
    """Short hash of the prepared English text, stored in the translation's note."""
    return hashlib.sha256(prepared.encode("utf-8")).hexdigest()[:8]


def stored_hash(translation: Path) -> str:
    """The source hash recorded in a translated page, or ``""`` (no page, or no note)."""
    if not translation.exists():
        return ""
    match = _NOTE.search(translation.read_text(encoding="utf-8"))
    return match.group("hash") if match else ""


def _structure(text: str) -> dict[str, object]:
    front = _FRONT_MATTER.match(text)
    meta = yaml.safe_load(front.group(1)) if front else {}
    meta = meta if isinstance(meta, dict) else {}
    body = text[front.end() :] if front else text
    return {
        "generated-section markers": re.findall(r"<!-- (?:BEGIN|END) generated:[\w-]+ -->", body),
        "link and image targets": sorted(re.findall(r"\]\(([^)\s]+)", body)),
        "attribute lists": sorted(re.findall(r"\{ ?[.#:]?[\w-]+(?:[ =][^}\n]*)?\}", body)),
        "icons": sorted(re.findall(r":(?:material|fontawesome|octicons|simple)-[\w-]+:", body)),
        "headings": Counter(len(m) for m in re.findall(r"^(#{1,6}) ", body, re.M)),
        "front-matter keys": sorted(meta),
        "front-matter hide": meta.get("hide"),
    }


def check_translation(original: str, translated: str) -> list[str]:
    """What the translation changed that it must keep (empty when the structure is intact)."""
    try:
        before, after = _structure(original), _structure(translated)
    except yaml.YAMLError as error:
        return [f"front matter is not valid YAML: {error}"]
    problems = [f"{name} differ" for name in before if before[name] != after[name]]
    if not translated.strip():
        problems.append("empty answer")
    return problems


def clean_answer(text: str) -> str:
    """Remove code fences a model may put around its answer; end with one newline."""
    text = text.strip()
    fenced = re.fullmatch(r"```[\w-]*\n(.*)\n```", text, re.S)
    return (fenced.group(1) if fenced else text).rstrip() + "\n"


def translate_text(
    prepared: str,
    *,
    language: str,
    model: BaseChatModel,
    prompt: ChatPromptTemplate,
    tracker: UsageTracker,
) -> str:
    """Translate one prepared page; retried once when the structure changed.

    Raises:
        LLMError: If the model fails, or no answer keeps the page's structure.
    """
    if len(prepared) > MAX_PAGE_CHARS:
        raise LLMError(f"page too long to translate in one call ({len(prepared)} characters)")
    messages = prompt.format_messages(language=LANGUAGE_NAMES[language], page=prepared)
    problems: list[str] = []
    for _ in range(MAX_ATTEMPTS):
        try:
            answer = model.invoke(messages)
        except Exception as error:  # boundary: any client/network error becomes a message for the report
            raise LLMError(f"translate: the language model call failed: {error}") from error
        tracker.record("translate", answer, getattr(model, "model_name", ""))
        content = answer.content if isinstance(answer.content, str) else json.dumps(answer.content)
        translated = clean_answer(content)
        problems = check_translation(prepared, translated)
        if not problems:
            return translated
    raise LLMError("the translation changed the page structure: " + "; ".join(problems))


def with_note(translated: str, *, source: str, digest: str, model: str, on: date) -> str:
    """The translated page with a closing note naming its English source, hash, date and model."""
    note = (
        f"<!-- Translated by `main.py translate` from {source} (source {digest}) on {on.isoformat()} with {model}. "
        "Corrections can be made here; translate rewrites this page only when the English page changes. -->"
    )
    return f"{translated.rstrip()}\n\n{note}\n"


class _AreaText(BaseModel):
    title: str = Field(min_length=1, max_length=80)
    description: str = Field(min_length=1, max_length=MAX_AREA_FIELD_CHARS)
    image_alt: str = Field(default="", max_length=MAX_AREA_FIELD_CHARS)


class _AreaTranslations(BaseModel):
    areas: dict[str, _AreaText]


def areas_source(group: Group) -> str:
    """The English area fields as JSON (sent to the model), in area order."""
    return json.dumps(
        {area.key: {name: getattr(area, name) for name in AREA_FIELDS} for area in group.areas},
        ensure_ascii=False,
        indent=1,
    )


def translate_areas(
    group: Group,
    *,
    language: str,
    model: BaseChatModel,
    prompt: ChatPromptTemplate,
    tracker: UsageTracker,
) -> dict[str, dict[str, str]]:
    """Translated title, description and photo description of every area.

    Raises:
        LLMError: If the model fails, gives invalid JSON, or the area keys differ.
    """
    answer = ask_json(
        model,
        prompt,
        {"language": LANGUAGE_NAMES[language], "areas": areas_source(group)},
        _AreaTranslations,
        tracker,
        feature="translate",
    )
    keys = [area.key for area in group.areas]
    if sorted(answer.areas) != sorted(keys):
        raise LLMError("translate: the area keys of the answer differ from group.yaml")
    return {key: answer.areas[key].model_dump() for key in keys}


@dataclass
class TranslateReport:
    """What a translation run did, for the console and the pull request."""

    language: str
    written: list[str]
    unchanged: list[str]
    failed: list[tuple[str, str]]
    areas: str

    def to_markdown(self) -> str:
        """Summary in Markdown."""
        lines = [
            f"**Translation ({self.language}):** {len(self.written)} page(s) written, {len(self.unchanged)} up to date"
        ]
        lines += ["", *[f"- {page}" for page in self.written]] if self.written else []
        if self.failed:
            lines += ["", f"**Not translated:** {len(self.failed)}", ""]
            lines += [f"- {page}: {error}" for page, error in self.failed]
        lines += ["", f"**Area names:** {self.areas}"]
        return "\n".join(lines) + "\n"


def pending(pages: Mapping[str, tuple[str, Path]], *, force: bool) -> list[str]:
    """Names of the pages to translate: those whose English changed since their translation (all with ``force``)."""
    return [name for name, (prepared, target) in pages.items() if force or stored_hash(target) != source_hash(prepared)]
