# MCP Workshop Final Polish Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver a generic ecommerce MCP service, corrected and clearly separated instructor/learner notebooks, and a verified fifteen-slide MCP/Skills/subagents deck.

**Architecture:** Rename the public Product capability at the MCP boundary while retaining the existing Cloud Run resource and upstream catalog provider. Keep transport, tracing, Skill parsing, and cleanup in the notebook helper module; generate four numbered workshop notebooks with composition isolated in its own instructor notebook. Update the standalone deck and private tailnet previews only after the live service and all notebook paths pass.

**Tech Stack:** Python 3.13, FastAPI, FastMCP, Monty sandbox, Google ADK 2.6.3, MCP 1.29.0, nbformat/nbclient, Phoenix/OpenTelemetry, React 19, Vite 6, Node test runner, Puppeteer, Cloud Run, Tailscale Serve.

## Global Constraints

- Public Product MCP tools are exactly `search_products` and `product_details`.
- The public MCP server title is exactly `Ecommerce Teaching Demo`.
- `/mcp` exposes `search_products`, `product_details`, `list_orders`, `get_order`, and `get_random_animal_fact`.
- `/mcp-code` exposes exactly `execute`; prepared internal tools are `search_products`, `product_details`, `list_orders`, and `get_order`.
- Preserve the ten-second timeout, fifty-megabyte memory limit, and six-call limit.
- Keep the existing Cloud Run service resource and routes; do not create a parallel service.
- Notebook 05 ends after the Order Skill path.
- Notebook 06 is a completed instructor comparison of Order+Store Skills versus Order+Store subagents.
- Notebook 07 is the output-free Product learner exercise.
- Notebook 08 is the output-free after-session Order+Product composition exercise.
- Do not expose raw ADK `Event(...)` lists or malformed YAML-frontmatter rendering in instructor previews.
- Use relative Skill-discovery claims; do not invent exact token counts.
- The deck contains exactly fifteen slides with hashes `#1` through `#15`.
- No pip-install cells, credentials, public hosting, Tailscale Funnel, or new Cloud Run service.

---

### Task 1: Genericize and harden the live MCP contract

**Files:**
- Modify: `services/ecommerce-demo-api/test_app.py`
- Modify: `services/ecommerce-demo-api/mcp_server.py`
- Modify: `services/ecommerce-demo-api/code_mode_mcp_server.py`
- Modify: `services/ecommerce-demo-api/app.py`
- Modify: `services/ecommerce-demo-api/README.md`

**Interfaces:**
- Produces: direct MCP tools `search_products(query: str)` and `product_details(product_id: str)`.
- Produces: Code Mode prepared calls with the same generic names.
- Preserves: `create_mcp_server(...)`, `create_ecommerce_code_mode_server(...)`, `/mcp`, and `/mcp-code`.

- [x] **Step 1: Write failing service-contract tests**

Change direct and Code Mode expectations to literal generic names:

```python
assert set(tools) == {
    "search_products",
    "product_details",
    "list_orders",
    "get_order",
    "get_random_animal_fact",
}
assert {tool.name for tool in code_mode_tools.tools} == {"execute"}
```

Add a title assertion against `await session.initialize()` metadata where available, assert the Product ID description contains `catalog product ID` and not `Walmart`, and update Product Code Mode programs to call the generic names. Add a regression program that ends with `return` and assert the parsed result is non-empty.

- [x] **Step 2: Run the focused tests and verify RED**

Run:

```bash
cd services/ecommerce-demo-api
USE_MEMORY_STORE=true uv run pytest -q test_app.py -k 'mcp_routes or code_mode or product_contract'
```

Expected: FAIL because the server still advertises the old names/title and the execute description does not forbid `print`-only results.

- [x] **Step 3: Rename the direct MCP tools and branding**

Use these definitions in `mcp_server.py`:

```python
mcp = FastMCP("Ecommerce Teaching Demo", ...)

@mcp.tool()
async def search_products(query: Annotated[str, Field(...)]) -> ProductSearchResult:
    return await products.search(query)

@mcp.tool()
async def product_details(
    product_id: Annotated[
        str,
        Field(description="Catalog product ID returned by search results."),
    ],
) -> ProductDetail:
    return await products.get(product_id)
```

