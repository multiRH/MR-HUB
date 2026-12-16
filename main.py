"""Maintain the MR-HUB website.

Usage:
    uv run python main.py update            # add new publications from OpenAlex, re-render the pages
    uv run python main.py render [--check]  # write (or verify) the generated page sections
    uv run python main.py build             # build the public site and the developer docs
"""

from mr_hub.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
