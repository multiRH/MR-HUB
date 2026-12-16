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
from tests.conftest import FakeResponse, fake_model  # noqa: E402


def abstract_get(url, params=None, timeout=None):
    """OpenAlex knows an abstract for 10.9/brand-new; Crossref knows nothing."""
    if "openalex" in url:
        return FakeResponse(
            {"results": [{"doi": "https://doi.org/10.9/brand-new", "abstract_inverted_index": {"Mangroves.": [0]}}]}
        )
    return FakeResponse(status_code=404)


def factory(*answers: str):
    return lambda settings, model: fake_model(*answers)


def test_update_fetches_abstract_and_assigns_areas(repo, tmp_path: Path) -> None:
    before = load_publications(repo.publications_file)
    new = make_publication("10.9/brand-new", 2027, title="Brand new mangrove paper")
    report = tmp_path / "report.md"
    code = cli.cmd_update(
        repo,
        report_file=report,
        fetcher=lambda settings, orcids: [*before, new],
        model_factory=factory(json.dumps({"areas": ["mangroves", "thermic_heat"], "new_area": "", "reason": "r"})),
        get=abstract_get,
    )
    assert code == 0
    stored = load_publications(repo.publications_file)[-1]
    assert stored.areas == ["mangroves", "thermic_heat"]
    assert load_abstracts(repo.abstracts_file)["10.9/brand-new"]["abstract"] == "Mangroves."
    text = report.read_text(encoding="utf-8")
    assert "Brand new mangrove paper → Mangroves, Thermic Heat" in text
    assert "**OpenRouter usage:** 1 calls" in text
    assert "Brand new mangrove paper" in (repo.docs_dir / "research" / "mangroves.md").read_text(encoding="utf-8")
    assert repo.usage_log.exists()


def test_update_without_key_still_adds_publication(repo, tmp_path: Path) -> None:
    before = load_publications(repo.publications_file)
    report = tmp_path / "report.md"
    new = make_publication("10.9/no-key", 2027)
    assert cli.cmd_update(repo, report_file=report, fetcher=lambda s, o: [*before, new]) == 0
    text = report.read_text(encoding="utf-8")
    assert "Abstracts:** not fetched" in text  # network is disabled in tests
    assert "not assigned (OPENROUTER_API_KEY is not set" in text
    assert load_publications(repo.publications_file)[-1].areas == []


def test_abstracts_command_lists_missing(repo, capsys) -> None:
    repo.abstracts_file.unlink(missing_ok=True)
    assert cli.cmd_abstracts(repo, get=abstract_get) == 0
    assert "Abstracts missing" in capsys.readouterr().out
    assert cli.main(["--root", str(repo.root), "abstracts"]) == 0  # network disabled: reported, not raised


def test_classify_only_publications_without_area(repo, capsys) -> None:
    publications = load_publications(repo.publications_file)
    without = [p for p in publications if not p.areas]
    answers = [json.dumps({"areas": ["agriculture"], "new_area": "", "reason": "r"})] * len(without)
    if without:
        assert cli.cmd_classify(repo, model_factory=factory(*answers), get=abstract_get) == 0
        assert all(p.areas for p in load_publications(repo.publications_file))
    assert cli.cmd_classify(repo, model_factory=factory()) == 0
    assert "every publication has one" in capsys.readouterr().out


def test_classify_all_only_adds(repo) -> None:
    before = {p.key: list(p.areas) for p in load_publications(repo.publications_file)}
    answers = [json.dumps({"areas": ["urban_noise"], "new_area": "", "reason": "r"})] * len(before)
    assert cli.cmd_classify(repo, check_all=True, model_factory=factory(*answers), get=abstract_get) == 0
    for p in load_publications(repo.publications_file):
        assert set(before[p.key]) <= set(p.areas) and "urban_noise" in p.areas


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


def test_classify_command_without_key(repo, capsys) -> None:
    assert cli.main(["--root", str(repo.root), "classify", "--all"]) == 0
    assert "not assigned (OPENROUTER_API_KEY" in capsys.readouterr().out
