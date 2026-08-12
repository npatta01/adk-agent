# Workshop Notebook Teaching Polish Design

**Date:** 2026-08-11  
**Status:** Approved direction; awaiting written-spec review  
**Scope:** The four active ADK workshop notebooks and their small shared helpers

## Objective

Make the workshop notebooks easier to read live without hiding the mechanisms being
taught. Incidental repository and tracing plumbing should stay out of teaching cells,
while agent prompts, tools, MCP filtering, Skills, subagents, model answers, and exact
Phoenix traces remain visible.

## Teaching Pattern Across All Four Notebooks

Each notebook will use the same progression:

1. **Setup** — clean imports and one `setup_workshop()` call only.
2. **Scenario** — the user request and system instruction in a separate cell, formatted
   as readable multiline strings.
3. **Mechanism** — display the relevant Python tool, MCP connection, Skill, or subagent
   wiring before running it.
4. **Run** — execute the agent and keep Gemini's final answer visible.
5. **Inspect** — display a clickable link to the exact Phoenix trace for that run.
6. **Checkpoint** — one short, encouraging statement about what the learner completed.

Notebook cells will not contain `repo_root`, `sys.path`, credential loading, Phoenix
registration, or telemetry-query plumbing. JupyterLab is expected to start from the
project root, where the `workshop` package is importable. The README will state this
launch assumption.

## Notebook-Specific Changes

### 01 · ADK Fundamentals

- Display the real `get_store_hours` source before building the agent.
- Separate the Store request and instruction from setup and agent construction.
- Remove the two unrelated shopping-agent screenshots.
- Use the exact live trace link as the trace evidence until correct Store-agent fallback
  screenshots are available.

### 02 · Order Agent with Local Tools

- Keep `list_orders` and `get_order` source visible.
- Move `ORDER_PROMPT` and `BASE_INSTRUCTION` into a separate scenario cell.
- Format both values over multiple source lines while preserving their exact text.

### 03 · Order Agent Optimizations

- Separate setup from the shared Order request and base instruction.
- Keep the same request and instruction for all four implementations.
- Show the real `McpToolset` construction, including
  `StreamableHTTPConnectionParams`, endpoint, and `tool_filter`.
- Explain that the MCP server advertises a broader ecommerce catalog while the Order
  agent receives only `list_orders` and `get_order`.
- Show the equivalent one-tool MCP Code connection to `execute`.
- Add short line comments to the Skill loading, MCP tool activation, SkillToolset, agent,
  and run steps.

### 04 · Agent Design Architectures

- Separate setup from the shared mixed request.
- Format the mixed request and architecture instructions readably.
- Add concise comments that distinguish Skill loading, shared-context tool activation,
  specialist construction, parent delegation, and result comparison.

## MCP Helper Boundary

The public helper functions will contain the complete teaching-worthy MCP construction
rather than delegating it to a private `_toolset` wrapper. A small amount of repetition is
intentional because `show_source(order_tools_from_mcp)` and
`show_source(order_code_from_mcp)` should reveal the actual ADK code participants need to
understand.

The helper still owns active-connection tracking and cleanup so notebooks do not need
connection lifecycle plumbing.

## Exact Phoenix Links

`run_agent()` will create one explicit OpenTelemetry parent span around each ADK run. The
span name will use the existing human-readable `trace_name`. Its OpenTelemetry trace ID
will be converted to a stable Phoenix redirect URL:

```text
{PHOENIX_UI_URL}/redirects/traces/{trace_id}
```

The helper will render **Open this exact trace in Phoenix** as a clickable notebook link
and return the same URL in `RunResult.trace_url`. The existing plain final Gemini answer
will remain visible. If rich notebook display is unavailable, the helper will fall back to
printing the URL.

If tracing or link rendering fails after the model has answered, the successful answer
must remain available and the notebook should show a gentle project-level trace fallback.

## Validation

Tests will verify:

- no active notebook contains repository-path bootstrap code;
- setup and scenario definitions are in separate cells;
- prompts and instructions preserve their approved text;
- Fundamentals displays `get_store_hours` and contains no unrelated screenshots;
- direct MCP and MCP Code source exposes the real `McpToolset` construction and filters;
- Skill and architecture wiring contains descriptive comments;
- `run_agent()` uses the requested trace name, captures a trace ID, and returns/renders an
  exact Phoenix redirect URL;
- trace-link failure does not discard a successful model answer;
- all four notebooks execute top-to-bottom on Python 3.12;
- committed outputs contain no errors, raw ADK event dumps, temporary paths, or credential
  patterns;
- all four rendered HTML notebook URLs return HTTP 200 through the tailnet-only portal.

The full repository test suite, notebook execution, HTML rendering, secret scan, and PR
update are required before handoff.
