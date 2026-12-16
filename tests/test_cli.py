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
