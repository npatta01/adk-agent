# Orders Agent and Phoenix Workshop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a paired beginner exercise/solution notebook lesson that creates a Google ADK orders agent and teaches learners to inspect model calls, tool calls, and token usage in Arize Phoenix.

**Architecture:** A file-backed `orders_agent_tools.py` module is the single REST boundary and exposes two small, model-visible functions. A deterministic `nbformat` builder produces structurally matched exercise and solution notebooks, while the solution can be executed privately and enriched with portable, annotated Phoenix screenshots after live verification.

**Tech Stack:** Python 3.13, Google ADK 2.5.0, Gemini 3.1 Flash-Lite, Arize Phoenix/OpenTelemetry, OpenInference Google GenAI and Google ADK instrumentors, HTTPX, Rich, python-dotenv, nbformat, pytest, JupyterLab 4.4.

## Global Constraints

- Follow `docs/superpowers/specs/2026-07-26-orders-agent-workshop-design.md` exactly.
- Do not modify or redeploy `services/walmart-demo-api`.
- Use `https://walmart-demo-api-k2yx3oubha-ue.a.run.app` and explicit inclusive dates `2026-07-01` through `2026-07-31`.
- Read `GOOGLE_API_KEY`, `PHOENIX_API_KEY`, and `PHOENIX_COLLECTOR_ENDPOINT` from `.env`; never print, persist, or commit their values.
- Ask the learner for a non-empty name and use it directly as `PHOENIX_PROJECT_NAME`; permit `WORKSHOP_PROJECT_NAME` only for unattended verification.
- Do not add a `%pip install` cell. JupyterHub preinstalls the pinned workshop requirements.
- Keep setup code in one code cell with `metadata.jupyter.source_hidden = true`.
- Keep the exercise notebook output-free. Save only successful, secret-scanned outputs in the solution.
- Present expected model/tool paths as hypotheses and actual Phoenix observations as evidence.
- Implement no MCP, Agent Skill, or subagent runtime behavior; mention them only in the closing bridge.
- Use actual Phoenix UI captures for solution evidence. Do not fabricate trace screenshots.
- Make no public publishing, deployment, sharing, or messaging changes.

## File Structure

- `notebooks/orders_agent_tools.py`: synchronous, validated REST tools imported by both notebooks.
- `notebooks/requirements-orders-workshop.txt`: exact JupyterHub dependency set.
- `scripts/build_orders_agent_notebooks.py`: shared cell definitions, exercise/solution builders, screenshot attachment support, and deterministic writer.
- `notebooks/04_orders_agent_exercise_phoenix.ipynb`: learner-editable notebook with cleared outputs.
- `notebooks/04_orders_agent_solution_phoenix.ipynb`: completed notebook with verified outputs and evidence.
- `notebooks/assets/orders-workshop/`: three actual annotated Phoenix PNGs.
- `tests/test_orders_agent_tools.py`: offline REST client behavior.
- `tests/test_orders_agent_notebooks.py`: notebook structure, pedagogy, safety, and attachment contracts.
- `README.md`: learner/instructor entrypoint and prerequisites.

---

### Task 1: Tested Orders REST Function Tools

**Files:**
- Create: `tests/test_orders_agent_tools.py`
- Create: `notebooks/orders_agent_tools.py`

**Interfaces:**
- Consumes: public REST endpoints `/health`, `/v1/orders`, and `/v1/orders/{order_id}`.
- Produces: `OrderAPIError`, `healthcheck() -> None`, `list_orders(start_date: str, end_date: str) -> list[dict[str, Any]]`, and `get_order(order_id: str) -> dict[str, Any]`.

- [ ] **Step 1: Write the failing REST tool tests**

Create focused HTTPX-mocked tests with these exact cases:

