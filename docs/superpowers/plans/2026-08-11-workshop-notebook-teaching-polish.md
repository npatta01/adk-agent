# Workshop Notebook Teaching Polish Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make all four active workshop notebooks easier to teach while exposing the real MCP construction and linking every run directly to its exact Phoenix trace.

**Architecture:** Keep notebooks as generated teaching artifacts. Put reusable execution, telemetry, MCP lifecycle, and display behavior in the small `workshop` package; express the reader-facing cell sequence in `scripts/build_simplified_workshop_notebooks.py`; regenerate and execute the four notebooks from that canonical builder.

**Tech Stack:** Python 3.12, Google ADK 2.6.3, OpenTelemetry/OpenInference, Arize Phoenix OTEL 0.17.0, MCP 1.29.0, nbformat, nbconvert, pytest, Rich, IPython display.

## Global Constraints

- Notebook cells must not contain repository-path bootstrap code, credentials, Phoenix registration, or trace-query plumbing.
- JupyterLab starts from the repository root so `workshop` is importable.
- Setup cells contain imports and `setup_workshop()` only; scenario prompts and instructions live in separate cells.
- Keep Gemini's final answer visible.
- Every run uses its existing human-readable trace name and renders a clickable exact-trace URL.
- Keep the exact shared Order request and base instruction unchanged across comparison paths.
- Use only the first and third supplied Fundamentals screenshots; omit the redundant middle screenshot.
- Use friendly language, restrained emojis, encouraging checkpoints, and no notebook `%pip` cells.
- Preserve unrelated worktree changes and stage only files named in this plan.

---

### Task 1: Exact Phoenix Trace Links

**Files:**
- Modify: `workshop/runtime.py`
- Test: `tests/test_workshop_runtime.py`

**Interfaces:**
- Consumes: `WorkshopRuntime.tracer_provider`, `WorkshopRuntime.phoenix_url`, `run_agent(agent, prompt, *, session_id: str | None = None, trace_name: str | None = None)`
- Produces: `RunResult.trace_url: str`, pointing to `{phoenix_url}/redirects/traces/{32-character-lowercase-trace-id}`

- [ ] **Step 1: Write failing exact-link and fallback tests**

Add a fake tracer/span context and test these behaviors:

```python
def test_run_agent_returns_clickable_exact_trace(monkeypatch):
    result = asyncio.run(
        runtime.run_agent(
            SimpleNamespace(name="order_agent"),
            "Where is my order?",
            session_id="lesson-1",
            trace_name="03-b-order-direct-mcp",
        )
    )
    assert result.trace_url == (
        "https://app.phoenix.arize.com/s/adk-demo-search/"
        "redirects/traces/00000000000000000000000000001234"
    )


def test_trace_display_failure_keeps_successful_answer(monkeypatch):
    monkeypatch.setattr(runtime, "_display_trace_link", lambda url: (_ for _ in ()).throw(RuntimeError("display offline")))
    result = asyncio.run(
        runtime.run_agent(
            SimpleNamespace(name="order_agent"),
            "Where is my order?",
            session_id="lesson-1",
            trace_name="03-b-order-direct-mcp",
        )
    )
    assert result.answer == "Your order is processing."
```

- [ ] **Step 2: Run tests and verify RED**

Run:

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q \
  tests/test_workshop_runtime.py::test_run_agent_returns_clickable_exact_trace \
  tests/test_workshop_runtime.py::test_trace_display_failure_keeps_successful_answer
```

Expected: FAIL because `trace_url` is still the project URL and no direct-link renderer exists.

- [ ] **Step 3: Wrap each run in one named OpenTelemetry parent span**

Implement the minimal behavior in `run_agent()`:

```python
tracer = runtime.tracer_provider.get_tracer("adk-workshop")
with tracer.start_as_current_span(trace_name or runtime.app_name) as trace_span:
    trace_span.set_attribute("openinference.span.kind", "CHAIN")
    trace_span.set_attribute("session.id", selected_session)
    events = await runner.run_debug(
        prompt,
        session_id=selected_session,
        verbose=False,
    )
    trace_id = format(trace_span.get_span_context().trace_id, "032x")

trace_url = f"{runtime.phoenix_url.rstrip('/')}/redirects/traces/{trace_id}"
```

Render a real link in notebooks and retain a terminal fallback:

```python
def _display_trace_link(url: str) -> None:
    try:
        from IPython.display import Markdown, display
        display(Markdown(f"🔎 [Open this exact trace in Phoenix]({url})"))
    except Exception:
        print(f"🔎 Phoenix trace: {url}")
```

If span creation or trace-link rendering fails, preserve the answer and use `runtime.phoenix_url` as the fallback URL.

- [ ] **Step 4: Run runtime tests and verify GREEN**

Run:

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests/test_workshop_runtime.py
```

Expected: PASS.

- [ ] **Step 5: Commit the runtime boundary**

```bash
git add workshop/runtime.py tests/test_workshop_runtime.py
git commit -m "feat: link workshop runs to exact Phoenix traces"
```

