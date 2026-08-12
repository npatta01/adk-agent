# Simplified ADK Workshop Notebooks Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the current overlapping workshop notebooks and helpers with four friendly, independently runnable ADK notebooks backed by one small `workshop` package.

**Architecture:** The notebooks own all teaching decisions: prompts, agents, tool selection, Skills, and subagent wiring. The `workshop` package hides only environment discovery, Phoenix/session plumbing, local data access, MCP lifecycle, and source/trace display. Notebook builders generate deterministic `.ipynb` files so structure and copy can be tested without manually editing JSON.

**Tech Stack:** Python 3.12, Google ADK 2.6, MCP 1.29, Arize Phoenix/OpenInference, Rich, nbformat, pytest.

## Global Constraints

- Support Python `>=3.12,<3.13`.
- Do not add `%pip install` cells; the repository environment is preinstalled.
- Use Phoenix for all active notebook tracing, but omit `phoenix` from notebook filenames.
- Use plain language, encouraging copy, and a restrained emoji vocabulary: `🎯` goal, `🧰` setup, `▶️` run, `🔎` inspect, and `✅` checkpoint.
- End meaningful sections with brief, sincere celebrations; do not decorate every line.
- Commit useful execution outputs and embedded trace screenshots, but no secrets, raw telemetry objects, or giant ADK `Event(...)` dumps.
- Use the same Order request and short base instruction for all four optimization paths.
- Refactor only `npatta01/adk-agent`; do not publish to the study-group repository in this plan.
- Preserve unrelated working-tree changes.

## File map

- Create `workshop/environment.py`: deterministic `.env` discovery and validation.
- Create `workshop/runtime.py`: Phoenix setup, runner/session creation, clean turn output, trace metadata, and cleanup.
- Create `workshop/tools.py`: local Order and Store teaching tools.
- Create `workshop/mcp.py`: direct Order MCP and MCP Code toolset constructors/lifecycle.
- Create `workshop/display.py`: Rich source/Skill rendering and comparison tables.
- Create `workshop/__init__.py`: narrow notebook-facing exports.
- Create `scripts/build_simplified_workshop_notebooks.py`: deterministic builder for four active notebooks.
- Create/update `notebooks/01_adk_fundamentals.ipynb`.
- Create `notebooks/02_order_agent_local_tools.ipynb`.
- Create `notebooks/03_order_agent_optimizations.ipynb`.
- Create `notebooks/04_agent_design_architectures.ipynb`.
- Move unfinished Product material to `future/product/`.
- Delete superseded active notebooks and obsolete helper packages after content transfer.
- Create `tests/test_workshop_environment.py`, `tests/test_workshop_runtime.py`, `tests/test_simplified_workshop_notebooks.py`, and update existing workshop tests that intentionally describe the superseded bundle.
- Modify `README.md` and notebook documentation to list only the four active notebooks.

---

### Task 1: Establish the small workshop interface

**Files:**
- Create: `workshop/__init__.py`
- Create: `workshop/environment.py`
- Create: `workshop/runtime.py`
- Create: `workshop/tools.py`
- Create: `workshop/mcp.py`
- Create: `workshop/display.py`
- Test: `tests/test_workshop_environment.py`
- Test: `tests/test_workshop_runtime.py`
- Test: `tests/test_workshop_tools.py`
- Test: `tests/test_workshop_mcp.py`
- Test: `tests/test_workshop_display.py`

**Interfaces:**
- Produces: `setup_workshop(app_name: str) -> WorkshopRuntime`
- Produces: `run_agent(agent: Agent, prompt: str, *, session_id: str | None = None) -> RunResult`
- Produces: `list_orders(start_date: str, end_date: str) -> list[dict]`
- Produces: `get_order(order_id: str) -> dict`
- Produces: `get_store_hours(store_name: str, day_of_week: str) -> dict`
- Produces: `order_tools_from_mcp() -> McpToolset`
- Produces: `order_code_from_mcp() -> McpToolset`
- Produces: `show_source(function) -> None`, `show_skill(path: Path) -> None`, and `show_comparison(rows: Sequence[Mapping]) -> None`

- [ ] **Step 1: Write environment tests**

Cover precedence for an existing kernel value, `cwd/.env`, notebook/repository ancestors, `~/search-agent-study-group/.env`, and `/etc/skel/.env`. Assert missing-setting errors list paths but never values.

- [ ] **Step 2: Run environment tests and verify they fail**

Run: `pytest -q tests/test_workshop_environment.py`

Expected: collection/import failure because `workshop.environment` does not exist.

- [ ] **Step 3: Implement `environment.py` minimally**

Use `Path` candidates with stable de-duplication, `load_dotenv(..., override=False)`, and a small `EnvironmentStatus` dataclass containing only the selected path and missing variable names.

