from __future__ import annotations

import ast
import asyncio
import base64
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import nbformat
import pytest


ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_orders_agent_notebooks.py"
EXERCISE = ROOT / "notebooks" / "04_orders_agent_exercise_phoenix.ipynb"
SOLUTION = ROOT / "notebooks" / "04_orders_agent_solution_phoenix.ipynb"
README = ROOT / "README.md"
REQUIREMENTS = ROOT / "notebooks" / "requirements-orders-workshop.txt"
ASSET_DIR = ROOT / "notebooks" / "assets" / "orders-workshop"
PREFLIGHT = ROOT / "scripts" / "validate_orders_workshop_environment.py"
WEATHER_TOOLS = ROOT / "notebooks" / "tools_weather.py"
ORDER_TOOLS = ROOT / "notebooks" / "tools_order.py"
WORKSHOP_HELPERS = ROOT / "notebooks" / "workshop_helpers.py"

EVIDENCE_ASSETS = (
    (
        "run-weather-demo",
        "weather-trace.png",
        "Phoenix trace for the weather example",
    ),
    (
        "run-orders-list",
        "orders-list-trace.png",
        "Phoenix trace for the one-tool order list",
    ),
    (
        "run-orders-details",
        "orders-details-trace.png",
        "Phoenix trace for the multi-tool latest-order details run",
    ),
)

ILLUSTRATION_ASSETS = (
    (
        "welcome-animals.png",
        "Friendly animal customers with a small robot order helper",
    ),
    (
        "tool-call-toolbox.png",
        "A cheerful toolbox representing callable Agent tools",
    ),
    (
        "phoenix-trace-detective.png",
        "A friendly trace detective following colorful Agent spans",
    ),
)

EXPECTED_REQUIREMENTS = (
    "google-adk==2.5.0",
    "arize-phoenix-otel==0.16.1",
    "openinference-instrumentation-google-adk==0.1.17",
    "openinference-instrumentation-google-genai==1.2.0",
    "google-genai==2.12.1",
    "httpx==0.28.1",
    "rich==14.2.0",
    "python-dotenv==1.1.0",
    "nbformat==5.10.4",
)

SECTION_ORDER = (
    "Goal",
    "Setup",
    "Worked Example",
    "Build",
    "Run 1",
    "Run 2",
    "Trace Investigation",
    "Next Week",
)

WEATHER_PROMPT = "Do I need an umbrella in Seattle today?"
LIST_PROMPT = (
    "List my orders from July 1 through July 31, 2026. "
    "Show each order's ID, date, status, and total."
)
DETAIL_PROMPT = (
    "Find my most recent order from July 1 through July 31, 2026. "
    "Tell me its status, total, and every item's name and quantity."
)


