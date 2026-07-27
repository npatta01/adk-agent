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

ILLUSTRATION_SPECS = (
    (
        "welcome-animals.png",
        "Friendly animal customers with a small robot order helper",
        "A tiny order helper is ready to lend a paw.",
        "# Build an Orders Agent",
    ),
    (
        "tool-call-toolbox.png",
        "A cheerful toolbox representing callable Agent tools",
        "Tools are the little handles your Agent can reach for.",
        "## Build",
    ),
    (
        "phoenix-trace-detective.png",
        "A friendly trace detective following colorful Agent spans",
        "Phoenix helps us follow each step of the Agent's journey.",
        "## Trace Investigation",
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
import sys
from pathlib import Path


_repository_root = next(
    candidate
    for candidate in (Path.cwd(), *Path.cwd().parents)
    if (candidate / "notebooks/workshop_helpers.py").is_file()
)
sys.path.insert(0, str(_repository_root / "notebooks"))

from workshop_helpers import (
    Agent,
    GOOGLE_MODEL,
    InMemoryRunner,
    PROJECT_NAME,
    repository_root,
    run_traced_turn,
)
"""


WEATHER_SOURCE = r'''
from tools_weather import get_weather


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


WEATHER_INSPECTION_SOURCE = r"""
from IPython.display import Code, display


display(Code(filename=str(repository_root / "notebooks/tools_weather.py"), language="python"))
"""


ORDER_INSPECTION_SOURCE = r"""
from IPython.display import Code, display


display(Code(filename=str(repository_root / "notebooks/tools_order.py"), language="python"))


from tools_order import get_order, list_orders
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


RUNNER_SOURCE = r"""
orders_runner = InMemoryRunner(
    agent=orders_agent,
    app_name="orders_agent_workshop",
)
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
    *, question: str, solution_note: str | None = None
) -> NotebookNode:
    lines = [
        "### Quick check 🤔 — concept check",
        "",
        "**Concept check:**",
        "",
        question,
    ]
    if solution_note:
        lines.extend(("", f"> **Solution note:** {solution_note}"))
    return markdown("\n".join(lines))


def trace_investigation(*, solution: bool) -> NotebookNode:
    lines = [
        "## Trace Investigation",
        "",
        "Time to be a Phoenix trace detective 🕵️! Open the named traces and answer these questions from the spans and attributes you can see. Your run may look a little different, and that is useful evidence—not a pop quiz with only one right answer.",
        "",
        "### 1. Reconstruct the path 🧩",
        "",
        "For each trace, open the parent span and follow its children.\n\n- What sequence of `call_llm` and `execute_tool` spans do you see?\n- Which trace has an extra model round, and why?",
        *(('', "> **Solution note:** The weather and order-list runs normally have one tool execution between two model calls; the latest-details run adds `get_order` and another model round.") if solution else ()),
        "",
        "### 2. Read the tool contract 🧾",
        "",
        "In the weather trace, open the tool-call details.\n\n- Which function name, parameter, and description did the model receive?\n- What evidence shows that the tool contract and Agent instruction led to the call?",
        *(('', "> **Solution note:** The trace exposes `get_weather`, its `city` parameter, and its docstring; the `execute_tool` span is evidence that the model selected the advertised function.") if solution else ()),
        "",
        "### 3. Check the order-list arguments 📅",
        "",
        "In `02-orders-list`, inspect the `list_orders` input.\n\n- What exact `start_date` and `end_date` were passed?\n- Why does “through July 31” require an inclusive end date?",
        *(('', "> **Solution note:** The expected arguments are `2026-07-01` and `2026-07-31`; the end date is included so the final day is not silently excluded.") if solution else ()),
        "",
        "### 4. Follow the data handoff 🏃",
        "",
        "In `03-orders-latest-details`, follow the `list_orders` output into the `get_order` input.\n\n- What order ID was transferred?\n- What evidence says the ID came from the service rather than being invented by the model?",
        *(('', "> **Solution note:** The current fixture transfers `WM-DEMO-1004`; compare the list result and the next tool input to verify the handoff.") if solution else ()),
        "",
        "### 5. Explain the token fields 🔢",
        "",
        "Open the `call_llm` spans.\n\n- Where is `llm.token_count.total` shown, and which span owns it?\n- Why should nested `AsyncGenerateContent` token values not be added again?",
        *(('', "> **Solution note:** Sum `llm.token_count.total` on the `call_llm` spans only; nested provider spans are children and would double-count the same generation.") if solution else ()),
        "",
        "### 6. Compare the runs 🏁",
        "",
        "**Concept check:**",
        "",
        "1. Which run do you expect to use more context and output tokens?",
        "",
        "2. Which run used more tokens, and what extra model round or tool result explains the difference?",
    ]
    if solution:
        lines.extend(
            (
                "",
                "> **Solution note:** The latest-details run normally adds a `get_order` span and another model round. Compare the actual span attributes in this run rather than expecting fixed token totals.",
            )
        )
    return markdown("\n".join(lines))


def add_workshop_illustrations(notebook: NotebookNode) -> None:
    """Embed the small, local workshop illustrations in explanatory cells."""
    for filename, alt_text, caption, heading in ILLUSTRATION_SPECS:
        asset_path = ASSET_DIR / filename
        payload = asset_path.read_bytes()
        if not payload.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Workshop illustration is not a PNG: {asset_path}")

        matching_cells = [
            cell
            for cell in notebook.cells
            if cell.cell_type == "markdown" and cell.source.startswith(heading)
        ]
        if len(matching_cells) != 1:
            raise ValueError(
                f"Expected one markdown target for {filename!r}, found "
                f"{len(matching_cells)}"
            )

        cell = matching_cells[0]
        cell.source = (
            f"{cell.source.rstrip()}\n\n"
            f"![{alt_text}](attachment:{filename})\n\n"
            f"*{caption}*"
        )
        attachments = dict(cell.get("attachments", {}))
        attachments[filename] = {
            "image/png": base64.b64encode(payload).decode("ascii"),
        }
        cell.attachments = attachments


def workshop_cells(*, solution: bool) -> list[NotebookNode]:
    solution_only = (lambda answer: answer) if solution else (lambda answer: None)
    agent_source = SOLUTION_AGENT_SOURCE if solution else EXERCISE_AGENT_SOURCE
    agent_name = (
        "build-orders-agent-solution" if solution else "build-orders-agent-exercise"
    )
    return [
        markdown(
            """
            # Build an Orders Agent and Read Its Phoenix Traces 🐾📦

            Welcome, Agent Explorer! 🐾

            This 45-minute tutorial starts with a tiny fake-weather tool.

            Then we build an orders agent. First it uses one tool. Then it uses two.

            Pause for a quick question before each run. Use Phoenix—the trace detective 🕵️—to see what really happened.

            The order data is synthetic classroom data.
            """
        ),
        markdown(
            """
            ## Goal

            By the end, you can:

            - name an Agent's instructions, model, and tools 🤖
            - register normal Python functions as tools
            - run grounded questions
            - read Phoenix traces for calls and tokens

            No magic wand required 🪄—just small steps and curious questions.
            """
        ),
        markdown(
            """
            ## Setup

            Run the one collapsed setup cell ▶️.

            The workshop environment is already prepared for you.

            It imports the helpers, uses your JupyterHub username for the Phoenix project (or your local OS username outside JupyterHub), and turns tracing on once for this notebook.
            """
        ),
        code(SETUP_SOURCE, name="workshop-setup", hidden=True),
        checkpoint(
            question="1. Which Phoenix project are your traces entering?\n\n2. What project name did you expect before running the cell?",
            solution_note=solution_only(
                "It is your JupyterHub username. When you run locally, the helper uses your current OS username instead. Easy peasy!"
            ),
        ),
        markdown(
            """
            ## Worked Example

            We will start with one small, complete weather tool ☔.

            Its type hint and docstring explain the tool to the model.

            The Seattle result is fixed, so everyone sees the same safe example.

            First look at the real Python file. Then see how the Agent instruction and `tools` list make the function available.
            """
        ),
        code(WEATHER_INSPECTION_SOURCE, name="inspect-weather-tool"),
        markdown(
            """
            ### Build the weather Agent

            The function is already written for you.

            The Agent is the little decision-maker 🤖. It adds a model and a simple instruction that says when to use the function.
            """
        ),
        code(WEATHER_SOURCE, name="define-weather-agent"),
        checkpoint(
            question="1. Which parts of get_weather become visible in the model's tool contract?\n\n2. Why do they matter?",
            solution_note=solution_only(
                "The function name, docstring, city parameter name, and city type annotation shape the contract."
            ),
        ),
        markdown(
            """
            ### Run the weather trace

            Before you run the cell, ask yourself what the trace should show 🔍:

            - one `execute_tool` span
            - two `call_llm` spans
            - the order model → tool → model

            Then run the fixed Seattle question in a fresh session and open the named parent trace in Phoenix.

            If the trace is different, that is a clue—not a catastrophe!
            """
        ),
        code(WEATHER_RUN_SOURCE, name="run-weather-demo"),
        checkpoint(
            question="1. How many execute_tool spans, call_llm spans, and total tokens appear?\n\n2. What does that path tell you?",
            solution_note=solution_only(
                "The expected path is one execute_tool span and two call_llm spans; the total tokens are an example-run value you read from this run."
            ),
        ),
        markdown(
            """
            ## Build

            Next, look at the two order tools in `tools_order.py` 📦.

            The file contains the API details, validation, type hints, and docstrings.

            The notebook renders the file and imports the two public functions.

            You can focus on how an Agent uses the tools instead of copying REST code into a cell. The boring paperwork is already handled!
            """
        ),
        code(ORDER_INSPECTION_SOURCE, name="inspect-order-tools"),
        checkpoint(
            question="1. Which tool discovers order IDs, and which tool is required for item details?",
            solution_note=solution_only(
                "list_orders discovers IDs for an inclusive date range; get_order retrieves the item details for one returned ID."
            ),
        ),
        markdown(
            """
            ### Configure the orders Agent

            Now you will configure the orders Agent 🤖.

            Its instruction should say:

            - use a tool for every factual order answer
            - use `list_orders` with clear, inclusive dates when you do not know an order ID
            - use `get_order` before answering item questions
            - use only IDs returned by the service
            - say when information is missing

            Then register both imported functions in the `tools` list.
            """
        ),
        code(agent_source, name=agent_name),
        checkpoint(
            question="1. Which field explains when to use a capability, and which field makes it available?",
            solution_note=solution_only(
                "The instruction explains when and how to use capabilities; the tools field makes the functions available."
            ),
        ),
        markdown(
            """
            ### Create the runner

            The runner starts a conversation with your Agent.

            It connects the Agent to ADK's in-memory session service.

            Run this cell once after you finish the instruction and `tools` list.
            """
        ),
        code(RUNNER_SOURCE, name="create-orders-runner"),
        markdown(
            """
            ## Run 1

            ### One-tool order list

            In this run, the user wants a list of orders 📦.

            Ask yourself:

            - one `list_orders` execution
            - two model calls

            The question is fixed so we can compare the code with the trace:

            “List my orders from July 1 through July 31, 2026. Show each order's ID, date, status, and total.”

            Run it in a new session named `02-orders-list`.
            """
        ),
        code(LIST_RUN_SOURCE, name="run-orders-list"),
        checkpoint(
            question=(
                "1. How many actual tool calls appear?\n\n"
                "2. How many model calls appear?\n\n"
                "3. Which start_date and end_date arguments were passed?\n\n"
                "4. What are the total tokens?"
            ),
            solution_note=solution_only(
                "The expected path is one list_orders call with 2026-07-01 and 2026-07-31, plus two model calls; record the total tokens as an example-run value."
            ),
        ),
        markdown(
            """
            ## Run 2

            ### List, choose, then inspect details

            This time the user wants details about the newest order 🕵️📦.

            Ask yourself:

            - a `list_orders` call
            - a `get_order` call
            - a third model round to turn the detail result into an answer

            The question is:

            “Find my most recent order from July 1 through July 31, 2026. Tell me its status, total, and every item's name and quantity.”

            Run it in a different fresh session named `03-orders-latest-details`.
            """
        ),
        code(DETAIL_RUN_SOURCE, name="run-orders-details"),
        checkpoint(
            question=(
                "1. How many actual tool calls appear?\n\n"
                "2. How many model calls appear?\n\n"
                "3. What transferred order ID entered get_order?\n\n"
                "4. What are the total tokens?"
            ),
            solution_note=solution_only(
                "The current fixtures transfer WM-DEMO-1004 from list_orders into get_order. Expect two tool calls and normally three model calls; the total tokens remain an example-run value."
            ),
        ),
        trace_investigation(solution=solution),
        markdown(
            """
            ## Next Week

            Today you built one agent and gave it a few Python tools. As a project grows, the four ideas below make the system easier to organize, extend, and keep safe. This is a short preview; there is no extra code to run in this notebook.

            ### Skills: package repeatable know-how 🧰

            **What it is:** A Skill is a small bundle of instructions, examples, and procedures for one job.

            Instead of putting every procedure in the Agent's main prompt, you can load the relevant Skill when it is needed.

            **Why it helps:**

            The Agent sees less unrelated context, and a procedure can be updated in one place.

            **Today’s connection:** our order instructions are still written directly in the Agent.

            A Skill could hold the order-support procedure later.

            ### MCP: connect to tools through a shared standard 🔌

            **What it is:** MCP is a common way for an Agent to discover and call tools provided by another service.

            The client does not need a custom REST wrapper for every service.

            **Why it helps:**

            Tools can be shared across many Agents and clients with a consistent interface.

            **Today’s connection:** `tools_order.py` is our small, hand-written wrapper.

            MCP could provide a standard remote version of that boundary.

            ### Subagents: give specialists their own focus 🧑‍🔧

            **What it is:** A subagent is another Agent that handles one focused part of a larger task.

            A main Agent can ask a specialist to do the work and then use the specialist's result.

            **Why it helps:**

            Each Agent has a smaller prompt and a clearer responsibility.

            **Today’s connection:** a future system might use one specialist for order lookup and another for shipping questions.

            ### Guardrails: set safe boundaries 🛡️

            **What it is:** Guardrails are checks around an Agent's inputs, outputs, and tool calls.

            They can reject unsafe requests, stop unsupported claims, or make sure a tool receives valid arguments.

            **Why it helps:**

            The Agent has clear limits instead of relying only on a prompt to do the right thing.

            **Today’s connection:** our instruction says to use service-returned order IDs and not invent details.

            A guardrail could enforce those rules automatically.
            """
        ),
    ]


def build_exercise_notebook() -> NotebookNode:
    notebook = finalize(workshop_cells(solution=False))
    add_workshop_illustrations(notebook)
    return notebook


def build_solution_notebook(include_screenshots: bool = False) -> NotebookNode:
    notebook = finalize(workshop_cells(solution=True))
    add_workshop_illustrations(notebook)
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