- [ ] **Step 4: Write runtime, tool, MCP, and display interface tests**

Use fakes for Phoenix registration, ADK runners, MCP classes, HTTP responses, and Rich console output. Assert setup is idempotent, `run_agent` returns only the final answer plus numeric metadata, MCP filters are exactly `list_orders/get_order` and `execute`, and displayed source comes from `inspect.getsource`.

- [ ] **Step 5: Run the focused tests and verify they fail**

Run: `pytest -q tests/test_workshop_runtime.py tests/test_workshop_tools.py tests/test_workshop_mcp.py tests/test_workshop_display.py`

Expected: failures for missing modules/interfaces.

- [ ] **Step 6: Implement the focused modules**

Move and simplify proven logic from `notebooks/orders_workshop` and `notebooks/mcp_workshop`. Do not copy Product helpers, agent constructors, prompts, or compatibility caches. Make MCP cleanup explicit through `close_mcp_tools()` and register it with the runtime cleanup path.

- [ ] **Step 7: Run all workshop module tests**

Run: `pytest -q tests/test_workshop_environment.py tests/test_workshop_runtime.py tests/test_workshop_tools.py tests/test_workshop_mcp.py tests/test_workshop_display.py`

Expected: all pass.

- [ ] **Step 8: Commit the workshop package**

```bash
git add workshop tests/test_workshop_environment.py tests/test_workshop_runtime.py \
  tests/test_workshop_tools.py tests/test_workshop_mcp.py tests/test_workshop_display.py
git commit -m "refactor: add focused workshop helpers"
```

### Task 2: Generate the four learner-friendly notebooks

**Files:**
- Create: `scripts/build_simplified_workshop_notebooks.py`
- Create/Modify: `notebooks/01_adk_fundamentals.ipynb`
- Create: `notebooks/02_order_agent_local_tools.ipynb`
- Create: `notebooks/03_order_agent_optimizations.ipynb`
- Create: `notebooks/04_agent_design_architectures.ipynb`
- Test: `tests/test_simplified_workshop_notebooks.py`

**Interfaces:**
- Consumes: the public exports from Task 1.
- Produces: four deterministic notebook files with active teaching code and no install cells.

- [ ] **Step 1: Write notebook-structure tests**

Assert exact filenames, titles, one friendly setup cell per notebook, no `%pip`, no Langfuse, no Product scenario, visible `Agent(...)` definitions, restrained emoji headings, brief `✅` checkpoints, clean-output policies, and the expected curriculum-specific code.

- [ ] **Step 2: Add semantic comparison tests**

Extract code/Markdown through `nbformat` and assert:

- notebook 2 contains local tools and no `McpToolset`;
- notebook 3 uses the exact common prompt/instruction in all four paths and includes direct MCP, MCP Code, Skill, four fallback images, and a comparison/conclusion;
- notebook 4 contains one Skills architecture, one parent/subagent architecture, two fallback images, and a balanced conclusion;
- helper source is rendered with `show_source` rather than copied into Markdown.

- [ ] **Step 3: Run notebook tests and verify they fail**

Run: `pytest -q tests/test_simplified_workshop_notebooks.py`

Expected: failures for missing notebooks/builder.

- [ ] **Step 4: Implement the deterministic builder**

Reuse small notebook-cell helpers from the existing builders, but write new concise copy. Each section follows `🎯 goal → visible code → ▶️ run → 🔎 inspect → ✅ checkpoint`. Avoid cartoon art and long setup explanations.

- [ ] **Step 5: Build the notebooks**

Run: `python scripts/build_simplified_workshop_notebooks.py`

Expected: exactly four active numbered notebooks are generated.

- [ ] **Step 6: Run structure tests**

Run: `pytest -q tests/test_simplified_workshop_notebooks.py`

Expected: all pass.

- [ ] **Step 7: Commit builder and unexecuted notebook structure**

```bash
git add scripts/build_simplified_workshop_notebooks.py notebooks/0*.ipynb \
  tests/test_simplified_workshop_notebooks.py
git commit -m "feat: simplify ADK workshop notebook journey"
```

### Task 3: Preserve Product work and remove superseded material

**Files:**
- Create: `future/product/README.md`
- Move: current Product notebooks and Product-specific Skill work to `future/product/`
- Delete: superseded notebooks not represented by the four active notebooks
- Delete: `notebooks/mcp_workshop/`
- Delete: `notebooks/orders_workshop/`
- Modify: affected legacy tests and build scripts that assert the superseded layout

**Interfaces:**
- Consumes: four active notebooks and `workshop` package.
- Produces: one unambiguous active notebook directory and an explicitly deferred Product area.

- [ ] **Step 1: Inventory useful assets before deletion**

Map each retained trace screenshot and explanation to its destination notebook. Confirm no unique Order, MCP, Skill, Store, or subagent teaching content would disappear.