def load_builder():
    assert BUILDER.exists(), f"missing builder: {BUILDER}"
    spec = importlib.util.spec_from_file_location("orders_notebook_builder", BUILDER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_notebook(path: Path) -> nbformat.NotebookNode:
    assert path.exists(), f"missing notebook: {path}"
    return nbformat.read(path, as_version=4)


def notebooks() -> tuple[nbformat.NotebookNode, nbformat.NotebookNode]:
    return read_notebook(EXERCISE), read_notebook(SOLUTION)


def all_source(notebook: nbformat.NotebookNode) -> str:
    return "\n".join(cell.source for cell in notebook.cells)


def code_cells(notebook: nbformat.NotebookNode) -> list[nbformat.NotebookNode]:
    return [cell for cell in notebook.cells if cell.cell_type == "code"]


def code_by_name(notebook: nbformat.NotebookNode) -> dict[str, nbformat.NotebookNode]:
    return {cell.metadata["name"]: cell for cell in code_cells(notebook)}


def test_orders_workshop_requirements_are_exactly_pinned() -> None:
    assert REQUIREMENTS.exists(), f"missing requirements file: {REQUIREMENTS}"
    assert REQUIREMENTS.read_text(encoding="utf-8") == (
        "\n".join(EXPECTED_REQUIREMENTS) + "\n"
    )


def test_tool_source_files_are_present_and_teachable() -> None:
    assert WEATHER_TOOLS.exists(), f"missing weather tools file: {WEATHER_TOOLS}"
    assert ORDER_TOOLS.exists(), f"missing order tools file: {ORDER_TOOLS}"
    weather_source = WEATHER_TOOLS.read_text(encoding="utf-8")
    order_source = ORDER_TOOLS.read_text(encoding="utf-8")
    assert "def get_weather(city: str) -> dict:" in weather_source
    for function_name in ("healthcheck", "list_orders", "get_order"):
        assert f"def {function_name}" in order_source


def test_readme_explains_orders_workshop_setup_and_learning_path() -> None:
    source = README.read_text(encoding="utf-8")
    section_heading = "### Orders agent and Phoenix workshop"

    assert section_heading in source
    section = source.split(section_heading, maxsplit=1)[1]
    expected_fragments = (
        "04_orders_agent_exercise_phoenix.ipynb",
        "learner copy",
        "04_orders_agent_solution_phoenix.ipynb",
        "answer key",
        "45-minute",
        "requirements-orders-workshop.txt",
        "JupyterHub",
        "preinstalls",
        "`GOOGLE_API_KEY`",
        "`PHOENIX_API_KEY`",
        "`PHOENIX_COLLECTOR_ENDPOINT`",
        "JUPYTERHUB_USER",
        "validate_orders_workshop_environment.py",
        "synthetic classroom data",
        "weather example",
        "one-tool order list",
        "multi-tool order-details",
        "Skills",
        "MCP",
        "subagents",
    )
    for fragment in expected_fragments:
        assert fragment in section


def seed_edited_notebook_pair(
    builder, tmp_path: Path
) -> tuple[Path, Path, bytes, bytes]:
    exercise_path = tmp_path / EXERCISE.name
    solution_path = tmp_path / SOLUTION.name

    exercise = builder.build_exercise_notebook()
    exercise_agent = next(
        cell
        for cell in code_cells(exercise)
        if cell.metadata["name"] == "build-orders-agent-exercise"
    )
    exercise_agent.source += "\n# learner edit that must survive a failed rebuild"

    solution = builder.build_solution_notebook(include_screenshots=False)
    solution_setup = code_by_name(solution)["workshop-setup"]
    solution_setup.execution_count = 9
    solution_setup.outputs = [
        nbformat.v4.new_output(
            output_type="stream", name="stdout", text="verified output\n"
        )
    ]

    nbformat.write(exercise, exercise_path)
    nbformat.write(solution, solution_path)
    return (
        exercise_path,
        solution_path,
        exercise_path.read_bytes(),
        solution_path.read_bytes(),
    )


def test_notebooks_are_valid_and_deterministic() -> None:
    builder = load_builder()
    for built in (
        builder.build_exercise_notebook(),
        builder.build_solution_notebook(include_screenshots=False),
    ):
        nbformat.validate(built)
    assert nbformat.writes(builder.build_exercise_notebook()) == nbformat.writes(
        builder.build_exercise_notebook()
    )
    assert nbformat.writes(
        builder.build_solution_notebook(include_screenshots=False)
    ) == nbformat.writes(builder.build_solution_notebook(include_screenshots=False))


def test_builder_cli_supports_offline_generation_without_screenshots() -> None:
    result = subprocess.run(
        [sys.executable, str(BUILDER), "--without-screenshots"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert EXERCISE.exists()
    assert SOLUTION.exists()


def test_embed_solution_screenshots_uses_portable_accessible_attachments(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Catches missing, misordered, external, or inaccessible evidence embeds."""
    builder = load_builder()
    source_bytes = {}
    for index, (_, filename, _) in enumerate(EVIDENCE_ASSETS, start=1):
        payload = b"\x89PNG\r\n\x1a\n" + f"verified-image-{index}".encode()
        (tmp_path / filename).write_bytes(payload)
        source_bytes[filename] = payload
    for index, (filename, _) in enumerate(ILLUSTRATION_ASSETS, start=1):
        (tmp_path / filename).write_bytes(
            b"\x89PNG\r\n\x1a\n" + f"illustration-{index}".encode()
        )
    monkeypatch.setattr(builder, "ASSET_DIR", tmp_path)

    notebook = builder.build_solution_notebook(include_screenshots=False)
    embedded = builder.embed_solution_screenshots(notebook)

    for run_name, filename, expected_alt in EVIDENCE_ASSETS:
        run_index = next(
            index
            for index, cell in enumerate(embedded.cells)
            if cell.metadata.get("name") == run_name
        )
        evidence = embedded.cells[run_index + 1]
        assert evidence.cell_type == "markdown"
        assert evidence.metadata["name"] == f"evidence-{run_name.removeprefix('run-')}"
        assert evidence.source.startswith(f"![{expected_alt}](attachment:{filename})")
        assert "\n\n*" in evidence.source
        assert evidence.source.rstrip().endswith("*")
        assert filename in evidence.attachments
        decoded = base64.b64decode(evidence.attachments[filename]["image/png"])
        assert decoded == source_bytes[filename]

    assert [cell.id for cell in embedded.cells] == [
        f"cell-{index:02d}" for index in range(len(embedded.cells))
    ]


def test_notebooks_embed_friendly_illustrations_as_accessible_attachments() -> None:
    for notebook in notebooks():
        image_cells = [
            cell
            for cell in notebook.cells
            if cell.cell_type == "markdown" and cell.get("attachments")
        ]
        for filename, expected_alt in ILLUSTRATION_ASSETS:
            matches = [cell for cell in image_cells if filename in cell.source]
            assert len(matches) == 1
            cell = matches[0]
            assert cell.source.startswith("#") or "attachment:" in cell.source
            assert expected_alt in cell.source
            assert filename in cell.get("attachments", {})
            payload = base64.b64decode(cell.attachments[filename]["image/png"])
            assert payload.startswith(b"\x89PNG\r\n\x1a\n")


def test_embedding_preserves_successful_outputs_and_rejects_error_outputs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Catches evidence persistence that rebuilds away verified execution output."""
    builder = load_builder()
    for _, filename, _ in EVIDENCE_ASSETS:
        (tmp_path / filename).write_bytes(b"\x89PNG\r\n\x1a\nverified")
    for index, (filename, _) in enumerate(ILLUSTRATION_ASSETS, start=1):
        (tmp_path / filename).write_bytes(
            b"\x89PNG\r\n\x1a\n" + f"illustration-{index}".encode()
        )
    monkeypatch.setattr(builder, "ASSET_DIR", tmp_path)

    executed = builder.build_solution_notebook(include_screenshots=False)
    original_outputs = {}
    for execution_count, cell in enumerate(code_cells(executed), start=1):
        output = nbformat.v4.new_output(
            output_type="stream",
            name="stdout",
            text=f"successful output {execution_count}\n",
        )
        cell.execution_count = execution_count
        cell.outputs = [output]
        original_outputs[cell.metadata["name"]] = (execution_count, [output])

    embedded = builder.embed_solution_screenshots(executed)
    for cell in code_cells(embedded):
        expected_count, expected_outputs = original_outputs[cell.metadata["name"]]
        assert cell.execution_count == expected_count
        assert cell.outputs == expected_outputs
        assert all(output.output_type != "error" for output in cell.outputs)

    failed = builder.build_solution_notebook(include_screenshots=False)
    code_cells(failed)[0].outputs = [
        nbformat.v4.new_output(
            output_type="error",
            ename="RuntimeError",
            evalue="boom",
            traceback=[],
        )
    ]
    with pytest.raises(RuntimeError, match="execution errors"):
        builder.embed_solution_screenshots(failed)


def test_saved_notebooks_match_the_canonical_offline_builds() -> None:
    builder = load_builder()

    assert nbformat.writes(read_notebook(EXERCISE)) == nbformat.writes(
        builder.build_exercise_notebook()
    )
    assert nbformat.writes(read_notebook(SOLUTION)) == nbformat.writes(
        builder.build_solution_notebook(include_screenshots=False)
    )


def test_tutorial_sections_have_the_approved_stable_order() -> None:
    for notebook in notebooks():
        headings = [
            match.group(1)
            for cell in notebook.cells
            if cell.cell_type == "markdown"
            for match in re.finditer(r"^## ([^#\n].*)$", cell.source, re.MULTILINE)
        ]
        assert headings == list(SECTION_ORDER)


def test_every_code_cell_has_a_unique_nonempty_name_and_explanation() -> None:
    for notebook in notebooks():
        names = []
        for index, cell in enumerate(notebook.cells):
            if cell.cell_type != "code":
                continue
            name = cell.metadata.get("name")
            assert isinstance(name, str) and name.strip()
            names.append(name)
            assert index > 0
            assert notebook.cells[index - 1].cell_type == "markdown", (
                f"code cell {name!r} is not immediately preceded by explanatory Markdown"
            )
        assert len(names) == len(set(names))


def test_paired_code_cells_have_identical_source_when_keyed_by_name() -> None:
    exercise, solution = notebooks()
    exercise_cells = code_by_name(exercise)
    solution_cells = code_by_name(solution)

    assert set(exercise_cells) - set(solution_cells) == {"build-orders-agent-exercise"}
    assert set(solution_cells) - set(exercise_cells) == {"build-orders-agent-solution"}
    for name in set(exercise_cells) & set(solution_cells):
        assert exercise_cells[name].source == solution_cells[name].source, name

    assert [cell.cell_type for cell in exercise.cells] == [
        cell.cell_type for cell in solution.cells
    ]


def test_setup_is_one_hidden_code_cell_without_install_commands() -> None:
    for notebook in notebooks():
        setup_cells = [
            cell
            for cell in notebook.cells
            if cell.metadata.get("name") == "workshop-setup"
        ]
        assert len(setup_cells) == 1
        setup = setup_cells[0]
        assert setup.cell_type == "code"
        assert setup.metadata["jupyter"]["source_hidden"] is True
        assert "%pip install" not in setup.source
        assert setup.source.startswith("import sys\nfrom pathlib import Path")
        assert "from workshop_helpers import" in setup.source
        assert len(setup.source.splitlines()) <= 24
        assert "register(" not in setup.source
        assert "force_flush" not in setup.source
        assert "raise" not in setup.source


def test_helper_loads_tools_and_registers_once_without_preflight_work() -> None:
    source = WORKSHOP_HELPERS.read_text(encoding="utf-8")

    for fragment in (
        "notebooks/tools_order.py",
        "from tools_order import get_order, list_orders",
        "from getpass import getuser",
        'PROJECT_NAME = os.getenv("JUPYTERHUB_USER") or getuser()',
        'if "_ORDERS_WORKSHOP_TRACER_PROVIDER" not in globals():',
        "workshop_tracer = trace.get_tracer",
    ):
        assert fragment in source
    assert source.count("register(") == 1


def test_helper_uses_the_configured_phoenix_space_endpoint() -> None:
    source = WORKSHOP_HELPERS.read_text(encoding="utf-8")
    for fragment in (
        "PHOENIX_COLLECTOR_ENDPOINT = (",
        'os.getenv("PHOENIX_COLLECTOR_ENDPOINT")',
        'os.getenv("PHOENIX_BASE_ENDPOINT")',
        '"https://app.phoenix.arize.com/s/adk-demo-search"',
        'os.environ["PHOENIX_COLLECTOR_ENDPOINT"] = PHOENIX_COLLECTOR_ENDPOINT',
        'protocol="http/protobuf"',
    ):
        assert fragment in source
    assert "localhost" not in source


def test_setup_uses_rehearsed_environment_and_trace_runner_contract() -> None:
    setup = WORKSHOP_HELPERS.read_text(encoding="utf-8")

    for fragment in (
        "from getpass import getuser",
        'PROJECT_NAME = os.getenv("JUPYTERHUB_USER") or getuser()',
        'os.environ["PHOENIX_PROJECT_NAME"] = PROJECT_NAME',
        'os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "FALSE")',
        'GOOGLE_MODEL = os.getenv("GOOGLE_MODEL", "gemini-3.1-flash-lite")',
        "async def run_traced_turn(*, trace_name, runner, prompt, session_id):",
        "with workshop_tracer.start_as_current_span(trace_name):",
        "result = await runner.run_debug(",
        "session_id=session_id,",
        "verbose=True,",
        "if not tracer_provider.force_flush():",
        'raise RuntimeError("Phoenix telemetry did not flush before the timeout.")',
        "return result",
    ):
        assert fragment in setup

    tree = ast.parse(setup)
    print_calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "print"
    ]
    assert len(print_calls) == 1
    for readiness_label in (
        "Model:",
        "Phoenix project:",
        "Orders API: ready",
        "Tracing: ready",
    ):
        assert readiness_label in setup

    register_call = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "register"
    )
    register_keywords = {
        keyword.arg: keyword.value for keyword in register_call.keywords
    }
    assert ast.literal_eval(register_keywords["verbose"]) is False


def test_trace_runner_retains_the_fixed_session_between_turns() -> None:
    setup = WORKSHOP_HELPERS.read_text(encoding="utf-8")
    setup_tree = ast.parse(setup)
    function = next(
        node
        for node in setup_tree.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "run_traced_turn"
    )
    namespace: dict[str, object] = {}
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), "trace-helper", "exec"),
        namespace,
    )

    events = []

    class Span:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    class Tracer:
        def start_as_current_span(self, trace_name):
            assert trace_name == "test-trace"
            events.append(("span", trace_name))
            return Span()

    class TracerProvider:
        def force_flush(self):
            events.append(("flush",))
            return True

    class Runner:
        app_name = "test-app"

        def __init__(self):
            self.calls = []

        async def run_debug(self, prompt, **kwargs):
            self.calls.append((prompt, kwargs))
            events.append(("run", prompt, kwargs))
            return ["event"]

    namespace["workshop_tracer"] = Tracer()
    namespace["tracer_provider"] = TracerProvider()
    runner = Runner()
    run_traced_turn = namespace["run_traced_turn"]

    for _ in range(2):
        result = asyncio.run(
            run_traced_turn(
                trace_name="test-trace",
                runner=runner,
                prompt="hello",
                session_id="fixed-session",
            )
        )
        assert result == ["event"]

    assert runner.calls == [
        ("hello", {"session_id": "fixed-session", "verbose": True}),
        ("hello", {"session_id": "fixed-session", "verbose": True}),
    ]
    expected_run = (
        "run",
        "hello",
        {"session_id": "fixed-session", "verbose": True},
    )
    assert events == [
        ("span", "test-trace"),
        expected_run,
        ("flush",),
        ("span", "test-trace"),
        expected_run,
        ("flush",),
    ]


