from __future__ import annotations

import argparse
import base64
import copy
import os
import tempfile
import textwrap
from pathlib import Path

import nbformat
from nbformat import NotebookNode


ROOT = Path(__file__).resolve().parents[1]
EXERCISE_OUTPUT = ROOT / "notebooks" / "04_orders_agent_exercise_phoenix.ipynb"
SOLUTION_OUTPUT = ROOT / "notebooks" / "04_orders_agent_solution_phoenix.ipynb"
ASSET_DIR = ROOT / "notebooks" / "assets" / "orders-workshop"

EVIDENCE_SPECS = (
    (
        "run-weather-demo",
        "weather-trace.png",
        "Phoenix trace for the weather example",
        "Numbered callouts identify the two model calls, get_weather execution, and token field in the verified weather trace.",
    ),
    (
        "run-orders-list",
        "orders-list-trace.png",
        "Phoenix trace for the one-tool order list",
        "Numbered callouts identify the inclusive date arguments, single list_orders execution, and token field in the verified order-list trace.",
    ),
    (
        "run-orders-details",
        "orders-details-trace.png",
        "Phoenix trace for the multi-tool latest-order details run",
        "Numbered callouts identify the list-to-WM-DEMO-1004-to-detail handoff, extra model round, and token field in the verified order-details trace.",
    ),
)


def markdown(source: str, *, name: str | None = None) -> NotebookNode:
    cell = nbformat.v4.new_markdown_cell(textwrap.dedent(source).strip())
    if name:
        cell.metadata["name"] = name
    return cell


def code(source: str, *, name: str | None = None, hidden: bool = False) -> NotebookNode:
    cell = nbformat.v4.new_code_cell(textwrap.dedent(source).strip())
    if name:
        cell.metadata["name"] = name
    if hidden:
        cell.metadata["jupyter"] = {"source_hidden": True}
    return cell


def finalize(cells: list[NotebookNode]) -> NotebookNode:
    for index, cell in enumerate(cells):
        cell.id = f"cell-{index:02d}"
    return nbformat.v4.new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.13"},
        },
    )


