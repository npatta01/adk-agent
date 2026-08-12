# Simplified ADK Workshop Notebooks Design

**Date:** 2026-08-11

**Repository:** `npatta01/adk-agent`

**Status:** Approved design; implementation pending written-spec review

## Objective

Simplify the canonical workshop materials into a clear, numbered learning path. The notebooks should teach visible ADK concepts without exposing participants to environment discovery, Phoenix instrumentation, runner/session plumbing, or MCP lifecycle code unless that code is itself the lesson.

The canonical `adk-agent` repository is refactored first. Publishing a clean copy to `absurdwall/search-agent-study-group` is a separate, later task.

## Audience and teaching principles

Participants may be intimidated by large setup cells and framework-specific helper abstractions. The materials therefore follow these rules:

- Each notebook begins with one calm setup/import cell.
- Agent definitions, instructions, tool selection, Skills, and subagent wiring remain visible.
- Operational code is hidden behind a small `workshop` package.
- Hidden teaching-relevant code can be rendered with Rich from its real source; snippets are not duplicated manually.
- Every notebook runs independently from a fresh kernel.
- Notebooks are committed with useful execution output so they remain readable when services are unavailable.
- Raw ADK event lists, telemetry internals, secrets, and oversized object representations are never committed as outputs.
- Use short, plain-language instructions and define unfamiliar terms before using them.
- Use a small, consistent set of helpful emojis as navigation cues (for example, `🎯` goal, `🧰` setup, `▶️` run, `🔎` inspect, and `✅` checkpoint), not as decoration on every line.
- Frame errors as recoverable next steps and never blame the participant.
- End each meaningful section with a soft acknowledgment of progress, such as “✅ Nice work—you just gave an agent its first tool.”
- Keep celebrations brief and sincere so they support confidence without interrupting the technical story.

## Repository organization

```text
adk-agent/
├── notebooks/
│   ├── 01_adk_fundamentals.ipynb
│   ├── 02_order_agent_local_tools.ipynb
│   ├── 03_order_agent_optimizations.ipynb
│   └── 04_agent_design_architectures.ipynb
├── workshop/
│   ├── __init__.py
│   ├── environment.py
│   ├── runtime.py
│   ├── tools.py
│   ├── mcp.py
│   └── display.py
├── skills/
│   ├── order-support/SKILL.md
│   └── store-information/SKILL.md
└── future/
    └── product/
```

Only the four numbered notebooks are active workshop material. Superseded notebooks are deleted after useful content is transferred; Git history is the archive. Unfinished Product curriculum moves to `future/product/` and is excluded from the active workshop documentation.

The old Langfuse-based ADK fundamentals notebook is superseded by the Phoenix-instrumented version and is not retained as active material. Phoenix remains the tracing standard but is not included in notebook filenames.

## Notebook curriculum

### 1. ADK fundamentals

`01_adk_fundamentals.ipynb` introduces the agent loop from first principles:

- LLM, prompt, tools, loop, and session/context;
- a small, visible ADK agent definition;
- one simple tool interaction;
- a Phoenix trace walkthrough.

The existing Phoenix lesson sequence is preserved while its setup is reduced to the shared workshop interface.

### 2. Order agent with local tools

`02_order_agent_local_tools.ipynb` establishes the understandable baseline:

- import the local `list_orders` and `get_order` Python functions;
- display their implementation with Rich when useful;
- define a short Order agent instruction visibly;
- build the agent with local function tools only;
- run the common Order request;
- inspect and capture the baseline Phoenix trace.

This notebook does not introduce MCP.

### 3. Order agent optimizations

`03_order_agent_optimizations.ipynb` compares four implementations of the same task:

1. local Python tools recap;
2. direct Order tools from MCP;
3. one MCP Code execution tool;
4. MCP tools guided by the Order Skill.

All implementations use the exact same customer request:

> Find my most recent order from July 1 through July 31, 2026. Tell me its status, total, and every item's name and quantity.

They also share the same short base system instruction:

> Help customers answer order questions using the available tools. Use only returned information, and clearly say when information is missing.

Architecture-specific mechanics belong in tool descriptions, the MCP Code interface, or the Skill rather than in large system instructions. The notebook concludes with a comparison of model calls, tool calls, tokens, latency, and intermediate data entering agent context. Values come from captured runs or traces rather than unsupported hard-coded claims.

### 4. Agent design architectures

`04_agent_design_architectures.ipynb` teaches a general architecture choice through one ecommerce Order + Store request:

- **Skills implementation:** one ecommerce agent loads the Order and Store Skills on demand.
- **Subagent implementation:** one parent ecommerce agent delegates bounded work to Order and Store specialist agents and combines their returned results.

The same request is used for both implementations. The notebook compares context ownership, model boundaries, tool exposure, calls, tokens, latency, and trace shape. It ends with practical guidance about choosing Skills versus subagents rather than declaring one universally superior.

## Shared workshop package

