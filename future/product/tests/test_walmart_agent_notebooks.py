from __future__ import annotations

import ast
import base64
import importlib.util
import re
from pathlib import Path

import nbformat
import pytest


ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_walmart_agent_notebooks.py"
FUNCTION_NOTEBOOK = ROOT / "notebooks" / "02_product_function_tools_phoenix.ipynb"
SKILL_NOTEBOOK = ROOT / "notebooks" / "03_product_agent_skill_phoenix.ipynb"
README = ROOT / "README.md"

FIRST_PROMPT = "Find two highly rated 55-inch 4K TVs under $400"
SECOND_PROMPT = "Compare those two using their full product details"


def _read(path: Path) -> nbformat.NotebookNode:
    assert path.exists(), f"missing notebook: {path}"
    return nbformat.read(path, as_version=4)


def _source(notebook: nbformat.NotebookNode) -> str:
    return "\n".join(cell.source for cell in notebook.cells)


def _load_builder():
    assert BUILDER.exists(), f"missing builder: {BUILDER}"
    spec = importlib.util.spec_from_file_location("walmart_notebook_builder", BUILDER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_notebooks_are_valid_and_deterministic() -> None:
    builder = _load_builder()
    function_notebook = _read(FUNCTION_NOTEBOOK)
    skill_notebook = _read(SKILL_NOTEBOOK)

    nbformat.validate(function_notebook)
    nbformat.validate(skill_notebook)
    assert nbformat.writes(builder.build_function_tools_notebook()) == nbformat.writes(
        builder.build_function_tools_notebook()
    )
    assert nbformat.writes(builder.build_skill_notebook()) == nbformat.writes(
        builder.build_skill_notebook()
    )


def test_tutorial_section_order_is_accessible() -> None:
    for notebook in (_read(FUNCTION_NOTEBOOK), _read(SKILL_NOTEBOOK)):
        source = _source(notebook)
        positions = [
            source.index("## Goal"),
            source.index("## Setup"),
            source.index("## Steps"),
            source.index("## Checks"),
            source.index("## Next Steps"),
        ]
        assert positions == sorted(positions)
        assert "Tracing notice" in source
        assert "What to notice" in source


def test_every_instructional_code_cell_has_an_explanation() -> None:
    for notebook in (_read(FUNCTION_NOTEBOOK), _read(SKILL_NOTEBOOK)):
        for index, cell in enumerate(notebook.cells):
            if cell.cell_type != "code":
                continue
            assert index > 0
            assert notebook.cells[index - 1].cell_type == "markdown", (
                f"code cell {index} is not immediately preceded by explanatory Markdown"
            )


def test_both_notebooks_use_phoenix_and_the_same_conversation() -> None:
    for notebook in (_read(FUNCTION_NOTEBOOK), _read(SKILL_NOTEBOOK)):
        source = _source(notebook)
        assert "$400" in source
        for fragment in (
            "GoogleADKInstrumentor",
            "from phoenix.otel import register",
            "PHOENIX_PROJECT_NAME",
            "force_flush()",
            FIRST_PROMPT,
            SECOND_PROMPT,
        ):
            assert fragment in source, f"missing notebook fragment: {fragment}"


def test_notebook_copy_stays_focused_on_the_agent_demo() -> None:
    for notebook in (_read(FUNCTION_NOTEBOOK), _read(SKILL_NOTEBOOK)):
        source = _source(notebook).lower()
        assert "teaching api" not in source
        assert "cloud run" not in source
        assert "/health" not in source
        assert "missing = [" not in source
        assert "walmart" not in source


def test_setup_reads_external_credentials_without_writing_env() -> None:
    for notebook in (_read(FUNCTION_NOTEBOOK), _read(SKILL_NOTEBOOK)):
        source = _source(notebook)
        assert "%%writefile .env" not in source
        assert "PHOENIX_API_KEY=your-phoenix-api-key" not in source
        assert "https://app.phoenix.arize.com/s/adk-demo-search" not in source
        assert 'load_dotenv(override=False)' in source
        assert 'https://phoenix.np-training.dev/v1/traces' in source
        assert "REPLACE THIS CELL" not in source


def test_external_setup_preserves_existing_settings_and_creates_no_file(monkeypatch, tmp_path) -> None:
    import dotenv
    import os

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("PHOENIX_API_KEY", "synthetic-member-key")
    monkeypatch.setenv("PHOENIX_BASE_URL", "https://other.example")
    monkeypatch.delenv("PHOENIX_COLLECTOR_ENDPOINT", raising=False)
    monkeypatch.delenv("PHOENIX_UI_URL", raising=False)
    monkeypatch.setenv("PHOENIX_PROJECT_NAME", "existing-project")

    exec(_read(FUNCTION_NOTEBOOK).cells[3].source, {})

    assert os.environ["PHOENIX_API_KEY"] == "synthetic-member-key"
    assert os.environ["PHOENIX_COLLECTOR_ENDPOINT"] == "https://other.example/v1/traces"
    assert os.environ["PHOENIX_PROJECT_NAME"] == "existing-project"
    assert not list(tmp_path.iterdir())


def test_external_setup_requires_writer_key(monkeypatch) -> None:
    import dotenv
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *args, **kwargs: False)
    for name in ("PHOENIX_BASE_URL", "PHOENIX_COLLECTOR_ENDPOINT", "PHOENIX_UI_URL", "PHOENIX_PROJECT_NAME"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("PHOENIX_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="MEMBER writer key"):
        exec(_read(FUNCTION_NOTEBOOK).cells[3].source, {})


def test_tracing_setup_runs_with_the_shared_workshop_dependencies(monkeypatch) -> None:
    import os
    import phoenix.otel
    from openinference.instrumentation.google_adk import GoogleADKInstrumentor

    calls = []
    provider = object()
    monkeypatch.setenv("PHOENIX_API_KEY", "synthetic-member-key")
    monkeypatch.setenv("PHOENIX_COLLECTOR_ENDPOINT", "https://phoenix.example/v1/traces")
    monkeypatch.setattr(phoenix.otel, "register", lambda **kwargs: calls.append(kwargs) or provider)
    instrumented = []
    monkeypatch.setattr(GoogleADKInstrumentor, "instrument", lambda self, **kwargs: instrumented.append(kwargs))

    exec(_read(FUNCTION_NOTEBOOK).cells[7].source, {"os": os, "PROJECT_NAME": "setup-test"})

    assert calls[0]["api_key"] == "synthetic-member-key"
    assert calls[0]["endpoint"] == "https://phoenix.example/v1/traces"
    assert instrumented == [{"tracer_provider": provider}]


def test_function_notebook_uses_direct_tools_only() -> None:
    source = _source(_read(FUNCTION_NOTEBOOK))

    assert "from product_catalog import" in source
    assert "tools=[search_products, get_product_details]" in source
    assert "SYSTEM_INSTRUCTION = (" in source
    assert "You are a helpful shopping assistant." in source
    assert "Use the available tools when needed and base your answer on their results." in source
    assert "FUNCTION_TOOL_INSTRUCTION" not in source
    assert "For discovery requests" not in source
    assert "SkillToolset" not in source
    assert "load_skill_from_dir" not in source


def test_skill_notebook_uses_directory_skill_only() -> None:
    source = _source(_read(SKILL_NOTEBOOK))

    assert "load_skill_from_dir" in source
    assert "SkillToolset" in source
    assert "UnsafeLocalCodeExecutor" in source
    assert "SYSTEM_INSTRUCTION = (" in source
    assert "Use the available skill when needed and base your answer on its results." in source
    assert "discover and load the relevant skill" not in source
    assert "tools=[product_shopping_toolset]" in source
    assert "from product_catalog import" not in source
    assert "additional_tools" not in source
    assert "trusted, instructor-authored" in source


def test_python_cells_compile_with_top_level_await() -> None:
    for notebook_path in (FUNCTION_NOTEBOOK, SKILL_NOTEBOOK):
        for index, cell in enumerate(_read(notebook_path).cells):
            if cell.cell_type != "code" or not cell.source.strip():
                continue
            if cell.source.lstrip().startswith("%"):
                continue
            compile(
                cell.source,
                f"{notebook_path.name}-cell-{index}",
                "exec",
                flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT,
            )


def test_saved_notebooks_contain_successful_outputs() -> None:
    for notebook in (_read(FUNCTION_NOTEBOOK), _read(SKILL_NOTEBOOK)):
        code_cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
        assert any(cell.execution_count is not None for cell in code_cells)
        assert not [
            output
            for cell in code_cells
            for output in cell.outputs
            if output.output_type == "error"
        ]
        output_text = "\n".join(
            str(output.get("text", ""))
            for cell in code_cells
            for output in cell.outputs
        )
        assert "Traces flushed to Phoenix project" in output_text


def test_function_notebook_embeds_trace_screenshots_after_each_turn() -> None:
    notebook = _read(FUNCTION_NOTEBOOK)
    expected = (
        (
            "FIRST_PROMPT =",
            "### Phoenix trace — Turn 1",
            (
                "turn-1-tool-definitions.png",
                "turn-1-tool-call.png",
                "turn-1-output.png",
            ),
        ),
        (
            "SECOND_PROMPT =",
            "### Phoenix trace — Turn 2",
            ("turn-2-detail-calls.png", "turn-2-output.png"),
        ),
    )

    for marker, heading, attachment_names in expected:
        run_index = next(
            index
            for index, cell in enumerate(notebook.cells)
            if cell.cell_type == "code" and marker in cell.source
        )
        trace_cell = notebook.cells[run_index + 1]
        assert trace_cell.cell_type == "markdown"
        assert heading in trace_cell.source
        assert set(trace_cell.attachments) == set(attachment_names)
        assert [trace_cell.source.index(name) for name in attachment_names] == sorted(
            trace_cell.source.index(name) for name in attachment_names
        )
        for name in attachment_names:
            image = base64.b64decode(trace_cell.attachments[name]["image/png"])
            assert image.startswith(b"\x89PNG\r\n\x1a\n")


def test_skill_notebook_embeds_toolset_screenshot_after_turn_one() -> None:
    notebook = _read(SKILL_NOTEBOOK)
    run_index = next(
        index
        for index, cell in enumerate(notebook.cells)
        if cell.cell_type == "code" and "FIRST_PROMPT =" in cell.source
    )
    trace_cell = notebook.cells[run_index + 1]

    assert trace_cell.cell_type == "markdown"
    assert "### Phoenix trace — Skill toolset" in trace_cell.source
    assert set(trace_cell.attachments) == {"skill-toolset.png"}
    image = base64.b64decode(trace_cell.attachments["skill-toolset.png"]["image/png"])
    assert image.startswith(b"\x89PNG\r\n\x1a\n")


def test_new_artifacts_do_not_contain_secrets() -> None:
    paths = [
        BUILDER,
        FUNCTION_NOTEBOOK,
        SKILL_NOTEBOOK,
        ROOT / "skills" / "product-shopping" / "SKILL.md",
        ROOT / "skills" / "product-shopping" / "scripts" / "product_catalog.py",
        README,
    ]
    jwt_pattern = re.compile(
        r"(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\."
        r"[A-Za-z0-9_-]{20,}(?![A-Za-z0-9_-])"
    )
    google_api_patterns = (
        re.compile(r"AQ\.[A-Za-z0-9_-]{20,}"),
        re.compile(r"AIza[A-Za-z0-9_-]{20,}"),
    )

    for path in paths:
        assert path.exists(), f"missing artifact: {path}"
        text = path.read_text(encoding="utf-8")
        assert not jwt_pattern.search(text), f"JWT-shaped secret found in {path}"
        assert not any(pattern.search(text) for pattern in google_api_patterns), (
            f"Google API key-shaped secret found in {path}"
        )
        assert 'PHOENIX_API_KEY = "' not in text
        assert 'GOOGLE_API_KEY = "' not in text


def test_readme_links_both_notebooks_and_skill() -> None:
    source = README.read_text(encoding="utf-8")

    assert "02_product_function_tools_phoenix.ipynb" in source
    assert "03_product_agent_skill_phoenix.ipynb" in source
    assert "product-shopping" in source
