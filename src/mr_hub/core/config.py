"""Paths and settings, in one object.

Everything the tools read or write is located relative to the repository root, so the same code runs locally,
in tests (on a temporary copy) and in GitHub Actions.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

OPENALEX_WORKS_URL = "https://api.openalex.org/works"
CROSSREF_WORKS_URL = "https://api.crossref.org/works"
OPENROUTER_URL = "https://openrouter.ai/api/v1"
SITE_URL = "https://multirh.github.io/MR-HUB/"
DEFAULT_SUMMARY_MODEL = "anthropic/claude-sonnet-5.5"
DEFAULT_TRANSLATE_MODEL = "anthropic/claude-sonnet-5.5"


@dataclass(frozen=True)
class Settings:
    """Locations of the content files and settings of the OpenAlex source.

    Attributes:
        root: Repository root.
        openalex_mailto: Optional e-mail sent to OpenAlex and Crossref to use their faster "polite pool". Read from
            the ``OPENALEX_MAILTO`` environment variable; never written to any file.
        timeout: Seconds to wait for each OpenAlex or Crossref request.
        openrouter_api_key: Key for the language model (``OPENROUTER_API_KEY``); never shown or written anywhere.
        summary_model: OpenRouter model that writes the research-area texts (``MRHUB_SUMMARY_MODEL``).
        translate_model: OpenRouter model that translates the site (``MRHUB_TRANSLATE_MODEL``).
    """

    root: Path
    openalex_mailto: str | None = None
    timeout: float = 30.0
    openrouter_api_key: str | None = field(default=None, repr=False)
    summary_model: str = DEFAULT_SUMMARY_MODEL
    translate_model: str = DEFAULT_TRANSLATE_MODEL

    @property
    def content_dir(self) -> Path:
        """Folder with the structured content (``content/``)."""
        return self.root / "content"

    @property
    def group_file(self) -> Path:
        """Members, research areas and founding year (``content/group.yaml``)."""
        return self.content_dir / "group.yaml"

    @property
    def publications_file(self) -> Path:
        """All publications, the source of the generated lists (``content/publications.yaml``)."""
        return self.content_dir / "publications.yaml"

    @property
    def abstracts_file(self) -> Path:
        """Abstracts and keywords by DOI, for sorting publications and area texts (``content/abstracts.yaml``)."""
        return self.content_dir / "abstracts.yaml"

    def group_translation_file(self, language: str) -> Path:
        """Translated area titles and descriptions (``content/group.<language>.yaml``)."""
        return self.content_dir / f"group.{language}.yaml"

    @property
    def prompts_dir(self) -> Path:
        """Prompt templates for the language model (``prompts/``)."""
        return self.root / "prompts"

    @property
    def usage_log(self) -> Path:
        """Local CSV log of every language-model call (``data/llm_usage.csv``, not committed)."""
        return self.root / "data" / "llm_usage.csv"

    @property
    def docs_dir(self) -> Path:
        """Markdown source of the public website (``docs/``)."""
        return self.root / "docs"

    @property
    def images_dir(self) -> Path:
        """Photos of the public website (``docs/images_index/``); thumbnails go in its ``thumbs/`` folder."""
        return self.docs_dir / "images_index"

    @property
    def site_configs(self) -> tuple[Path, Path]:
        """MkDocs configurations: the public site first, then the developer docs built into ``site/dev``."""
        return self.root / "mkdocs.yml", self.root / "mkdocs.dev.yml"


def load_settings(root: Path | str | None = None) -> Settings:
    """Create the settings for a repository root (default: the current directory).

    Values come from the environment; a ``.env`` file in the root is read first (it never overrides variables that
    are already set, such as GitHub Actions secrets).
    """
    resolved = Path(root or Path.cwd()).resolve()
    load_dotenv(resolved / ".env", override=False)
    return Settings(
        root=resolved,
        openalex_mailto=os.environ.get("OPENALEX_MAILTO") or None,
        openrouter_api_key=os.environ.get("OPENROUTER_API_KEY") or None,
        summary_model=os.environ.get("MRHUB_SUMMARY_MODEL") or DEFAULT_SUMMARY_MODEL,
        translate_model=os.environ.get("MRHUB_TRANSLATE_MODEL") or DEFAULT_TRANSLATE_MODEL,
    )
