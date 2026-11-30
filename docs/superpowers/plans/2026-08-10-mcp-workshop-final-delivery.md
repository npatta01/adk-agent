# MCP Workshop Final Delivery Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Deliver the verified ecommerce Code Mode service, instructor Orders progression, two-task Product exercise, after-session Ecommerce exercise, and aligned twelve-slide workshop deck for tomorrow.

**Architecture:** Extend the existing `/mcp-code` endpoint without changing its one-tool public surface, then expose small prepared helper interfaces to generated notebooks. Keep learner work limited to system instructions, agent wiring, a scaffolded Product Skill, ecommerce composition, and trace analysis; all transport, credentials, runners, and cleanup remain in helpers. Finish by deploying the service, executing filled verification copies, and refreshing only the authorized private tailnet previews.

**Tech Stack:** Python 3.13, FastAPI, FastMCP Code Mode, Monty sandbox, Google ADK 2.6.3, MCP 1.29.0, nbformat/nbclient, Phoenix/OpenTelemetry, React 19, Vite 6, Node test runner, Puppeteer, Cloud Run, Tailscale Serve.

## Global Constraints

- `/mcp-code` exposes exactly one visible tool: `execute(code)`.
- Prepared Code Mode tools are exactly `list_orders`, `get_order`, `search_walmart_products`, and `get_walmart_product`.
- Preserve the ten-second timeout, fifty-megabyte memory limit, and six-call limit.
- Keep `/mcp` behavior unchanged.
- Notebook 05 is fully completed instructor material and includes direct Order MCP, Order MCP Code, Order Skill, and the short subagent demonstration.
- Notebook 06 provides the fixed user prompt; learners write Product system instructions, direct Agent wiring, the scaffolded Product Skill procedure, and Skill-backed Agent wiring.
- Notebook 06 uses the same direct Product tools and fixed prompt in both tasks; MCP Code is not part of the learner comparison.
- Do not revise or publish the Product reveal-only solution notebook today.
- Notebook 07 provides the Order agent and Order Skill; learners implement both Product+Order subagents and Product+Order Skills, then answer Phoenix trace questions.
- Distributed learner notebooks remain output-free; filled copies exist only under a disposable verification directory.
- Keep the deck at exactly twelve slides with hashes `#1` through `#12`.
- Do not add pip-install cells, public hosting, Tailscale Funnel, or ADK `AgentTool`.
- Never copy `.env` files or credential values into notebooks, HTML, tests, logs, or commits.

---

### Task 1: Generalize the bounded Code Mode service to ecommerce

**Files:**
- Modify: `services/ecommerce-demo-api/test_app.py`
- Modify: `services/ecommerce-demo-api/code_mode_mcp_server.py`
- Modify: `services/ecommerce-demo-api/app.py`
- Modify: `services/ecommerce-demo-api/README.md`

**Interfaces:**
- Consumes: `ProductService.search(query)`, `ProductService.get(product_id)`, `OrdersService.list(start_date, end_date)`, and `OrdersService.get(order_id)`.
- Produces: `create_ecommerce_code_mode_server(products, orders) -> FastMCP`.
- Produces: `/mcp-code` with visible tool set `{"execute"}` and four prepared internal tools.

- [x] **Step 1: Write failing ecommerce Code Mode tests**

Replace the product-only fixture with deterministic Product and Order services. Add a test whose program calls both Order tools:

```python
@pytest.mark.asyncio
async def test_code_mode_exposes_only_execute_and_chains_order_tools():
    code = '''
orders = await call_tool(
    "list_orders",
    {"start_date": "2026-07-01", "end_date": "2026-07-31"},
)
order_id = orders[0]["order_id"]
return await call_tool("get_order", {"order_id": order_id})
'''
    async with ecommerce_code_mode_session(products, orders) as session:
        listed = await session.list_tools()
        result = await session.call_tool("execute", {"code": code})
    assert {tool.name for tool in listed.tools} == {"execute"}
    assert result.isError is False
    assert orders.calls == [
        ("list", "2026-07-01", "2026-07-31"),
        ("get", "WM-DEMO-1004"),
    ]
```