```python
def test_list_orders_sends_inclusive_dates(monkeypatch):
    seen = {}

    def fake_get(path, *, params=None):
        seen.update(path=path, params=params)
        return [{"order_id": "WM-DEMO-1004", "status": "processing"}]

    monkeypatch.setattr(module, "_get_json", fake_get)
    result = module.list_orders("2026-07-01", "2026-07-31")

    assert seen == {
        "path": "/v1/orders",
        "params": {"start_date": "2026-07-01", "end_date": "2026-07-31"},
    }
    assert result[0]["order_id"] == "WM-DEMO-1004"


def test_get_order_uses_valid_demo_id(monkeypatch):
    monkeypatch.setattr(
        module,
        "_get_json",
        lambda path, *, params=None: {"order_id": path.rsplit("/", 1)[-1]},
    )
    assert module.get_order("WM-DEMO-1004") == {"order_id": "WM-DEMO-1004"}
```

Also assert these exact cases:

- `""`, `"2026/07/01"`, and `"July 1, 2026"` each raise `ValueError("dates must use YYYY-MM-DD format")` before `_get_json` is called.
- `list_orders("2026-07-31", "2026-07-01")` raises `ValueError("start_date must not be after end_date")`.
- `""`, `"1004"`, `"WM-DEMO-4"`, and `"WM-DEMO-ABCD"` each raise `ValueError("order_id must match WM-DEMO-####")`.
- An object returned for `/v1/orders` raises `OrderAPIError("The orders service returned invalid order summaries.")`.
- A list returned for `/v1/orders/WM-DEMO-1004` raises `OrderAPIError("The orders service returned invalid order details.")`.
- A patched `httpx.Client` that raises `httpx.TimeoutException` yields only `The orders service timed out; retry the cell once.`.
- A patched HTTP 500 response whose body contains `do-not-expose` yields `The orders service returned HTTP 500.` and the exception text does not contain `do-not-expose`.
- A health response other than `{"status": "ok"}` raises `OrderAPIError("The orders service health check did not return status=ok.")`.

- [ ] **Step 2: Run the tool tests and verify RED**

Run:

```bash
pytest -q tests/test_orders_agent_tools.py
```

Expected: collection or import failure because `notebooks/orders_agent_tools.py` does not exist.

- [ ] **Step 3: Implement the REST module**

Use this public shape and validation behavior:

```python
from __future__ import annotations

import re
from datetime import date
from typing import Any

import httpx

ORDER_API_BASE_URL = "https://walmart-demo-api-k2yx3oubha-ue.a.run.app"
REQUEST_TIMEOUT_SECONDS = 30.0
ORDER_ID_PATTERN = re.compile(r"WM-DEMO-[0-9]{4}")


class OrderAPIError(RuntimeError):
    """A concise, learner-safe failure from the teaching orders API."""


def _get_json(path: str, *, params: dict[str, str] | None = None) -> Any:
    try:
        with httpx.Client(
            base_url=ORDER_API_BASE_URL,
            timeout=REQUEST_TIMEOUT_SECONDS,
        ) as client:
            response = client.get(path, params=params)
            response.raise_for_status()
            return response.json()
    except httpx.TimeoutException as exc:
        raise OrderAPIError("The orders service timed out; retry the cell once.") from exc
    except httpx.HTTPStatusError as exc:
        raise OrderAPIError(
            f"The orders service returned HTTP {exc.response.status_code}."
        ) from exc
    except (httpx.HTTPError, ValueError) as exc:
        raise OrderAPIError("The orders service returned an invalid response.") from exc


def healthcheck() -> None:
    payload = _get_json("/health")
    if payload != {"status": "ok"}:
        raise OrderAPIError("The orders service health check did not return status=ok.")


def list_orders(start_date: str, end_date: str) -> list[dict[str, Any]]:
    """List order summaries for an inclusive YYYY-MM-DD date range."""
    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except ValueError as exc:
        raise ValueError("dates must use YYYY-MM-DD format") from exc
    if start > end:
        raise ValueError("start_date must not be after end_date")
    payload = _get_json(
        "/v1/orders",
        params={"start_date": start.isoformat(), "end_date": end.isoformat()},
    )
    if not isinstance(payload, list) or not all(isinstance(row, dict) for row in payload):
        raise OrderAPIError("The orders service returned invalid order summaries.")
    return payload


def get_order(order_id: str) -> dict[str, Any]:
    """Retrieve full details for one demo order ID."""
    if ORDER_ID_PATTERN.fullmatch(order_id) is None:
        raise ValueError("order_id must match WM-DEMO-####")
    payload = _get_json(f"/v1/orders/{order_id}")
    if not isinstance(payload, dict):
        raise OrderAPIError("The orders service returned invalid order details.")
    return payload
```

