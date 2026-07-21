from __future__ import annotations

import ast
import hashlib
import re
import sys
from pathlib import Path

import nbformat
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import build_phoenix_companion_notebook as builder

build_notebook = builder.build_notebook


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "notebooks" / "01_adk_fundamentals.ipynb"
COMPANION = ROOT / "notebooks" / "01_adk_fundamentals_phoenix.ipynb"
ORIGINAL_SHA256 = "6a64a72f8a413ebe060eca7a64da2f0cd62df769658332c32d449297deb52d78"
PHOENIX_ASSET_DIR = ROOT / "notebooks" / "assets" / "phoenix"


def _read_companion() -> nbformat.NotebookNode:
    return nbformat.read(COMPANION, as_version=4)


def _all_source(notebook: nbformat.NotebookNode) -> str:
    return "\n".join(cell.source for cell in notebook.cells)


def _attachment_digests(notebook: nbformat.NotebookNode) -> dict[str, str]:
    return {
        filename: hashlib.sha256(payload["image/png"].encode("ascii")).hexdigest()
        for cell in notebook.cells
        if cell.cell_type == "markdown"
        for filename, payload in cell.get("attachments", {}).items()
    }


def test_companion_is_valid_notebook() -> None:
    notebook = _read_companion()
    nbformat.validate(notebook)


def test_builder_is_deterministic() -> None:
    assert nbformat.writes(build_notebook()) == nbformat.writes(build_notebook())


def test_builder_preserves_embedded_images_without_separate_pngs() -> None:
    assert not list(PHOENIX_ASSET_DIR.glob("*.png"))
    assert _attachment_digests(build_notebook()) == _attachment_digests(
        _read_companion()
    )


