# Workshop Trace Anatomy Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Teach the complete ADK tool loop in Notebook 01 and reinforce multi-step context growth in Notebook 02 using the supplied Phoenix screenshots and exact visible call metrics.

**Architecture:** Keep the generated notebook builder canonical. Commit sanitized screenshots under notebook assets, reference them from concise reader-facing markdown cells, regenerate and execute the affected notebooks, then refresh the private tailnet HTML views and existing PR.

**Tech Stack:** Python 3.12, Google ADK 2.6.3, Jupyter/nbformat/nbconvert, Rich, Phoenix screenshots, pytest.

## Global Constraints

- Notebook 01 is the detailed first-principles agent-loop lesson.
- Notebook 02 is entirely about ordinary Python Order tools and must not mention MCP in reader-facing text.
- Use the supplied screenshots and only claim counts/token values visible in those screenshots.
- Model call 1 Order prompt/completion split is unavailable and must not be inferred.
- Tool calls have parameters, results, and latency—not LLM prompt/completion tokens.
- Keep Gemini final answers and exact Phoenix trace links visible.
- Do not add runtime Phoenix trace parsing or notebook `%pip` cells.
- Preserve unrelated worktree changes and stage only files named in this plan.

---

### Task 1: Trace-Anatomy Assets and Teaching Flow

**Files:**
- Modify: `scripts/build_simplified_workshop_notebooks.py`
- Modify: `tests/test_simplified_workshop_notebooks.py`
- Create: `notebooks/assets/fundamentals/phoenix-store-tool-definition.png`
- Create: `notebooks/assets/orders/phoenix-order-trace-overview.png`
- Create: `notebooks/assets/orders/phoenix-order-tool-definitions.png`
- Create: `notebooks/assets/orders/phoenix-list-orders-result.png`
- Create: `notebooks/assets/orders/phoenix-order-context-growth.png`
- Create: `notebooks/assets/orders/phoenix-get-order-result.png`
- Create: `notebooks/assets/orders/phoenix-order-final-answer.png`
- Regenerate: `notebooks/01_adk_fundamentals.ipynb`
- Regenerate: `notebooks/02_order_agent_local_tools.ipynb`
- Regenerate: `notebooks/03_order_agent_optimizations.ipynb`
- Regenerate: `notebooks/04_agent_design_architectures.ipynb`

**Interfaces:**
- Consumes: `attached_trace(title, image_path, notes)`, `show_source()`, `_STORE_HOURS` in `workshop.tools`
- Produces: generated notebooks containing the approved screenshots, sequence, counts, and trace-reading prompts

- [ ] **Step 1: Copy the supplied screenshots to stable assets**

Use these exact source-to-target mappings:

```text
/home/npatta01/.codex/attachments/a31b55a2-2422-4d33-96bf-50a06b16583c/codex-clipboard-120dea40-190f-4f42-a0a0-65fa2ce6c7e4.png
  -> notebooks/assets/fundamentals/phoenix-store-tool-definition.png
/home/npatta01/.codex/attachments/1dedd1aa-a3eb-4063-b8a8-ee5a032c6180/codex-clipboard-1d68d53e-4909-4053-b97e-d8dc68840ce1.png
  -> notebooks/assets/orders/phoenix-order-trace-overview.png
/home/npatta01/.codex/attachments/47589dfe-d0c1-4067-99e1-0bd14fdecbe8/codex-clipboard-e238e97d-f48f-410b-a83f-74d0e7fb4acd.png
  -> notebooks/assets/orders/phoenix-order-tool-definitions.png
/home/npatta01/.codex/attachments/a59debd7-932f-4526-86d2-b64e0042eb1c/codex-clipboard-98022c51-b570-45d5-8710-64da38f83ba0.png
  -> notebooks/assets/orders/phoenix-list-orders-result.png
/home/npatta01/.codex/attachments/70f6a3ae-dd39-45bc-9da0-01ed52993cc3/codex-clipboard-46a1ed8b-c5a1-4124-80a3-3f6090e08228.png
  -> notebooks/assets/orders/phoenix-order-context-growth.png
/home/npatta01/.codex/attachments/6bed8cbe-8ec4-4295-ad6f-81933e5b64e7/codex-clipboard-dd9115e8-22a3-4afc-a6c4-072815ee6707.png
  -> notebooks/assets/orders/phoenix-get-order-result.png
/home/npatta01/.codex/attachments/ca681955-6d10-4a45-ab56-fad62d908ffd/codex-clipboard-4b18eb42-8c5b-42eb-a5c3-12f0ae644e83.png
  -> notebooks/assets/orders/phoenix-order-final-answer.png
```

- [ ] **Step 2: Write failing structural tests**

Add assertions that Notebook 01:

```python
assert "_STORE_HOURS" in code
assert "2 LLM calls" in all_text
assert "1 tool call" in all_text
assert "phoenix-store-tool-definition.png" in all_text
assert "appended to the message history" in all_text
assert "If Phoenix is unavailable" not in all_text
```

Add assertions that Notebook 02:

```python
assert "MCP" not in reader_facing_markdown
assert "3 LLM calls" in all_text
assert "2 tool calls" in all_text
for value in ("283", "567", "1,206", "541", "26", "1,081", "125"):
    assert value in all_text
for filename in ORDER_SCREENSHOTS:
    assert filename in all_text
```

Require concise trace-reading prompts in Notebooks 03 and 04 without requiring additional screenshots.

- [ ] **Step 3: Run the structural tests and verify RED**

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests/test_simplified_workshop_notebooks.py
```

Expected: failures for missing assets, missing trace anatomy, and the MCP sentence in Notebook 02.

- [ ] **Step 4: Implement the Notebook 01 flow**

Import `_STORE_HOURS` from `workshop.tools` and render a bounded dictionary cell before `show_source(get_store_hours)`:

```python
from pprint import pprint
from workshop.tools import _STORE_HOURS

pprint(_STORE_HOURS)
```

After the live run, explain and order the evidence:

1. Existing Store call-tree screenshot: model call 1 returns a structured function-call request.
2. New Store tool-definition screenshot: name, description, and JSON input schema are in model context.
3. Existing Store result/final screenshot: the tool result is appended to message history; model call 2 writes the grounded answer.
4. A recap states `2 LLM calls · 1 tool call` and reports only visible token totals.

Remove the Phoenix-unavailable sentence.

- [ ] **Step 5: Implement the Notebook 02 flow**

Change the goal to:

```markdown
Build a useful Order agent with two ordinary Python functions and inspect how a multi-step request moves through the agent loop.
```

After the live run, add the six screenshots in the approved sequence. Add a compact table:

| Step | Boundary | Evidence | Tokens |
|---|---|---|---|
| 1 | LLM call | Chooses `list_orders` | 283 total; split not visible |
| 2 | Tool call | Date range in; summaries out | not applicable |
| 3 | LLM call | Reads summaries; chooses `get_order` | 567 total = 541 prompt + 26 completion |
| 4 | Tool call | Order ID in; full record out | not applicable |
| 5 | LLM call | Reads both results; writes answer | 1,206 total = 1,081 prompt + 125 completion |

Explain that the later model calls include the earlier tool results in message history, so context and prompt-token usage grow.

- [ ] **Step 6: Add short later-notebook prompts**

Notebook 03: ask readers to compare LLM/tool boundaries, tool schemas in context, and total tokens across the four implementations.

Notebook 04: ask readers to compare which Skills or specialist contexts are loaded and the existing total-token comparison.

- [ ] **Step 7: Regenerate and verify GREEN**

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" scripts/build_simplified_workshop_notebooks.py
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests/test_simplified_workshop_notebooks.py
```

- [ ] **Step 8: Commit the teaching flow**

Stage only the builder, structural tests, seven new assets, and four regenerated notebooks. Commit:

```text
docs: teach agent loops through Phoenix traces
```

### Task 2: Execute, Render, Verify, and Update PR

**Files:**
- Modify through execution: `notebooks/01_adk_fundamentals.ipynb`
- Modify through execution: `notebooks/02_order_agent_local_tools.ipynb`
- Modify through execution: `notebooks/03_order_agent_optimizations.ipynb`
- Modify through execution: `notebooks/04_agent_design_architectures.ipynb`
- Derived: `/home/npatta01/codex-rendered/plans/adk-workshop/*.html`

**Interfaces:**
- Produces: executed notebooks with visible answers/exact trace links and refreshed private HTML views

- [ ] **Step 1: Execute all four notebooks**

Load `/home/npatta01/data/presentation/adk_agent/.env`, set `PYTHONPATH` to the repository root, and execute with the pinned Python 3.12 kernel and 300-second timeout.

- [ ] **Step 2: Validate outputs**

Require non-null execution counts, zero error outputs, and exact trace links for all eight live runs. Scan for secrets, bearer tokens, tracebacks, raw ADK event dumps, warnings, and temporary venv paths.

- [ ] **Step 3: Run the full suite**

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests
```

- [ ] **Step 4: Render and verify the portal**

Render with embedded images, require all four tailnet URLs to return HTTP 200, and verify Tailscale Serve remains `tailnet only`.

- [ ] **Step 5: Commit, push, and update PR #14**

Commit the four executed notebooks as:

```text
docs: refresh trace anatomy notebook outputs
```

Push `codex/mcp-workshop-intro-deck` and update PR #14 with the new screenshot walkthrough and final test count.
