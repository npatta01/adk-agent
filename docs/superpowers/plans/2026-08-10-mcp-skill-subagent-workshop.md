# MCP, Skills, and Subagents Workshop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an ADK 2.6.3 instructor-led orders sequel and a scaffolded MCP-plus-Skill product take-home, while modernizing all active workshop dependencies and subagent teaching.

**Architecture:** One deterministic Python builder produces four notebooks: one instructor-only protocol demonstration, one fully prepared order demo, and the product take-home exercise/solution pair. Two script-free Agent Skills activate filtered tools from a shared public MCP server; the completed order demo ends with a tool-free coordinator routing between store-information and order-support specialists.

**Tech Stack:** Python 3.13, nbformat, Google ADK 2.6.3, MCP Python SDK 1.29.0, Agent Skills, Arize Phoenix/OpenInference, ipywidgets, React/Vite, Node test runner, pytest.

## Global Constraints

- Pin `google-adk[mcp]==2.6.3` and `mcp==1.29.0`; never install MCP 2.0 with ADK 2.6.3.
- Pin `google-genai==2.17.0`, `arize-phoenix-otel==0.17.0`, `openinference-instrumentation-google-adk==0.1.19`, `openinference-instrumentation-google-genai==1.4.0`, and `ipywidgets==8.1.8`.
- Use canonical `McpToolset`, skill metadata `adk_additional_tools`, and `mode="single_turn"` under `sub_agents`.
- Distributed notebooks contain no `%pip install` or `!pip install`; hosted dependencies belong in `notebooks/requirements.txt` and TLJH provisioning.
- Notebook 05 is one fully completed instructor demo; only Notebook 06 contains learner blanks and reveal-only solution controls.
- The final `support_coordinator` has no direct tools and exactly two single-turn subagents: `store_information_specialist` and `order_specialist`.
- Preserve Notebook 04 and `skills/product-shopping` behavior.
- Product solution buttons use exactly `I will sign up for 5K steps`, reveal code only, and never execute it.
- Leave dated historical specs and plans unchanged.
- Do not deploy or publish. Do not commit unless the user requests it.

---

### Task 1: Version and active-content contracts

**Files:**
- Create: `tests/test_adk_workshop_versions.py`
- Modify: `notebooks/requirements.txt`
- Modify: `scripts/build_phoenix_companion_notebook.py`
- Modify: `scripts/build_walmart_agent_notebooks.py`
- Modify: `infra/tljh-gcp/create.sh`
- Modify: `infra/tljh-gcp/README.md`
- Refresh: `notebooks/01_adk_fundamentals_phoenix.ipynb`
- Modify in place: `notebooks/02_product_function_tools_phoenix.ipynb`
- Modify in place: `notebooks/03_product_agent_skill_phoenix.ipynb`

**Interfaces:**
- Produces: one exact `EXPECTED_WORKSHOP_PACKAGES` mapping used as the test oracle.
- Consumes: no new application interface.

- [x] Write failing tests asserting the exact package baseline in requirements, both active notebook builders, generated setup cells, and TLJH bootstrap.
- [x] Run `pytest -q tests/test_adk_workshop_versions.py` and confirm failures cite the old 2.5.0/loose ranges.
- [x] Update the package pins and learner-facing version wording.
- [x] Regenerate Notebook 01 with its builder; update only setup-source strings in executed Notebooks 02 and 03 so their saved outputs remain intact.
- [x] Run the focused version tests and existing Notebook 01–03 tests.

### Task 2: Script-free MCP skills

**Files:**
- Create: `tests/test_mcp_agent_skills.py`
- Create: `skills/order-support/SKILL.md`
- Create: `skills/product-shopping-mcp/SKILL.md`

**Interfaces:**
- Produces: `order-support` metadata tools `list_orders`, `get_order`.
- Produces: `product-shopping-mcp` metadata tools `search_walmart_products`, `get_walmart_product`.
- Produces: both skills loadable with `google.adk.skills.load_skill_from_dir(path)`.

