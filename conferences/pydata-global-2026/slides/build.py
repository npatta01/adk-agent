#!/usr/bin/env python3
"""Build the current editable, offline PyData deck with the Python standard library."""
import argparse
from pathlib import Path
import runpy


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    source = Path(__file__).resolve().parent / 'src/current_deck.py'
    runpy.run_path(str(source))['build']()


if __name__ == '__main__':
    main()
