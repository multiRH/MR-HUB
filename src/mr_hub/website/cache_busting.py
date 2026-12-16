"""MkDocs hook: give the site's own stylesheets and scripts a URL that changes with their content.

GitHub Pages lets browsers keep a file for 10 minutes under the same URL, so after a deploy a browser could combine
the new pages with an old ``extra.css`` (the first publications chart showed black bars that way). This hook appends
``?v=<first 8 characters of the file's SHA-256>`` to every local ``extra_css`` and ``extra_javascript`` entry, so a
changed file always gets a new URL and an unchanged one stays cached.

Used in ``mkdocs.yml`` with ``hooks: [src/mr_hub/website/cache_busting.py]``.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any


def versioned(docs_dir: Path, path: str) -> str:
    """``path`` with ``?v=<hash>`` when it is a file in ``docs_dir``; URLs and missing files are left as they are."""
    if "://" in path or "?" in path:
        return path
    file = docs_dir / path
    if not file.is_file():
        return path
    return f"{path}?v={hashlib.sha256(file.read_bytes()).hexdigest()[:8]}"


def on_config(config: Any, **kwargs: Any) -> Any:
    """Version the local entries of ``extra_css`` and ``extra_javascript``."""
    docs_dir = Path(config["docs_dir"])
    config["extra_css"] = [versioned(docs_dir, path) for path in config["extra_css"]]
    for index, script in enumerate(config["extra_javascript"]):
        if isinstance(script, str):
            config["extra_javascript"][index] = versioned(docs_dir, script)
        else:  # ExtraScriptValue (MkDocs 1.5+)
            script.path = versioned(docs_dir, script.path)
    return config
