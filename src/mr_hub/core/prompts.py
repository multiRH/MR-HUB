"""Prompt templates, kept as Markdown files in ``prompts/``.

Each file has a ``## System`` section and a ``## Human`` section. Placeholders are written ``{name}``; literal braces
(e.g. in a JSON example) are doubled: ``{{`` and ``}}``.
"""

from __future__ import annotations

import re
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate


class PromptError(ValueError):
    """A prompt file is missing or does not have both sections."""


def load_prompt(prompts_dir: Path, name: str) -> ChatPromptTemplate:
    """Load ``prompts/<name>.md`` as a chat prompt with a system and a human message."""
    path = prompts_dir / f"{name}.md"
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise PromptError(f"{path} not found") from error
    sections = dict(
        (match.group(1).lower(), match.group(2).strip())
        for match in re.finditer(r"^## (System|Human)\s*\n(.*?)(?=^## (?:System|Human)\s*$|\Z)", text, re.M | re.S)
    )
    if set(sections) != {"system", "human"}:
        raise PromptError(f"{path} needs a '## System' and a '## Human' section")
    return ChatPromptTemplate.from_messages([("system", sections["system"]), ("human", sections["human"])])
