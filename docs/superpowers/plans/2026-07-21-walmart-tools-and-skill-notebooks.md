# Walmart Tools and Agent Skill Notebooks Implementation Plan

## Concise system-instruction amendment

- [x] Add a regression check requiring `SYSTEM_INSTRUCTION` with the approved two-sentence prompt.
- [x] Replace the prescriptive function-tool instruction in the notebook builder.
- [x] Regenerate both notebooks and run the notebook test suite.

## Placeholder `.env` setup amendment

- [x] Require a placeholder-only `%%writefile .env` cell in both notebooks.
- [x] Replace the wiki-cell instructions and regenerate the notebooks.
- [x] Execute isolated notebook copies with temporary process credentials and confirm Phoenix export.

## Concise skill system-instruction amendment

- [x] Require the concise `SYSTEM_INSTRUCTION` in the skill notebook.
- [x] Remove explicit skill-discovery choreography from the agent prompt.
- [x] Regenerate and verify the notebook.

## Brand-neutral executed-notebook amendment

- [x] Require generic notebook filenames, titles, tool names, skill resources, and source text.
- [x] Rename the participant-facing notebooks and shared product script; update the builder, skill, tests, and README.
- [x] Execute both notebooks with temporary process credentials and save their outputs.
- [x] Verify trace flushing, remove secret-bearing state, scan sources and outputs, and delete temporary execution files.

## Inline Phoenix screenshots amendment

- [x] Require inline screenshots immediately after each function-tools conversation turn.
- [x] Add the five source images as reproducible notebook assets and teach the builder to embed them as attachments.
- [x] Insert the attachment cells into the saved executed notebook without removing its outputs.
- [x] Validate attachment integrity, notebook rendering, saved outputs, and secret scans.

## Inline skill-toolset screenshot amendment

- [x] Require the skill-toolset screenshot immediately after Turn 1 in the second notebook.
- [x] Add the source image as a reproducible asset and embed it through the builder.
- [x] Preserve the saved execution outputs and verify rendering and attachment integrity.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build two accessible, Phoenix-traced Google ADK notebooks that solve the same Walmart shopping task with ordinary function tools and with a self-contained Agent Skill.

**Architecture:** A single trusted `product_catalog.py` module inside the skill directory is canonical. The function-tools notebook imports its two synchronous functions directly; the skill notebook loads the containing directory and runs the same module as a CLI through `SkillToolset`. A deterministic `nbformat` builder produces both notebooks, and validated execution outputs are saved after credential scrubbing.

**Tech Stack:** Python 3.13, Google ADK 2.5.x, Gemini 3.1 Flash-Lite, Arize Phoenix/OpenTelemetry, `httpx`, `nbformat`, `pytest`.

## Global Constraints

- Use `https://ecommerce-demo-api-222609509207.us-east1.run.app` without Google Cloud participant authentication.
- Read `GOOGLE_API_KEY`, `PHOENIX_API_KEY`, `PHOENIX_COLLECTOR_ENDPOINT`, and `PHOENIX_PROJECT_NAME` from the existing participant setup pattern; never commit or print secrets.
- Send Google GenAI and Google ADK spans to Phoenix and call `force_flush()` before the trace-inspection section.
- Save validated notebook outputs without committed credentials.
- Notebook 1 must not load a skill; Notebook 2 must not register the product functions as ordinary agent tools.
- Use `UnsafeLocalCodeExecutor` only for the trusted repository-owned skill and explain that boundary immediately before configuration.
- Keep the tutorial section order `Goal`, `Setup`, `Steps`, `Checks`, `Next Steps`.

---

### Task 1: Self-contained Walmart product skill

**Files:**
- Create: `skills/product-shopping/SKILL.md`
- Create: `skills/product-shopping/scripts/product_catalog.py`
- Create: `tests/test_walmart_product_skill.py`

**Interfaces:**
- Produces: `search_products(query: str) -> dict`
- Produces: `get_product_details(product_id: str) -> dict`
- Produces: CLI commands `product_catalog.py search --query TEXT` and `product_catalog.py details --product-id DIGITS`
- Consumes: public REST endpoints `/v1/products/search?q=...` and `/v1/products/{product_id}`