Retain the existing Product chaining, call-limit, timeout, invalid-code, and sanitized-error assertions. Add parameter validation cases for missing order IDs and malformed ISO dates.

- [x] **Step 2: Run the focused service tests and verify RED**

Run: `pytest -q services/ecommerce-demo-api/test_app.py -k 'code_mode or mcp_routes'`

Expected: FAIL because `create_ecommerce_code_mode_server` and Order dispatch do not exist.

- [x] **Step 3: Implement the ecommerce Code Mode dispatcher**

Rename `ProductCodeMode` to `EcommerceCodeMode`. Inject both services and dispatch exactly four names:

```python
if tool_name == "list_orders":
    start_date = parse_optional_date(params.get("start_date"), "start_date")
    end_date = parse_optional_date(params.get("end_date"), "end_date")
    return orders.list(start_date, end_date)
if tool_name == "get_order":
    order_id = require_non_empty_string(params, "order_id")
    return orders.get(order_id)
```

Keep Product dispatch unchanged, update the execute description, and preserve the sandbox and error limits.

- [x] **Step 4: Wire the generalized server into FastAPI**

In `app.py`, construct:

```python
ecommerce_code_mcp = create_ecommerce_code_mode_server(products, orders)
```

Mount its stateless HTTP app at the existing `/mcp-code` route and include it in the application lifespan.

- [x] **Step 5: Run the complete service suite and verify GREEN**

Run: `pytest -q services/ecommerce-demo-api/test_app.py`

Expected: all service tests pass, including unchanged direct `/mcp` contracts.

- [x] **Step 6: Update service documentation and commit**

Document all four prepared tools and existing limits in the README, then commit only the service files:

```bash
git add services/ecommerce-demo-api/code_mode_mcp_server.py services/ecommerce-demo-api/app.py services/ecommerce-demo-api/test_app.py services/ecommerce-demo-api/README.md
git commit -m "feat: support ecommerce tools in MCP Code Mode"
```

### Task 2: Deepen the prepared workshop helper interface

**Files:**
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`
- Modify: `notebooks/mcp_workshop/workshop_helpers.py`
- Modify: `notebooks/product_takehome/product-shopping-code/SKILL.md`

**Interfaces:**
- Produces: `load_order_mcp_tools() -> McpToolset`.
- Produces: `load_order_code_tools() -> McpToolset`.
- Produces: `load_product_mcp_tools() -> McpToolset`.
- Produces: `load_product_skill_tools(skill_dir: Path) -> SkillToolset`.
- Produces: `load_order_skill() -> Skill`, `make_order_agent() -> Agent`, and `load_order_skill_tools() -> SkillToolset`.
- Produces: `make_workshop_runner(agent: Agent, app_name: str) -> InMemoryRunner`.
- Produces: `close_workshop_tools() -> None`.

- [x] **Step 1: Write failing helper contract tests**

Add a subprocess contract that imports the helper and asserts exact tool visibility without making a model call:

```python
order_direct = await load_order_mcp_tools().get_tools()
order_code = await load_order_code_tools().get_tools()
product_direct = await load_product_mcp_tools().get_tools()
assert {tool.name for tool in order_direct} == {"list_orders", "get_order"}
assert {tool.name for tool in order_code} == {"execute"}
assert {tool.name for tool in product_direct} == {
    "search_walmart_products", "get_walmart_product"
}
```

Add a local Skill fixture declaring the two direct Product tools and assert they appear only after `load_skill`. Add a backward-compatibility fixture declaring `execute` so the deferred solution can still resolve the Code Mode tool without changing its notebook today.

- [x] **Step 2: Run the helper tests and verify RED**

Run: `pytest -q tests/test_mcp_skill_workshop_notebooks.py -k 'helper or prepared'`

Expected: FAIL because the new loaders and close function do not exist.

- [x] **Step 3: Implement cached toolset loaders**

Store one shared instance per connection. Direct loaders connect to `/mcp` with exact filters; `load_order_code_tools()` connects to `/mcp-code` filtered to `execute`.

Implement `load_product_skill_tools(skill_dir)` by reading the Skill metadata:

- if `adk_additional_tools` contains `execute`, supply the Code Mode toolset for deferred-solution compatibility;
- otherwise supply the direct Product toolset.

Do not infer any other tool names.

- [x] **Step 4: Provide completed Order components**

`load_order_skill()` loads `skills/order-support`. `make_order_agent()` returns `order_agent` with `mode="single_turn"`, fixed grounded Order instructions, and the direct Order MCP toolset. `load_order_skill_tools()` supplies that Skill with the direct Order toolset for the completed instructor path.

- [x] **Step 5: Replace the Product Skill scaffold metadata and procedure blanks**

The scaffold metadata declares:

```yaml
metadata:
  adk_additional_tools:
    - search_walmart_products
    - get_walmart_product
