"""Photo optimization for phones, and limits on the committed photos."""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image

from mr_hub import cli
from mr_hub.website.images import MAX_WIDTH, THUMB_SIZE, optimize_images
from tests.conftest import REPO_ROOT

MAX_PHOTO_KB = 500
MAX_THUMB_KB = 200


def _noise(width: int, height: int, mode: str = "RGB") -> Image.Image:
    """An image that does not compress to nothing, so size comparisons are meaningful."""
    return Image.effect_noise((width, height), 64).convert(mode)


def test_large_png_photo_becomes_resized_jpeg_with_thumbnail(tmp_path: Path) -> None:
    _noise(3000, 2000).save(tmp_path / "field.png")

    report = optimize_images(tmp_path)

    assert not (tmp_path / "field.png").exists()
    assert report.renamed == {"field.png": "field.jpg"}
    with Image.open(tmp_path / "field.jpg") as photo:
        assert photo.format == "JPEG" and photo.width == MAX_WIDTH
    with Image.open(tmp_path / "thumbs" / "field.jpg") as thumb:
        assert thumb.size == THUMB_SIZE
    assert report.bytes_after < report.bytes_before


def test_transparent_png_stays_png(tmp_path: Path) -> None:
    _noise(300, 200, "RGBA").save(tmp_path / "logo.png")
    report = optimize_images(tmp_path)
    assert (tmp_path / "logo.png").exists() and report.renamed == {}
    assert (tmp_path / "thumbs" / "logo.jpg").exists()


def test_second_run_changes_nothing(tmp_path: Path) -> None:
    _noise(2000, 1500).save(tmp_path / "a.jpg", quality=95)
    _noise(400, 300).save(tmp_path / "small.jpg", quality=60)
    optimize_images(tmp_path)
    before = {p: p.read_bytes() for p in tmp_path.rglob("*.jpg")}

    report = optimize_images(tmp_path)

    assert report.written == []
    assert {p: p.read_bytes() for p in tmp_path.rglob("*.jpg")} == before


def test_images_command(tmp_path: Path, capsys) -> None:
    images = tmp_path / "docs" / "images_index"
    images.mkdir(parents=True)
    _noise(1600, 900).save(images / "x.png")
    assert cli.main(["--root", str(tmp_path), "images"]) == 0
    out = capsys.readouterr().out
    assert "Renamed x.png -> x.jpg" in out
    assert "KB ->" in out


def test_committed_photos_are_light() -> None:
    """Photos stay small enough for phones (run `main.py images` after adding one)."""
    folder = REPO_ROOT / "docs" / "images_index"
    for photo in folder.glob("*.*"):
        assert photo.stat().st_size <= MAX_PHOTO_KB * 1024, f"{photo.name}: run `uv run python main.py images`"
    for thumb in (folder / "thumbs").glob("*.jpg"):
        assert thumb.stat().st_size <= MAX_THUMB_KB * 1024, thumb.name


def test_home_cards_use_existing_lazy_thumbnails() -> None:
    home = (REPO_ROOT / "docs" / "index.md").read_text(encoding="utf-8")
    cards = re.findall(r"\]\((images_index/[^)]+)\)(\{[^}]*\})", home)
    assert len(cards) == 8
    for path, attributes in cards:
        assert path.startswith("images_index/thumbs/"), path
        assert (REPO_ROOT / "docs" / path).is_file(), path
        assert "loading=lazy" in attributes