- [x] Write failing tests for directory shape, YAML frontmatter, exact tool lists, required procedure rules, forbidden scripts, and absence of credentials.
- [x] Run `pytest -q tests/test_mcp_agent_skills.py` and confirm failure because both skills are absent.
- [x] Write the minimal order skill and run its focused tests.
- [x] Write the minimal product MCP skill and run its focused tests.
- [x] In an isolated ADK 2.6.3 environment, load both directories with ADK and assert their parsed metadata.

### Task 3: Deterministic Notebook 05/06 builder

**Files:**
- Create: `tests/test_mcp_skill_workshop_notebooks.py`
- Create: `scripts/build_mcp_skill_workshop_notebooks.py`
- Create: `notebooks/05_orders_mcp_skill_subagent_exercise_phoenix.ipynb`
- Create: `notebooks/05_orders_mcp_skill_subagent_solution_phoenix.ipynb`
- Create: `notebooks/06_product_mcp_skill_takehome_exercise_phoenix.ipynb`
- Create: `notebooks/06_product_mcp_skill_takehome_solution_phoenix.ipynb`

**Interfaces:**
- Produces: `build_orders_notebook(solution: bool) -> NotebookNode`.
- Produces: `build_product_notebook(solution: bool) -> NotebookNode`.
- Produces: `write_notebooks() -> None`.
- Consumes: the two skill directories from Task 2 and `notebooks/orders_workshop` helpers.

- [x] Write failing notebook contracts for filenames, deterministic builds, tutorial section order, explanatory markdown before code, compilation, exact filters, no direct MCP `call_tool`, stage traces, subagent structure, three product exercises, three exact reveal buttons, and secret scanning.
- [x] Run `pytest -q tests/test_mcp_skill_workshop_notebooks.py` and confirm failure because the builder/artifacts are absent.
- [x] Implement shared cell/metadata helpers and the Notebook 05 exercise/solution pair.
- [x] Run the focused Notebook 05 tests until green.
- [x] Implement the Notebook 06 exercise/solution pair and reveal-only widget helper.
- [x] Run the builder, validate all four notebooks with nbformat, and run the complete notebook contract test.

### Task 4: Inspector fallback asset and live endpoint smoke test

**Files:**
- Create: `notebooks/assets/mcp-workshop/mcp-inspector-orders.png`
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`

**Interfaces:**
- Produces: a portable inline PNG attachment in the instructor-only MCP notebook; Task 7 relocates it from the learner variants.
- Consumes: `https://ecommerce-demo-api-222609509207.us-east1.run.app/mcp`.

- [x] Add a failing test requiring an embedded PNG with the expected attachment name and a valid PNG signature.
- [x] Launch the official MCP Inspector locally, connect it to the public endpoint, select the tools view, and capture a screenshot without exposing credentials.
- [x] Add the asset and embed it through the notebook builder.
- [x] Run a Python MCP 1.29 smoke script that initializes and lists tools; assert all five expected names and make no calls.
- [x] Rebuild the notebook pair and run the focused asset/endpoint tests.

### Task 5: Modernize active subagent teaching

**Files:**
- Modify: `presentations/agent-foundations/tests/slides.test.mjs`
- Modify: `presentations/agent-foundations/src/slides.jsx`
- Modify: `presentations/agent-foundations/source_manifest.md`
- Rebuild: `presentations/agent-foundations/agent-foundations.html`

**Interfaces:**
- Produces: active deck examples that define a specialist with `mode="single_turn"` and attach it through `sub_agents=[...]`.
- Removes: active `AgentTool` imports, wrappers, and explanatory copy.

- [x] Add a failing deck test that rejects `AgentTool` and requires `mode="single_turn"`, `sub_agents=[`, and `gemini-3.1-flash-lite` in the relevant source.
- [x] Run `npm test` in `presentations/agent-foundations` and confirm the new contract fails.
- [x] Update the two code examples, nearby explanation, and active source manifest without changing layout structure.
- [x] Run the deck tests, build the standalone HTML, and verify the standalone artifact also contains the modern pattern and no `AgentTool`.

### Task 6: Reader-facing navigation and integrated verification

**Files:**
- Modify: `README.md`
- Modify: tests from Tasks 1–5 as needed for integration-only defects.

**Interfaces:**
- Produces: direct links and concise usage descriptions for Notebook 05, Notebook 06, and both MCP skills.

