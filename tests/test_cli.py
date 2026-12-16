"""Command line and ``main.py`` end to end, on a temporary copy of the repository."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from mr_hub import cli
from mr_hub.data.openalex import OpenAlexError
from mr_hub.data.store import load_publications
from tests.conftest import REPO_ROOT, make_publication


def test_render_check_passes_on_committed_repo(repo, capsys) -> None:
    assert cli.main(["--root", str(repo.root), "render", "--check"]) == 0
    assert "up to date" in capsys.readouterr().out


def test_render_check_fails_then_render_fixes(repo, capsys) -> None:
    page = repo.docs_dir / "publication_list.md"
    page.write_text("stale\n", encoding="utf-8")
    assert cli.main(["--root", str(repo.root), "render", "--check"]) == 1
    assert "publication_list.md" in capsys.readouterr().out
    assert cli.main(["--root", str(repo.root), "render"]) == 0
    assert cli.main(["--root", str(repo.root), "render", "--check"]) == 0


def test_update_adds_new_publication(repo, tmp_path: Path) -> None:
    before = load_publications(repo.publications_file)
    new = make_publication("10.9/brand-new", 2027, title="Brand new paper")
    report = tmp_path / "report.md"

    code = cli.cmd_update(repo, report_file=report, fetcher=lambda settings, orcids: [*before, new])

    assert code == 0
    after = load_publications(repo.publications_file)
    assert after[:-1] == before and after[-1].doi == "10.9/brand-new"
    assert "Brand new paper" in report.read_text(encoding="utf-8")
    assert "Brand new paper" in (repo.docs_dir / "index.md").read_text(encoding="utf-8")


def test_update_dry_run_and_nothing_new_write_nothing(repo) -> None:
    original = repo.publications_file.read_text(encoding="utf-8")
    new = make_publication("10.9/x", 2027)
    assert cli.cmd_update(repo, dry_run=True, fetcher=lambda s, o: [new]) == 0
    assert cli.cmd_update(repo, fetcher=lambda s, o: load_publications(repo.publications_file)) == 0
    assert repo.publications_file.read_text(encoding="utf-8") == original


def test_update_reports_source_failure(repo, capsys) -> None:
    original = repo.publications_file.read_text(encoding="utf-8")

    def failing(settings, orcids):
        raise OpenAlexError("OpenAlex answered HTTP 503")

    assert cli.cmd_update(repo, fetcher=failing) == 1
    assert "nothing was changed" in capsys.readouterr().err
    assert repo.publications_file.read_text(encoding="utf-8") == original


def test_update_command_uses_openalex(repo, monkeypatch) -> None:
    monkeypatch.setattr(cli, "fetch_works", lambda orcids, **kwargs: [])
    assert cli.main(["--root", str(repo.root), "update", "--dry-run"]) == 0


def test_content_error_becomes_message(repo, capsys) -> None:
    repo.group_file.unlink()
    assert cli.main(["--root", str(repo.root), "render"]) == 1
    assert "group.yaml not found" in capsys.readouterr().err


def test_build_both_sites_offline(repo, capsys) -> None:
    """Strict build of the public site and the developer docs (no font download)."""
    assert cli.main(["--root", str(repo.root), "build", "--offline"]) == 0
    assert (repo.root / "site" / "index.html").is_file()
    assert (repo.root / "site" / "publication_list" / "index.html").is_file()
    assert (repo.root / "site" / "dev" / "index.html").is_file()
    assert (repo.root / "site" / "dev" / "reference" / "index.html").is_file()


def test_command_is_required() -> None:
    with pytest.raises(SystemExit):
        cli.main([])


def test_main_py_end_to_end() -> None:
    """Run the real entry point as a user would."""
    result = subprocess.run(
        [sys.executable, "main.py", "render", "--check"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "up to date" in result.stdout


# --- research areas and texts (fake language model, fake HTTP) ---

import json  # noqa: E402

from mr_hub.data.abstracts import load_abstracts  # noqa: E402
from mr_hub.data.store import save_publications  # noqa: E402
from tests.conftest import FakeResponse, fake_model  # noqa: E402


def abstract_get(url, params=None, timeout=None, **kwargs):
    """OpenAlex knows 10.9/brand-new; the publisher page of 10.9/web-only has the abstract; nothing else answers."""
    if "openalex" in url:
        work = {
            "doi": "https://doi.org/10.9/brand-new",
            "abstract_inverted_index": {"Mangrove": [0], "cover": [1], "in": [2], "wetlands.": [3]},
            "keywords": [{"display_name": "Ramsar site"}],
        }
        return FakeResponse({"results": [work]})
    if url == "https://doi.org/10.9/web-only":
        return FakeResponse(status_code=302, headers={"Location": "https://pub.example/web-only"})
    if url == "https://pub.example/web-only":
        abstract = "We map urban noise with portable sound level meters across the city centre. " * 3
        return FakeResponse(text=f'<meta name="citation_abstract" content="{abstract}">')
    return FakeResponse(status_code=404)


def factory(*answers: str):
    return lambda settings, model: fake_model(*answers)


def test_update_fetches_abstract_and_sorts_by_keywords(repo, tmp_path: Path) -> None:
    before = load_publications(repo.publications_file)
    new = make_publication("10.9/brand-new", 2027, title="Brand new mangrove paper")
    web = make_publication("10.9/web-only", 2027, title="Street noise maps")
    report = tmp_path / "report.md"
    code = cli.cmd_update(
        repo, report_file=report, fetcher=lambda settings, orcids: [*before, new, web], get=abstract_get
    )
    assert code == 0
    stored = {p.key: p for p in load_publications(repo.publications_file)}
    assert stored["10.9/brand-new"].areas == ["mangroves"]
    assert stored["10.9/web-only"].areas == ["urban_noise"]
    saved = load_abstracts(repo.abstracts_file)
    assert saved["10.9/brand-new"]["keywords"] == ["Ramsar site"]
    assert saved["10.9/web-only"]["source"] == "web"
    text = report.read_text(encoding="utf-8")
    assert "Brand new mangrove paper → Mangroves (mangrove, Ramsar, wetland)" in text
    assert "1 from openalex, 1 from web" in text
    assert "OpenRouter" not in text  # sorting uses no language model
    assert "Brand new mangrove paper" in (repo.docs_dir / "research" / "mangroves.md").read_text(encoding="utf-8")


def test_update_offline_still_adds_publication(repo, tmp_path: Path) -> None:
    before = load_publications(repo.publications_file)
    report = tmp_path / "report.md"
    new = make_publication("10.9/offline", 2027, title="Something unrelated")
    assert cli.cmd_update(repo, report_file=report, fetcher=lambda s, o: [*before, new]) == 0
    text = report.read_text(encoding="utf-8")
    assert "Abstracts:** not fetched" in text  # network is disabled in tests
    assert "No area matched" in text and "- Something unrelated" in text
    assert load_publications(repo.publications_file)[-1].areas == []


def test_abstracts_command_lists_missing(repo, capsys) -> None:
    repo.abstracts_file.unlink(missing_ok=True)
    assert cli.cmd_abstracts(repo, get=abstract_get) == 0
    assert "Abstracts missing" in capsys.readouterr().out
    assert cli.main(["--root", str(repo.root), "abstracts"]) == 0  # network disabled: reported, not raised


def test_classify_without_area_and_all(repo, capsys) -> None:
    before = {p.key: list(p.areas) for p in load_publications(repo.publications_file)}
    assert cli.cmd_classify(repo, get=abstract_get) == 0
    assert "No area matched" in capsys.readouterr().out  # the four papers outside every area stay open
    assert cli.main(["--root", str(repo.root), "classify", "--all"]) == 0
    after = {p.key: p.areas for p in load_publications(repo.publications_file)}
    assert all(set(before[key]) <= set(areas) for key, areas in after.items())
    assert cli.main(["--root", str(repo.root), "render", "--check"]) == 0


def test_classify_when_every_publication_has_an_area(repo, capsys) -> None:
    publications = load_publications(repo.publications_file)
    for publication in publications:
        publication.areas = publication.areas or ["agriculture"]
    save_publications(repo.publications_file, publications)
    assert cli.cmd_classify(repo) == 0
    assert "every publication has one" in capsys.readouterr().out


def test_classify_check_changes_nothing(repo, capsys, tmp_path: Path) -> None:
    before = repo.publications_file.read_text(encoding="utf-8")
    report = tmp_path / "check.md"
    assert cli.main(["--root", str(repo.root), "classify", "--check", "--report", str(report)]) == 0
    assert "Rules vs. areas set by hand" in report.read_text(encoding="utf-8")
    assert repo.publications_file.read_text(encoding="utf-8") == before


def test_summarize_writes_area_pages(repo, tmp_path: Path) -> None:
    paragraphs = json.dumps({"paragraphs": ["Motivation.", "Methods.", "Implementation.", "Results."]})
    report = tmp_path / "r.md"
    code = cli.cmd_summarize(repo, area_keys=["mangroves"], report_file=report, model_factory=factory(paragraphs))
    assert code == 0
    page = (repo.docs_dir / "research" / "mangroves.md").read_text(encoding="utf-8")
    assert "Motivation.\n\nMethods.\n\nImplementation.\n\nResults.\n<!-- END generated:summary -->" in page
    assert "Mangroves: written from" in report.read_text(encoding="utf-8")
    assert cli.cmd_render(repo, check=True) == 0


def test_summarize_failures(repo, capsys) -> None:
    assert cli.main(["--root", str(repo.root), "summarize", "--area", "nope"]) == 1
    assert "Unknown area(s): nope" in capsys.readouterr().err
    assert cli.main(["--root", str(repo.root), "summarize"]) == 1  # no API key in tests
    assert "OPENROUTER_API_KEY" in capsys.readouterr().err
    assert cli.cmd_summarize(repo, area_keys=["mangroves"], model_factory=factory("bad", "bad")) == 1
    assert "not written" in capsys.readouterr().out