SETUP_SOURCE = r"""
import importlib.metadata
import os
import sys
from pathlib import Path


EXPECTED_VERSIONS = {
    "google-adk": "2.5.0",
    "arize-phoenix-otel": "0.16.1",
    "openinference-instrumentation-google-adk": "0.1.17",
    "openinference-instrumentation-google-genai": "1.2.0",
    "google-genai": "2.12.1",
    "httpx": "0.28.1",
    "rich": "14.2.0",
    "python-dotenv": "1.1.0",
    "nbformat": "5.10.4",
}
dependency_mismatches = []
for distribution, expected_version in EXPECTED_VERSIONS.items():
    try:
        actual_version = importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        actual_version = "not installed"
    if actual_version != expected_version:
        dependency_mismatches.append(
            f"{distribution}={actual_version} (expected {expected_version})"
        )
if sys.version_info[:2] != (3, 13):
    dependency_mismatches.append(
        f"Python={sys.version_info.major}.{sys.version_info.minor} (expected 3.13)"
    )
if dependency_mismatches:
    raise RuntimeError(
        "Workshop dependency mismatch: " + "; ".join(dependency_mismatches)
    )


from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from openinference.instrumentation.google_adk import GoogleADKInstrumentor
from openinference.instrumentation.google_genai import GoogleGenAIInstrumentor
from opentelemetry import trace
from phoenix.otel import register


load_dotenv()
required = ["GOOGLE_API_KEY", "PHOENIX_API_KEY", "PHOENIX_COLLECTOR_ENDPOINT"]
missing = [name for name in required if not os.getenv(name)]
if missing:
    raise RuntimeError("Missing workshop configuration: " + ", ".join(missing))

if "PROJECT_NAME" not in globals():
    PROJECT_NAME = os.getenv("WORKSHOP_PROJECT_NAME") or input(
        "Enter your name for the Phoenix project: "
    ).strip()
if not PROJECT_NAME:
    raise ValueError("Enter a non-empty name for the Phoenix project.")

os.environ["PHOENIX_PROJECT_NAME"] = PROJECT_NAME
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "FALSE")
GOOGLE_MODEL = os.getenv("GOOGLE_MODEL", "gemini-3.1-flash-lite")


search_root = Path.cwd().resolve()
repository_root = next(
    (
        candidate
        for candidate in (search_root, *search_root.parents)
        if (candidate / "notebooks/orders_agent_tools.py").is_file()
    ),
    None,
)
if repository_root is None:
    raise RuntimeError(
        "Could not find notebooks/orders_agent_tools.py. Start JupyterLab from this repository."
    )
notebooks_path = str(repository_root / "notebooks")
if notebooks_path not in sys.path:
    sys.path.insert(0, notebooks_path)

from orders_agent_tools import healthcheck, list_orders, get_order


healthcheck()

if "_ORDERS_WORKSHOP_TRACER_PROVIDER" not in globals():
    _ORDERS_WORKSHOP_TRACER_PROVIDER = register(
        project_name=PROJECT_NAME,
        batch=True,
        verbose=False,
    )
    GoogleGenAIInstrumentor().instrument(
        tracer_provider=_ORDERS_WORKSHOP_TRACER_PROVIDER
    )
    GoogleADKInstrumentor().instrument(
        tracer_provider=_ORDERS_WORKSHOP_TRACER_PROVIDER
    )

tracer_provider = _ORDERS_WORKSHOP_TRACER_PROVIDER
workshop_tracer = trace.get_tracer("orders-agent-workshop")


async def run_traced_turn(*, trace_name, runner, prompt, session_id):
    await runner.session_service.delete_session(
        app_name=runner.app_name,
        user_id="debug_user_id",
        session_id=session_id,
    )
    try:
        with workshop_tracer.start_as_current_span(trace_name):
            result = await runner.run_debug(
                prompt,
                session_id=session_id,
                verbose=True,
            )
    except Exception:
        try:
            tracer_provider.force_flush()
        except Exception:
            pass
        raise
    if not tracer_provider.force_flush():
        raise RuntimeError("Phoenix telemetry did not flush before the timeout.")
    return result


print(
    f"Model: {GOOGLE_MODEL}\n"
    f"Phoenix project: {PROJECT_NAME}\n"
    "Orders API: ready\n"
    "Tracing: ready"
)
"""


WEATHER_SOURCE = r'''
FAKE_WEATHER = {
    "seattle": {
        "city": "Seattle",
        "condition": "rain",
        "temperature_f": 58,
        "precipitation_chance_percent": 80,
    }
}


def get_weather(city: str) -> dict:
    """Return simulated current weather for a supported city."""
    normalized = " ".join(city.split()).casefold()
    return FAKE_WEATHER.get(normalized, {"error": f"No simulated weather for {city}."})


weather_agent = Agent(
    name="weather_example_agent",
    model=GOOGLE_MODEL,
    instruction=(
        "Use get_weather for every weather fact. "
        "Tell the user the result is simulated and do not invent missing data."
    ),
    tools=[get_weather],
)
weather_runner = InMemoryRunner(agent=weather_agent, app_name="orders_workshop_weather")
'''


WEATHER_RUN_SOURCE = r"""
await run_traced_turn(
    trace_name="01-weather-demo",
    runner=weather_runner,
    prompt="Do I need an umbrella in Seattle today?",
    session_id="weather-demo-session",
)
"""


TOOL_INSPECTION_SOURCE = r"""
import inspect

from IPython.display import display
from rich.syntax import Syntax


for function in (list_orders, get_order):
    display(Syntax(inspect.getsource(function), "python", theme="monokai", line_numbers=True))
"""


EXERCISE_AGENT_SOURCE = r'''
orders_agent = Agent(
    name="orders_agent",
    model=GOOGLE_MODEL,
    instruction="""# YOUR TURN: write the grounding instruction described above.""",
    tools=[
        # YOUR TURN: register the two provided order functions.
    ],
)
'''