- [ ] **Step 1: Write failing skill artifact tests**

Create tests that assert the directory and both files exist, load the module with `importlib.util.spec_from_file_location`, verify both async public functions exist, reject a nonnumeric product ID before HTTP, and parse both CLI subcommands. Verify `SKILL.md` contains the exact script path and both operation names.

```python
def test_product_id_validation_happens_before_http():
    with pytest.raises(ValueError, match="digits"):
        asyncio.run(module.get_product_details("not-an-id"))

def test_cli_supports_search_and_details():
    parser = module.build_parser()
    assert parser.parse_args(["search", "--query", "tv"]).operation == "search"
    assert parser.parse_args(["details", "--product-id", "123"]).operation == "details"
```

- [ ] **Step 2: Run the focused tests and confirm RED**

Run: `pytest -q tests/test_walmart_product_skill.py`

Expected: FAIL because `skills/product-shopping` does not exist.

- [ ] **Step 3: Implement the bounded API client and CLI**

Implement one module with a constant base URL, a 30-second `httpx.AsyncClient` timeout, concise status errors, numeric product-ID validation, and JSON-only CLI output.

```python
def search_products(query: str) -> dict:
    """Search Walmart products matching a concise natural-language query."""
    normalized = " ".join(query.split())
    if not normalized:
        raise ValueError("query must not be empty")
    return await _get_json("/v1/products/search", params={"q": normalized})

def get_product_details(product_id: str) -> dict:
    """Retrieve authoritative details for one numeric Walmart product ID."""
    if not re.fullmatch(r"[0-9]{1,32}", product_id):
        raise ValueError("product_id must contain 1–32 digits")
    return await _get_json(f"/v1/products/{product_id}")
```

The CLI uses `argparse` subparsers and calls the appropriate async function with `asyncio.run()`.

- [ ] **Step 4: Author the complete skill procedure**

`SKILL.md` must tell the model to call `load_skill`, run `scripts/product_catalog.py` with `args` as a complete string list, search before retrieving details, retrieve both selected IDs before comparison, and never invent missing product facts.

```yaml
---
name: product-shopping
description: Use for finding Walmart products, inspecting full product details, and making grounded product comparisons.
---
```

- [ ] **Step 5: Run focused and repository tests**

Run: `pytest -q tests/test_walmart_product_skill.py`

Expected: PASS.

Run: `pytest -q`

Expected: all repository tests PASS.

### Task 2: Deterministic notebook builder and structural tests

**Files:**
- Create: `scripts/build_walmart_agent_notebooks.py`
- Create: `tests/test_walmart_agent_notebooks.py`
- Create: `notebooks/02_product_function_tools_phoenix.ipynb`
- Create: `notebooks/03_product_agent_skill_phoenix.ipynb`

**Interfaces:**
- Consumes: Task 1 skill directory and public functions.
- Produces: `build_function_tools_notebook() -> nbformat.NotebookNode`
- Produces: `build_skill_notebook() -> nbformat.NotebookNode`
- Produces: `write_notebooks() -> None`

- [ ] **Step 1: Write failing notebook contract tests**

Assert both output paths exist and validate with `nbformat.validate`. Assert deterministic serialization, no outputs, top-level-await compilation, required Phoenix fragments, shared prompts, and the contrasting architecture.

```python
def test_function_notebook_uses_direct_tools_only():
    source = all_source(read_notebook(FUNCTION_NOTEBOOK))
    assert "tools=[search_products, get_product_details]" in source
    assert "SkillToolset" not in source

def test_skill_notebook_uses_directory_skill_only():
    source = all_source(read_notebook(SKILL_NOTEBOOK))
    assert "load_skill_from_dir" in source
    assert "SkillToolset" in source
    assert "UnsafeLocalCodeExecutor" in source
    assert "tools=[product_shopping_toolset]" in source
```

Also scan the new builder, notebooks, skill, README, and tests for JWT-shaped strings and credential assignments.

- [ ] **Step 2: Run the notebook tests and confirm RED**

Run: `pytest -q tests/test_walmart_agent_notebooks.py`