### Task 2: Teaching-Visible MCP Construction

**Files:**
- Modify: `workshop/mcp.py`
- Test: `tests/test_workshop_mcp.py`

**Interfaces:**
- Produces: `order_tools_from_mcp()` with visible direct `McpToolset` construction
- Produces: `order_code_from_mcp()` with visible direct `McpToolset` construction
- Preserves: `close_mcp_tools()` connection tracking and cleanup

- [ ] **Step 1: Write failing source-visibility tests**

```python
def test_order_mcp_helpers_show_complete_teaching_construction():
    direct_source = inspect.getsource(order_tools_from_mcp)
    code_source = inspect.getsource(order_code_from_mcp)

    for source in (direct_source, code_source):
        assert "McpToolset(" in source
        assert "StreamableHTTPConnectionParams(" in source
        assert "tool_filter=" in source
        assert "_toolset(" not in source

    assert '["list_orders", "get_order"]' in direct_source
    assert '["execute"]' in code_source
```

- [ ] **Step 2: Run the MCP test and verify RED**

Run:

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q \
  tests/test_workshop_mcp.py::test_order_mcp_helpers_show_complete_teaching_construction
```

Expected: FAIL because both helpers currently delegate to private `_toolset()`.

- [ ] **Step 3: Put the complete construction in each public helper**

Use intentional repetition:

```python
def order_tools_from_mcp():
    """Connect to only the two Order tools published by the MCP server."""

    from google.adk.tools.mcp_tool import (
        McpToolset,
        StreamableHTTPConnectionParams,
    )

    toolset = McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=MCP_ENDPOINT),
        tool_filter=["list_orders", "get_order"],
    )
    _active_toolsets.append(toolset)
    return toolset
```

Implement the same shape for `order_code_from_mcp()` using `MCP_CODE_ENDPOINT` and `tool_filter=["execute"]`.

- [ ] **Step 4: Run MCP tests and verify GREEN**

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests/test_workshop_mcp.py
```

- [ ] **Step 5: Commit the visible MCP implementation**

```bash
git add workshop/mcp.py tests/test_workshop_mcp.py
git commit -m "refactor: expose teaching MCP construction"
```

### Task 3: Consistent Reader-Facing Notebook Structure

**Files:**
- Modify: `scripts/build_simplified_workshop_notebooks.py`
- Modify: `tests/test_simplified_workshop_notebooks.py`
- Modify: `README.md`
- Create: `notebooks/assets/fundamentals/phoenix-store-agent-loop.png`
- Create: `notebooks/assets/fundamentals/phoenix-store-grounded-answer.png`
- Regenerate: `notebooks/01_adk_fundamentals.ipynb`
- Regenerate: `notebooks/02_order_agent_local_tools.ipynb`
- Regenerate: `notebooks/03_order_agent_optimizations.ipynb`
- Regenerate: `notebooks/04_agent_design_architectures.ipynb`

**Interfaces:**
- Consumes: clean `workshop` imports, exact-link `run_agent()`, visible MCP helper source
- Produces: four generated tutorial notebooks with setup → scenario → mechanism → run → inspect → checkpoint flow

- [ ] **Step 1: Copy and inspect the two selected Fundamentals assets**

Copy:

```bash
cp /home/npatta01/.codex/attachments/b1eed22a-2153-4479-87da-00ea6186e11b/codex-clipboard-ad477464-c091-497d-8aa9-f03179d494e3.png \
  notebooks/assets/fundamentals/phoenix-store-agent-loop.png
cp /home/npatta01/.codex/attachments/3733e5fe-e265-4637-ab75-2fedd506733c/codex-clipboard-f33a5386-4f51-4baf-8c0a-e9a341b1bf69.png \
  notebooks/assets/fundamentals/phoenix-store-grounded-answer.png
```

Verify both display `store_agent`, `get_store_hours`, the Seattle Downtown Saturday request, and trace ID `f791eaedc2b09fd13de62ded65ba918`.

- [ ] **Step 2: Write failing notebook-structure tests**

Add assertions that:

```python
for name in ACTIVE:
    code_sources = [cell.source for cell in read(name).cells if cell.cell_type == "code"]
    assert all("repo_root" not in cell and "sys.path" not in cell for cell in code_sources)

fundamentals = read("01_adk_fundamentals.ipynb")
assert "show_source(get_store_hours)" in source(fundamentals, "code")
assert "shopping_assistant" not in source(fundamentals)

optimized_cells = [cell.source for cell in read("03_order_agent_optimizations.ipynb").cells]
assert not any("setup_workshop" in cell and "ORDER_PROMPT" in cell for cell in optimized_cells)
assert "McpToolset(" in source(read("03_order_agent_optimizations.ipynb"))
```

Also require descriptive comments such as `# Load the reusable procedures`, `# Activate only the tools`, and `# Give the parent focused specialists` in the appropriate notebooks.

