#!/usr/bin/env python3
"""Build the current editable, offline PyData deck with the Python standard library."""
import argparse
from pathlib import Path
import runpy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compact', action='store_true', help='Also build the offline preview below 5 MB (requires Pillow).')
    args = parser.parse_args()
    source = Path(__file__).resolve().parent / 'src/current_deck.py'
    runpy.run_path(str(source))['build']()
    if args.compact:
        root = source.parents[1]
        runpy.run_path(str(root / 'scripts/build_compact_preview.py'))['build'](
            root / 'pydata-shopping-agent-full.html', root / 'pydata-shopping-agent-preview.html',
            root / 'review/compact-preview/verification.json')


if __name__ == '__main__':
    main()
