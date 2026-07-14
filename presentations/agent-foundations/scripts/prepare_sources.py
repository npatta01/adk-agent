#!/usr/bin/env python3
"""Decode the photographed slide sources into browser-friendly JPEGs."""

from pathlib import Path
import argparse

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener


EXPECTED_NAMES = [f"IMG_{number:04d}.HEIC" for number in range(291, 323)]


def discover_source_files(source_dir: Path) -> list[Path]:
    files = sorted(source_dir.glob("IMG_*.HEIC"))
    if [path.name for path in files] != EXPECTED_NAMES:
        raise ValueError("Expected IMG_0291 through IMG_0322 with no gaps")
    return files


def prepare_sources(source_dir: Path, output_dir: Path) -> int:
    register_heif_opener()
    files = discover_source_files(source_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for source in files:
        destination = output_dir / f"{source.stem}.jpg"
        with Image.open(source) as image:
            rgb = ImageOps.exif_transpose(image).convert("RGB")
            rgb.save(destination, format="JPEG", quality=94, optimize=True)

    return len(files)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert photographed HEIC slide sources into JPEG previews."
    )
    parser.add_argument("source_dir", type=Path)
    parser.add_argument(
        "output_dir",
        nargs="?",
        type=Path,
        default=Path("source-preview"),
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    count = prepare_sources(args.source_dir, args.output_dir)
    print(f"Prepared {count} source images (IMG_0291–IMG_0322)")


if __name__ == "__main__":
    main()