SOLUTION_AGENT_SOURCE = r"""
orders_agent = Agent(
    name="orders_agent",
    model=GOOGLE_MODEL,
    instruction=(
        "Use tools for every factual order claim. "
        "Call list_orders with explicit inclusive dates when the order ID is unknown. "
        "Call get_order before answering about items. "
        "Use only order IDs returned by the service. "
        "Identify missing information instead of inventing it."
    ),
    tools=[list_orders, get_order],
)
"""


VALIDATE_AGENT_SOURCE = r"""
learner_marker = "# YOUR" + " TURN:"
if learner_marker in str(orders_agent.instruction):
    raise ValueError("Complete the orders agent instruction before continuing.")

registered_tools = {tool.__name__ for tool in orders_agent.tools}
expected_tools = {"list_orders", "get_order"}
if registered_tools != expected_tools:
    raise ValueError("Register both list_orders and get_order before continuing.")

orders_runner = InMemoryRunner(agent=orders_agent, app_name="orders_agent_workshop")
print("Orders agent ready.")
"""


LIST_RUN_SOURCE = r"""
LIST_PROMPT = (
    "List my orders from July 1 through July 31, 2026. "
    "Show each order's ID, date, status, and total."
)

await run_traced_turn(
    trace_name="02-orders-list",
    runner=orders_runner,
    prompt=LIST_PROMPT,
    session_id="orders-list-session",
)
"""


DETAIL_RUN_SOURCE = r"""
DETAIL_PROMPT = (
    "Find my most recent order from July 1 through July 31, 2026. "
    "Tell me its status, total, and every item's name and quantity."
)

await run_traced_turn(
    trace_name="03-orders-latest-details",
    runner=orders_runner,
    prompt=DETAIL_PROMPT,
    session_id="orders-details-session",
)
"""


def checkpoint(
    *, prediction: str, observation: str, solution_note: str | None = None
) -> NotebookNode:
    lines = [
        "### Checkpoint — predict, then observe",
        "",
        f"- **Prediction:** {prediction}",
        f"- **Observation:** {observation}",
    ]
    if solution_note:
        lines.extend(("", f"> **Solution note:** {solution_note}"))
    return markdown("\n".join(lines))


def scorecard(*, solution: bool) -> NotebookNode:
    rows = (
        [
            "| Weather example | 1 | unobserved | unobserved | unobserved |",
            "| Order list | 1 | unobserved | unobserved | unobserved |",
            "| Latest order details | 2 | unobserved | unobserved | unobserved |",
        ]
        if solution
        else [
            "| Weather example | 1 | learner records | learner records | learner records |",
            "| Order list | 1 | learner records | learner records | learner records |",
            "| Latest order details | 2 | learner records | learner records | learner records |",
        ]
    )
    lines = [
        "## Trace Scorecard",
        "",
        "Fill the five-column scorecard from Phoenix. Expected paths are hypotheses; valid model behavior can vary.",
        "",
        "| Trace | Predicted tool calls | Actual tool calls | Model calls | Total tokens |",
        "| --- | ---: | ---: | ---: | ---: |",
        *rows,
        "",
        "Counting rules:",
        "",
        "- Count yellow `execute_tool` spans as tool executions.",
        "- Count orange `call_llm` spans as model calls.",
        "- Add `llm.token_count.total` from the `call_llm` spans for the trace total.",
        "- Do not add nested `AsyncGenerateContent` token values again.",
        "",
        "### Final comparison",
        "",
        "- **Prediction:** Which run do you expect to use more context and output tokens?",
        "- **Observation:** Which run used more tokens, and what extra model round or tool result explains the difference?",
    ]
    if solution:
        lines.extend(
            (
                "",
                "> **Solution note:** The latest-details run normally uses more tokens because get_order adds a tool result and another model round. Compare your example-run values rather than expecting fixed totals.",
            )
        )
    return markdown("\n".join(lines))