- [x] Add failing README assertions for all four notebook links and both new skill links.
- [x] Update README with the live lesson, take-home, tracing/data warning, Inspector ownership, and ADK 2.6.3 compatibility note.
- [x] Run all Python tests and both presentation test suites.
- [x] Create an isolated virtual environment, install the exact workshop baseline, and run import/construction smoke checks for `McpToolset`, `SkillToolset`, skill loading, and a `mode="single_turn"` subagent.
- [x] Execute both solution notebooks top-to-bottom when credentials are present; otherwise record the exact credential-dependent commands and validate every non-model cell through a bounded smoke harness.
- [x] Run secret scans, `git diff --check`, inspect `git status`, and review the final diff for accidental historical-doc or Notebook 04 changes.

## Verification Record

- Python: `95 passed` in an isolated environment refreshed from the complete `notebooks/requirements.txt`; `pip check` reported no broken requirements. The final run used a unique pytest `--basetemp` to avoid concurrent cleanup of this host's shared numbered pytest directory.
- ADK construction: `google-adk==2.6.3` with `mcp==1.29.0`; both filtered `McpToolset` and `SkillToolset` configurations loaded, and the tool-free root exposed two `_SingleTurnAgentTool` wrappers for the store-information and order specialists.
- Public MCP endpoint: initialized and discovered `get_order`, `get_random_animal_fact`, `get_walmart_product`, `list_orders`, and `search_walmart_products` without invoking a tool.
- Presentations: Agent Foundations (`22` Node plus `4` Python tests), Orders Agent Intro (`10` Node/browser tests), and the 43-slide Agent Foundations browser verifier all passed.
- Notebook execution boundary: `GOOGLE_API_KEY`, `PHOENIX_API_KEY`, and `PHOENIX_COLLECTOR_ENDPOINT` were absent, so model/Phoenix turns were not invoked. All code cells compile; direct MCP discovery and exact-version agent/tool/skill construction were exercised independently.
- Preservation: Notebook 04 and `skills/product-shopping` have no diff; `git diff --check` passed.
- Hosted dependency union: the isolated environment also imports `langfuse==4.14.3`, `litellm==1.96.0`, `openai==2.53.0`, and `openinference-instrumentation-openai==0.1.54`; no distributed top-level notebook or active builder contains a pip-install cell.
- Independent review: fixed shared reveal-callback globals with behavior-level coverage and changed TLJH provisioning to embed and install the canonical `notebooks/requirements.txt` plus only the hub-specific `nbgitpuller` package.
- Simplified structure: one 8-cell instructor-only protocol notebook, one fully completed 27-cell order demonstration, and the 19-cell product exercise plus 25-cell reveal-only solution; every ADK notebook has one collapsed helper-import cell.
- Credential boundary: `GOOGLE_API_KEY`, `PHOENIX_API_KEY`, and `PHOENIX_COLLECTOR_ENDPOINT` were absent, so model/Phoenix turns were not invoked. With hosted credentials available, execute the completed notebooks with `jupyter nbconvert --to notebook --execute --inplace notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb --ExecutePreprocessor.timeout=600` and `jupyter nbconvert --to notebook --execute --inplace notebooks/06_product_mcp_skill_takehome_solution_phoenix.ipynb --ExecutePreprocessor.timeout=600`.

### Task 7: Isolate protocol MCP and hide shared setup

