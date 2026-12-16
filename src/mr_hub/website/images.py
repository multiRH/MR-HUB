"""Making the site's photos light enough for phones.

``optimize_images`` resizes every photo in a folder to at most ``MAX_WIDTH`` pixels wide and saves it as a
compressed JPEG (photos saved as PNG are converted; images with transparency stay PNG). It also writes a small 16:9
thumbnail of each photo into ``thumbs/``, used by the cards on the home page.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageOps

MAX_WIDTH = 1400
THUMB_SIZE = (800, 450)
JPEG_QUALITY = 80
MIN_SAVING = 0.9  # rewrite a photo only if the new file is at least 10% smaller (avoids recompressing each run)
PHOTO_SUFFIXES = {".jpg", ".jpeg", ".png"}


@dataclass
class ImageReport:
    """What ``optimize_images`` did.

    Attributes:
        written: Files written (optimized photos and thumbnails).
        renamed: Photos whose file name changed (old name → new name): update the pages that use them.
        bytes_before: Total size of the photos before.
        bytes_after: Total size of the photos after (without thumbnails).
    """

    written: list[Path] = field(default_factory=list)
    renamed: dict[str, str] = field(default_factory=dict)
    bytes_before: int = 0
    bytes_after: int = 0


def _has_transparency(image: Image.Image) -> bool:
    return image.mode in {"RGBA", "LA"} or (image.mode == "P" and "transparency" in image.info)


def _save_jpeg(image: Image.Image, path: Path) -> None:
    image.convert("RGB").save(path, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)


def optimize_images(folder: Path) -> ImageReport:
    """Resize and compress the photos in ``folder`` and (re)write their thumbnails in ``folder/thumbs``.

    A photo is only rewritten when it is too wide, converted, or at least 10% smaller afterwards, and a thumbnail
    only when its content changes, so running this twice changes nothing.
    """
    report = ImageReport()
    thumbs = folder / "thumbs"
    thumbs.mkdir(exist_ok=True)
    for path in sorted(p for p in folder.iterdir() if p.suffix.lower() in PHOTO_SUFFIXES):
        size_before = path.stat().st_size
        report.bytes_before += size_before
        with Image.open(path) as opened:
            image = ImageOps.exif_transpose(opened)
            image.load()
        resized = image.width > MAX_WIDTH
        if resized:
            image = image.resize((MAX_WIDTH, round(image.height * MAX_WIDTH / image.width)), Image.Resampling.LANCZOS)

        keep_png = path.suffix.lower() == ".png" and _has_transparency(image)
        target = path if keep_png or path.suffix.lower() in {".jpg", ".jpeg"} else path.with_suffix(".jpg")
        candidate = target.with_name(target.name + ".tmp")
        if keep_png:
            image.save(candidate, "PNG", optimize=True)
        else:
            _save_jpeg(image, candidate)
        if resized or target != path or candidate.stat().st_size < size_before * MIN_SAVING:
            candidate.replace(target)
            report.written.append(target)
            if target != path:
                path.unlink()
                report.renamed[path.name] = target.name
        else:
            candidate.unlink()
        report.bytes_after += target.stat().st_size

        thumb = thumbs / f"{target.stem}.jpg"
        new_thumb = thumb.with_name(thumb.name + ".tmp")
        with Image.open(target) as source:
            _save_jpeg(ImageOps.fit(ImageOps.exif_transpose(source), THUMB_SIZE, Image.Resampling.LANCZOS), new_thumb)
        if thumb.exists() and thumb.read_bytes() == new_thumb.read_bytes():
            new_thumb.unlink()
        else:
            new_thumb.replace(thumb)
            report.written.append(thumb)
    return report
