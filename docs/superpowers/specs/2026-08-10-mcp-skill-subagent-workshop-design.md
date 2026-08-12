# MCP, Skills, and Subagents Workshop Design

## Objective

Extend the current ADK workshop with one instructor-led orders sequel and one product take-home. The material must make three boundaries visible:

1. MCP supplies remote capabilities.
2. An Agent Skill supplies a reusable operating procedure and can activate only the MCP tools named in its metadata.
3. Two single-turn subagents give a root coordinator two explicit ecommerce destinations while the root itself remains a pure router.

The live lesson is 60 minutes. The take-home reuses the existing fixed two-turn product scenario and includes a separate reveal-only solution notebook.

## Version baseline

All active learner-facing setup and runtime material uses these exact versions:

```text
google-adk[mcp]==2.6.3
mcp==1.29.0
google-genai==2.17.0
arize-phoenix-otel==0.17.0
openinference-instrumentation-google-adk==0.1.19
openinference-instrumentation-google-genai==1.4.0
ipywidgets==8.1.8
```

ADK 2.6.3 requires `mcp>=1.24,<2`; MCP 2.0 must not be installed. Existing direct dependencies that are not part of this upgrade remain pinned unless the resolver requires a compatible update.

Current ADK names and patterns are used throughout:

- `McpToolset`, not the deprecated `MCPToolset` alias;
- `SkillToolset(additional_tools=[...])` with skill frontmatter metadata `adk_additional_tools`;
- `sub_agents=[specialist]` plus `mode="single_turn"`, not an explicit `AgentTool` wrapper.

Update active notebooks, notebook builders, shared TLJH installation, active README text, and the editable/standalone Agent Foundations deck. Leave dated files under `docs/superpowers/specs/`, `docs/superpowers/plans/`, and presentation-local historical design folders unchanged.

## Artifacts

Create:

- `notebooks/05_mcp_under_the_hood_instructor.ipynb`
- `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`
- `notebooks/06_product_mcp_skill_takehome_exercise_phoenix.ipynb`
- `notebooks/06_product_mcp_skill_takehome_solution_phoenix.ipynb`
- `notebooks/mcp_workshop/workshop_helpers.py`
- `notebooks/orders_workshop/tools_store.py`
- `scripts/build_mcp_skill_workshop_notebooks.py`
- `skills/order-support/SKILL.md`
- `skills/product-shopping-mcp/SKILL.md`
- `notebooks/assets/mcp-workshop/mcp-inspector-orders.png`
- focused tests for notebook, skill, version, and presentation contracts.

The builder is the deterministic source of all four new notebooks. The product exercise and solution share common cells so wording and runnable setup cannot drift.

## Notebook 05: fully prepared instructor demonstration

The order notebook is a single fully completed instructor artifact. It contains no `YOUR TURN` markers, learner blanks, reveal controls, or duplicate solution variant. The instructor runs the prepared code and teaches from the three Phoenix trace stages. The product take-home is the only student coding exercise.

### Teaching flow and timing

| Time | Section | Outcome |
| --- | --- | --- |
| 0–5 | Recap | Distinguish tools, prompts, skills, MCP, and agents. |
| 5–10 | Inspect MCP | Instructor opens MCP Inspector against the public endpoint; notebook contains a real screenshot fallback. A direct Python MCP client initializes and lists tools, then stops. |
| 10–22 | ADK + MCP | Build an order-filtered `McpToolset`; an ADK agent makes the first real MCP calls. Inspect its Phoenix trace. |
| 22–35 | Skill + MCP | Load the prepared order skill. Its metadata activates only `list_orders` and `get_order`; its procedure supplies list-before-details and grounding rules. Inspect the changed trace. |
| 35–50 | Subagents | Create two ecommerce specialists with `mode="single_turn"`. A tool-free root routes one mixed request to store information and order support, then combines the results. Inspect both nested branches. |
| 50–57 | Compare | Compare the three trace shapes and identify which layer supplied connection, procedure, and isolation. |
| 57–60 | Handoff | Introduce the product take-home. |

