"""Spanish version: labels, area translations, page translation and the ``translate`` command (offline, fake model)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from mr_hub import cli
from mr_hub.core.llm import LLMError, UsageTracker
from mr_hub.core.prompts import load_prompt
from mr_hub.data.store import load_group, load_publications
from mr_hub.translation import pages as translation
from mr_hub.website import i18n, sections
from tests.conftest import REPO_ROOT, fake_model

PAGE = """---
title: Home
description: The group.
hide:
  - toc
---

# Welcome to the group

Some text with [a link](research/index.md) and a button.
{ .md-button }

:material-volcano-outline: Volcanoes

<!-- BEGIN generated:latest -->
- old generated list
<!-- END generated:latest -->

<!-- BEGIN generated:summary -->
We measure gases.
<!-- END generated:summary -->
"""


def spanish(text: str) -> str:
    """What a well-behaved model answers: the same structure, with the prose changed."""
    return (
        text.replace("title: Home", "title: Inicio")
        .replace("Welcome to the group", "Bienvenidos al grupo")
        .replace("We measure gases.", "Medimos gases.")
    )


def test_prepare_empties_generated_sections_but_keeps_summaries() -> None:
    prepared = translation.prepare(PAGE)
    assert "<!-- BEGIN generated:latest -->\n<!-- END generated:latest -->" in prepared
    assert "old generated list" not in prepared
    assert "We measure gases." in prepared
    assert translation.source_hash(prepared) == translation.source_hash(translation.prepare(PAGE))


def test_check_translation_accepts_prose_changes_and_rejects_structure_changes() -> None:
    prepared = translation.prepare(PAGE)
    assert translation.check_translation(prepared, spanish(prepared)) == []
    broken = {
        "generated-section markers": prepared.replace("<!-- END generated:latest -->\n", ""),
        "link and image targets": prepared.replace("(research/index.md)", "(investigacion/index.md)"),
        "attribute lists": prepared.replace("{ .md-button }", ""),
        "icons": prepared.replace(":material-volcano-outline:", ""),
        "headings": prepared.replace("# Welcome", "## Welcome"),
        "front-matter keys": prepared.replace("description: The group.\n", ""),
        "front-matter hide": prepared.replace("  - toc", "  - navigation"),
    }
    for name, text in broken.items():
        assert f"{name} differ" in translation.check_translation(prepared, text), name
    assert "empty answer" in translation.check_translation(prepared, "  ")
    assert translation.check_translation(prepared, "---\ntitle: [\n---\n")[0].startswith("front matter")


def test_clean_answer_removes_code_fences() -> None:
    assert translation.clean_answer("```markdown\n# Hola\n```") == "# Hola\n"
    assert translation.clean_answer("# Hola\n\n") == "# Hola\n"


def test_translate_text_retries_once_then_fails() -> None:
    prompt = load_prompt(REPO_ROOT / "prompts", translation.PAGE_PROMPT)
    prepared = translation.prepare(PAGE)
    tracker = UsageTracker()
    model = fake_model("# no markers", spanish(prepared))
    result = translation.translate_text(prepared, language="es", model=model, prompt=prompt, tracker=tracker)
    assert "Bienvenidos al grupo" in result
    assert len(tracker.records) == 2
    with pytest.raises(LLMError, match="structure"):
        translation.translate_text(
            prepared, language="es", model=fake_model("# a", "# b"), prompt=prompt, tracker=tracker
        )
    with pytest.raises(LLMError, match="too long"):
        translation.translate_text("x" * 50_000, language="es", model=model, prompt=prompt, tracker=tracker)


def test_note_records_the_source_hash(tmp_path: Path) -> None:
    page = tmp_path / "index.es.md"
    page.write_text(translation.with_note("# Hola\n", source="index.md", digest="abcd1234", model="m", on=date.today()))
    assert translation.stored_hash(page) == "abcd1234"
    assert translation.stored_hash(tmp_path / "missing.es.md") == ""


def test_prompts_have_the_variables_the_code_passes() -> None:
    page = load_prompt(REPO_ROOT / "prompts", translation.PAGE_PROMPT)
    areas = load_prompt(REPO_ROOT / "prompts", translation.AREAS_PROMPT)
    assert set(page.input_variables) == translation.PAGE_VARIABLES
    assert set(areas.input_variables) == translation.AREAS_VARIABLES


def test_source_pages_skip_translations_and_the_publication_list(repo) -> None:
    (repo.docs_dir / "about.es.md").write_text("# Acerca de\n", encoding="utf-8")
    names = [p.relative_to(repo.docs_dir).as_posix() for p in translation.source_pages(repo.docs_dir)]
    assert "about.md" in names and "index.md" in names
    assert not any(name.endswith(".es.md") for name in names)
    assert sections.PUBLICATION_PAGE not in names


def area_answer(group) -> str:
    return json.dumps(
        {
            "areas": {
                a.key: {"title": f"ES {a.title}", "description": "Descripción.", "image_alt": "Foto."}
                for a in group.areas
            }
        }
    )


def test_translate_areas_checks_the_keys(repo) -> None:
    group = load_group(repo.group_file)
    prompt = load_prompt(repo.prompts_dir, translation.AREAS_PROMPT)
    result = translation.translate_areas(
        group, language="es", model=fake_model(area_answer(group)), prompt=prompt, tracker=UsageTracker()
    )
    assert list(result) == [a.key for a in group.areas]
    wrong = json.dumps({"areas": {"other": {"title": "x", "description": "y"}}})
    with pytest.raises(LLMError, match="area keys"):
        translation.translate_areas(
            group, language="es", model=fake_model(wrong), prompt=prompt, tracker=UsageTracker()
        )


def test_area_translation_file_round_trip(tmp_path: Path, repo) -> None:
    group = load_group(repo.group_file)
    path = tmp_path / "group.es.yaml"
    assert i18n.load_area_translations(path) == {} and i18n.stored_source(path) == ""
    key = group.areas[0].key
    i18n.save_area_translations(path, {key: {"title": "Título", "description": "Texto."}}, source="ab12", note="n")
    assert i18n.stored_source(path) == "ab12"
    local = i18n.localized_group(group, i18n.load_area_translations(path))
    assert local.areas[0].title == "Título"
    assert local.areas[0].image_alt == group.areas[0].image_alt  # untranslated fields keep the English text
    assert local.areas[1] == group.areas[1]
    path.write_text("areas: [1, 2]\n", encoding="utf-8")
    with pytest.raises(i18n.ContentError):
        i18n.load_area_translations(path)


def test_localized_path() -> None:
    assert i18n.localized_path("research/air.md", "es") == "research/air.es.md"
    assert i18n.localized_path("index.md", "en") == "index.md"


def test_spanish_publication_page_keeps_titles(repo) -> None:
    publications = load_publications(repo.publications_file)
    group = load_group(repo.group_file)
    english = sections.render_publication_page(publications, group)
    spanish_page = sections.render_publication_page(publications, group, i18n.LABELS["es"])
    assert "# Publicaciones" in spanish_page and '=== "Por año"' in spanish_page
    assert "Mostrar como tabla" in spanish_page and ">Todas</button>" in spanish_page
    for publication in publications:
        assert publication.title in spanish_page or publication.title not in english


def test_render_fills_existing_spanish_pages_only(repo) -> None:
    for old in repo.docs_dir.rglob("*.es.md"):
        old.unlink()
    publications = load_publications(repo.publications_file)
    group = load_group(repo.group_file)
    spanish_list = repo.docs_dir / i18n.localized_path(sections.PUBLICATION_PAGE, "es")
    pages = sections.render_pages(repo.docs_dir, publications, group)
    assert [p for p in pages if p.name.endswith(".es.md")] == [spanish_list]  # always generated

    (repo.docs_dir / "index.es.md").write_text((repo.docs_dir / "index.md").read_text(encoding="utf-8"), "utf-8")
    pages = sections.render_pages(repo.docs_dir, publications, group)
    assert "trabajando juntos desde" in pages[repo.docs_dir / "index.es.md"]
    assert "working together since" in pages[repo.docs_dir / "index.md"]


def translating_factory(group):
    """A model factory whose model translates every page correctly, then the areas."""

    def make(settings, model):
        answers = [
            spanish(translation.prepare(page.read_text(encoding="utf-8")))
            for page in translation.source_pages(settings.docs_dir)
        ]
        return fake_model(*answers, area_answer(group))

    return make


def test_translate_command_writes_pages_and_skips_unchanged(repo, tmp_path: Path) -> None:
    for old in repo.docs_dir.rglob("*.es.md"):
        old.unlink()
    repo.group_translation_file("es").unlink(missing_ok=True)
    group = load_group(repo.group_file)
    report = tmp_path / "r.md"
    assert cli.cmd_translate(repo, report_file=report, model_factory=translating_factory(group)) == 0
    sources = translation.source_pages(repo.docs_dir)
    for page in sources:
        assert page.with_suffix(".es.md").exists(), page
    text = report.read_text(encoding="utf-8")
    assert f"{len(sources)} page(s) written" in text and "**Area names:** translated" in text
    home = (repo.docs_dir / "index.es.md").read_text(encoding="utf-8")
    assert "trabajando juntos desde" in home  # render filled the generated sections in Spanish
    assert "ES " in home  # with the translated area titles
    assert cli.cmd_render(repo, check=True) == 0

    def no_model(settings, model):
        raise AssertionError("nothing should be translated")

    assert cli.cmd_translate(repo, report_file=report, model_factory=no_model) == 0
    assert "every page is up to date" in report.read_text(encoding="utf-8")


def test_translate_command_failures(repo, capsys) -> None:
    assert cli.main(["--root", str(repo.root), "translate", "--page", "nope.md"]) == 1
    assert "Unknown page(s): nope.md" in capsys.readouterr().err
    assert cli.main(["--root", str(repo.root), "translate", "--all"]) == 1  # no API key in tests
    assert "OPENROUTER_API_KEY" in capsys.readouterr().err
    code = cli.cmd_translate(
        repo, pages=["about.md"], model_factory=lambda s, m: fake_model("# bad", "# bad", "{}", "{}")
    )
    assert code == 1
    assert "Not translated" in capsys.readouterr().out


def test_texts_command_summarizes_then_translates_what_changed(repo, tmp_path: Path) -> None:
    paragraphs = json.dumps({"paragraphs": ["Motivation.", "Methods.", "Implementation.", "Results."]})
    page = repo.docs_dir / "research" / "mangroves.md"
    calls = []

    def factory(settings, model):
        calls.append(model)
        if len(calls) == 1:
            return fake_model(paragraphs)  # summarize
        # translate, created after the summary was written: only the mangroves page changed
        return fake_model(spanish(translation.prepare(page.read_text(encoding="utf-8"))))

    report = tmp_path / "r.md"
    assert cli.cmd_texts(repo, area_keys=["mangroves"], report_file=report, model_factory=factory) == 0
    text = report.read_text(encoding="utf-8")
    assert "Mangroves: written from" in text
    assert "1 page(s) written" in text and "- research/mangroves.md" in text
    assert "**OpenRouter usage:** 2 calls" in text  # one line for both steps
    spanish_page = (repo.docs_dir / "research" / "mangroves.es.md").read_text(encoding="utf-8")
    assert (
        "Motivation." in spanish_page
        and "source " + translation.source_hash(translation.prepare(page.read_text(encoding="utf-8"))) in spanish_page
    )
    assert cli.cmd_render(repo, check=True) == 0


def test_texts_command_stops_when_nothing_was_written(repo, capsys) -> None:
    assert cli.main(["--root", str(repo.root), "texts", "--area", "nope"]) == 1
    assert "Unknown area(s): nope" in capsys.readouterr().err
    assert cli.main(["--root", str(repo.root), "texts"]) == 1  # no API key in tests: no translation attempted
    err = capsys.readouterr().err
    assert "OPENROUTER_API_KEY" in err and "Nothing translated" not in err