def test_facilitator_preflight_owns_environment_validation() -> None:
    source = PREFLIGHT.read_text(encoding="utf-8")

    for fragment in (
        "importlib.metadata",
        '"google-adk": "2.5.0"',
        '"arize-phoenix-otel": "0.16.1"',
        '"openinference-instrumentation-google-adk": "0.1.17"',
        '"openinference-instrumentation-google-genai": "1.2.0"',
        '"google-genai": "2.12.1"',
        '"httpx": "0.28.1"',
        '"rich": "14.2.0"',
        '"python-dotenv": "1.1.0"',
        '"nbformat": "5.10.4"',
        'required = ["GOOGLE_API_KEY", "PHOENIX_API_KEY", "PHOENIX_COLLECTOR_ENDPOINT", "JUPYTERHUB_USER"]',
        "healthcheck()",
        "force_flush()",
    ):
        assert fragment in source


def test_trace_runner_flushes_failed_turns_without_masking_the_error() -> None:
    setup = WORKSHOP_HELPERS.read_text(encoding="utf-8")
    setup_tree = ast.parse(setup)
    function = next(
        node
        for node in setup_tree.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "run_traced_turn"
    )
    namespace: dict[str, object] = {}
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), "trace-helper", "exec"),
        namespace,
    )

    class Span:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    class Tracer:
        def start_as_current_span(self, trace_name):
            return Span()

    class TracerProvider:
        def __init__(self):
            self.flush_calls = 0

        def force_flush(self):
            self.flush_calls += 1
            raise RuntimeError("flush failed")

    class SessionService:
        async def delete_session(self, **kwargs):
            return None

    class FailingRunner:
        app_name = "test-app"

        def __init__(self):
            self.session_service = SessionService()

        async def run_debug(self, prompt, **kwargs):
            raise ValueError("model request failed")

    tracer_provider = TracerProvider()
    namespace["workshop_tracer"] = Tracer()
    namespace["tracer_provider"] = tracer_provider
    run_traced_turn = namespace["run_traced_turn"]

    with pytest.raises(ValueError, match="^model request failed$"):
        asyncio.run(
            run_traced_turn(
                trace_name="test-trace",
                runner=FailingRunner(),
                prompt="hello",
                session_id="fixed-session",
            )
        )

    assert tracer_provider.flush_calls == 1