def workshop_cells(*, solution: bool) -> list[NotebookNode]:
    solution_only = (lambda answer: answer) if solution else (lambda answer: None)
    agent_source = SOLUTION_AGENT_SOURCE if solution else EXERCISE_AGENT_SOURCE
    agent_name = (
        "build-orders-agent-solution" if solution else "build-orders-agent-exercise"
    )
    return [
        markdown(
            """
            # Build an Orders Agent and Read Its Phoenix Traces

            This 45-minute tutorial moves from a complete fake-weather tool to an orders agent that uses one tool and then two. Treat the expected call paths as predictions; Phoenix provides the observations. Use only the synthetic classroom data in these traces.
            """
        ),
        markdown(
            """
            ## Goal

            By the end, you will be able to identify an ADK Agent's instruction, model, and tools; register typed Python functions; run grounded turns; and count model calls, tool calls, and tokens in Phoenix.
            """
        ),
        markdown(
            """
            ## Setup

            Run the single collapsed setup cell. It checks the rehearsed environment, loads configuration without showing secrets, asks for your Phoenix project name when needed, warms the orders API, and enables tracing once per kernel.
            """
        ),
        code(SETUP_SOURCE, name="workshop-setup", hidden=True),
        checkpoint(
            prediction="Before reading the readiness output, which project name do you expect to see?",
            observation="Which Phoenix project are your traces entering?",
            solution_note=solution_only(
                "It is the non-empty name you entered, or the WORKSHOP_PROJECT_NAME override used for unattended verification."
            ),
        ),
        markdown(
            """
            ## Worked Example

            Start with a complete local tool. Its typed parameter and docstring give the model a tool contract, while deterministic Seattle data keeps the example safe and repeatable. The Agent instruction says when to call the tool; the tools field makes it available.
            """
        ),
        code(WEATHER_SOURCE, name="define-weather-agent"),
        checkpoint(
            prediction="Which Python details do you think ADK will expose as the tool schema?",
            observation="Which parts of get_weather become visible in the model's tool contract?",
            solution_note=solution_only(
                "The function name, docstring, city parameter name, and city type annotation shape the contract."
            ),
        ),
        markdown(
            """
            ### Run the weather trace

            Predict one `execute_tool` span and two `call_llm` spans: model → tool → model. Then run the fixed Seattle prompt in a fresh session and inspect the named parent trace in Phoenix.
            """
        ),
        code(WEATHER_RUN_SOURCE, name="run-weather-demo"),
        checkpoint(
            prediction="Will the trace follow one tool execution and two model calls?",
            observation="How many execute_tool spans, call_llm spans, and total tokens appear?",
            solution_note=solution_only(
                "The expected path is one execute_tool span and two call_llm spans; the total tokens are an example-run value you read from this run."
            ),
        ),
        markdown(
            """
            ## Build

            The REST and error-handling details stay in `notebooks/orders_agent_tools.py`. Render the exact two public tool functions below so you can inspect their signatures, types, and docstrings without copying them into the notebook.
            """
        ),
        code(TOOL_INSPECTION_SOURCE, name="inspect-order-tools"),
        checkpoint(
            prediction="Which function can start without an order ID, and which one needs an ID?",
            observation="Which tool discovers order IDs, and which tool is required for item details?",
            solution_note=solution_only(
                "list_orders discovers IDs for an inclusive date range; get_order retrieves the item details for one returned ID."
            ),
        ),
        markdown(
            """
            ### Configure the orders Agent

            The grounding instruction must require tools for every factual order claim, `list_orders` with explicit inclusive dates when the ID is unknown, `get_order` before item answers, only service-returned IDs, and an honest statement when information is missing. Register both provided functions in the tools field.
            """
        ),
        code(agent_source, name=agent_name),
        checkpoint(
            prediction="Which Agent field guides tool use, and which field registers callable functions?",
            observation="Which field explains when to use a capability, and which field makes it available?",
            solution_note=solution_only(
                "The instruction explains when and how to use capabilities; the tools field makes the functions available."
            ),
        ),
        markdown(
            """
            ### Validate the guided build

            This supplied guard catches either unfinished learner field before a Gemini request is made, then creates the in-memory runner.
            """
        ),
        code(VALIDATE_AGENT_SOURCE, name="validate-orders-agent"),
        markdown(
            """
            ## Run 1

            ### One-tool order list

            Predict one `list_orders` execution and two model calls. The fixed request is: “List my orders from July 1 through July 31, 2026. Show each order's ID, date, status, and total.” Run it in a new session under `02-orders-list`.
            """
        ),
        code(LIST_RUN_SOURCE, name="run-orders-list"),
        checkpoint(
            prediction="Will this trace contain one execute_tool span and two call_llm spans?",
            observation="How many actual tool calls and model calls appear, which start_date and end_date arguments were passed, and what are the total tokens?",
            solution_note=solution_only(
                "The expected path is one list_orders call with 2026-07-01 and 2026-07-31, plus two model calls; record the total tokens as an example-run value."
            ),
        ),
        markdown(
            """
            ## Run 2

            ### List, choose, then inspect details

            Predict `list_orders` followed by `get_order`, with a third model round to use the detail result. The fixed request is: “Find my most recent order from July 1 through July 31, 2026. Tell me its status, total, and every item's name and quantity.” Run it in a different fresh session under `03-orders-latest-details`.
            """
        ),
        code(DETAIL_RUN_SOURCE, name="run-orders-details"),
        checkpoint(
            prediction="Will the trace show list_orders → get_order and three call_llm spans?",
            observation="How many actual tool calls and model calls appear, what transferred order ID entered get_order, and what are the total tokens?",
            solution_note=solution_only(
                "The current fixtures transfer WM-DEMO-1004 from list_orders into get_order. Expect two tool calls and normally three model calls; the total tokens remain an example-run value."
            ),
        ),
        scorecard(solution=solution),
        markdown(
            """
            ## Next Week

            Today's pressure points motivate three patterns. This is a conceptual bridge only—there is no runnable MCP, Skill, or subagent code in this notebook.

            | Pressure in today's design | Next pattern |
            | --- | --- |
            | Hand-registering many tools and keeping all procedures in context | Skills package procedures and load context when relevant |
            | Every client hand-writing REST wrappers | MCP provides a standard, discoverable remote-tool boundary |
            | One agent accumulating every responsibility | Subagents isolate specialist context and work |
            """
        ),
    ]


