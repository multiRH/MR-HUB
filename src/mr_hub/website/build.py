"""Building the public website and the developer docs with MkDocs.

The public site is built into ``site/`` and the developer docs into ``site/dev/``, so both are published together
on GitHub Pages.
"""

from __future__ import annotations

import os
from pathlib import Path

from mkdocs.commands.build import build
from mkdocs.config import load_config

from mr_hub.core.config import Settings


def build_sites(settings: Settings, *, offline: bool = False, site_dir: Path | None = None) -> list[Path]:
    """Build both sites in strict mode (warnings, such as broken links, fail the build).

    Args:
        settings: Repository settings.
        offline: Skip the privacy plugin, which downloads the web fonts; used by tests.
        site_dir: Output folder (default: the ``site_dir`` of ``mkdocs.yml``, i.e. ``site/``).

    Returns:
        The output folders, public site first.

    Raises:
        mkdocs.exceptions.Abort: If a build fails or has warnings.
    """
    previous = os.environ.get("MKDOCS_PRIVACY")
    if offline:
        os.environ["MKDOCS_PRIVACY"] = "false"
    try:
        public_config, dev_config = settings.site_configs
        outputs: list[Path] = []
        for config_file, subfolder in ((public_config, ""), (dev_config, "dev")):
            overrides = {}
            if site_dir is not None:
                overrides["site_dir"] = str(Path(site_dir) / subfolder)
            config = load_config(config_file=str(config_file), strict=True, **overrides)
            build(config)
            outputs.append(Path(config["site_dir"]))
        return outputs
    finally:
        if previous is None:
            os.environ.pop("MKDOCS_PRIVACY", None)
        else:
            os.environ["MKDOCS_PRIVACY"] = previous
