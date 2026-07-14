#!/usr/bin/env python3
"""Decode the photographed slide sources into browser-friendly JPEGs."""

from pathlib import Path
import argparse

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener


DEFAULT_SOURCE = Path(
    "/home/npatta01/.codex/attachments/2a195048-9d4c-4230-93cb-cb38d4a1a994"
)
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).parents[1] / "source-preview",
    )
    args = parser.parse_args()
    count = prepare_sources(args.source, args.output)
    print(f"Prepared {count} source images (IMG_0291–IMG_0322)")


if __name__ == "__main__":
    main()