The direct MCP client must not call a tool. It uses the public streamable HTTP endpoint and displays discovered names/descriptions only. MCP resources and prompts receive one sentence: they exist, but this lesson focuses on tools.

The `McpToolset` exposes exactly `list_orders` and `get_order`. There is no REST fallback. The fixed order task asks for the most recent July 2026 order, its status, total, and every item name and quantity.

The final fixed prompt asks what time the synthetic Seattle Downtown store closes on Saturday and asks for the same July 2026 order details. The root `support_coordinator` has no direct tools. Its `sub_agents` are:

- `store_information_specialist`, which owns the deterministic local `get_store_hours` function; and
- `order_specialist`, which owns the Skill-backed MCP path.

Both specialists use `mode="single_turn"`, so ADK 2.6.3 exposes them to the coordinator as call-and-return agent tools. The coordinator may invoke both and synthesize one response. The notebook explicitly states that wrapping a trivial deterministic lookup in a model loop is a teaching device for routing clarity; a production design might keep store hours as a direct tool.

Phoenix tracing is flushed after the MCP-agent, skill-backed, and two-specialist coordinator stages. Each trace section states a short prediction before execution and a focused observation checklist afterward.

## Skills

### `order-support`

The prepared skill has no script. Its frontmatter metadata names only `list_orders` and `get_order`. Its procedure requires:

1. explicit inclusive ISO date bounds;
2. `list_orders` before selecting an order;
3. `get_order` before any item-level claim;
4. newest-order selection from returned dates only;
5. explicit reporting of missing fields and tool errors;
6. no invented IDs, dates, statuses, totals, or items.

### `product-shopping-mcp`

The reference solution skill has no script. Its frontmatter metadata names only `search_walmart_products` and `get_walmart_product`. Learners receive a scaffold and complete the search-before-details procedure and metadata in their notebook-local copy. The procedure requires search-result filtering, detail lookup for every selected ID, grounded comparison, and explicit missing-data reporting.

The existing script-backed `skills/product-shopping` directory remains unchanged to preserve Notebook 03's contrast.

## Notebook 06: product take-home

Both notebooks use the existing fixed two-turn scenario:

1. Find two highly rated 55-inch 4K TVs under $400, prioritizing rating and review count.
2. Retrieve both full product records, compare availability, seller, brand, and key specifications, identify missing information, and recommend one.

The exercise has three code exercises:

1. complete and write a notebook-local `product-shopping-mcp/SKILL.md`;
2. create a product-filtered `McpToolset`;
3. connect the MCP toolset through `SkillToolset`, then build the agent and runner.

The two-turn run and Phoenix verification cells are provided so the take-home tests architecture rather than notebook plumbing.

Only the product solution notebook contains reveal controls. It has exactly one `ipywidgets.Button` per code exercise, each labeled exactly `I will sign up for 5K steps`. A click reveals that exercise's complete code as syntax-highlighted text. It does not execute the code, reveal hints, or reveal another exercise.

## MCP Inspector

The instructor runs the official Node-based MCP Inspector on the presenting laptop against the public Cloud Run `/mcp` endpoint. Attendees do not install or run Inspector. The notebook embeds a real captured screenshot as a fallback and labels it as an instructor view.

The live demo stops after tool discovery in Inspector. Actual calls are shown through ADK and Phoenix.

## Active material refresh