The package is a deep module with a small notebook-facing interface. It hides operational complexity but does not construct agents, own teaching prompts, or decide workshop architecture.

### `environment.py`

- Load the first available `.env` without overriding variables already present in the kernel.
- Search in deterministic order:
  1. current Jupyter working directory and its ancestors;
  2. notebook directory;
  3. repository root and its ancestors;
  4. `~/search-agent-study-group/.env` for compatibility;
  5. `/etc/skel/.env` for the hosted work environment.
- Return the selected path for diagnostics.
- If required settings remain absent, raise one friendly error listing checked paths but no credential values.

### `runtime.py`

- Configure Phoenix instrumentation once per kernel.
- Create the necessary ADK runner and session internally.
- Run one agent turn and display concise tool progress plus the final answer.
- Return structured run/trace metadata suitable for comparison tables.
- Flush telemetry and provide a trace link when available.
- Print one calm setup status line, for example:

  ```text
  ✅ Workshop ready · Gemini configured · Phoenix tracing enabled
  ```

### `tools.py`

- Provide local `list_orders`, `get_order`, and `get_store_hours` teaching tools.
- Hide HTTP or data-access plumbing while retaining clear docstrings and signatures.
- Do not contain agent constructors or system instructions.

### `mcp.py`

- Provide `order_tools_from_mcp()` for the filtered direct Order toolset.
- Provide `order_code_from_mcp()` for the bounded MCP Code tool.
- Own MCP connection and cleanup details.
- Do not contain agent constructors, Skills, system instructions, or Product compatibility behavior.

### `display.py`

- Render actual Python function source with Rich and syntax highlighting.
- Render `SKILL.md` content clearly without malformed frontmatter output.
- Render trace comparison tables and trace links.
- Avoid widgets and custom collapse controls.

### Notebook-facing interface

The package root re-exports only the small set needed by notebooks. A representative setup cell is:

```python
from google.adk.agents import Agent
from google.adk.tools.skill_toolset import SkillToolset

from workshop import (
    MODEL,
    get_order,
    get_store_hours,
    list_orders,
    order_code_from_mcp,
    order_tools_from_mcp,
    run_agent,
    setup_workshop,
    show_skill,
    show_source,
)

workshop = setup_workshop("orders-demo")
```

The exact exports may be reduced during implementation, but they must not expand to include agent constructors, scenario prompts, or deferred Product compatibility helpers.

## Outputs and offline fallback

All active notebooks are committed after successful execution. Retained outputs include:

- final agent answers;
- concise tool-call progress;
- Phoenix trace links;
- trace comparison tables;
- embedded annotated Phoenix screenshots.

The Order optimization notebook includes fallback screenshots for local tools, direct MCP, MCP Code, and MCP + Skill. The architecture notebook includes fallback screenshots for the Skills and subagent implementations. Screenshots contain two or three short annotations focused on model calls, tool calls, and context/token behavior.

Images are embedded as notebook attachments or otherwise bundled so the offline notebook remains complete. They supplement live traces; they do not replace live execution.

## Dependencies and runtime assumptions

- The supported workshop runtime is Python `>=3.12,<3.13`.
- The repository environment is assumed to be installed before opening a notebook.
- No `%pip install` cells appear in active notebooks.
- The existing repository dependency manifest remains the installation source; the refactor does not introduce notebook-specific dependency files.
- Rich is used for source rendering.

## Failure behavior

- Missing environment settings produce one actionable message with checked locations.
- An unavailable MCP endpoint produces a concise explanation and points participants to the embedded trace screenshots.
- Phoenix export failure does not obscure a successful agent answer; it reports that the live trace is unavailable and leaves the offline walkthrough usable.
- MCP toolsets are closed safely so reruns and kernel restarts do not leave stale sessions.
- Tool or model failures appear as short participant-facing errors; raw event objects are not dumped.

## Verification

Implementation is complete only after all of the following pass:

1. Run each active notebook independently from a fresh kernel on Python 3.12.
2. Run all four notebooks in numeric order.
3. Verify the environment loader against notebook-local, repository, and `/etc/skel/.env` fixtures.
4. Verify each live agent run and its Phoenix trace link.
5. Verify the same Order request and base instruction are used in all four Order optimization paths.
6. Verify committed notebook outputs contain no secrets, credential values, raw telemetry internals, or giant ADK `Event(...)` representations.
7. Verify embedded screenshots render without external services.
8. Verify MCP cleanup supports rerunning notebook cells.
9. Verify Product materials under `future/product/` are excluded from the active workshop index.
10. Verify superseded notebooks have been removed only after their useful content is represented in the four active notebooks.

## Deferred work

- Refactor and teach the Product curriculum.
- Publish the simplified canonical notebooks into the dated `absurdwall/search-agent-study-group` materials.
- Revisit Product Skills and Product subagents after that topic has been taught.

These are explicitly outside this refactor and must not add compatibility code to the active workshop package.