- [ ] **Step 4: Run the focused tests and verify GREEN**

Run:

```bash
pytest -q tests/test_orders_agent_tools.py
```

Expected: all tool tests pass without network access.

- [ ] **Step 5: Commit the tested tool boundary**

```bash
git add notebooks/orders_agent_tools.py tests/test_orders_agent_tools.py
git commit -m "feat: add orders agent function tools"
```

---

### Task 2: Paired Exercise and Solution Notebook Generator

**Files:**
- Create: `tests/test_orders_agent_notebooks.py`
- Create: `scripts/build_orders_agent_notebooks.py`
- Create: `notebooks/04_orders_agent_exercise_phoenix.ipynb`
- Create: `notebooks/04_orders_agent_solution_phoenix.ipynb`

**Interfaces:**
- Consumes: `healthcheck`, `list_orders`, and `get_order` from Task 1.
- Produces: `build_exercise_notebook() -> NotebookNode`, `build_solution_notebook(include_screenshots: bool = False) -> NotebookNode`, `embed_solution_screenshots(notebook: NotebookNode) -> NotebookNode`, `preserve_successful_outputs(existing: NotebookNode, rebuilt: NotebookNode) -> NotebookNode`, and `write_notebooks(include_screenshots: bool = False) -> None`.

- [ ] **Step 1: Write failing notebook contract tests**

Test exact file paths and these contracts:

```python
def test_notebooks_are_valid_and_deterministic():
    builder = load_builder()
    for built in (
        builder.build_exercise_notebook(),
        builder.build_solution_notebook(include_screenshots=False),
    ):
        nbformat.validate(built)
    assert nbformat.writes(builder.build_exercise_notebook()) == nbformat.writes(
        builder.build_exercise_notebook()
    )


def test_setup_is_one_hidden_code_cell_without_install_commands():
    for notebook in notebooks():
        setup = next(cell for cell in notebook.cells if cell.metadata.get("name") == "workshop-setup")
        assert setup.metadata["jupyter"]["source_hidden"] is True
        assert "%pip install" not in setup.source
        assert "load_dotenv" in setup.source
        assert "WORKSHOP_PROJECT_NAME" in setup.source
        assert "input(" in setup.source
        assert "GoogleGenAIInstrumentor" in setup.source
        assert "GoogleADKInstrumentor" in setup.source
        assert "force_flush" in setup.source
```

Add tests asserting:

- stable section order `Goal`, `Setup`, `Worked Example`, `Build`, `Run 1`, `Run 2`, `Trace Scorecard`, `Next Week`;
- every code cell has a unique, non-empty `metadata.name` used for safe output preservation;
- every code cell has immediately preceding explanatory Markdown;
- `get_weather`, `Agent`, `InMemoryRunner`, and `01-weather-demo` appear in both notebooks;
- Rich renders file-backed `list_orders` and `get_order` source;
- the exercise contains exactly two `# YOUR TURN:` markers and no saved outputs;
- the solution contains no learner-edit markers and exactly `tools=[list_orders, get_order]`;
- solution instruction contains every grounding rule from the design;
- prompts, session IDs, and trace names are exact and distinct;
- checkpoint questions cover project name, tool schema, tool choice, Agent fields, call counts, token totals, date arguments, ID handoff, and final comparison;
- scorecard counting rules name `execute_tool`, `call_llm`, `llm.token_count.total`, and `AsyncGenerateContent`;
- all code cells compile with `ast.PyCF_ALLOW_TOP_LEVEL_AWAIT`;
- no code cell writes `.env` or installs packages;
- no literal credential value or key-shaped string is present.