Set the FastAPI title to `Ecommerce Teaching Demo API` and make its description generic while leaving the actual REST paths unchanged.

- [x] **Step 4: Rename prepared Code Mode calls and strengthen the return contract**

Update `EXECUTE_DESCRIPTION` to name the four generic prepared operations and include:

```text
End the program with `return <json-serializable value>`.
Do not use `print()` as the program result; printed text is not returned to the agent.
```

Dispatch `search_products` and `product_details` inside `call_tool`. Name the transformed server `Ecommerce Teaching Demo Code Mode`.

- [x] **Step 5: Run the complete service suite and verify GREEN**

Run: `USE_MEMORY_STORE=true uv run pytest -q test_app.py`

Expected: all service tests pass and the existing sandbox, timeout, memory, call-limit, sanitization, nested-product, and Order tests remain green.

- [x] **Step 6: Update service documentation and commit**

Document the generic surface and explicit return requirement, then commit only service files:

```bash
git add services/ecommerce-demo-api/{mcp_server.py,code_mode_mcp_server.py,app.py,test_app.py,README.md}
git commit -m "feat(mcp): genericize ecommerce product tools"
```

### Task 2: Prepare generic Skills and clean helper boundaries

**Files:**
- Modify: `tests/test_mcp_agent_skills.py`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`
- Modify: `notebooks/mcp_workshop/workshop_helpers.py`
- Modify: `skills/order-support/SKILL.md`
- Create: `skills/store-information/SKILL.md`
- Modify: `notebooks/product_takehome/product-shopping-code/SKILL.md`
- Modify: `skills/product-shopping-mcp/SKILL.md`
- Modify: `skills/product-shopping/SKILL.md` only where the active MCP names appear

**Interfaces:**
- Produces: `PRODUCT_TOOL_FILTER = ["search_products", "product_details"]`.
- Produces: `load_store_skill() -> Skill`.
- Produces: `skill_preview_markdown(skill_dir: Path) -> str`.
- Preserves: cached MCP toolsets, `load_order_skill_tools()`, and one cleanup boundary.

- [x] **Step 1: Write failing helper and Skill tests**

Add assertions that Product toolsets expose the generic names, all active Product Skill metadata uses those names, and no active Skill body mentions the old identifiers. Add:

```python
preview = helpers.skill_preview_markdown(ROOT / "skills" / "order-support")
assert preview.startswith("## Order support")
assert "name: order-support" not in preview
assert "metadata:" not in preview
assert "## Procedure" in preview

store_skill = helpers.load_store_skill()
assert store_skill.frontmatter.name == "store-information"
assert store_skill.frontmatter.metadata["adk_additional_tools"] == ["get_store_hours"]
```

- [x] **Step 2: Run focused tests and verify RED**

Run:

```bash
pytest -q tests/test_mcp_agent_skills.py tests/test_mcp_skill_workshop_notebooks.py -k 'generic or preview or store_skill or prepared'
```

Expected: FAIL because the helper and Skills still use the old Product names and no Store Skill/preview formatter exists.

- [x] **Step 3: Implement generic Product filters and Skill metadata**

Set:

```python
PRODUCT_TOOL_FILTER = ["search_products", "product_details"]
```

Update every active Product procedure to search first, preserve returned IDs, then call `product_details` for each selected ID.

- [x] **Step 4: Add the completed Store Skill**

Create `skills/store-information/SKILL.md` with metadata `adk_additional_tools: [get_store_hours]`, a concise procedure for store-hours questions, and grounding rules that forbid invented locations, hours, dates, or time zones.

- [x] **Step 5: Implement clean Skill preview formatting**

Use ADK's parser rather than manual YAML splitting:

```python
def skill_preview_markdown(skill_dir: Path) -> str:
    skill = load_skill_from_dir(skill_dir)
    title = skill.frontmatter.name.replace("-", " ").title()
    return (
        f"## {title}\n\n"
        f"**When to use:** {skill.frontmatter.description}\n\n"
        f"{skill.instructions.strip()}"
    )