def test_both_notebooks_include_the_complete_worked_weather_trace() -> None:
    for notebook in notebooks():
        source = all_source(notebook)
        for fragment in (
            "from tools_weather import get_weather",
            "Agent(",
            "InMemoryRunner(",
            'name="weather_example_agent"',
            "tools=[get_weather]",
            WEATHER_PROMPT,
            'trace_name="01-weather-demo"',
            'session_id="weather-demo-session"',
        ):
            assert fragment in source


def test_rich_renders_only_the_two_file_backed_order_tools() -> None:
    for notebook in notebooks():
        weather_source = code_by_name(notebook)["inspect-weather-tool"].source
        order_source = code_by_name(notebook)["inspect-order-tools"].source
        for source in (weather_source, order_source):
            assert "from IPython.display import Code, display" in source
            assert "Code(filename=" in source
            assert "language=\"python\"" in source
            assert "rich" not in source
            assert "inspect.getsource" not in source
        assert "tools_weather.py" in weather_source
        assert "tools_order.py" in order_source
        assert "from tools_order import get_order, list_orders" in order_source


def test_next_week_is_beginner_friendly_and_vertically_scannable() -> None:
    for notebook in notebooks():
        source = all_source(notebook)
        assert "Today you built one agent" in source
        assert "Today's pressure points motivate" not in source
        assert "| Pressure in today's design | Next pattern |" not in source
        for heading in (
            "### Skills: package repeatable know-how",
            "### MCP: connect to tools through a shared standard",
            "### Subagents: give specialists their own focus",
            "### Guardrails: set safe boundaries",
        ):
            assert heading in source