- [ ] **Step 2: Run the notebook tests and verify RED**

Run:

```bash
pytest -q tests/test_orders_agent_notebooks.py
```

Expected: failure because the builder and notebooks do not exist.

- [ ] **Step 3: Implement deterministic shared notebook primitives**

The builder must use these helpers:

```python
ROOT = Path(__file__).resolve().parents[1]
EXERCISE_OUTPUT = ROOT / "notebooks" / "04_orders_agent_exercise_phoenix.ipynb"
SOLUTION_OUTPUT = ROOT / "notebooks" / "04_orders_agent_solution_phoenix.ipynb"
ASSET_DIR = ROOT / "notebooks" / "assets" / "orders-workshop"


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
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.13"},
        },
    )
```

Use one shared cell factory so the two notebooks differ only where the specification requires.

`write_notebooks()` must always rewrite the exercise from its cleared canonical build. When a solution already exists, call `preserve_successful_outputs()` before writing: copy `execution_count` and `outputs` only between code cells with identical `metadata.name` and identical source, and reject any existing error output. This lets final regeneration update deterministic source and screenshot attachments without erasing verified solution evidence.

Add a test that executes this preservation helper with one successful output and one changed-source cell; only the identical-source cell keeps its output.

- [ ] **Step 4: Implement the collapsed setup and trace runner**

The hidden setup cell must:

```python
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
```

It must find `notebooks/orders_agent_tools.py`, import the three public functions, call `healthcheck()`, register Phoenix once per kernel, and define:

```python
async def run_traced_turn(*, trace_name, runner, prompt, session_id):
    with workshop_tracer.start_as_current_span(trace_name):
        result = await runner.run_debug(
            prompt,
            session_id=session_id,
            verbose=True,
        )
    if not tracer_provider.force_flush():
        raise RuntimeError("Phoenix telemetry did not flush before the timeout.")
    return result
```

Print only the model, project name, API readiness, and tracing readiness.

- [ ] **Step 5: Implement the complete fake-weather example**

Use deterministic Seattle data and this agent shape:

```python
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
```

Run `Do I need an umbrella in Seattle today?` with trace `01-weather-demo` and session `weather-demo-session`.

- [ ] **Step 6: Implement Rich tool inspection and the guided build**

Render only `inspect.getsource(list_orders)` and `inspect.getsource(get_order)`:

```python
from IPython.display import display
from rich.syntax import Syntax

for function in (list_orders, get_order):
    display(Syntax(inspect.getsource(function), "python", theme="monokai", line_numbers=True))
```

The exercise Agent cell must visibly contain exactly two learner edits:

```python
orders_agent = Agent(
    name="orders_agent",
    model=GOOGLE_MODEL,
    instruction="""# YOUR TURN: write the grounding instruction described above.""",
    tools=[
        # YOUR TURN: register the two provided order functions.
    ],
)
```

The following validation cell must reject the instructional marker or an incorrect tool-name set before constructing the runner. The solution replaces those edits with the complete grounding instruction and `tools=[list_orders, get_order]`.

Use this validation and runner construction:

```python
if "# YOUR TURN:" in str(orders_agent.instruction):
    raise ValueError("Complete the orders agent instruction before continuing.")

registered_tools = {tool.__name__ for tool in orders_agent.tools}
expected_tools = {"list_orders", "get_order"}
if registered_tools != expected_tools:
    raise ValueError("Register both list_orders and get_order before continuing.")

orders_runner = InMemoryRunner(agent=orders_agent, app_name="orders_agent_workshop")
print("Orders agent ready.")
```

- [ ] **Step 7: Implement both order runs and scorecards**

Use these exact constants:

```python
LIST_PROMPT = (
    "List my orders from July 1 through July 31, 2026. "
    "Show each order's ID, date, status, and total."
)
DETAIL_PROMPT = (
    "Find my most recent order from July 1 through July 31, 2026. "
    "Tell me its status, total, and every item's name and quantity."
)
```

Run them with:

```python
await run_traced_turn(
    trace_name="02-orders-list",
    runner=orders_runner,
    prompt=LIST_PROMPT,
    session_id="orders-list-session",
)

await run_traced_turn(
    trace_name="03-orders-latest-details",
    runner=orders_runner,
    prompt=DETAIL_PROMPT,
    session_id="orders-details-session",
)
```

Place these approved checkpoints immediately after their conceptual steps:

1. setup: `Which Phoenix project are your traces entering?`
2. weather tool: `Which parts of get_weather become visible in the model's tool contract?`
3. weather run: `How many execute_tool spans, call_llm spans, and total tokens appear?`
4. order tools: `Which tool discovers order IDs, and which tool is required for item details?`
5. Agent build: `Which field explains when to use a capability, and which field makes it available?`
6. list run: ask for actual tool/model counts, date arguments, and total tokens.
7. detail run: ask for actual tool/model counts, transferred order ID, and total tokens.
8. comparison: `Which run used more tokens, and what extra model round or tool result explains the difference?`

Place the five-column scorecard after the runs. The solution answer identifies `WM-DEMO-1004` and marks token totals as example-run values.

End both notebooks with this conceptual bridge and no runnable MCP, Skill, or subagent code:

| Pressure in today's design | Next pattern |
| --- | --- |
| Hand-registering many tools and keeping all procedures in context | Skills package procedures and load context when relevant |
| Every client hand-writing REST wrappers | MCP provides a standard, discoverable remote-tool boundary |
| One agent accumulating every responsibility | Subagents isolate specialist context and work |

- [ ] **Step 8: Generate the notebooks and verify GREEN offline**

Run:

```bash
python scripts/build_orders_agent_notebooks.py --without-screenshots
pytest -q tests/test_orders_agent_tools.py tests/test_orders_agent_notebooks.py
```

Expected: both notebooks exist, validate, compile, meet the paired structure, and pass safety scans without requiring credentials.

- [ ] **Step 9: Commit the paired offline notebooks**

```bash
git add scripts/build_orders_agent_notebooks.py tests/test_orders_agent_notebooks.py notebooks/04_orders_agent_exercise_phoenix.ipynb notebooks/04_orders_agent_solution_phoenix.ipynb
git commit -m "feat: add orders agent workshop notebooks"
```

---

### Task 3: Reproducible JupyterHub Requirements and Documentation

**Files:**
- Create: `notebooks/requirements-orders-workshop.txt`
- Modify: `README.md`
- Modify: `tests/test_orders_agent_notebooks.py`

**Interfaces:**
- Consumes: final notebook paths and the approved 45-minute flow.
- Produces: exact preinstall requirements and a concise repository entrypoint.

- [ ] **Step 1: Add failing documentation assertions**

Require the README to name both notebooks, explain exercise versus solution, state that JupyterHub copies `.env` and preinstalls dependencies, mention manual Phoenix project-name entry, and describe the weather → one-tool → multi-tool progression.

Require the dependency file to equal:

```text
google-adk==2.5.0
arize-phoenix-otel==0.16.1
openinference-instrumentation-google-adk==0.1.17
openinference-instrumentation-google-genai==1.2.0
google-genai==2.12.1
httpx==0.28.1
rich==14.2.0
python-dotenv==1.1.0
nbformat==5.10.4
```

- [ ] **Step 2: Run the documentation tests and verify RED**

```bash
pytest -q tests/test_orders_agent_notebooks.py -k "readme or requirements"
```

Expected: failure because the requirements file and README section do not exist.

- [ ] **Step 3: Add the requirements file and README section**

Document:

- `04_orders_agent_exercise_phoenix.ipynb` as the learner copy;
- `04_orders_agent_solution_phoenix.ipynb` as the available answer key;
- the 45-minute notebook allocation;
- the preinstalled dependency file;
- `.env` key names without values;
- the learner-entered Phoenix project name;
- the synthetic-data tracing notice; and
- the closing Skills/MCP/subagent preview.

- [ ] **Step 4: Run the documentation tests and verify GREEN**

```bash
pytest -q tests/test_orders_agent_notebooks.py -k "readme or requirements"
```

Expected: the requirements and README assertions pass.

- [ ] **Step 5: Commit documentation**

```bash
git add README.md notebooks/requirements-orders-workshop.txt tests/test_orders_agent_notebooks.py
git commit -m "docs: add orders workshop instructions"
```

---

### Task 4: Live Execution and Actual Phoenix Evidence

**Files:**
- Create: `notebooks/assets/orders-workshop/weather-trace.png`
- Create: `notebooks/assets/orders-workshop/orders-list-trace.png`
- Create: `notebooks/assets/orders-workshop/orders-details-trace.png`
- Modify: `scripts/build_orders_agent_notebooks.py`
- Modify: `notebooks/04_orders_agent_solution_phoenix.ipynb`
- Modify: `tests/test_orders_agent_notebooks.py`

**Interfaces:**
- Consumes: the complete solution notebook, process-only credentials from `/home/npatta01/data/presentation/adk_agent/.env`, and Phoenix project name `orders-workshop-verification`.
- Produces: a successfully executed solution, three verified traces, and three embedded actual screenshots with accessible annotations.

- [ ] **Step 1: Execute a temporary solution copy with process-only configuration**

Use a temporary directory and never copy `.env` into the worktree:

```bash
set -a
source /home/npatta01/data/presentation/adk_agent/.env
set +a
export WORKSHOP_PROJECT_NAME=orders-workshop-verification
jupyter nbconvert \
  --to notebook \
  --execute notebooks/04_orders_agent_solution_phoenix.ipynb \
  --output 04_orders_agent_solution_phoenix.executed.ipynb \
  --output-dir /tmp \
  --ExecutePreprocessor.timeout=300
```

Expected: exit code 0, no error output, successful health check, three agent answers, and three flush confirmations.

- [ ] **Step 2: Verify the live trajectories in Phoenix**

Use HTTPX against Phoenix's authenticated project-traces REST endpoint with the same process-only environment:

```python
import os
from urllib.parse import quote

import httpx

project = "orders-workshop-verification"
base_url = os.environ["PHOENIX_COLLECTOR_ENDPOINT"].rstrip("/")
response = httpx.get(
    f"{base_url}/v1/projects/{quote(project, safe='')}/traces",
    params={"include_spans": "true", "limit": 20, "order": "desc"},
    headers={"Authorization": f"Bearer {os.environ['PHOENIX_API_KEY']}"},
    timeout=30,
)
response.raise_for_status()
traces = response.json()["data"]
```

Confirm fresh traces named:

- `01-weather-demo`: one `execute_tool`, two `call_llm` spans;
- `02-orders-list`: one `execute_tool`, two `call_llm` spans; and
- `03-orders-latest-details`: `list_orders` then `get_order`, normally three `call_llm` spans, with `WM-DEMO-1004` passed to `get_order`.

Record prompt, completion, and total token attributes from `call_llm` spans for the solution scorecard. If a trajectory differs, inspect the evidence, tighten only the Agent instruction or prompt, rerun in a fresh session, and update the structural test to match the approved behavior.

- [ ] **Step 3: Capture the three actual Phoenix views**

Capture each verified trace at readable resolution with:

- the trace tree visible;
- the relevant `execute_tool` or `call_llm` span selected;
- token fields visible;
- tool arguments visible for the date or ID handoff; and
- no unrelated traces, credentials, browser chrome containing identity, or non-synthetic data.

- [ ] **Step 4: Add numbered annotations and verify the images**