```

Keep five concise `YOUR TURN` procedure lines matching the approved search, ID preservation, detail retrieval, grounded comparison, and missing/error handling checklist.

- [x] **Step 6: Implement one cleanup boundary and verify GREEN**

`close_workshop_tools()` closes every non-null shared toolset once and resets all globals. Run:

`pytest -q tests/test_mcp_skill_workshop_notebooks.py -k 'helper or prepared'`

Expected: all focused helper tests pass.

- [x] **Step 7: Commit the helper boundary**

```bash
git add notebooks/mcp_workshop/workshop_helpers.py notebooks/product_takehome/product-shopping-code/SKILL.md tests/test_mcp_skill_workshop_notebooks.py
git commit -m "feat: prepare direct MCP and Skill workshop helpers"
```

### Task 3: Rebuild the instructor Orders and learner Product notebooks

**Files:**
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Regenerate: `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`
- Regenerate: `notebooks/06_product_mcp_skill_takehome_exercise_phoenix.ipynb`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`
- Modify: `README.md`

**Interfaces:**
- Consumes: Task 2 helper functions and fixed endpoint constants.
- Produces: deterministic output-free source notebooks generated by the builder.

- [x] **Step 1: Replace outdated notebook tests with the approved learner ownership**

Write contracts that assert:

- Notebook 05 contains MCP discovery, direct Order, Order Code Mode, Order Skill, and subagent stages with four named traces;
- Notebook 06 contains a fixed non-empty Product prompt in setup;
- Notebook 06 contains two editable system-instruction cells and two editable Agent-construction cells;
- Notebook 06 does not ask learners to write a user prompt;
- Task 1 uses the two direct Product MCP tools;
- Task 2 uses a scaffolded Skill declaring those same two tools; and
- the solution notebook is neither regenerated nor required by today's builder contract.

- [x] **Step 2: Run the notebook contracts and verify RED**

Run: `pytest -q tests/test_mcp_skill_workshop_notebooks.py -k 'orders_demo or product_exercise or deterministic or tutorial'`

Expected: FAIL on missing Order Code Mode and the old Product prompt/Code Mode exercise.

- [x] **Step 3: Consolidate discovery into Notebook 05**

Move the direct Python MCP discovery cells from `build_mcp_under_the_hood_notebook()` into the opening of `build_orders_demo_notebook()`. Keep the Inspector fallback instructor-only and stop listing the standalone under-the-hood notebook as a learner artifact.

- [x] **Step 4: Add the completed Order Code Mode stage**

Build `order_code_agent` with `load_order_code_tools()` and fixed instructions requiring one generated program. Run the unchanged Order prompt under trace name `05-02-order-code-agent`; renumber the Skill and subagent traces to `05-03` and `05-04`.