def test_workshop_copy_is_playful_without_hiding_the_concepts() -> None:
    for notebook in notebooks():
        source = all_source(notebook)
        for playful_fragment in (
            "🐾",
            "☔",
            "📦",
            "🤖",
            "🕵️",
            "No magic wand required",
            "Quick check 🤔",
        ):
            assert playful_fragment in source
        for concept in ("Agent", "Phoenix", "tool", "tokens", "guardrail"):
            assert concept.casefold() in source.casefold()


def test_reader_copy_uses_short_blocks_and_scanable_lists() -> None:
    for notebook in notebooks():
        source = all_source(notebook)
        assert "By the end, you can:" in source
        assert "- name an Agent's instructions, model, and tools" in source
        assert "- register normal Python functions as tools" in source
        assert "- read Phoenix traces for calls and tokens" in source

        next_week = notebook.cells[-1].source
        assert next_week.count("**What it is:**") == 4
        assert next_week.count("**Why it helps:**") == 4
        assert next_week.count("**Today’s connection:**") == 4


def test_exercise_has_exactly_two_learner_edits_and_no_saved_outputs() -> None:
    exercise = read_notebook(EXERCISE)
    source = all_source(exercise)

    assert source.count("# YOUR TURN:") == 2
    assert (
        'instruction="""# YOUR TURN: write the grounding instruction described above."""'
        in source
    )
    assert "# YOUR TURN: register the two provided order functions." in source
    for cell in code_cells(exercise):
        assert cell.execution_count is None
        assert cell.outputs == []


def test_solution_has_the_complete_grounded_agent_and_exact_tool_list() -> None:
    source = all_source(read_notebook(SOLUTION))

    assert "# YOUR TURN:" not in source
    assert source.count("tools=[list_orders, get_order]") == 1
    for grounding_rule in (
        "Use tools for every factual order claim.",
        "Call list_orders with explicit inclusive dates when the order ID is unknown.",
        "Call get_order before answering about items.",
        "Use only order IDs returned by the service.",
        "Identify missing information instead of inventing it.",
    ):
        assert grounding_rule in source


def test_runner_cell_stays_small_and_does_not_expose_validation_plumbing() -> None:
    for notebook in notebooks():
        runner = code_by_name(notebook)["create-orders-runner"].source
        assert runner.strip() == (
            'orders_runner = InMemoryRunner(\n'
            '    agent=orders_agent,\n'
            '    app_name="orders_agent_workshop",\n'
            ")"
        )
        assert "YOUR TURN" not in runner
        assert "raise" not in runner


