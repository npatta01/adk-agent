"""Execute the active workshop in fresh kernels and save a sanitized receipt."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import time

import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell


ROOT = Path(__file__).resolve().parents[1]
ACTIVE = (
    "01_adk_fundamentals.ipynb",
    "02_order_agent_local_tools.ipynb",
    "03_order_agent_optimizations.ipynb",
    "04_agent_design_architectures.ipynb",
)
RESULT_MARKER = "WORKSHOP_EXECUTION_RESULTS="
EXTRACT_RESULTS = """
from dataclasses import asdict as _asdict
from workshop.runtime import RunResult as _RunResult
import json as _json
_executed_results = {
    name: _asdict(value) for name, value in list(globals().items())
    if isinstance(value, _RunResult)
}
assert _executed_results, "No live agent results were produced"
for _name, _result in _executed_results.items():
    assert _result["model_calls"] > 0, _name
    assert _result["tokens"] > 0, _name
    assert _result["tool_calls"] > 0, _name
    assert _result["trace_url"] and "/redirects/traces/" in _result["trace_url"], _name
print("WORKSHOP_EXECUTION_RESULTS=" + _json.dumps(_executed_results))
"""


def redact(text: str) -> str:
    for name in ("OPENROUTER_API_KEY", "PHOENIX_API_KEY"):
        if secret := os.getenv(name):
            text = text.replace(secret, "[REDACTED]")
    return text


def execute(name: str, kernel: str) -> dict:
    path = ROOT / "notebooks" / name
    notebook = nbformat.read(path, as_version=4)
    notebook.cells.append(new_code_cell(EXTRACT_RESULTS))
    client = NotebookClient(
        notebook,
        timeout=240,
        kernel_name=kernel,
        resources={"metadata": {"path": str(path.parent)}},
        allow_errors=False,
    )
    started = time.monotonic()
    print(f"Executing {name}", flush=True)
    try:
        client.execute()
    except Exception as error:
        diagnostic = Path("/tmp") / f"openrouter-failed-{name}"
        diagnostic.write_text(redact(nbformat.writes(notebook)))
        raise RuntimeError(
            f"{name}: {type(error).__name__}; sanitized diagnostic: {diagnostic}"
        ) from None
    results = None
    for output in notebook.cells[-1].get("outputs", []):
        for line in output.get("text", "").splitlines():
            if line.startswith(RESULT_MARKER):
                results = json.loads(line.removeprefix(RESULT_MARKER))
    if not results:
        raise RuntimeError(f"{name}: execution receipt was not returned")
    notebook.cells.pop()
    serialized = nbformat.writes(notebook)
    if redact(serialized) != serialized:
        raise RuntimeError(f"{name}: a credential appeared in output; refusing to save")
    path.write_text(serialized)
    summary = {
        "notebook": name,
        "code_cells": sum(cell.cell_type == "code" for cell in notebook.cells),
        "elapsed_seconds": round(time.monotonic() - started, 2),
        "results": results,
    }
    print(f"Passed {name}: {summary['code_cells']} code cells", flush=True)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebooks", nargs="*", metavar="NOTEBOOK")
    parser.add_argument("--kernel", default="python3")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if set(args.notebooks) - set(ACTIVE):
        parser.error("Choose notebooks from: " + ", ".join(ACTIVE))
    if not os.getenv("OPENROUTER_API_KEY"):
        parser.error("OPENROUTER_API_KEY is required; load it through SOPS exec-env")
    receipts = []
    try:
        for name in args.notebooks or ACTIVE:
            receipts.append(execute(name, args.kernel))
    finally:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(
            redact(json.dumps({"executions": receipts}, indent=2)) + "\n"
        )


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        print(redact(str(error)), file=sys.stderr)
        raise SystemExit(1)