def build_exercise_notebook() -> NotebookNode:
    return finalize(workshop_cells(solution=False))


def build_solution_notebook(include_screenshots: bool = False) -> NotebookNode:
    notebook = finalize(workshop_cells(solution=True))
    if include_screenshots:
        return embed_solution_screenshots(notebook)
    return notebook


def embed_solution_screenshots(notebook: NotebookNode) -> NotebookNode:
    """Attach verified Phoenix evidence after each executed workshop run."""
    errors = [
        output
        for cell in notebook.cells
        if cell.cell_type == "code"
        for output in cell.outputs
        if output.output_type == "error"
    ]
    if errors:
        raise RuntimeError(
            "Refusing to attach evidence to a notebook with execution errors."
        )

    evidence_by_run = {}
    for run_name, filename, alt_text, caption in EVIDENCE_SPECS:
        asset_path = ASSET_DIR / filename
        payload = asset_path.read_bytes()
        if not payload.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Verified evidence asset is not a PNG: {asset_path}")
        evidence = markdown(
            f"![{alt_text}](attachment:{filename})\n\n*{caption}*",
            name=f"evidence-{run_name.removeprefix('run-')}",
        )
        evidence.attachments = {
            filename: {
                "image/png": base64.b64encode(payload).decode("ascii"),
            }
        }
        evidence_by_run[run_name] = evidence

    embedded = copy.deepcopy(notebook)
    cells = []
    found_runs = set()
    for cell in embedded.cells:
        cells.append(cell)
        run_name = cell.metadata.get("name")
        if run_name in evidence_by_run:
            cells.append(evidence_by_run[run_name])
            found_runs.add(run_name)
    missing_runs = set(evidence_by_run) - found_runs
    if missing_runs:
        raise ValueError(
            "Cannot attach evidence; missing run cells: "
            + ", ".join(sorted(missing_runs))
        )
    embedded.cells = cells
    for index, cell in enumerate(embedded.cells):
        cell.id = f"cell-{index:02d}"
    return embedded