def test_prompts_trace_names_and_fresh_session_ids_are_exact_and_distinct() -> None:
    for notebook in notebooks():
        weather_run = code_by_name(notebook)["run-weather-demo"].source
        assert f'prompt="{WEATHER_PROMPT}"' in weather_run
        assert 'trace_name="01-weather-demo"' in weather_run
        assert 'session_id="weather-demo-session"' in weather_run
        list_run = code_by_name(notebook)["run-orders-list"].source
        list_assignments = {
            target.id: ast.literal_eval(node.value)
            for node in ast.walk(ast.parse(list_run))
            if isinstance(node, ast.Assign)
            for target in node.targets
            if isinstance(target, ast.Name)
        }
        assert list_assignments["LIST_PROMPT"] == LIST_PROMPT
        assert 'trace_name="02-orders-list"' in list_run
        assert 'session_id="orders-list-session"' in list_run

        detail_run = code_by_name(notebook)["run-orders-details"].source
        detail_assignments = {
            target.id: ast.literal_eval(node.value)
            for node in ast.walk(ast.parse(detail_run))
            if isinstance(node, ast.Assign)
            for target in node.targets
            if isinstance(target, ast.Name)
        }
        assert detail_assignments["DETAIL_PROMPT"] == DETAIL_PROMPT
        assert 'trace_name="03-orders-latest-details"' in detail_run
        assert 'session_id="orders-details-session"' in detail_run

        session_ids = {
            "weather-demo-session",
            "orders-list-session",
            "orders-details-session",
        }
        assert len(session_ids) == 3


def test_each_conceptual_step_is_followed_by_a_concept_check() -> None:
    checkpoints = {
        "workshop-setup": "Which Phoenix project are your traces entering?",
        "define-weather-agent": "Which parts of get_weather become visible in the model's tool contract?",
        "run-weather-demo": "How many execute_tool spans, call_llm spans, and total tokens appear?",
        "inspect-order-tools": "Which tool discovers order IDs, and which tool is required for item details?",
        "run-orders-list": "start_date",
        "run-orders-details": "transferred order ID",
    }

    for notebook in notebooks():
        for cell_name, required_text in checkpoints.items():
            index = next(
                index
                for index, cell in enumerate(notebook.cells)
                if cell.metadata.get("name") == cell_name
            )
            checkpoint = notebook.cells[index + 1]
            assert checkpoint.cell_type == "markdown"
            assert "**Concept check:**" in checkpoint.source
            assert required_text in checkpoint.source

        agent_name = next(
            name
            for name in code_by_name(notebook)
            if name.startswith("build-orders-agent-")
        )
        agent_index = next(
            index
            for index, cell in enumerate(notebook.cells)
            if cell.metadata.get("name") == agent_name
        )
        agent_checkpoint = notebook.cells[agent_index + 1]
        assert agent_checkpoint.cell_type == "markdown"
        assert "**Concept check:**" in agent_checkpoint.source
        assert (
            "Which field explains when to use a capability, and which field makes it available?"
            in agent_checkpoint.source
        )

        source = all_source(notebook)
        assert source.count("**Concept check:**") == 8
        assert "**Prediction:**" not in source
        assert "**Observation:**" not in source
        assert "actual tool calls" in source
        assert "model calls" in source
        assert "end_date" in source
        assert "total tokens" in source
        assert (
            "Which run used more tokens, and what extra model round or tool result explains the difference?"
            in source
        )


def test_concept_checks_present_multi_part_answers_as_numbered_questions() -> None:
    for notebook in notebooks():
        checks = [
            cell.source.split("**Concept check:**", maxsplit=1)[1]
            for cell in notebook.cells
            if cell.cell_type == "markdown" and "**Concept check:**" in cell.source
        ]
        assert len(checks) == 8
        assert all(re.search(r"(?m)^1\. ", check) for check in checks)


def test_trace_investigation_asks_phoenix_grounded_questions() -> None:
    for notebook in notebooks():
        source = all_source(notebook)
        assert "## Trace Investigation" in source
        assert "learner records" not in source
        assert "| Trace | Predicted tool calls |" not in source
        for question_fragment in (
            "parent span",
            "execute_tool",
            "call_llm",
            "tool contract",
            "start_date",
            "end_date",
            "`list_orders` output",
            "`get_order` input",
            "llm.token_count.total",
            "nested `AsyncGenerateContent`",
            "Which run used more tokens, and what extra model round or tool result explains the difference?",
        ):
            assert question_fragment in source


def test_reader_facing_markdown_is_not_accidentally_rendered_as_code() -> None:
    for notebook in notebooks():
        for cell in notebook.cells:
            if cell.cell_type != "markdown":
                continue
            assert not re.search(r"(?m)^ {4,}\S", cell.source), (
                f"Markdown cell {cell.id} contains an unintended indented code block"
            )

        investigation = next(
            cell
            for cell in notebook.cells
            if cell.cell_type == "markdown"
            and cell.source.startswith("## Trace Investigation")
        )
        assert "learner records" not in investigation.source
        assert "| Trace |" not in investigation.source


def test_trace_investigation_has_the_approved_phoenix_concepts() -> None:
    for notebook in notebooks():
        source = all_source(notebook)
        for term in (
            "execute_tool",
            "call_llm",
            "llm.token_count.total",
            "AsyncGenerateContent",
            "tool contract",
            "start_date",
            "end_date",
            "list_orders",
            "get_order",
        ):
            assert term in source

    solution = read_notebook(SOLUTION)
    solution_source = all_source(solution)
    assert "WM-DEMO-1004" in solution_source
    assert "example-run value" in solution_source
    assert "The latest-details run normally adds a `get_order` span" in solution_source
    solution_investigation = next(
        cell.source
        for cell in solution.cells
        if cell.cell_type == "markdown"
        and cell.source.startswith("## Trace Investigation")
    )
    assert solution_investigation.count("> **Solution note:**") >= 6