```

Implement `load_store_skill()` from `skills/store-information` and export both functions.

- [x] **Step 6: Verify helper and Skill tests GREEN and commit**

Run:

```bash
pytest -q tests/test_mcp_agent_skills.py tests/test_mcp_skill_workshop_notebooks.py -k 'generic or preview or store_skill or prepared'
```

Then commit the helper, Skill, and test files:

```bash
git add notebooks/mcp_workshop/workshop_helpers.py skills/order-support/SKILL.md skills/store-information/SKILL.md notebooks/product_takehome/product-shopping-code/SKILL.md skills/product-shopping-mcp/SKILL.md skills/product-shopping/SKILL.md tests/test_mcp_agent_skills.py tests/test_mcp_skill_workshop_notebooks.py
git commit -m "feat(skills): prepare generic ecommerce procedures"
```

### Task 3: Restructure and regenerate the workshop notebooks

**Files:**
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`
- Regenerate: `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`
- Create: `notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb`
- Rename: `notebooks/06_product_mcp_skill_takehome_exercise_phoenix.ipynb` → `notebooks/07_product_mcp_skill_takehome_exercise_phoenix.ipynb`
- Rename: `notebooks/07_ecommerce_composition_takehome_exercise_phoenix.ipynb` → `notebooks/08_ecommerce_composition_takehome_exercise_phoenix.ipynb`
- Rename/update: `notebooks/06_product_mcp_skill_takehome_solution_phoenix.ipynb` → `notebooks/07_product_mcp_skill_takehome_solution_phoenix.ipynb`
- Modify: `README.md`

**Interfaces:**
- Produces: deterministic, output-free source notebooks 05–08.
- Consumes: `skill_preview_markdown`, `load_store_skill`, `load_order_skill_tools`, `get_store_hours`, and generic Product MCP helpers.

- [x] **Step 1: Write failing notebook contracts**

Assert Notebook 05 has exactly three named agent traces, contains no `Step 4`, no `sub_agents=`, no raw full-file Markdown display, and no redundant `order_skill = load_order_skill()` assignment. Assert every instructor run cell begins with `_ = await run_traced_turn(`.

Assert Notebook 06 is complete and contains both:

```python
SkillToolset(
    skills=[order_skill, store_skill],
    additional_tools=[order_mcp_tools, get_store_hours],
)
```

and:

```python
sub_agents=[store_information_specialist, order_specialist]
```

Assert both paths use the same `MIXED_PROMPT`, distinct Phoenix trace names, and no `YOUR TURN` cells. Update distribution expectations to 05, 06, 07, and 08.

- [x] **Step 2: Run notebook contracts and verify RED**

Run: `pytest -q tests/test_mcp_skill_workshop_notebooks.py`

Expected: FAIL on the old numbering, embedded subagent section, raw Skill rendering, old Product names, and missing Notebook 06.

- [x] **Step 3: Correct Notebook 05**

Keep MCP discovery, direct Order MCP, MCP Code, and Order Skill only. Use a natural Code Mode instruction:

```python
instruction=(
    "Help customers answer questions about their orders. Use execute once with "
    "a short Python program. Inside the program, call list_orders first, select "
    "an ID only from those results, and call get_order for full details. End the "
    "program with return, never print, and report missing information plainly."
)
```

Display `Markdown(skill_preview_markdown(...))`, construct only `order_skill_toolset = load_order_skill_tools()`, and assign each traced result to `_` to suppress raw event repr.

- [x] **Step 4: Build completed Notebook 06**

Use one fixed mixed Order + Seattle Downtown store-hours prompt. Part A constructs one agent with `SkillToolset(skills=[order_skill, store_skill], additional_tools=[order_mcp_tools, get_store_hours])`. Part B constructs single-turn Store and Order specialists plus a parent `ecommerce_agent`. Run both with distinct traces and include a compact comparison table for model calls, visible tools, shared/separate context, delegation, tokens, and grounding.

- [x] **Step 5: Renumber and genericize learner notebooks**