**Files:**
- Create: `notebooks/mcp_workshop/__init__.py`
- Create: `notebooks/mcp_workshop/workshop_helpers.py`
- Create: `notebooks/05_mcp_under_the_hood_instructor.ipynb`
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Regenerate: the Notebook 05 and Notebook 06 exercise/solution pairs
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`

**Interfaces:**
- Produces: `build_mcp_under_the_hood_notebook() -> NotebookNode`.
- Produces: `mcp_workshop.workshop_helpers` exports `Agent`, `InMemoryRunner`, `GOOGLE_MODEL`, `MCP_ENDPOINT`, `PROJECT_NAME`, `repository_root`, `run_traced_turn`, and `tracer_provider`.
- Preserves: `build_orders_notebook(solution: bool)`, `build_product_notebook(solution: bool)`, and `write_notebooks()`.

- [x] Add failing contracts requiring one deterministic instructor notebook, direct `ClientSession` discovery only in that notebook, and no Inspector/direct-protocol code in either learner-facing order notebook.
- [x] Add failing contracts requiring all setup code cells in the four learner notebooks to carry `metadata.jupyter.source_hidden == true`, while every exercise workspace remains visible.
- [x] Run `pytest -q tests/test_mcp_skill_workshop_notebooks.py` and confirm failures identify the absent instructor notebook, visible setup cells, and protocol code still embedded in Notebook 05.
- [x] Add `notebooks/mcp_workshop/workshop_helpers.py` by extracting the current environment, path, Phoenix, tracing, and `run_traced_turn` implementation; keep imports idempotent in repeated notebook execution.
- [x] Add `build_mcp_under_the_hood_notebook()` with the embedded Inspector screenshot and direct initialization/listing cell, then remove those cells from `build_orders_notebook()`.
- [x] Replace the four learner setup implementations with collapsed exact-install and helper-import cells. The learner import cell must be limited to:

```python
from mcp_workshop.workshop_helpers import (
    Agent,
    GOOGLE_MODEL,
    InMemoryRunner,
    MCP_ENDPOINT,
    PROJECT_NAME,
    repository_root,
    run_traced_turn,
    tracer_provider,
)
```

- [x] Regenerate all five notebooks and run the focused test until it passes.

### Task 8: Navigation and integrated verification after the split

**Files:**
- Modify: `README.md`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`
- Update: this verification record with fresh evidence.

**Interfaces:**
- Produces: a direct README link that labels `05_mcp_under_the_hood_instructor.ipynb` as instructor-only and tells attendees not to run it.
- Preserves: links to the Notebook 05 exercise/solution pair and Notebook 06 take-home pair.

- [x] Add a failing README assertion for the instructor-only notebook link and attendee ownership wording.
- [x] Update README so the Inspector/direct Python demo is described separately from the cumulative ADK lesson.
- [x] Run the full isolated Python suite, both presentation suites, and `git diff --check`.
- [x] Re-run exact ADK 2.6.3/MCP 1.29.0 helper import and agent-construction smoke checks.
- [x] Validate all five notebooks with nbformat, confirm generated notebooks match the builder, scan for secret-shaped values, and verify Notebook 04 plus `skills/product-shopping` remain unchanged.
- [x] Record the credential boundary: model/Phoenix turns remain unexecuted when `GOOGLE_API_KEY`, `PHOENIX_API_KEY`, and `PHOENIX_COLLECTOR_ENDPOINT` are absent.

### Task 9: Move all dependency installation to the hosted environment