def test_notebooks_end_with_the_approved_conceptual_bridge_only() -> None:
    expected_sections = (
        "### Skills: package repeatable know-how",
        "### MCP: connect to tools through a shared standard",
        "### Subagents: give specialists their own focus",
        "### Guardrails: set safe boundaries",
    )
    for notebook in notebooks():
        final_cell = notebook.cells[-1]
        assert final_cell.cell_type == "markdown"
        assert "Today you built one agent" in final_cell.source
        assert "there is no extra code to run" in final_cell.source
        for section in expected_sections:
            assert section in final_cell.source
        for cell in code_cells(notebook):
            assert "MCP" not in cell.source
            assert "Skill" not in cell.source
            assert "subagent" not in cell.source.casefold()


def test_all_python_cells_compile_with_top_level_await() -> None:
    for notebook_path, notebook in zip((EXERCISE, SOLUTION), notebooks(), strict=True):
        for index, cell in enumerate(notebook.cells):
            if cell.cell_type != "code" or not cell.source.strip():
                continue
            compile(
                cell.source,
                f"{notebook_path.name}-cell-{index}",
                "exec",
                flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT,
            )


def test_code_cells_neither_install_packages_nor_write_env_files() -> None:
    forbidden = (
        "%pip",
        "!pip",
        "pip install",
        "%%writefile",
        'open(".env"',
        "open('.env'",
        'Path(".env").write',
        "Path('.env').write",
    )
    for notebook in notebooks():
        for cell in code_cells(notebook):
            for fragment in forbidden:
                assert fragment not in cell.source


def test_new_notebook_artifacts_contain_no_literal_credentials() -> None:
    jwt_pattern = re.compile(
        r"(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\."
        r"[A-Za-z0-9_-]{20,}(?![A-Za-z0-9_-])"
    )
    google_key_patterns = (
        re.compile(r"AQ\.[A-Za-z0-9_-]{20,}"),
        re.compile(r"AIza[A-Za-z0-9_-]{20,}"),
    )
    literal_assignment = re.compile(
        r"(?:GOOGLE_API_KEY|PHOENIX_API_KEY)\s*=\s*['\"][^'\"]+['\"]"
    )

    for path in (BUILDER, EXERCISE, SOLUTION):
        assert path.exists(), f"missing artifact: {path}"
        source = path.read_text(encoding="utf-8")
        assert not jwt_pattern.search(source), f"JWT-shaped value found in {path}"
        assert not any(pattern.search(source) for pattern in google_key_patterns), (
            f"Google-key-shaped value found in {path}"
        )
        assert not literal_assignment.search(source), (
            f"literal credential assignment found in {path}"
        )


def test_preserve_successful_outputs_only_matches_name_and_source() -> None:
    builder = load_builder()
    successful_output = nbformat.v4.new_output(
        output_type="stream", name="stdout", text="verified\n"
    )
    existing = nbformat.v4.new_notebook(
        cells=[
            nbformat.v4.new_code_cell(
                "print('same')",
                metadata={"name": "same"},
                execution_count=7,
                outputs=[successful_output],
            ),
            nbformat.v4.new_code_cell(
                "print('old')",
                metadata={"name": "changed"},
                execution_count=8,
                outputs=[successful_output],
            ),
        ]
    )
    rebuilt = nbformat.v4.new_notebook(
        cells=[
            nbformat.v4.new_code_cell("print('same')", metadata={"name": "same"}),
            nbformat.v4.new_code_cell("print('new')", metadata={"name": "changed"}),
        ]
    )

    preserved = builder.preserve_successful_outputs(existing, rebuilt)
    assert preserved.cells[0].execution_count == 7
    assert preserved.cells[0].outputs == [successful_output]
    assert preserved.cells[1].execution_count is None
    assert preserved.cells[1].outputs == []


def test_preserve_successful_outputs_rejects_any_existing_error() -> None:
    builder = load_builder()
    existing = nbformat.v4.new_notebook(
        cells=[
            nbformat.v4.new_code_cell(
                "raise RuntimeError('boom')",
                metadata={"name": "failed"},
                execution_count=1,
                outputs=[
                    nbformat.v4.new_output(
                        output_type="error",
                        ename="RuntimeError",
                        evalue="boom",
                        traceback=[],
                    )
                ],
            )
        ]
    )
    rebuilt = nbformat.v4.new_notebook(
        cells=[
            nbformat.v4.new_code_cell(
                "raise RuntimeError('boom')", metadata={"name": "failed"}
            )
        ]
    )

    with pytest.raises(RuntimeError, match="execution errors"):
        builder.preserve_successful_outputs(existing, rebuilt)