- [ ] **Step 2: Move only unfinished Product curriculum**

Move Product notebooks, Product Skills, and relevant source assets to `future/product/`. Add a README stating that the material is not part of the current session and has not yet received the simplification pass.

- [ ] **Step 3: Delete superseded notebooks and helper packages**

Remove old Langfuse fundamentals, old Phoenix duplicate, combined MCP demo, low-level MCP discovery, ecommerce instructor duplicate, take-home notebooks, and obsolete notebook-local helper packages after the new notebooks contain their retained material.

- [ ] **Step 4: Update or retire legacy tests/builders**

Keep tests for still-supported services and slides. Replace tests that assert old notebook names/layout with the new structure tests; do not keep compatibility code solely to satisfy obsolete tests.

- [ ] **Step 5: Run repository-focused tests**

Run: `pytest -q tests/test_simplified_workshop_notebooks.py tests/test_workshop_*.py tests/test_adk_workshop_versions.py`

Expected: all pass.

- [ ] **Step 6: Commit cleanup**

```bash
git add -A notebooks future workshop scripts tests
git commit -m "chore: remove superseded workshop materials"
```

### Task 4: Execute notebooks and retain clean evidence

**Files:**
- Modify: all four active `.ipynb` files with execution outputs
- Reuse/Embed: relevant files from `notebooks/assets/mcp-workshop/` and prior Phoenix screenshots
- Test: `tests/test_simplified_workshop_notebooks.py`

**Interfaces:**
- Consumes: installed Python 3.12 environment, project `.env` or `/etc/skel/.env`, teaching MCP endpoint, and Phoenix.
- Produces: four executed notebooks with useful outputs and offline trace fallbacks.

- [ ] **Step 1: Run the cheapest portability preflight**

Run the environment tests under Python 3.12 and import `workshop` from both repository root and `notebooks/` as working directory. Confirm the selected `.env` path without printing values.

- [ ] **Step 2: Execute each notebook independently**

Use `jupyter nbconvert --execute --ExecutePreprocessor.timeout=300 --to notebook --inplace` from a fresh kernel for each numbered notebook. Stop on the first failure and fix the smallest responsible seam.

- [ ] **Step 3: Execute the full numeric sequence**

Run all four notebooks in order to catch shared instrumentation or MCP lifecycle conflicts.

- [ ] **Step 4: Add trace links and embed fallback screenshots**

Retain the four Order traces and two architecture traces. Annotate model calls, tool calls, and context/token behavior in two or three short notes per image.

- [ ] **Step 5: Sanitize committed outputs**

Programmatically reject credential-like strings, raw `Event(` representations, oversized text outputs, stack traces, and environment values. Keep final answers, concise progress, metrics, links, tables, and screenshots.

- [ ] **Step 6: Re-run notebook tests**

Run: `pytest -q tests/test_simplified_workshop_notebooks.py`

Expected: all output and attachment checks pass.

- [ ] **Step 7: Commit execution evidence**

```bash
git add notebooks/0*.ipynb notebooks/assets
git commit -m "docs: include executed workshop examples"
```

### Task 5: Update the canonical entry points and verify the refactor

**Files:**
- Modify: `README.md`
- Modify: any canonical notebook index or sync manifest that lists active materials
- Test: complete focused test suite

**Interfaces:**
- Consumes: final active notebook paths.
- Produces: one canonical learning path with Product clearly deferred.

- [ ] **Step 1: Update documentation**

List the four notebooks in order, explain that dependencies are preinstalled, mention Phoenix and offline screenshots, and link Product only under “Future material.” Use concise, encouraging language.

- [ ] **Step 2: Run static and unit verification**

Run:

```bash
pytest -q tests/test_workshop_*.py tests/test_simplified_workshop_notebooks.py \
  tests/test_adk_workshop_versions.py tests/test_store_hours_tool.py
git diff --check
```

Expected: all pass and no whitespace errors.

- [ ] **Step 3: Verify repository shape and secrets**

Assert exactly four active numbered notebooks, no active Langfuse/Product/take-home notebook, no tracked `.env`, and no credential-shaped strings in notebook sources or outputs.

- [ ] **Step 4: Review notebook readability**

Render each notebook to HTML and inspect headings, code width, images, setup output, error language, and end-of-section celebrations. Confirm emojis aid navigation and do not create clutter.

- [ ] **Step 5: Commit documentation and final verification fixes**

```bash
git add README.md notebooks workshop future scripts tests
git commit -m "docs: publish simplified workshop path"
```

- [ ] **Step 6: Request independent review before PR handoff**

Review the final diff against the approved design, with special attention to accidental deletion of user-owned work, portability to hosted Jupyter, secret exposure, and whether helpers hide teaching concepts.