Expected: FAIL because the builder and notebooks do not exist.

- [ ] **Step 3: Implement shared notebook cells**

Create helper constructors for dedented Markdown/code cells, a repository-root discovery cell, dependency installation, replaceable wiki setup, environment validation, and Phoenix instrumentation. Keep the setup aligned with `01_adk_fundamentals_phoenix.ipynb`:

```python
if "_PHOENIX_TRACER_PROVIDER" not in globals():
    _PHOENIX_TRACER_PROVIDER = register(project_name=PROJECT_NAME, batch=True)
    GoogleGenAIInstrumentor().instrument(tracer_provider=_PHOENIX_TRACER_PROVIDER)
    GoogleADKInstrumentor().instrument(tracer_provider=_PHOENIX_TRACER_PROVIDER)
```

- [ ] **Step 4: Build Notebook 1**

Include direct health/API explanation, import the canonical script directory without reading `SKILL.md`, call both functions directly, register them as the agent’s two tools, and run the shared prompts using `InMemoryRunner` and one session ID.

```python
shopping_agent = Agent(
    name="walmart_function_tools_agent",
    model=GOOGLE_MODEL,
    instruction=FUNCTION_TOOL_INSTRUCTION,
    tools=[search_products, get_product_details],
)
```

- [ ] **Step 5: Build Notebook 2**

Display the skill tree and `SKILL.md`, load the skill directory, configure the trusted local executor, give the agent only `product_shopping_toolset`, and run the identical prompts.

```python
product_shopping_skill = load_skill_from_dir(SKILL_DIR)
product_shopping_toolset = SkillToolset(
    skills=[product_shopping_skill],
    code_executor=UnsafeLocalCodeExecutor(),
)
shopping_agent = Agent(
    name="walmart_skill_agent",
    model=GOOGLE_MODEL,
    instruction="Use the product-shopping skill for Walmart shopping requests.",
    tools=[product_shopping_toolset],
)
```

- [ ] **Step 6: Generate notebooks and verify GREEN**

Run: `python scripts/build_walmart_agent_notebooks.py`

Expected: both notebook paths printed.

Run: `pytest -q tests/test_walmart_agent_notebooks.py tests/test_walmart_product_skill.py`

Expected: PASS.

### Task 3: Documentation and end-to-end verification

**Files:**
- Modify: `README.md`
- Modify as needed: `.env.example`
- Test: `tests/test_walmart_agent_notebooks.py`

**Interfaces:**
- Consumes: both generated notebooks and the skill directory.
- Produces: discoverable README links, participant instructions, and recorded verification evidence.

- [ ] **Step 1: Write a failing documentation assertion**

Add a test requiring README links for both notebook names and a `product-shopping` skill reference.

- [ ] **Step 2: Run the documentation assertion and confirm RED**

Run: `pytest -q tests/test_walmart_agent_notebooks.py -k readme`

Expected: FAIL because the new links are missing.

- [ ] **Step 3: Document the new study-group sequence**

Explain that Notebook 2 follows Notebook 1, both use the same product service and prompts, and Phoenix credentials follow the existing internal-wiki setup. State that the skill notebook executes only the trusted bundled script locally.

- [ ] **Step 4: Run cheap verification**

Run: `python -m compileall skills scripts tests`

Expected: success.

Run: `git diff --check`

Expected: no output.

Run: `pytest -q`

Expected: all tests PASS.

- [ ] **Step 5: Verify public service connectivity**

Run a representative search and detail request through the shared client.

Expected: `{"status":"ok"}`.

- [ ] **Step 6: Execute clean notebook copies when credentials are available**

Copy both notebooks to a temporary directory that preserves access to the repository, execute them with `jupyter nbconvert --execute`, scrub credentials recursively, verify the outputs, and save the executed copies.

Expected: both executed copies complete and `force_flush()` reports success. If credentials are unavailable, record the exact missing environment names and the reproduction command in the handoff.

- [ ] **Step 7: Final artifact review**

Read both notebooks in cell order and confirm that every code cell has an immediately preceding explanation, expected and observed behavior are distinguished, and the local-executor warning is visible.