def test_attachment_loader_rejects_a_missing_notebook(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(builder, "OUTPUT", tmp_path / "missing.ipynb")

    with pytest.raises(ValueError, match="Missing embedded Phoenix attachment"):
        builder.load_embedded_attachments()


def test_stateless_trace_images_are_inline_attachments() -> None:
    notebook = _read_companion()
    cells = [
        cell
        for cell in notebook.cells
        if cell.cell_type == "markdown" and "### 1. Stateless request" in cell.source
    ]
    assert len(cells) == 1, "missing the stateless-trace screenshot section"
    cell = cells[0]
    expected = {
        "phoenix-stateless-overview.png",
        "phoenix-stateless-input.png",
        "phoenix-stateless-output.png",
    }

    assert set(cell.attachments) == expected
    for filename in expected:
        assert f"attachment:{filename}" in cell.source
        assert cell.attachments[filename]["image/png"]


def test_agent_loop_images_are_inline_attachments() -> None:
    notebook = _read_companion()
    cells = [
        cell
        for cell in notebook.cells
        if cell.cell_type == "markdown" and "### 2. Model → tool → model" in cell.source
    ]
    assert len(cells) == 1, "missing the agent-loop screenshot section"
    cell = cells[0]
    expected = {
        "phoenix-agent-tool-call.png",
        "phoenix-agent-grounded-answer.png",
    }

    assert set(cell.attachments) == expected
    for filename in expected:
        assert f"attachment:{filename}" in cell.source
        assert cell.attachments[filename]["image/png"]


def test_tool_schema_image_is_inline_attachment() -> None:
    notebook = _read_companion()
    cells = [
        cell
        for cell in notebook.cells
        if cell.cell_type == "markdown"
        and "### 3. Function call and tool definition" in cell.source
    ]
    assert len(cells) == 1, "missing the tool-schema screenshot section"
    cell = cells[0]
    filename = "phoenix-tool-execution-schema.png"

    assert set(cell.attachments) == {filename}
    assert f"attachment:{filename}" in cell.source
    assert cell.attachments[filename]["image/png"]


def test_original_notebook_is_unchanged() -> None:
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == ORIGINAL_SHA256


def test_companion_contains_required_phoenix_flow() -> None:
    source = _all_source(_read_companion())

    required_fragments = (
        "from phoenix.otel import register",
        "project_name=PROJECT_NAME",
        'PROJECT_NAME = os.getenv("PHOENIX_PROJECT_NAME")',
        'GOOGLE_MODEL = os.getenv("GOOGLE_MODEL", "gemini-3.1-flash-lite")',
        "GoogleGenAIInstrumentor",
        "GoogleADKInstrumentor",
        "tracer.start_as_current_span(trace_name)",
        '"01 — State preference"',
        '"02 — Stateless question"',
        '"03 — Resend history"',
        "agent_runner.run_debug",
        "force_flush()",
        "## Checks",
    )
    for fragment in required_fragments:
        assert fragment in source, f"missing notebook fragment: {fragment}"

    # The environment-variable form accepts the Phoenix space base URL and
    # derives the OTLP path. Passing that base URL as register(endpoint=...)
    # would require callers to append /v1/traces themselves.
    assert "endpoint=PHOENIX_COLLECTOR_ENDPOINT" not in source

    for removed_fragment in (
        "OpenAIInstrumentor",
        "from openai import OpenAI",
        "LiteLlm",
        "OPENROUTER_API_KEY",
        "OPENROUTER_MODEL",
        "OpenRouter",
    ):
        assert removed_fragment not in source


def test_participant_setup_uses_a_replaceable_wiki_cell() -> None:
    notebook = _read_companion()
    source = _all_source(notebook)
    placeholder_cells = [
        cell
        for cell in notebook.cells
        if cell.cell_type == "code" and "# ⬇️ REPLACE THIS CELL" in cell.source
    ]
    load_cells = [
        cell
        for cell in notebook.cells
        if cell.cell_type == "code" and 'PROJECT_NAME = os.getenv("PHOENIX_PROJECT_NAME")' in cell.source
    ]
    assert len(placeholder_cells) == 1
    assert len(load_cells) == 1
    placeholder_cell = placeholder_cells[0]
    load_cell = load_cells[0]

    assert "### 2. Participant setup — paste the wiki cell" in source
    assert "internal wiki" in placeholder_cell.source
    assert "PHOENIX_PROJECT_NAME" in placeholder_cell.source
    assert "from getpass import getpass" not in source
    assert "%%writefile" not in source
    assert len([line for line in load_cell.source.splitlines() if line.strip()]) <= 10

    for redundant_fragment in (
        "required_values =",
        "PHOENIX_API_KEY = os.getenv",
        'os.environ["PHOENIX_API_KEY"] = PHOENIX_API_KEY',
        "PHOENIX_COLLECTOR_ENDPOINT = os.getenv",
    ):
        assert redundant_fragment not in source


def test_python_cells_compile_with_top_level_await() -> None:
    for index, cell in enumerate(_read_companion().cells):
        if cell.cell_type != "code" or not cell.source.strip():
            continue
        if cell.source.lstrip().startswith("%"):
            continue
        compile(
            cell.source,
            f"cell-{index}",
            "exec",
            flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT,
        )


def test_repository_artifacts_do_not_contain_secrets() -> None:
    paths = [
        ROOT / ".env.example",
        ROOT / "README.md",
        COMPANION,
        ROOT / "scripts" / "build_phoenix_companion_notebook.py",
        Path(__file__),
    ]
    jwt_pattern = re.compile(
        r"(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\."
        r"[A-Za-z0-9_-]{20,}(?![A-Za-z0-9_-])"
    )

    for path in paths:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        assert not jwt_pattern.search(text), f"JWT-shaped secret found in {path}"
        assignment_marker = "PHOENIX_API" + "_KEY="
        assert assignment_marker not in text or path.name == ".env.example"


def test_committed_notebook_has_no_outputs() -> None:
    notebook = _read_companion()
    for cell in notebook.cells:
        if cell.cell_type == "code":
            assert cell.execution_count is None
            assert cell.outputs == []
