"""Command-line interface, run through ``main.py``.

Commands:

- ``update``: add new publications from OpenAlex to ``content/publications.yaml``, then ``render``.
- ``render``: write the generated sections (publication list, research-page lists, home figures and latest papers).
  ``--check`` only reports out-of-date pages and fails if there are any.
- ``build``: build the public site and the developer docs in strict mode.
- ``images``: resize and compress the photos in ``docs/images_index/`` and write their thumbnails.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from mr_hub.core.config import Settings, load_settings
from mr_hub.data.models import Publication
from mr_hub.data.openalex import OpenAlexError, fetch_works, to_publication
from mr_hub.data.store import ContentError, check_areas, load_group, load_publications, save_publications
from mr_hub.publications.update import merge
from mr_hub.website.sections import MarkerError, outdated, render_pages, write_pages

Fetcher = Callable[[Settings, list[str]], list[Publication]]


def fetch_from_openalex(settings: Settings, orcids: list[str]) -> list[Publication]:
    """Fetch the works of all members from OpenAlex as publications."""
    works = fetch_works(orcids, mailto=settings.openalex_mailto, timeout=settings.timeout)
    return [publication for work in works if (publication := to_publication(work)) is not None]


def _relative(settings: Settings, paths: list[Path]) -> str:
    return "\n".join(f"  {path.relative_to(settings.root).as_posix()}" for path in paths)


def cmd_render(settings: Settings, *, check: bool = False) -> int:
    """Write (or with ``check``, verify) the generated page sections. Returns the exit code."""
    group = load_group(settings.group_file)
    publications = load_publications(settings.publications_file)
    check_areas(publications, group)
    pages = render_pages(settings.docs_dir, publications, group)
    if check:
        stale = outdated(pages)
        if stale:
            print("Generated pages are out of date; run `uv run python main.py render`:")
            print(_relative(settings, stale))
            return 1
        print("Generated pages are up to date.")
        return 0
    changed = write_pages(pages)
    print(f"Updated {len(changed)} page(s)." + (f"\n{_relative(settings, changed)}" if changed else ""))
    return 0


def cmd_update(
    settings: Settings,
    *,
    dry_run: bool = False,
    report_file: Path | None = None,
    fetcher: Fetcher = fetch_from_openalex,
) -> int:
    """Add new publications from OpenAlex, then re-render the pages. Returns the exit code."""
    group = load_group(settings.group_file)
    existing = load_publications(settings.publications_file)
    try:
        found = fetcher(settings, [member.orcid for member in group.members])
    except OpenAlexError as error:
        print(f"Update failed, nothing was changed: {error}", file=sys.stderr)
        return 1
    merged, report = merge(existing, found)
    summary = report.to_markdown()
    print(summary)
    if report_file is not None:
        Path(report_file).write_text(summary, encoding="utf-8")
    if dry_run or not report.changed:
        return 0
    save_publications(settings.publications_file, merged)
    return cmd_render(settings)


def cmd_build(settings: Settings, *, offline: bool = False) -> int:
    """Build both sites. Returns the exit code."""
    from mr_hub.website.build import build_sites  # MkDocs is only needed for this command

    outputs = build_sites(settings, offline=offline)
    print("Built:\n" + _relative(settings, outputs))
    return 0


def cmd_images(settings: Settings) -> int:
    """Optimize the site's photos for phones. Returns the exit code."""
    from mr_hub.website.images import optimize_images  # Pillow is only needed for this command

    report = optimize_images(settings.images_dir)
    print(
        f"Photos: {report.bytes_before // 1024} KB -> {report.bytes_after // 1024} KB; "
        f"{len(report.written)} file(s) written."
    )
    for old, new in report.renamed.items():
        print(f"Renamed {old} -> {new}: update the pages that use it.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """The argument parser of ``main.py``."""
    parser = argparse.ArgumentParser(prog="main.py", description="Maintain the MR-HUB website.")
    parser.add_argument("--root", type=Path, default=None, help="repository root (default: current folder)")
    commands = parser.add_subparsers(dest="command", required=True)

    update = commands.add_parser("update", help="add new publications from OpenAlex and re-render the pages")
    update.add_argument("--dry-run", action="store_true", help="report new publications without writing")
    update.add_argument("--report", type=Path, default=None, help="also write the report (Markdown) to this file")

    render = commands.add_parser("render", help="write the generated page sections")
    render.add_argument("--check", action="store_true", help="fail if a generated page is out of date")

    build = commands.add_parser("build", help="build the public site and the developer docs (strict)")
    build.add_argument("--offline", action="store_true", help="skip downloading web fonts")

    commands.add_parser("images", help="resize and compress photos, write card thumbnails")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run a command and return its exit code; content errors become a message and exit code 1."""
    args = build_parser().parse_args(argv)
    settings = load_settings(args.root)
    try:
        if args.command == "update":
            return cmd_update(settings, dry_run=args.dry_run, report_file=args.report)
        if args.command == "render":
            return cmd_render(settings, check=args.check)
        if args.command == "images":
            return cmd_images(settings)
        return cmd_build(settings, offline=args.offline)
    except (ContentError, MarkerError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