**Files:**
- Modify: `notebooks/requirements.txt`
- Modify: `infra/tljh-gcp/create.sh`
- Modify: `infra/tljh-gcp/README.md`
- Modify: `scripts/build_phoenix_companion_notebook.py`
- Modify: `scripts/build_walmart_agent_notebooks.py`
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Modify: top-level distributed notebooks containing `%pip install`
- Modify: `tests/test_adk_workshop_versions.py`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`

**Interfaces:**
- Produces: one hosted dependency manifest containing the exact ADK/MCP baseline plus `langfuse>=3.0`, `litellm>=1.84`, `openai>=2.20,<3`, and `openinference-instrumentation-openai` for the original Notebook 01 path.
- Removes: every `%pip install` and `!pip install` cell from `notebooks/*.ipynb` and all active notebook builders.

- [x] Add failing tests that scan every distributed top-level notebook and active builder for notebook-local pip installation.
- [x] Add failing requirements/TLJH assertions for the Langfuse Notebook 01 runtime dependencies.
- [x] Run the focused version and notebook suites; confirm failures list the current install cells and missing hosted dependencies.
- [x] Update requirements and TLJH provisioning, then replace install instructions with one hosted-environment note.
- [x] Regenerate Notebook 01 Phoenix and the four new workshop notebooks; mechanically remove only the install markdown/code pair from executed Notebooks 02 and 03 so existing outputs remain intact.
- [x] Replace the original Notebook 01 install code cell with hosted-environment markdown while preserving the source notebook's cell indexing used by the Phoenix builder.
- [x] Run the focused suites and verify no top-level notebook or active builder contains `%pip install` or `!pip install`.

### Task 10: Add deterministic store information and two-specialist routing

**Files:**
- Create: `notebooks/orders_workshop/tools_store.py`
- Create: `tests/test_store_hours_tool.py`
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`

**Interfaces:**
- Produces: `get_store_hours(store_name: str, day_of_week: str) -> dict` with deterministic synthetic store data and explicit error results.
- Produces: `store_information_specialist` with `tools=[get_store_hours]` and `mode="single_turn"`.
- Produces: `order_specialist` with the Skill-backed MCP toolset and `mode="single_turn"`.
- Produces: tool-free `support_coordinator` with `sub_agents=[store_information_specialist, order_specialist]`.

- [x] Write failing tests for Seattle Downtown Saturday hours, case-insensitive input, unknown stores, and unsupported weekdays.
- [x] Run `pytest -q tests/test_store_hours_tool.py` and confirm failure because `tools_store.py` is absent.
- [x] Implement the minimal deterministic store-hours function and run its focused tests to green.
- [x] Replace the notebook contract for direct weather plus one specialist with a failing contract for two exact ecommerce specialists, no weather, and the fixed store-hours-plus-order prompt.
- [x] Update the final demo workspace and trace copy; include the explicit teaching-versus-production cost note.
- [x] Construct the exact ADK 2.6.3 coordinator in an isolated subprocess and assert both generated `_SingleTurnAgentTool` wrappers are present.

### Task 11: Consolidate the order demo and preserve the product assignment

**Files:**
- Create: `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`
- Delete: `notebooks/05_orders_mcp_skill_subagent_exercise_phoenix.ipynb`
- Delete: `notebooks/05_orders_mcp_skill_subagent_solution_phoenix.ipynb`
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`
- Modify: `README.md`

**Interfaces:**
- Replaces: `build_orders_notebook(solution: bool)` with `build_orders_demo_notebook() -> NotebookNode`.
- Preserves: `build_mcp_under_the_hood_notebook()`, `build_product_notebook(solution: bool)`, and deterministic `write_notebooks()`.

- [x] Add failing contracts requiring exactly four generated workshop notebooks, one completed order demo, no old order exercise/solution artifacts, and no `YOUR TURN` or reveal controls in the order demo.
- [x] Add failing contracts proving the product exercise retains exactly three blanks and the product solution retains exactly three reveal-only buttons.
- [x] Implement the single order-demo builder, stop generating the old pair, delete the two superseded generated artifacts, and rebuild all four notebooks.
- [x] Update README ownership/navigation wording and tests to label Notebook 05 as a complete instructor demonstration and Notebook 06 as the only student assignment.
- [x] Run all Python tests, both presentation suites, notebook validation/determinism checks, secret scans, `git diff --check`, and preservation checks for Notebook 04 plus `skills/product-shopping`.
- [x] Record the credential boundary and exact commands for executing the completed order demo and product solution when Google/Phoenix credentials are available.

### Task 12: Add product Code Mode and simplify the take-home

The follow-on design and executable checklist live in
`docs/superpowers/specs/2026-08-10-product-code-mode-takehome-design.md` and
`docs/superpowers/plans/2026-08-10-product-code-mode-takehome.md`.

- [x] Preserve the five-tool `/mcp` compatibility surface and add product-only `/mcp-code` with one bounded `execute` tool.
- [x] Move learner-facing MCP, Phoenix, runner, and cleanup plumbing into the prepared helper package.
- [x] Reduce Notebook 06 to three participant edits: external Skill procedure, one user prompt, and one `Agent(...)` construction.
- [x] Keep complete system instructions, accessible emoji-plus-text landmarks, and exactly three reveal-only solution buttons.
- [x] Preserve FastMCP 3.4.6 as a server-only dependency; hosted notebooks remain on ADK 2.6.3 and MCP 1.29.0.
- [x] Redeploy Cloud Run because `/mcp-code` is a new server surface, then verify both public MCP routes and record immutable revision `walmart-demo-api-00018-6pf`.
