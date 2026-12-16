"""Paths and settings, in one object.

Everything the tools read or write is located relative to the repository root, so the same code runs locally,
in tests (on a temporary copy) and in GitHub Actions.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

OPENALEX_WORKS_URL = "https://api.openalex.org/works"


@dataclass(frozen=True)
class Settings:
    """Locations of the content files and settings of the OpenAlex source.

    Attributes:
        root: Repository root.
        openalex_mailto: Optional e-mail sent to OpenAlex to use its faster "polite pool". Read from the
            ``OPENALEX_MAILTO`` environment variable; never written to any file.
        timeout: Seconds to wait for each OpenAlex request.
    """

    root: Path
    openalex_mailto: str | None = None
    timeout: float = 30.0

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
    """Create the settings for a repository root (default: the current directory)."""
    return Settings(
        root=Path(root or Path.cwd()).resolve(),
        openalex_mailto=os.environ.get("OPENALEX_MAILTO") or None,
    )