Change output constants to 07/08, update fixed prompts and Skill metadata to generic Product names, keep all learner-owned instruction/agent cells blank, and update the deferred solution only enough to use the generic contract. Ensure `write_notebooks()` writes 05, 06, 07, and 08 but not the unlisted solution.

- [x] **Step 6: Regenerate and verify deterministic GREEN**

Run:

```bash
python scripts/build_mcp_skill_workshop_notebooks.py
pytest -q tests/test_mcp_skill_workshop_notebooks.py tests/test_mcp_agent_skills.py tests/test_adk_workshop_versions.py tests/test_store_hours_tool.py
python scripts/build_mcp_skill_workshop_notebooks.py
git diff --exit-code -- notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb notebooks/07_product_mcp_skill_takehome_exercise_phoenix.ipynb notebooks/08_ecommerce_composition_takehome_exercise_phoenix.ipynb
```

Expected: all tests pass and the second generation produces no diff.

- [x] **Step 7: Update workshop README and commit**

Document 05 Order instructor, 06 architecture instructor, 07 Product learner, and 08 after-session composition. Remove stale learner links and commit builder, generated notebooks, tests, and README.

```bash
git add scripts/build_mcp_skill_workshop_notebooks.py tests/test_mcp_skill_workshop_notebooks.py README.md notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb notebooks/07_product_mcp_skill_takehome_exercise_phoenix.ipynb notebooks/08_ecommerce_composition_takehome_exercise_phoenix.ipynb notebooks/07_product_mcp_skill_takehome_solution_phoenix.ipynb
git add -u notebooks/06_product_mcp_skill_takehome_exercise_phoenix.ipynb notebooks/07_ecommerce_composition_takehome_exercise_phoenix.ipynb notebooks/06_product_mcp_skill_takehome_solution_phoenix.ipynb
git commit -m "feat(notebooks): separate ecommerce architecture demo"
```

### Task 4: Rebuild the deck as the approved fifteen-slide story

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/src/deck-model.js`
- Modify: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/verify-deck-browser.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/README.md`
- Regenerate: `presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html`

**Interfaces:**
- Produces: exactly fifteen unique slide records and renderers.
- Preserves: keyboard/swipe navigation, overview, reduced motion, responsive stacking, offline standalone build, and private delivery.

- [x] **Step 1: Write the failing fifteen-slide fixture and behavior contracts**

Encode the exact titles/visual keys from the approved spec. Change hash parsing to `^#([1-9]|1[0-5])$`, End index to 14, overview entries to 15, and invalid hashes to include `#16`.

Add browser assertions for:

- slide 1: one `.agent-anatomy-shell` containing LLM, prompt, tools, loop, session context, and hooks;
- slide 3: `.two-problems-board` with duplicate wrappers and context overload;
- slide 4: three vertical `.agent-wrapper-stack` lanes;
- slide 5: `.agent-context-shell` containing or receiving the schema meter;
- slide 7: no text matching `/\d+ of \d+/`;
- slide 8: the full July prompt and four growing conversation layers;
- slide 11: lightweight versus on-demand Skill tiers and three benefit cards;
- slide 12: Order query → Order Skill selected → Order tools loaded, Product/Store unloaded;
- slide 13: subagent benefits and cost language;
- slide 14: syntax-highlighted `sub_agents=[order_agent, product_agent, store_agent]`; and
- slide 15: equal paths with `.choice-divider`.

- [x] **Step 2: Build the stale artifact and verify RED**

Run: `npm run build && npm test`

Expected: FAIL because the source still publishes twelve slides and lacks the new semantics.

- [x] **Step 3: Implement slides 1–9**

Build agent anatomy inside one boundary, the minimal ADK code, the two-problem transition, vertical duplicate wrappers, schemas visibly entering agent context, MCP publish-once, count-free ADK filtering, the complete two-call Order context-growth sequence, and bounded Order MCP Code.

- [x] **Step 4: Implement slides 10–15**

Build Skill definition, relative two-tier Skill benefits, Order Skill activation, subagent definition/benefits, subagent architecture plus readable parent Python, and the final vertically divided architecture choice. Use `search_products` and `product_details` everywhere.