- Remove `%pip install` cells and installation instructions from every distributed notebook, including both Notebook 01 variants and the active Notebook 02–06 materials.
- Keep the union of runtime dependencies in `notebooks/requirements.txt`; keep TLJH provisioning aligned with that file so hosted JupyterLab owns installation.
- Update the TLJH shared installation to the exact baseline, including MCP and ipywidgets.
- Update active learner-facing text from broad “ADK 2.x” wording to ADK 2.6.3 where a version is relevant.
- Replace active Agent Foundations `AgentTool` examples and descriptions with the ADK 2.6.3 single-turn subagent pattern. Update stale example model IDs to the workshop's explicit `gemini-3.1-flash-lite` where touched.
- Rebuild the standalone deck from its editable source.
- Keep Notebook 04's teaching behavior and the existing script-backed product skill behavior unchanged; removing redundant notebook-local installation cells is permitted where present.
- Do not redeploy Cloud Run unless endpoint verification demonstrates a compatibility problem.

## Validation

Automated checks must prove:

- the package baseline is consistent across active requirements, builders, and TLJH setup;
- all four new notebooks are valid, deterministic, ordered as tutorials, compile with top-level `await`, and contain no secret-shaped values;
- the order demo contains no learner blanks or duplicate solution artifact;
- product exercise and solution cells remain paired;
- the product solution has exactly three reveal-only buttons with the exact label;
- no distributed notebook contains `%pip install` or `!pip install`, and project requirements cover the imported third-party packages;
- direct MCP discovery contains no `call_tool` invocation;
- order and product `McpToolset` filters are exact;
- both skill files parse with the expected frontmatter metadata and contain no scripts;
- the final root has no direct tools and exposes exactly the `store_information_specialist` and `order_specialist` single-turn subagents;
- active presentation source contains no `AgentTool` and the standalone build matches it;
- the public endpoint initializes and lists the five expected tools;
- ADK 2.6.3 imports and constructs the selected MCP, Skill, and subagent APIs in an isolated environment.

When credentials are available, execute the completed order demo and product solution top-to-bottom and confirm the three order traces plus the two-turn product trace flush to Phoenix. If credentials are unavailable, preserve the exact execution command and report that gap.

## Notebook split and setup-simplification addendum

Separate protocol-level MCP material from the cumulative ADK lesson without fragmenting the ADK progression:

1. `notebooks/05_mcp_under_the_hood_instructor.ipynb` is an instructor-only artifact. It contains the MCP Inspector fallback and a tiny direct Python client that initializes the public server and lists tools without calling one. It contains no ADK agent, Skill, subagent, Phoenix, exercise, or solution flow. Attendees watch this notebook and do not run it.
2. The single completed Notebook 05 demo contains the cumulative ADK arc: filtered `McpToolset`, the prepared Skill, and then two single-turn ecommerce specialists under a pure coordinator. It contains no MCP Inspector, direct `ClientSession` protocol code, or learner blanks.
3. The existing Notebook 06 product exercise/solution pair remains the separate take-home.

Notebook 05 and Notebook 06 must not expose environment, Phoenix instrumentation, path discovery, or shared runner plumbing as learner-facing code. That reusable implementation lives in `notebooks/mcp_workshop/workshop_helpers.py`, following the prepared-library pattern already used by Notebook 04.

The completed order demo and both product notebooks retain concise hosted-environment instructions followed by one collapsed helper-import cell. There is no notebook-local installation cell. The import cell exposes only the names needed by the lesson, such as `Agent`, `InMemoryRunner`, `GOOGLE_MODEL`, `MCP_ENDPOINT`, `PROJECT_NAME`, `repository_root`, `run_traced_turn`, and the tracer provider. `McpToolset`, `SkillToolset`, Agent Skill, and subagent code remain visible because those are the concepts being taught.

The deterministic notebook builder remains the source of all four new notebooks. Tests must verify that the instructor notebook exclusively owns Inspector/direct-protocol discovery, the helper module owns the hidden setup behavior, helper-import cells carry JupyterLab's `jupyter.source_hidden` metadata, saved notebooks match deterministic builds, the order demo has no incomplete workspace, and only the product exercise contains learner blanks. Notebook 04 remains behaviorally unchanged.