- [ ] **Step 3: Run notebook tests and verify RED**

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests/test_simplified_workshop_notebooks.py
```

Expected: FAIL for bootstrap code, combined setup/scenario cells, missing Store tool display, old screenshots, and missing comments.

- [ ] **Step 4: Rewrite the four generated teaching flows**

Apply these exact patterns in the builder:

```python
# Setup cell
from google.adk.agents import Agent
from workshop import MODEL, get_store_hours, run_agent, setup_workshop, show_source

workshop = setup_workshop("adk-fundamentals")
```

```python
# Separate scenario cell
STORE_PROMPT = "When does Seattle Downtown close on Saturday?"
STORE_INSTRUCTION = (
    "Help customers with store-hour questions. "
    "Use the available tool and only report returned information."
)
```

Before agent construction, add `show_source(get_store_hours)`. Use the two new Store screenshots and stop referencing the old shopping screenshots.

For Order text, generate readable source:

```python
ORDER_PROMPT = (
    "Find my most recent order from July 1 through July 31, 2026. "
    "Tell me its status, total, and every item's name and quantity."
)
BASE_INSTRUCTION = (
    "Help customers answer order questions using the available tools. "
    "Use only returned information, and clearly say when information is missing."
)
```

For Notebook 03, add a brief catalog note: the server advertises ecommerce capabilities including Product and Order tools; `tool_filter` exposes only the two Order tools to this agent. Display `show_source(order_tools_from_mcp)` and `show_source(order_code_from_mcp)`.

For Skills and subagents, add short comments before each conceptual step. Keep comments descriptive rather than narrating obvious Python syntax.

- [ ] **Step 5: Document the project-root launch assumption**

Add to `README.md`:

```markdown
Start JupyterLab from the repository root so the small `workshop` helper package is importable. The notebooks intentionally omit path and package-install plumbing.
```

- [ ] **Step 6: Regenerate and verify notebook tests GREEN**

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" scripts/build_simplified_workshop_notebooks.py
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q \
  tests/test_simplified_workshop_notebooks.py
```

- [ ] **Step 7: Commit notebook source and assets**

```bash
git add README.md scripts/build_simplified_workshop_notebooks.py \
  tests/test_simplified_workshop_notebooks.py notebooks/assets/fundamentals \
  notebooks/01_adk_fundamentals.ipynb \
  notebooks/02_order_agent_local_tools.ipynb \
  notebooks/03_order_agent_optimizations.ipynb \
  notebooks/04_agent_design_architectures.ipynb
git commit -m "docs: clarify workshop notebook teaching flow"
```

### Task 4: Execute, Render, Verify, and Update PR

**Files:**
- Modify through execution: `notebooks/01_adk_fundamentals.ipynb`
- Modify through execution: `notebooks/02_order_agent_local_tools.ipynb`
- Modify through execution: `notebooks/03_order_agent_optimizations.ipynb`
- Modify through execution: `notebooks/04_agent_design_architectures.ipynb`
- Derived portal files: `/home/npatta01/codex-rendered/plans/adk-workshop/*.html`

**Interfaces:**
- Produces: committed executed outputs and four private rendered notebook URLs

- [ ] **Step 1: Execute all notebooks with the pinned Python 3.12 kernel**

```bash
set -a
source /home/npatta01/data/presentation/adk_agent/.env
set +a
export PYTHONPATH="$PWD"
PY312="$(cat /tmp/adk-workshop-py312-path)/bin/python"
for notebook in notebooks/0[1-4]_*.ipynb; do
  "$PY312" -m nbconvert --execute --to notebook --inplace \
    --ExecutePreprocessor.timeout=300 \
    --ExecutePreprocessor.kernel_name=python3 "$notebook"
done
```

- [ ] **Step 2: Verify exact trace links and clean outputs**

For every notebook, require non-null execution counts and zero `output_type == "error"`. Require the rendered output to include `/redirects/traces/` for every live run. Scan notebook JSON for `GOOGLE_API_KEY`, `PHOENIX_API_KEY`, bearer tokens, raw ADK events, tracebacks, warnings, and temporary venv paths; fail on any match.

- [ ] **Step 3: Run the full Python 3.12 test suite**

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests
```

Expected: all tests pass.

- [ ] **Step 4: Render and verify the private portal**

```bash
for notebook in notebooks/0[1-4]_*.ipynb; do
  "$PY312" -m nbconvert --to html --HTMLExporter.embed_images=True \
    --output-dir=/home/npatta01/codex-rendered/plans/adk-workshop "$notebook"
done
```

Verify each tailnet URL returns HTTP 200 and `tailscale serve status` says `tailnet only`.

- [ ] **Step 5: Commit executed outputs and push PR #14**

```bash
git add notebooks/01_adk_fundamentals.ipynb \
  notebooks/02_order_agent_local_tools.ipynb \
  notebooks/03_order_agent_optimizations.ipynb \
  notebooks/04_agent_design_architectures.ipynb
git commit -m "docs: refresh executed workshop notebooks"
git push
```

Update PR #14 validation counts and summarize the exact Phoenix links, selected Fundamentals screenshots, Python 3.12 execution, full test result, and portal HTTP checks.
