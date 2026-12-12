"""Validate the attendee notebooks, including cells with top-level await."""

from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

import nbformat


HERE = Path(__file__).resolve().parent
NOTEBOOKS = (
    HERE / "00_setup.ipynb",
    HERE / "01_llm_calls.ipynb",
    HERE / "02_function_tools.ipynb",
    HERE / "03_mcp_skills.ipynb",
    HERE / "04_memory.ipynb",
    HERE / "05_evaluate.ipynb",
    HERE / "05b_shopping_chat.ipynb",
    HERE / "05c_shopping_agent_scenarios.ipynb",
    HERE / "06_optional_agent_designs.ipynb",
    HERE / "07_optional_adk_callbacks.ipynb",
)


def verify(notebooks: tuple[Path, ...] = NOTEBOOKS) -> int:
    failures = 0
    for path in notebooks:
        try:
            notebook = nbformat.read(path, as_version=4)
            nbformat.validate(notebook)
            if "https://phoenix.np-training.dev" in json.dumps(notebook):
                raise ValueError("stale hosted Phoenix link; use a live trace or attached screenshot")
            for index, cell in enumerate(notebook.cells, start=1):
                if cell.cell_type == "code":
                    compile(cell.source, f"{path.name} cell {index}", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
        except (OSError, SyntaxError, ValueError, nbformat.ValidationError) as exc:
            print(f"FAIL {path.name}: {exc}")
            failures += 1
        else:
            print(f"PASS {path.name} source")
    return int(failures != 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--notebook", choices=[path.name for path in NOTEBOOKS])
    args = parser.parse_args()
    selected = (HERE / args.notebook,) if args.notebook else NOTEBOOKS
    raise SystemExit(verify(selected))