Add color-independent numbered callouts:

- weather: model-call count, `get_weather`, and token field;
- order list: date arguments, single tool execution, and token field;
- order details: list → `WM-DEMO-1004` → detail flow, extra model round, and token field.

Inspect every annotated image at original resolution. Reject any edit that changes Phoenix text, clips the trace tree, obscures values, or makes callouts depend on color alone.

- [ ] **Step 5: Embed evidence while preserving successful outputs**

First read `/tmp/04_orders_agent_solution_phoenix.executed.ipynb`, reject any error output, and scan its serialized JSON for JWT-shaped values, Google-key shapes, and the in-memory Phoenix API-key value before it can enter the repository. Then pass that executed notebook to `embed_solution_screenshots()` and write the result to `notebooks/04_orders_agent_solution_phoenix.ipynb`.

Implement `embed_solution_screenshots()` using base64 notebook attachments. It must insert one evidence cell immediately after each run, preserve executed outputs, and use descriptive alt text and captions. Update the solution scorecard with the observed example-run token totals.

Use this persistence shape:

```python
executed = nbformat.read(
    "/tmp/04_orders_agent_solution_phoenix.executed.ipynb",
    as_version=4,
)
errors = [
    output
    for cell in executed.cells
    if cell.cell_type == "code"
    for output in cell.outputs
    if output.output_type == "error"
]
if errors:
    raise RuntimeError("Refusing to save a solution notebook with execution errors.")

solution = builder.embed_solution_screenshots(executed)
nbformat.write(solution, builder.SOLUTION_OUTPUT)
```

- [ ] **Step 6: Add and pass evidence tests**

Assert all three source PNGs start with the PNG signature, all three attachment names exist in the expected solution cells, decoded attachments match the source files, alt text and captions are non-empty, the solution contains successful outputs, and no output is an error.

Run:

```bash
pytest -q tests/test_orders_agent_notebooks.py
```

- [ ] **Step 7: Commit verified evidence**

```bash
git add notebooks/assets/orders-workshop scripts/build_orders_agent_notebooks.py notebooks/04_orders_agent_solution_phoenix.ipynb tests/test_orders_agent_notebooks.py
git commit -m "docs: add verified Phoenix workshop traces"
```

---

### Task 5: Integrated Verification and Handoff

**Files:**
- Verify: all files changed by Tasks 1–4
- Modify only if a verification failure identifies a concrete defect.

**Interfaces:**
- Consumes: the complete workshop artifact set.
- Produces: a clean, reproducible, secret-free handoff.

- [ ] **Step 1: Run focused and service regression tests**

```bash
pytest -q tests/test_orders_agent_tools.py tests/test_orders_agent_notebooks.py
pytest -q services/walmart-demo-api/test_app.py
```

Expected: all tests pass.

- [ ] **Step 2: Regenerate and check determinism**

Regenerate the notebooks with screenshots enabled, then verify no uncommitted source drift:

```bash
python scripts/build_orders_agent_notebooks.py
git diff --check
pytest -q tests/test_orders_agent_notebooks.py -k deterministic
```

- [ ] **Step 3: Run repository safety scans**

Scan the new helper, builder, notebooks, outputs, images, requirements, README, tests, design, and plan for JWT-shaped strings, Google API-key shapes, literal secret assignments, `.env` contents, and private log material. Confirm the exercise has no outputs and the solution has no errors.

- [ ] **Step 4: Perform a notebook teaching-quality read-through**

Confirm each code cell has immediately preceding explanation, every checkpoint follows the concept it tests, the scorecard uses the documented counting rules, the solution answers remain supportive rather than punitive, the closing bridge stays conceptual, and the complete learner path fits 45 minutes.

- [ ] **Step 5: Review final diff and commit any verification-only corrections**

```bash
git diff --check
git status --short
```

If verification required code or copy corrections, rerun the affected test group and commit only those corrections with a focused message. Otherwise leave the clean, already-committed task history unchanged.
