"""Command-line interface, run through ``main.py``.

Commands:

- ``update``: add new publications from OpenAlex, fetch their abstracts and keywords, sort them into research areas
  with keyword rules (no language model), then ``render``.
- ``abstracts``: fetch missing abstracts and keywords from OpenAlex, Crossref and publisher pages into
  ``content/abstracts.yaml``.
- ``classify``: sort publications without a research area into areas with keyword rules (``--all``: check every
  publication; areas are only added, never removed; ``--check``: compare the rules with the areas set by hand).
- ``summarize``: write the introduction of research-area pages from their abstracts with a language model (on demand,
  needs ``OPENROUTER_API_KEY``).
- ``texts``: the on-demand text update in one run: ``summarize``, then ``translate`` (which picks up the rewritten
  area pages and any English page edited since), then ``render``; one report.
- ``translate``: translate the pages into Spanish with a language model (on demand, needs ``OPENROUTER_API_KEY``);
  only pages whose English changed, or ``--all``, or the ``--page`` given; then ``render``.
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
from mr_hub.data.web import LandingPages
from mr_hub.publications.update import merge
from mr_hub.research import classify, summarize
from mr_hub.translation import pages as translation
from mr_hub.website.i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGES,
    load_area_translations,
    localized_path,
    save_area_translations,
    stored_source,
)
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


def _translations(settings: Settings) -> dict[str, dict[str, dict[str, str]]]:
    """Translated area fields of every other language (``content/group.<lang>.yaml``)."""
    return {
        language: load_area_translations(settings.group_translation_file(language))
        for language in LANGUAGES
        if language != DEFAULT_LANGUAGE
    }


def cmd_render(settings: Settings, *, check: bool = False) -> int:
    """Write (or with ``check``, verify) the generated page sections. Returns the exit code."""
    group = load_group(settings.group_file)
    publications = load_publications(settings.publications_file)
    check_areas(publications, group)
    pages = render_pages(settings.docs_dir, publications, group, _translations(settings))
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


def _fill_abstracts(
    settings: Settings, publications: list[Publication], get: Getter | None, pages: LandingPages | None = None
) -> str:
    """Fetch missing abstracts and keywords for ``publications`` and save them; returns a report (never raises)."""
    abstracts = load_abstracts(settings.abstracts_file)
    try:
        report = complete_abstracts(
            abstracts,
            [p.doi for p in publications],
            get=get,
            mailto=settings.openalex_mailto,
            timeout=settings.timeout,
            pages=pages,
        )
    except OpenAlexError as error:
        return f"**Abstracts:** not fetched ({error})\n"
    save_abstracts(settings.abstracts_file, abstracts)
    return report.to_markdown()


def _classify(settings: Settings, targets: list[Publication]) -> str:
    """Sort ``targets`` into areas in place with the keyword rules; returns the report."""
    group = load_group(settings.group_file)
    report = classify.classify_publications(targets, load_abstracts(settings.abstracts_file), group=group)
    return report.to_markdown(group)


def cmd_update(
    settings: Settings,
    *,
    dry_run: bool = False,
    report_file: Path | None = None,
    fetcher: Fetcher = fetch_from_openalex,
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

    summary += "\n" + _fill_abstracts(settings, report.added, get)
    summary += "\n" + _classify(settings, report.added)
    save_publications(settings.publications_file, merged)
    _finish(summary, report_file)
    return cmd_render(settings)


def cmd_abstracts(settings: Settings, *, report_file: Path | None = None, get: Getter | None = None) -> int:
    """Fetch the missing abstracts and keywords of all publications. Returns the exit code."""
    publications = load_publications(settings.publications_file)
    _finish(_fill_abstracts(settings, publications, get), report_file)
    return 0


def cmd_classify(
    settings: Settings,
    *,
    check_all: bool = False,
    check: bool = False,
    report_file: Path | None = None,
    get: Getter | None = None,
) -> int:
    """Sort publications into research areas with the keyword rules (only adds areas). Returns the exit code.

    With ``check``, nothing is fetched or written: the rules are compared with the areas set by hand.
    """
    publications = load_publications(settings.publications_file)
    if check:
        group = load_group(settings.group_file)
        result = classify.check_rules(publications, load_abstracts(settings.abstracts_file), group=group)
        _finish(result.to_markdown(group), report_file)
        return 0
    targets = publications if check_all else [p for p in publications if not p.areas]
    if not targets:
        _finish("**Research areas:** every publication has one\n", report_file)
        return 0
    summary = _fill_abstracts(settings, targets, get)
    summary += "\n" + _classify(settings, targets)
    save_publications(settings.publications_file, publications)
    _finish(summary, report_file)
    return cmd_render(settings)


def _summarize(
    settings: Settings, *, area_keys: list[str] | None, model_factory: ModelFactory, tracker: UsageTracker
) -> tuple[int, str]:
    """Write the area introductions. Returns the exit code and the report (without the usage line)."""
    group = load_group(settings.group_file)
    known = {area.key for area in group.areas}
    unknown = sorted(set(area_keys or []) - known)
    if unknown:
        print(f"Unknown area(s): {', '.join(unknown)}. Known: {', '.join(sorted(known))}", file=sys.stderr)
        return 1, ""
    areas = [area for area in group.areas if not area_keys or area.key in area_keys]
    publications = load_publications(settings.publications_file)
    abstracts = load_abstracts(settings.abstracts_file)
    try:
        model = model_factory(settings, settings.summary_model)
        prompt = load_prompt(settings.prompts_dir, summarize.PROMPT_NAME)
    except (LLMError, PromptError) as error:
        print(f"Summaries not written: {error}", file=sys.stderr)
        return 1, ""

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
            with_abstract=sum(1 for p in members if (abstracts.get(p.key) or {}).get("abstract")),
            model=settings.summary_model,
            on=date.today(),
        )
        write_summary(settings.docs_dir / area.page, block)
        lines.append(f"- {area.title}: written from {len(members)} publications")
    return (1 if failures == len(areas) else 0), "\n".join(lines) + "\n"


def cmd_summarize(
    settings: Settings,
    *,
    area_keys: list[str] | None = None,
    report_file: Path | None = None,
    model_factory: ModelFactory = make_chat_model,
) -> int:
    """Write the introduction of research-area pages from their abstracts. Returns the exit code."""
    tracker = UsageTracker()
    code, report = _summarize(settings, area_keys=area_keys, model_factory=model_factory, tracker=tracker)
    if report:
        _finish(report + "\n" + _log_usage(settings, tracker), report_file)
    return code


def _translate(
    settings: Settings,
    *,
    language: str,
    pages: list[str] | None,
    force: bool,
    model_factory: ModelFactory,
    tracker: UsageTracker,
) -> tuple[int, str]:
    """Translate the pages and area names whose English changed. Returns the exit code and the report."""
    docs = settings.docs_dir
    sources = {path.relative_to(docs).as_posix(): path for path in translation.source_pages(docs)}
    unknown = sorted(set(pages or []) - set(sources))
    if unknown:
        print(f"Unknown page(s): {', '.join(unknown)}. Pages: {', '.join(sources)}", file=sys.stderr)
        return 1, ""
    chosen = {name: path for name, path in sources.items() if not pages or name in pages}
    prepared = {
        name: (translation.prepare(path.read_text(encoding="utf-8")), docs / localized_path(name, language))
        for name, path in chosen.items()
    }
    todo = translation.pending(prepared, force=force or bool(pages))
    group = load_group(settings.group_file)
    areas_file = settings.group_translation_file(language)
    areas_hash = translation.source_hash(translation.areas_source(group))
    areas_todo = force or stored_source(areas_file) != areas_hash
    if not todo and not areas_todo:
        return 0, f"**Translation ({language}):** every page is up to date\n"
    try:
        model = model_factory(settings, settings.translate_model)
        page_prompt = load_prompt(settings.prompts_dir, translation.PAGE_PROMPT)
        areas_prompt = load_prompt(settings.prompts_dir, translation.AREAS_PROMPT)
    except (LLMError, PromptError) as error:
        print(f"Nothing translated: {error}", file=sys.stderr)
        return 1, ""

    written: list[str] = []
    failed: list[tuple[str, str]] = []
    for name in todo:
        text, target = prepared[name]
        try:
            translated = translation.translate_text(
                text, language=language, model=model, prompt=page_prompt, tracker=tracker
            )
        except LLMError as error:
            failed.append((name, str(error)))
            continue
        digest = translation.source_hash(text)
        target.write_text(
            translation.with_note(
                translated, source=name, digest=digest, model=settings.translate_model, on=date.today()
            ),
            encoding="utf-8",
            newline="\n",
        )
        written.append(name)
    areas_status = "up to date"
    if areas_todo:
        try:
            areas = translation.translate_areas(
                group, language=language, model=model, prompt=areas_prompt, tracker=tracker
            )
            note = f"translated on {date.today().isoformat()} with {settings.translate_model}"
            save_area_translations(areas_file, areas, source=areas_hash, note=note)
            areas_status = f"translated ({areas_file.relative_to(settings.root).as_posix()})"
        except LLMError as error:
            areas_status = f"not translated ({error})"
            failed.append(("area names", str(error)))
    report = translation.TranslateReport(
        language, written, [n for n in prepared if n not in todo], failed, areas_status
    )
    return (1 if failed and not written else 0), report.to_markdown()


def cmd_translate(
    settings: Settings,
    *,
    language: str = "es",
    pages: list[str] | None = None,
    force: bool = False,
    report_file: Path | None = None,
    model_factory: ModelFactory = make_chat_model,
) -> int:
    """Translate the pages (and area names) whose English changed, then re-render. Returns the exit code."""
    tracker = UsageTracker()
    code, report = _translate(
        settings, language=language, pages=pages, force=force, model_factory=model_factory, tracker=tracker
    )
    if not report:
        return code
    _finish(report + ("\n" + _log_usage(settings, tracker) if tracker.records else ""), report_file)
    rendered = cmd_render(settings)
    return code or rendered


def cmd_texts(
    settings: Settings,
    *,
    area_keys: list[str] | None = None,
    report_file: Path | None = None,
    model_factory: ModelFactory = make_chat_model,
) -> int:
    """Update every LLM-written text in one run: the area introductions, then the Spanish version, then render.

    The translation step picks up the rewritten area pages, and any English page edited since its last translation.
    One report, with one usage line for both steps. Returns the exit code.
    """
    tracker = UsageTracker()
    code, summaries = _summarize(settings, area_keys=area_keys, model_factory=model_factory, tracker=tracker)
    if not summaries:
        return code  # nothing was written (unknown area, no key): do not translate either
    translated_code, translated = _translate(
        settings, language="es", pages=None, force=False, model_factory=model_factory, tracker=tracker
    )
    _finish(
        summaries + "\n" + (translated or "**Translation:** not run\n") + "\n" + _log_usage(settings, tracker),
        report_file,
    )
    rendered = cmd_render(settings)
    return code or translated_code or rendered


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

    update = commands.add_parser("update", help="add new publications from OpenAlex, sort them into areas, re-render")
    update.add_argument("--dry-run", action="store_true", help="report new publications without writing")
    update.add_argument("--report", type=Path, default=None, help=report_help)

    abstracts = commands.add_parser(
        "abstracts", help="fetch missing abstracts and keywords (OpenAlex, Crossref, publisher pages)"
    )
    abstracts.add_argument("--report", type=Path, default=None, help=report_help)

    classify_cmd = commands.add_parser("classify", help="sort publications into research areas (keyword rules)")
    classify_cmd.add_argument("--all", action="store_true", help="check every publication (only adds areas)")
    classify_cmd.add_argument("--check", action="store_true", help="compare the rules with the areas set by hand")
    classify_cmd.add_argument("--report", type=Path, default=None, help=report_help)

    summarize_cmd = commands.add_parser("summarize", help="write the research-area texts with a language model")
    summarize_cmd.add_argument("--area", action="append", default=None, help="area key (repeatable; default: all)")
    summarize_cmd.add_argument("--report", type=Path, default=None, help=report_help)

    texts_cmd = commands.add_parser(
        "texts", help="rewrite the area texts and update the Spanish version (language model, one run)"
    )
    texts_cmd.add_argument("--area", action="append", default=None, help="area key (repeatable; default: all)")
    texts_cmd.add_argument("--report", type=Path, default=None, help=report_help)

    translate_cmd = commands.add_parser("translate", help="translate the pages into Spanish with a language model")
    translate_cmd.add_argument("--page", action="append", default=None, help="page under docs/ (repeatable)")
    translate_cmd.add_argument("--all", action="store_true", help="translate every page, also unchanged ones")
    translate_cmd.add_argument("--report", type=Path, default=None, help=report_help)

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
                return cmd_classify(settings, check_all=args.all, check=args.check, report_file=args.report)
            case "summarize":
                return cmd_summarize(settings, area_keys=args.area, report_file=args.report)
            case "texts":
                return cmd_texts(settings, area_keys=args.area, report_file=args.report)
            case "translate":
                return cmd_translate(settings, pages=args.page, force=args.all, report_file=args.report)
            case "render":
                return cmd_render(settings, check=args.check)
            case "images":
                return cmd_images(settings)
            case _:
                return cmd_build(settings, offline=args.offline)
    except (ContentError, MarkerError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