- [x] **Step 5: Implement responsive and accessibility behavior**

At desktop widths, use the full teaching canvas without oversized empty nodes. At stacked widths, preserve narrative order and convert vertical dividers to horizontal rules. Keep code readable at 1369×1053 and 1600×900, required text non-color-dependent, and all slide content unclipped.

- [x] **Step 6: Build and verify GREEN**

Run:

```bash
npm run build
npm test
npm run test:sites
npm run verify:browser
```

Expected: all fifteen slides pass at three desktop and two stacked viewports, navigation/overview/reduced-motion work, and the standalone artifact performs no network requests.

- [x] **Step 7: Commit the deck**

Commit only the deck source, tests, README, manifest inputs, and generated standalone artifact.

```bash
git add presentations/mcp-skills-subagents-intro/src presentations/mcp-skills-subagents-intro/tests presentations/mcp-skills-subagents-intro/README.md presentations/mcp-skills-subagents-intro/scripts presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
git commit -m "feat(deck): teach MCP boundaries in fifteen slides"
```

### Task 5: Deploy, execute, and refresh private workshop previews

**Files:**
- Update canonical evidence: `docs/superpowers/plans/2026-08-11-mcp-workshop-final-polish.md`
- Update derived private HTML only under: `$HOME/codex-rendered/plans/`
- Preserve disposable executed notebooks only under: `/tmp/mcp-workshop-final-polish/`

**Interfaces:**
- Consumes: Tasks 1–4.
- Produces: verified Cloud Run revision, executed instructor notebooks, verified filled learner copies, and private tailnet previews.

- [x] **Step 1: Run the complete local gate**

Run:

```bash
cd services/ecommerce-demo-api
USE_MEMORY_STORE=true uv run pytest -q test_app.py
cd ../..
pytest -q tests/test_mcp_skill_workshop_notebooks.py tests/test_mcp_agent_skills.py tests/test_adk_workshop_versions.py tests/test_store_hours_tool.py
cd presentations/mcp-skills-subagents-intro
npm run build
npm test
npm run test:sites
npm run verify:browser
cd ../..
! rg -n 'search_walmart_products|get_walmart_product' services/ecommerce-demo-api notebooks/mcp_workshop notebooks/product_takehome skills README.md scripts/build_mcp_skill_workshop_notebooks.py presentations/mcp-skills-subagents-intro/src presentations/mcp-skills-subagents-intro/README.md
```

Expected: every command exits 0. Historical specs/plans are outside the active-identifier scan.

- [x] **Step 2: Redeploy the existing Cloud Run service**

Run `services/ecommerce-demo-api/deploy.sh`. Record the immutable image digest and latest ready revision without printing credentials. Do not create a new service.

- [x] **Step 3: Verify live generic MCP contracts**

Initialize `/mcp`, assert the five exact direct tools and generic server metadata, call `search_products` then `product_details`, and verify nested details. Initialize `/mcp-code`, assert only `execute`, then run one returning Order program and one returning Product program.

- [x] **Step 4: Capture the generic Inspector fallback**

Connect the instructor-only MCP Inspector to the live `/mcp` endpoint and replace `notebooks/assets/mcp-workshop/mcp-inspector-orders.png` with a capture showing `Ecommerce Teaching Demo` and generic Product tools. Regenerate Notebook 05 after replacing the asset.

- [x] **Step 5: Execute notebook verification copies**

Load the main checkout `.env` into a temporary ADK 2.6.3 kernel without copying the file. Execute source copies of Notebooks 05 and 06 top-to-bottom. Fill disposable copies of 07 and 08, execute every code cell, and verify each `force_flush()` succeeds.

For Notebook 05, assert the executed output contains the selected order's status, total, item names, and quantities; contains no `No orders found`; and contains no raw `Event(model_version=` dump.

- [x] **Step 6: Render and safety-scan private previews**