def preserve_successful_outputs(
    existing: NotebookNode, rebuilt: NotebookNode
) -> NotebookNode:
    errors = [
        output
        for cell in existing.cells
        if cell.cell_type == "code"
        for output in cell.outputs
        if output.output_type == "error"
    ]
    if errors:
        raise RuntimeError("Refusing to preserve a notebook with execution errors.")

    existing_by_name = {
        cell.metadata.get("name"): cell
        for cell in existing.cells
        if cell.cell_type == "code" and cell.metadata.get("name")
    }
    for rebuilt_cell in rebuilt.cells:
        if rebuilt_cell.cell_type != "code":
            continue
        name = rebuilt_cell.metadata.get("name")
        existing_cell = existing_by_name.get(name)
        if existing_cell is None or existing_cell.source != rebuilt_cell.source:
            continue
        rebuilt_cell.execution_count = existing_cell.execution_count
        rebuilt_cell.outputs = copy.deepcopy(existing_cell.outputs)
    return rebuilt


def _serialized_notebook(notebook: NotebookNode) -> bytes:
    nbformat.validate(notebook)
    source = nbformat.writes(notebook)
    if not source.endswith("\n"):
        source += "\n"
    return source.encode("utf-8")


def _stage_bytes(path: Path, payload: bytes, *, mode: int) -> Path:
    staged_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as staged_file:
            staged_path = Path(staged_file.name)
            staged_file.write(payload)
            staged_file.flush()
            os.fsync(staged_file.fileno())
        os.chmod(staged_path, mode)
        return staged_path
    except Exception:
        if staged_path is not None:
            staged_path.unlink(missing_ok=True)
        raise


def _replace_notebook_pair(outputs: tuple[tuple[Path, bytes], ...]) -> None:
    originals = {
        path: (
            (path.read_bytes(), path.stat().st_mode & 0o777) if path.exists() else None
        )
        for path, _ in outputs
    }
    staged: dict[Path, Path] = {}
    replaced: list[Path] = []
    try:
        for path, payload in outputs:
            staged[path] = _stage_bytes(
                path,
                payload,
                mode=originals[path][1] if originals[path] is not None else 0o644,
            )
        for path, _ in outputs:
            os.replace(staged[path], path)
            replaced.append(path)
    except Exception:
        rollback_errors = []
        for path in reversed(replaced):
            original = originals[path]
            try:
                if original is None:
                    path.unlink(missing_ok=True)
                else:
                    original_payload, original_mode = original
                    restore_path = _stage_bytes(
                        path,
                        original_payload,
                        mode=original_mode,
                    )
                    try:
                        os.replace(restore_path, path)
                    finally:
                        restore_path.unlink(missing_ok=True)
            except Exception as rollback_error:
                rollback_errors.append(rollback_error)
        if rollback_errors:
            raise RuntimeError(
                "Notebook generation failed and the output rollback was incomplete."
            ) from rollback_errors[0]
        raise
    finally:
        for staged_path in staged.values():
            staged_path.unlink(missing_ok=True)


def write_notebooks(include_screenshots: bool = False) -> None:
    exercise = build_exercise_notebook()
    solution = build_solution_notebook(include_screenshots=False)
    if SOLUTION_OUTPUT.exists():
        existing = nbformat.read(SOLUTION_OUTPUT, as_version=4)
        solution = preserve_successful_outputs(existing, solution)
    if include_screenshots:
        solution = embed_solution_screenshots(solution)

    outputs = (
        (EXERCISE_OUTPUT, _serialized_notebook(exercise)),
        (SOLUTION_OUTPUT, _serialized_notebook(solution)),
    )
    _replace_notebook_pair(outputs)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the paired orders-agent workshop notebooks."
    )
    parser.add_argument(
        "--without-screenshots",
        action="store_true",
        help="Build the offline notebooks before verified Phoenix evidence is captured.",
    )
    args = parser.parse_args()
    write_notebooks(include_screenshots=not args.without_screenshots)


if __name__ == "__main__":
    main()