- [x] **Step 5: Rebuild Product Task 1**

Provide `PRODUCT_PROMPT` as a fixed constant. Add a Markdown checklist, then learner cells:

```python
PRODUCT_DIRECT_INSTRUCTIONS = ""  # YOUR TURN
product_mcp_tools = load_product_mcp_tools()
product_agent = Agent(
    name="product_agent",
    model=GOOGLE_MODEL,
    instruction=PRODUCT_DIRECT_INSTRUCTIONS,
    tools=[product_mcp_tools],
)
```

The validation checks non-empty instructions and complete Agent wiring without comparing exact prose.

- [x] **Step 6: Rebuild Product Task 2**

Keep the external scaffold edit, then add:

```python
PRODUCT_SKILL_INSTRUCTIONS = ""  # YOUR TURN
product_skill_tools = load_product_skill_tools(PRODUCT_SKILL_DIR)
product_skill_agent = Agent(
    name="product_skill_agent",
    model=GOOGLE_MODEL,
    instruction=PRODUCT_SKILL_INSTRUCTIONS,
    tools=[product_skill_tools],
)
```

Run the same fixed prompt and add Markdown trace-answer cells. Do not add reveal buttons.

- [x] **Step 7: Regenerate and verify GREEN**

Run:

```bash
python scripts/build_mcp_skill_workshop_notebooks.py
pytest -q tests/test_mcp_skill_workshop_notebooks.py
```

Expected: deterministic generation and all notebook contracts pass; the deferred solution file remains byte-for-byte unchanged.

- [x] **Step 8: Update README roles and commit**

Label Notebook 05 Instructor, Notebook 06 Learner, and Notebook 07 After-session. Do not list the standalone under-the-hood or deferred solution as learner work.

```bash
git add scripts/build_mcp_skill_workshop_notebooks.py notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb notebooks/06_product_mcp_skill_takehome_exercise_phoenix.ipynb tests/test_mcp_skill_workshop_notebooks.py README.md
git commit -m "feat: rebuild Orders and Product workshop notebooks"
```

### Task 4: Add the after-session Ecommerce composition exercise

**Files:**
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Create: `notebooks/07_ecommerce_composition_takehome_exercise_phoenix.ipynb`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`
- Modify: `README.md`

**Interfaces:**
- Consumes: provided `make_order_agent()`, `load_order_skill_tools()`, direct Product helpers, and the learner's Product Skill path.
- Produces: one output-free learner notebook with two runnable architecture workspaces and trace questions.

- [x] **Step 1: Write the failing Ecommerce notebook contract**

Assert the generated notebook:

- imports and constructs the provided `order_agent` and Order Skill toolset;
- leaves `product_agent`, Product Skill, both `ecommerce_agent` definitions, and parent instructions as learner-owned workspaces;
- uses `mode="single_turn"` and `sub_agents=[order_agent, product_agent]` in Part A;
- uses Order and Product Skills in one `SkillToolset`/agent boundary in Part B;
- runs the same fixed mixed prompt twice under distinct Phoenix trace names; and
- includes all eight trace questions from the specification as Markdown answer prompts.

- [x] **Step 2: Run the Ecommerce contract and verify RED**

Run: `pytest -q tests/test_mcp_skill_workshop_notebooks.py -k ecommerce`

Expected: FAIL because Notebook 07 and its builder do not exist.

- [x] **Step 3: Build Part A with provided Order ownership**

The setup calls `order_agent = make_order_agent()`. Students provide Product instructions/agent, then wire:

```python
ecommerce_subagent_agent = Agent(
    name="ecommerce_agent",
    model=GOOGLE_MODEL,
    instruction=ECOMMERCE_SUBAGENT_INSTRUCTIONS,
    sub_agents=[order_agent, product_agent],
)
```

Both specialists use `mode="single_turn"`; the parent owns no direct domain tools.

- [x] **Step 4: Build Part B with provided Order Skill ownership**

The setup calls `order_skill = load_order_skill()` and provides the direct Order toolset. Students load their Product Skill, write parent instructions, and construct one `SkillToolset` with `skills=[order_skill, product_skill]` and `additional_tools=[order_mcp_tools, product_mcp_tools]` so only activated domain tools appear.

- [x] **Step 5: Add execution and trace-analysis cells**

Use one fixed mixed Product+Order request for both traces. Add Markdown response areas for model calls, delegation, context/tool visibility, tokens, context leakage, grounding, small-agent choice, and scaled-domain choice.

- [x] **Step 6: Regenerate, verify GREEN, and commit**

Run:

```bash
python scripts/build_mcp_skill_workshop_notebooks.py
pytest -q tests/test_mcp_skill_workshop_notebooks.py
```

Then commit:

```bash
git add scripts/build_mcp_skill_workshop_notebooks.py notebooks/07_ecommerce_composition_takehome_exercise_phoenix.ipynb tests/test_mcp_skill_workshop_notebooks.py README.md
git commit -m "feat: add ecommerce composition take-home"
```

### Task 5: Finish the twelve-slide context and architecture visuals

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/verify-deck-browser.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/browser-deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`
- Regenerate: `presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html`