Render successful, stderr-sanitized 05 and 06 outputs plus output-free 07 and 08 learner sources. Render the fifteen-slide deck. Scan HTML for credentials, `/home/npatta01`, disposable paths, old Product tool names, malformed Skill frontmatter, and raw ADK events.

- [x] **Step 7: Verify private delivery**

Update `$HOME/codex-rendered/index.html` with the new 05–08 sequence. Confirm every HTTPS URL returns 200, live SHA-256 hashes match local derived files, and `tailscale serve status` remains tailnet-only with no Funnel.

- [x] **Step 8: Record evidence and commit canonical documentation**

Check every plan step and append test counts, notebook cell counts, Phoenix trace names, Cloud Run revision/digest, and private preview URLs. Commit only this canonical plan update; leave derived HTML and disposable notebooks uncommitted.

```bash
git add docs/superpowers/plans/2026-08-11-mcp-workshop-final-polish.md
git commit -m "docs: record final ecommerce workshop evidence"
```

## Final Verification Evidence — 2026-08-11

- **Cloud Run:** existing service `walmart-demo-api`, ready revision
  `walmart-demo-api-00021-sb5`, 100% traffic, immutable image digest
  `sha256:cab5e41798de88796d324083f7c0c1b40e910bd92e754941d7717ba1eeb6d685`.
- **Live direct MCP:** server title `Ecommerce Teaching Demo`; tools
  `search_products`, `product_details`, `list_orders`, `get_order`, and
  `get_random_animal_fact`. A live Product search-to-details sequence passed.
- **Live MCP Code:** server title `Ecommerce Teaching Demo Code Mode`; only
  `execute` is public. Live returning Order and Product compositions passed.
- **Service tests:** 33 passed. One third-party Pydantic settings warning about
  an unresolved FastMCP `lifespan` forward reference remains non-failing.
- **Workshop tests:** 24 Skill/notebook tests passed; 11 ADK-version and
  store-hours tests passed. A second notebook generation produced no diff.
- **Deck:** 14 model/source/offline/browser tests and 4 Sites packaging tests
  passed. Browser verification covered 15 slides, three desktop viewports, two
  stacked viewports, navigation, overview, reduced motion, and offline runtime.
- **Notebook 05:** 30 cells, 13 code cells, 11 output-bearing code cells.
  Traces: `05-01-order-mcp-agent`, `05-02-order-code-agent`, and
  `05-03-order-skill-agent`.
- **Notebook 06:** 19 cells, 8 code cells, 7 output-bearing code cells. Traces:
  `06-A-ecommerce-skills` and `06-B-ecommerce-subagents`.
- **Disposable learner verification:** filled Notebook 07 had 21 cells, 9 code
  cells, and 6 output-bearing code cells; filled Notebook 08 had 29 cells, 13
  code cells, and 7 output-bearing code cells. Both executed top-to-bottom.
- **Output checks:** Notebook 05 direct MCP, MCP Code, and Skill paths all
  returned `WM-DEMO-1004`; all four verification notebooks contain no raw ADK
  `Event(...)` repr, error output, or `No orders found` regression.
- **Phoenix traces:** all instructor and disposable learner runs flushed to the
  Phoenix project selected by the prepared helper (`npatta01` during this run).
- **Private delivery:** Tailscale Serve reports `tailnet only`; no Funnel is
  configured. Every URL below returned HTTP 200, and the deck's published hash
  matched the committed standalone artifact.

  - `https://npatta01-framework.tail481212.ts.net/plans/mcp-skills-subagents-intro.html`
  - `https://npatta01-framework.tail481212.ts.net/plans/05-orders-mcp-code-skill-instructor-executed.html`
  - `https://npatta01-framework.tail481212.ts.net/plans/06-ecommerce-skills-vs-subagents-instructor-executed.html`
  - `https://npatta01-framework.tail481212.ts.net/plans/07-product-mcp-skill-learner.html`
  - `https://npatta01-framework.tail481212.ts.net/plans/08-ecommerce-composition-after-session.html`
- **Safety scan:** rendered artifacts contain no credential-shaped values,
  project `.env` path, disposable execution path, old Product tool identifiers,
  malformed Order Skill frontmatter, or raw ADK events.
