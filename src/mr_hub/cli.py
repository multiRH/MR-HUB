"""Command-line interface, run through ``main.py``.

Commands:

- ``update``: add new publications from OpenAlex, fetch their abstracts, sort them into research areas with the
  language model (if ``OPENROUTER_API_KEY`` is set), then ``render``.
- ``abstracts``: fetch missing abstracts from OpenAlex and Crossref into ``content/abstracts.yaml``.
- ``classify``: sort publications without a research area into areas (``--all``: check every publication; areas are
  only added, never removed).
- ``summarize``: write the introduction of research-area pages from their abstracts (on demand).
- ``render``: write the generated sections (publication lists, area cards, home figures and latest papers).
  ``--check`` only reports out-of-date pages and fails if there are any.
- ``build``: build the public site and the developer docs in strict mode.
- ``images``: resize and compress the photos in ``docs/images_index/`` and write their thumbnails.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path

from langchain_core.language_models import BaseChatModel

from mr_hub.core.config import Settings, load_settings
from mr_hub.core.llm import LLMError, UsageTracker, make_chat_model
from mr_hub.core.prompts import PromptError, load_prompt
from mr_hub.data.abstracts import complete_abstracts, load_abstracts, save_abstracts
from mr_hub.data.models import Publication
from mr_hub.data.openalex import Getter, OpenAlexError, fetch_works, to_publication
from mr_hub.data.store import ContentError, check_areas, load_group, load_publications, save_publications
from mr_hub.publications.update import merge
from mr_hub.research import classify, summarize
from mr_hub.website.sections import MarkerError, outdated, render_pages, write_pages, write_summary

Fetcher = Callable[[Settings, list[str]], list[Publication]]
ModelFactory = Callable[[Settings, str], BaseChatModel]


def fetch_from_openalex(settings: Settings, orcids: list[str]) -> list[Publication]:
    """Fetch the works of all members from OpenAlex as publications."""
    works = fetch_works(orcids, mailto=settings.openalex_mailto, timeout=settings.timeout)
    return [publication for work in works if (publication := to_publication(work)) is not None]


def _relative(settings: Settings, paths: list[Path]) -> str:
    return "\n".join(f"  {path.relative_to(settings.root).as_posix()}" for path in paths)


def _finish(summary: str, report_file: Path | None) -> None:
    print(summary)
    if report_file is not None:
        Path(report_file).write_text(summary, encoding="utf-8")


def _log_usage(settings: Settings, tracker: UsageTracker) -> str:
    tracker.append_csv(settings.usage_log)
    return tracker.summary() + "\n"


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


def _fill_abstracts(settings: Settings, publications: list[Publication], get: Getter | None) -> str:
    """Fetch missing abstracts for ``publications`` and save them; returns a report line (never raises)."""
    abstracts = load_abstracts(settings.abstracts_file)
    try:
        missing = complete_abstracts(
            abstracts, [p.doi for p in publications], get=get, mailto=settings.openalex_mailto, timeout=settings.timeout
        )
    except OpenAlexError as error:
        return f"**Abstracts:** not fetched ({error})\n"
    save_abstracts(settings.abstracts_file, abstracts)
    if not missing:
        return "**Abstracts:** all available\n"
    listed = "\n".join(f"- {doi}" for doi in missing)
    return f"**Abstracts missing** (paste them into `content/abstracts.yaml` with `source: manual`):\n\n{listed}\n"


def _classify(
    settings: Settings,
    publications: list[Publication],
    targets: list[Publication],
    model_factory: ModelFactory,
    tracker: UsageTracker,
) -> str:
    """Sort ``targets`` into areas in place; returns the report (never raises for LLM problems)."""
    group = load_group(settings.group_file)
    try:
        model = model_factory(settings, settings.classify_model)
        prompt = load_prompt(settings.prompts_dir, classify.PROMPT_NAME)
    except (LLMError, PromptError) as error:
        return f"**Research areas:** not assigned ({error})\n"
    abstracts = load_abstracts(settings.abstracts_file)
    report = classify.classify_publications(
        publications, targets, abstracts, group=group, model=model, prompt=prompt, tracker=tracker
    )
    return report.to_markdown(group)


def cmd_update(
    settings: Settings,
    *,
    dry_run: bool = False,
    report_file: Path | None = None,
    fetcher: Fetcher = fetch_from_openalex,
    model_factory: ModelFactory = make_chat_model,
    get: Getter | None = None,
) -> int:
    """Add new publications from OpenAlex, sort them into areas, then re-render the pages. Returns the exit code."""
    group = load_group(settings.group_file)
    existing = load_publications(settings.publications_file)
    try:
        found = fetcher(settings, [member.orcid for member in group.members])
    except OpenAlexError as error:
        print(f"Update failed, nothing was changed: {error}", file=sys.stderr)
        return 1
    merged, report = merge(existing, found)
    summary = report.to_markdown()
    if dry_run or not report.changed:
        _finish(summary, report_file)
        return 0

    tracker = UsageTracker()
    summary += "\n" + _fill_abstracts(settings, report.added, get)
    summary += "\n" + _classify(settings, merged, report.added, model_factory, tracker)
    summary += "\n" + _log_usage(settings, tracker)
    save_publications(settings.publications_file, merged)
    _finish(summary, report_file)
    return cmd_render(settings)


def cmd_abstracts(settings: Settings, *, report_file: Path | None = None, get: Getter | None = None) -> int:
    """Fetch the missing abstracts of all publications. Returns the exit code."""
    publications = load_publications(settings.publications_file)
    _finish(_fill_abstracts(settings, publications, get), report_file)
    return 0


def cmd_classify(
    settings: Settings,
    *,
    check_all: bool = False,
    report_file: Path | None = None,
    model_factory: ModelFactory = make_chat_model,
    get: Getter | None = None,
) -> int:
    """Sort publications into research areas (only adds areas). Returns the exit code."""
    publications = load_publications(settings.publications_file)
    targets = publications if check_all else [p for p in publications if not p.areas]
    if not targets:
        _finish("**Research areas:** every publication has one\n", report_file)
        return 0
    tracker = UsageTracker()
    summary = _fill_abstracts(settings, targets, get)
    summary += "\n" + _classify(settings, publications, targets, model_factory, tracker)
    summary += "\n" + _log_usage(settings, tracker)
    save_publications(settings.publications_file, publications)
    _finish(summary, report_file)
    return cmd_render(settings)


def cmd_summarize(
    settings: Settings,
    *,
    area_keys: list[str] | None = None,
    report_file: Path | None = None,
    model_factory: ModelFactory = make_chat_model,
) -> int:
    """Write the introduction of research-area pages from their abstracts. Returns the exit code."""
    group = load_group(settings.group_file)
    known = {area.key for area in group.areas}
    unknown = sorted(set(area_keys or []) - known)
    if unknown:
        print(f"Unknown area(s): {', '.join(unknown)}. Known: {', '.join(sorted(known))}", file=sys.stderr)
        return 1
    areas = [area for area in group.areas if not area_keys or area.key in area_keys]
    publications = load_publications(settings.publications_file)
    abstracts = load_abstracts(settings.abstracts_file)
    try:
        model = model_factory(settings, settings.summary_model)
        prompt = load_prompt(settings.prompts_dir, summarize.PROMPT_NAME)
    except (LLMError, PromptError) as error:
        print(f"Summaries not written: {error}", file=sys.stderr)
        return 1

    tracker = UsageTracker()
    lines = ["**Research-area texts:**", ""]
    failures = 0
    for area in areas:
        members = [p for p in publications if area.key in p.areas]
        try:
            paragraphs = summarize.summarize_area(
                area, publications, abstracts, model=model, prompt=prompt, tracker=tracker
            )
        except (ValueError, LLMError) as error:
            failures += 1
            lines.append(f"- {area.title}: not written ({error})")
            continue
        block = summarize.summary_block(
            paragraphs,
            sources=len(members),
            with_abstract=sum(1 for p in members if p.key in abstracts),
            model=settings.summary_model,
            on=date.today(),
        )
        write_summary(settings.docs_dir / area.page, block)
        lines.append(f"- {area.title}: written from {len(members)} publications")
    _finish("\n".join(lines) + "\n\n" + _log_usage(settings, tracker), report_file)
    return 1 if failures == len(areas) else 0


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
    report_help = "also write the report (Markdown) to this file"

    update = commands.add_parser("update", help="add new publications from OpenAlex, sort them, re-render")
    update.add_argument("--dry-run", action="store_true", help="report new publications without writing")
    update.add_argument("--report", type=Path, default=None, help=report_help)

    abstracts = commands.add_parser("abstracts", help="fetch missing abstracts from OpenAlex and Crossref")
    abstracts.add_argument("--report", type=Path, default=None, help=report_help)

    classify_cmd = commands.add_parser("classify", help="sort publications without an area into research areas")
    classify_cmd.add_argument("--all", action="store_true", help="check every publication (only adds areas)")
    classify_cmd.add_argument("--report", type=Path, default=None, help=report_help)

    summarize_cmd = commands.add_parser("summarize", help="write the research-area texts from the abstracts")
    summarize_cmd.add_argument("--area", action="append", default=None, help="area key (repeatable; default: all)")
    summarize_cmd.add_argument("--report", type=Path, default=None, help=report_help)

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
        match args.command:
            case "update":
                return cmd_update(settings, dry_run=args.dry_run, report_file=args.report)
            case "abstracts":
                return cmd_abstracts(settings, report_file=args.report)
            case "classify":
                return cmd_classify(settings, check_all=args.all, report_file=args.report)
            case "summarize":
                return cmd_summarize(settings, area_keys=args.area, report_file=args.report)
            case "render":
                return cmd_render(settings, check=args.check)
            case "images":
                return cmd_images(settings)
            case _:
                return cmd_build(settings, offline=args.offline)
    except (ContentError, MarkerError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