**Interfaces:**
- Consumes: the already-committed twelve-slide model and fixture.
- Produces: reviewed DOM semantics and responsive visuals for slides 1, 4, 7, 8, 10, and 12.

- [x] **Step 1: Write failing rendered-behavior assertions**

Extend the Puppeteer verifier to assert:

- slide 1 contains `.agent-parts-box .agent-shell`;
- slide 4 contains `.company-tool-catalog`, Product Search, Store, and Recipe groups, and no animal copy;
- slide 7 contains `.context-growth-board` and `Intermediate results enter agent context`;
- slide 8 contains `Intermediate payloads stay inside execution` and `One final result returns`;
- slide 10 contains `Available Skills`, `Loaded for this order question`, and `Not loaded` states; and
- slide 12 contains `.choice-divider` between equal paths.

Update overview/mobile/code indices and text from eleven to twelve.

- [x] **Step 2: Build the stale artifact and verify RED**

Run:

```bash
npm run build
npm test
```

Expected: browser contract fails on the missing reviewed DOM semantics.

- [x] **Step 3: Implement the six reviewed visuals**

Use compact semantic markup and existing domain colors. Slide 8's code must use Order `list_orders` then `get_order`. Slide 10 must show discovery as lightweight and only the selected Skill's full context/tools active. Slide 12 uses a three-column layout: equal Skill path, visible divider, equal subagent path.

- [x] **Step 4: Implement responsive behavior**

At the mobile breakpoint, stack Agent rows and grouped tools, convert context growth to a vertical sequence, and turn `.choice-divider` into a horizontal rule. Preserve readable code without horizontal scrolling.

- [x] **Step 5: Run deck verification and commit**

Run:

```bash
npm run build
npm test
npm run test:sites
npm run verify:browser
```

Expected: all deck and browser checks pass for twelve slides.

```bash
git add presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx presentations/mcp-skills-subagents-intro/src/styles.css presentations/mcp-skills-subagents-intro/tests presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
git commit -m "feat: align MCP deck with final workshop"
```

### Task 6: Deploy and run the integrated workshop

**Files:**
- Update derived private HTML only under: `$HOME/codex-rendered/plans/`
- Preserve disposable executed notebooks only under: `/tmp/mcp-workshop-verification/`

**Interfaces:**
- Consumes: Tasks 1–5.
- Produces: verified Cloud Run MCP surfaces, executed instructor/reference evidence, output-free learner notebooks, and private tailnet previews.

- [x] **Step 1: Run the complete local verification gate**

Run:

```bash
pytest -q services/ecommerce-demo-api/test_app.py
pytest -q tests/test_mcp_skill_workshop_notebooks.py tests/test_mcp_agent_skills.py tests/test_adk_workshop_versions.py
cd presentations/mcp-skills-subagents-intro && npm run build && npm test && npm run test:sites && npm run verify:browser
```

Expected: all commands exit 0.

- [x] **Step 2: Redeploy the existing teaching service**

Use the repository's existing digest-pinned deployment script/workflow. Do not create a new service or public endpoint. Record the deployed revision and image digest without printing credentials.

- [x] **Step 3: Verify the live MCP contracts**

Against the configured Cloud Run URL:

- `/mcp` lists the unchanged direct tools;
- `/mcp-code` lists exactly `execute`;
- one Order Code Mode program succeeds; and
- one Product Code Mode program succeeds.

- [x] **Step 4: Execute notebook verification copies**

Load the main project `.env` into the disposable execution process only. Execute Notebook 05 top-to-bottom. Create filled copies of Notebooks 06 and 07 under `/tmp/mcp-workshop-verification/`, execute every code cell, and confirm each named Phoenix flush succeeds. Never write outputs back to learner source notebooks.

- [x] **Step 5: Validate learner distribution safety**

Assert Notebooks 06 and 07 have zero execution counts/outputs, compile all code cells, contain no secret-shaped values, and retain obvious learner workspaces with accessible instructions.

- [x] **Step 6: Refresh private previews**

Render executed Notebook 05 and clearly labeled output-free learner Notebooks 06 and 07. Do not list the standalone under-the-hood notebook or Product solution. Refresh the twelve-slide deck. Scan rendered HTML for credentials and local paths.

- [x] **Step 7: Verify private delivery**

Confirm all intended HTTPS URLs return 200, live files match local derived copies, and `tailscale serve status` remains tailnet-only with no Funnel.

- [x] **Step 8: Record final evidence**

Update this plan's checkboxes and add a short verification appendix with test counts, deployed revision, notebook execution counts, and preview URLs. Commit only canonical repository documentation; derived HTML and disposable executed notebooks remain uncommitted.

## Verification Appendix — 2026-08-11

- Service: 26 tests passed with the memory store. A live-run regression exposed a recursive Product response schema that ADK 2.6.3 forwarded to Gemini; commit `f59a783` replaces only the recursive schema types with shallow object schemas while retaining nested runtime data.
- Workshop contracts: 29 tests passed across notebook structure, MCP Skills, and pinned ADK versions.
- Deck: 14 deck tests and 4 Sites-worker tests passed; browser verification passed all 12 slides at three desktop and two stacked viewports.
- Deployment: Cloud Run revision `walmart-demo-api-00020-gkm`, immutable image `sha256:8ee9fb6590987f2bce0a45ba05709262fb897205bd213d34bd786158da920d68`.
- Live MCP: `/mcp` exposed the five expected direct tools; `/mcp-code` exposed only `execute`; Order and Product Code Mode programs both succeeded. A focused Gemini probe accepted the simplified `get_walmart_product` schema.
- Notebook execution: Notebook 05 ran 16/16 code cells; a filled disposable Notebook 06 ran 9/9; a filled disposable Notebook 07 ran 13/13. No execution outputs were written back to learner sources.
- Private previews:
  - `https://npatta01-framework.tail481212.ts.net/plans/mcp-skills-subagents-intro.html`
  - `https://npatta01-framework.tail481212.ts.net/plans/05-orders-mcp-skill-subagents-demo-executed.html`
  - `https://npatta01-framework.tail481212.ts.net/plans/06-product-mcp-skill-learner.html`
  - `https://npatta01-framework.tail481212.ts.net/plans/07-ecommerce-composition-after-session.html`
- Delivery safety: all preview URLs and the portal returned HTTP 200; HTML scans found no credential-shaped values or local paths; Tailscale Serve remained tailnet-only with no Funnel.
