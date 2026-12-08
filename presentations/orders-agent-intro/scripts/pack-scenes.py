"""Pack the original story scenes for the offline deck and check their fidelity."""

import argparse
from base64 import b64decode, b64encode
from io import BytesIO
import json
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageStat


DATA_URL_PREFIX = "data:image/webp;base64,"


def check_scene(source, original, packed):
    with Image.open(BytesIO(packed)) as image:
        if image.format != "WEBP" or image.size != original.size:
            raise ValueError(f"{source.name} must retain its dimensions as WebP")
        if image.info.get("icc_profile") != original.info.get("icc_profile"):
            raise ValueError(f"{source.name} must retain its color profile")

        expected = original.convert("RGBA")
        actual = image.convert("RGBA")
        if expected.getchannel("A").tobytes() != actual.getchannel("A").tobytes():
            raise ValueError(f"{source.name} must retain its transparency")
        difference = ImageChops.difference(expected.convert("RGB"), actual.convert("RGB"))
        if max(ImageStat.Stat(difference).mean) > 4:
            raise ValueError(f"{source.name} differs too much from the source image")


def pack_scene(source):
    with Image.open(source) as original:
        output = BytesIO()
        original.convert("RGBA").save(
            output,
            format="WEBP",
            quality=85,
            method=4,
            exact=True,
            icc_profile=original.info.get("icc_profile"),
        )
        packed = output.getvalue()
        check_scene(source, original, packed)
    return DATA_URL_PREFIX + b64encode(packed).decode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenes", type=Path, nargs="+")
    parser.add_argument("--check", action="store_true", help="Check JSON scene data URLs from stdin")
    args = parser.parse_args()

    if args.check:
        for source, url in zip(args.scenes, json.load(sys.stdin), strict=True):
            if not url.startswith(DATA_URL_PREFIX):
                raise ValueError(f"{source.name} must be embedded as a WebP data URL")
            with Image.open(source) as original:
                check_scene(source, original, b64decode(url[len(DATA_URL_PREFIX):], validate=True))
    else:
        json.dump([pack_scene(source) for source in args.scenes], sys.stdout)


if __name__ == "__main__":
    main()