def test_failed_default_generation_leaves_learner_edits_and_solution_unchanged(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    builder = load_builder()
    exercise_path, solution_path, exercise_before, solution_before = (
        seed_edited_notebook_pair(builder, tmp_path)
    )
    monkeypatch.setattr(builder, "EXERCISE_OUTPUT", exercise_path)
    monkeypatch.setattr(builder, "SOLUTION_OUTPUT", solution_path)

    def unavailable_screenshots(notebook):
        raise FileNotFoundError("screenshots unavailable")

    monkeypatch.setattr(builder, "embed_solution_screenshots", unavailable_screenshots)

    with pytest.raises(FileNotFoundError, match="screenshots unavailable"):
        builder.write_notebooks(include_screenshots=True)

    assert exercise_path.read_bytes() == exercise_before
    assert solution_path.read_bytes() == solution_before


def test_preservation_failure_through_write_path_leaves_both_outputs_unchanged(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    builder = load_builder()
    exercise_path, solution_path, exercise_before, _ = seed_edited_notebook_pair(
        builder, tmp_path
    )
    solution = read_notebook(solution_path)
    solution_setup = code_by_name(solution)["workshop-setup"]
    solution_setup.execution_count = 10
    solution_setup.outputs = [
        nbformat.v4.new_output(
            output_type="error",
            ename="RuntimeError",
            evalue="learner execution failed",
            traceback=[],
        )
    ]
    nbformat.write(solution, solution_path)
    solution_before = solution_path.read_bytes()
    monkeypatch.setattr(builder, "EXERCISE_OUTPUT", exercise_path)
    monkeypatch.setattr(builder, "SOLUTION_OUTPUT", solution_path)

    with pytest.raises(RuntimeError, match="execution errors"):
        builder.write_notebooks(include_screenshots=False)

    assert exercise_path.read_bytes() == exercise_before
    assert solution_path.read_bytes() == solution_before


def test_invalid_rebuild_is_rejected_before_either_output_changes(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    builder = load_builder()
    exercise_path, solution_path, exercise_before, solution_before = (
        seed_edited_notebook_pair(builder, tmp_path)
    )
    monkeypatch.setattr(builder, "EXERCISE_OUTPUT", exercise_path)
    monkeypatch.setattr(builder, "SOLUTION_OUTPUT", solution_path)

    def invalid_screenshot_build(notebook):
        notebook.cells.append(
            nbformat.NotebookNode(
                cell_type="invalid",
                id="invalid-cell",
                metadata={},
                source="invalid",
            )
        )
        return notebook

    monkeypatch.setattr(builder, "embed_solution_screenshots", invalid_screenshot_build)

    with pytest.raises(nbformat.validator.NotebookValidationError):
        builder.write_notebooks(include_screenshots=True)

    assert exercise_path.read_bytes() == exercise_before
    assert solution_path.read_bytes() == solution_before


def test_stage_bytes_cleans_its_temp_file_when_staging_fails(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    builder = load_builder()
    destination = tmp_path / "notebook.ipynb"

    def fail_chmod(path, mode):
        raise OSError("simulated chmod failure")

    monkeypatch.setattr(builder.os, "chmod", fail_chmod)

    with pytest.raises(OSError, match="simulated chmod failure"):
        builder._stage_bytes(destination, b"notebook", mode=0o644)

    assert list(tmp_path.iterdir()) == []


def test_second_staging_failure_cleans_prior_temp_and_preserves_both_outputs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    builder = load_builder()
    exercise_path, solution_path, exercise_before, solution_before = (
        seed_edited_notebook_pair(builder, tmp_path)
    )
    monkeypatch.setattr(builder, "EXERCISE_OUTPUT", exercise_path)
    monkeypatch.setattr(builder, "SOLUTION_OUTPUT", solution_path)

    real_stage_bytes = builder._stage_bytes
    stage_calls = 0

    def fail_second_stage(path, payload, *, mode):
        nonlocal stage_calls
        stage_calls += 1
        if stage_calls == 2:
            raise OSError("simulated second staging failure")
        return real_stage_bytes(path, payload, mode=mode)

    monkeypatch.setattr(builder, "_stage_bytes", fail_second_stage)

    with pytest.raises(OSError, match="simulated second staging failure"):
        builder.write_notebooks(include_screenshots=False)

    assert stage_calls == 2
    assert exercise_path.read_bytes() == exercise_before
    assert solution_path.read_bytes() == solution_before
    assert set(tmp_path.iterdir()) == {exercise_path, solution_path}


def test_atomic_pair_write_rolls_back_if_the_second_replace_fails(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    builder = load_builder()
    exercise_path, solution_path, exercise_before, solution_before = (
        seed_edited_notebook_pair(builder, tmp_path)
    )
    monkeypatch.setattr(builder, "EXERCISE_OUTPUT", exercise_path)
    monkeypatch.setattr(builder, "SOLUTION_OUTPUT", solution_path)

    real_replace = os.replace
    replace_destinations = []
    successful_forward_replacements = []

    def fail_second_forward_replace(source, destination):
        replace_destinations.append(Path(destination))
        if len(replace_destinations) == 2:
            raise OSError("simulated second replace failure")
        real_replace(source, destination)
        if len(replace_destinations) == 1:
            successful_forward_replacements.append(Path(destination))

    monkeypatch.setattr(os, "replace", fail_second_forward_replace)

    with pytest.raises(OSError, match="simulated second replace failure"):
        builder.write_notebooks(include_screenshots=False)

    assert len(successful_forward_replacements) == 1
    assert len(replace_destinations) == 3
    assert replace_destinations[2] == successful_forward_replacements[0]
    assert exercise_path.read_bytes() == exercise_before
    assert solution_path.read_bytes() == solution_before
    assert set(tmp_path.iterdir()) == {exercise_path, solution_path}
