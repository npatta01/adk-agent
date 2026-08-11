# MCP Workshop Final Notebook and Deck Design

**Date:** 2026-08-10

**Status:** Approved conversational design; awaiting written-spec review

## Objective

Prepare tomorrow's MCP workshop around one coherent progression:

1. the instructor demonstrates Orders with direct MCP, MCP Code, a Skill, and a short subagent example;
2. participants build a Product agent first with direct MCP and then with a Skill that activates the same tools;
3. after the session, participants build both ecommerce composition architectures and compare their Phoenix traces; and
4. the slide deck explains the same direct-call, Code Mode, Skill, and subagent boundaries.

Only the Product and Ecommerce notebooks are learner deliverables. Instructor and solution/reference artifacts must be labeled and distributed separately so participants do not mistake every notebook for required work.

## Artifact inventory

### Instructor material

- `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`
  - the one live instructor notebook;
  - absorbs the useful MCP-under-the-hood discovery material;
  - fully completed and executed before the workshop.
- `notebooks/05_mcp_under_the_hood_instructor.ipynb`
  - no longer listed as a separate workshop deliverable;
  - retain its source until the consolidated Orders notebook is verified, then leave it unlisted rather than deleting it during this deadline-bound change.

### Learner material

- `notebooks/06_product_mcp_skill_takehome_exercise_phoenix.ipynb`
  - one two-task Product exercise;
  - intentionally output-free when distributed.
- `notebooks/07_ecommerce_composition_takehome_exercise_phoenix.ipynb`
  - one after-session exercise in which students implement both composition architectures;
  - intentionally output-free when distributed.

### Deferred material

- `notebooks/06_product_mcp_skill_takehome_solution_phoenix.ipynb`
  - do not revise today;
  - preserve the existing reveal-only file for later cleanup;
  - do not publish or present it as part of tomorrow's learner path.

## Service design: ecommerce MCP Code

The existing `/mcp-code` surface is product-only. Extend it into one bounded ecommerce Code Mode surface while preserving its public shape:

```text
POST /mcp-code
visible tools: execute(code)
prepared internal tools:
  - list_orders
  - get_order
  - search_walmart_products
  - get_walmart_product
```

The generated program may use only `await call_tool(name, arguments)`. It receives no arbitrary network, filesystem, environment, or subprocess capability. Preserve the current limits unless tests prove a change is required:

- ten-second execution timeout;
- fifty-megabyte memory limit; and
- six internal tool calls per execution.

Rename product-specific implementation types and copy to ecommerce terminology. The execute description must list all four prepared tools and their required arguments. Unknown tools, invalid arguments, excessive calls, timeouts, and invalid code must return bounded errors without traceback or local-path disclosure.

The direct `/mcp` surface remains unchanged. It continues to publish the direct Product, Order, and existing demonstration tools.

Redeploy the existing teaching service only after local tests pass. Verify both `/mcp` and `/mcp-code` against the deployed Cloud Run URL before executing notebooks.

## Notebook 05: instructor Orders progression

Use one fixed synthetic order request throughout the direct, Code Mode, and Skill comparisons:

> Find my most recent order from July 1 through July 31, 2026. Tell me its status, total, and every item's name and quantity.

### Opening: MCP under the hood

Keep setup collapsed. Show only the Python MCP client code needed to:

1. connect to `/mcp`;
2. initialize a session; and
3. list tool names, descriptions, and schemas.

The instructor can additionally show MCP Inspector outside the notebook. Participants do not install or run Inspector.

### Step 1: direct Order MCP agent

Create an `McpToolset` against `/mcp` filtered to exactly:

- `list_orders`; and
- `get_order`.

Build and run the completed direct order agent. Flush the named Phoenix trace.

### Step 2: Order MCP Code agent

Create a second `McpToolset` against `/mcp-code` filtered to `execute`. Build a completed order Code Mode agent whose instruction requires one bounded program that:

1. calls `list_orders` for the date range;
2. selects the most recent returned order;
3. calls `get_order` with that exact ID; and
4. returns one compact final object.

Run the same fixed order request. Explain that the generated code and one final result enter agent context, while intermediate order-list and order-detail payloads remain inside execution. Do not claim Code Mode uses zero tokens.

### Step 3: Order Skill conversion

Use the existing complete `skills/order-support/SKILL.md`. The Order Skill activates the same two direct Order tools through `adk_additional_tools`. Keep the user request unchanged and run a third named trace.

### Step 4: short subagent example

Retain the completed coordinator demonstration, but keep it short. It foreshadows the after-session Ecommerce exercise rather than becoming another participant task.

### Instructor trace prompts

After the direct and Code Mode runs, ask the audience to identify:

- how many tool schemas the agent saw;
- how many tool responses entered the model context;
- where generated code appears;
- which trace used more input and output tokens; and
- whether each final answer remained grounded in returned fields.

## Notebook 06: Product learner exercise

Use one fixed, provided synthetic request for both tasks. Participants do not write the user prompt. Use the existing two-product television comparison scenario or another deterministic scenario verified against the deployed teaching data.

Hide transport, credential loading, Phoenix setup, runner boilerplate, and cleanup in `notebooks/mcp_workshop/workshop_helpers.py`. Do not add pip-install cells.

### Learner Task 1: direct Product MCP agent

Provide a prepared Product `McpToolset` against `/mcp`, filtered to exactly:

- `search_walmart_products`; and
- `get_walmart_product`.

Participants must:

1. write the Product agent's system instructions;
2. construct the ADK `Agent` with the provided model and prepared direct MCP toolset; and
3. run the fixed prompt through the prepared traced runner.

The instructions checklist asks them to search before details, preserve returned IDs, retrieve full records, compare only returned fields, report missing data, and never invent facts. The notebook checks that their instruction is non-empty and that the Agent is wired to the prepared toolset; it must not grade exact prose.

### Learner Task 2: Skill-backed Product agent

Use a scaffolded `SKILL.md` stored outside the notebook. Metadata, name, description, and tool declarations are provided. Participants complete a short procedure covering:

1. search before detail retrieval;
2. selecting returned product IDs;
3. retrieving both full records;
4. comparing only returned fields; and
5. handling missing data and errors without guessing.

The Skill declares the same two direct Product tools used in Task 1 through `adk_additional_tools`. Do not introduce MCP Code in this learner comparison.

Participants must:

1. complete the scaffolded Skill procedure;
2. write Skill-aware system instructions;
3. construct the Skill-backed Product agent; and
4. run the same fixed prompt.

The comparison changes only how procedure and tool activation are packaged. It does not change the underlying Product tools or user request.

### Product trace questions

Ask learners to record answers in Markdown cells:

- When did the Skill load?
- Which Product tools appeared before and after activation?
- How many model calls and tool calls occurred in each run?
- How did input/output token usage differ?
- Did either run use search snippets as if they were full product records?
- Which instructions belong in the system prompt versus the reusable Skill?

## Notebook 07: Ecommerce after-session exercise

This notebook is learner-facing and requires both architectures. It is not a live-session requirement.

Use one fixed mixed request containing an Order question and a Product question. Keep the request identical for both architectures.

### Provided Order components

Provide completed, importable components:

- `order_agent` with its direct Order MCP tools;
- the complete Order Skill;
- the Order Skill toolset and direct MCP wiring; and
- synthetic Order prompts and validation helpers.

Students must not reimplement the Order domain.

### Part A: specialist subagents

Students reuse their completed `product_agent` from Notebook 06 and combine it with the provided `order_agent`:

```text
ecommerce_agent
  -> order_agent
  -> product_agent
```

The parent owns the user conversation and delegates bounded work. Each specialist owns its own instructions, tools, context, and model loop. Students write the parent instructions and wire both specialists through ADK `sub_agents` using the supported `mode="single_turn"` pattern.

### Part B: one agent with two Skills

Students reuse their completed Product Skill and combine it with the provided Order Skill:

```text
ecommerce_agent
  -> order-support Skill
  -> product-shopping Skill
```

The single agent owns one prompt, one conversation context, and one model loop. It loads only the Skill and dynamically declared domain tools required by the current work. Students write the ecommerce system instructions and wire the two Skills plus their prepared additional toolsets.

### Ecommerce trace questions

Require written answers in Markdown cells:

- How many model calls occurred in each architecture?
- Where did delegation appear in the subagent trace?
- Which instructions and tools entered each context?
- Which architecture used more input and output tokens?
- Did Product context enter Order specialist work, or vice versa?
- Did the parent combine grounded results without inventing fields?
- Which architecture would the learner choose for a small stable agent?
- Which architecture would the learner choose as more domains and domain-specific policies are added?

The notebook provides checks for construction and execution but does not prescribe one architecture as universally superior. The teaching recommendation is:

- direct/Skill composition is simpler when one agent can safely own the work; and
- specialist subagents are preferable when domains require isolated prompts, tools, context, or independent reasoning loops.

## Helper interfaces

Extend `notebooks/mcp_workshop/workshop_helpers.py` with these prepared interfaces:

- `load_order_mcp_tools()` returns the shared direct Order `McpToolset`;
- `load_order_code_tools()` returns the shared `/mcp-code` toolset filtered to `execute`;
- `load_product_mcp_tools()` returns the shared direct Product `McpToolset`;
- `load_product_skill_tools(skill_dir)` loads a Product Skill backed by the same direct Product toolset;
- `load_order_skill()` returns the complete Order Skill definition used by Notebook 07;
- `make_order_agent()` returns the completed single-turn direct-MCP `order_agent` used by Notebook 07;
- `load_order_skill_tools()` returns the completed Order Skill toolset used by Notebook 07;
- `make_workshop_runner(agent, app_name)` creates a traced runner with an explicit stable app name; and
- `close_workshop_tools()` closes and resets every shared MCP connection safely.

The helpers may expose constants for the fixed user prompts. They must not expose credential values, print secrets, or hide learner-owned system instructions.

## Slide alignment

Keep the approved twelve-slide deck and implement the pending reviewed visuals:

1. a large vertical Agent box containing LLM, prompt, and tools;
2. a larger grouped ecommerce tool catalog without animal facts;
3. a direct-call slide showing `list_orders` and `get_order` intermediate results growing context;
4. an Order MCP Code slide showing generated code, bounded intermediate work, and one final returned result;
5. an on-demand Skills slide showing unused Skill instructions/tools remain unloaded; and
6. a final side-by-side ecommerce diagram with a strong divider:
   - one agent with Order and Product Skills; and
   - one parent with Order and Product subagents.

The slide copy and notebook terminology must use the same names: `ecommerce_agent`, `order_agent`, `product_agent`, Order Skill, and Product Skill.

## Execution and preview policy

- Execute the instructor Orders notebook end to end and preserve a disposable executed copy for verification.
- Keep learner exercise source notebooks output-free.
- Build internal filled reference copies of Notebooks 06 and 07 only for automated/end-to-end verification; do not publish those as learner solutions today.
- Browser previews of instructor material must show executed outputs.
- Browser previews of learner material must be labeled `Exercise — intentionally not executed`.
- Do not render or list every internal/reference notebook on the learner portal.

## Verification

### Service

- Unit-test all four internal Code Mode tools.
- Verify direct prepared-tool calls are unavailable outside `execute` on `/mcp-code`.
- Verify call limits, timeout, invalid arguments, unknown tools, invalid code, and sanitized errors.
- Verify the existing direct `/mcp` contract remains unchanged.
- After redeploy, list tools and execute one Order program plus one Product program against the live endpoint.

### Notebooks and helpers

- Compile every code cell.
- Assert Product fixed prompts are provided and learner system instructions remain editable.
- Assert Product Task 1 and Task 2 use the same direct tool names and same user prompt.
- Assert Notebook 07 provides Order components and requires both architectures.
- Execute Notebook 05 end to end with the project environment.
- Execute filled disposable copies of Notebooks 06 and 07 end to end.
- Confirm Phoenix flush succeeds for every named run.
- Confirm distributed learner notebooks contain no outputs or secrets.

### Slides

- Preserve the exact twelve-slide fixture and `#1` through `#12` navigation.
- Verify Python syntax highlighting on the ADK and MCP Code slides.
- Run desktop checks at 1600×900 and 1333×1053.
- Run mobile, navigation, overview, reduced-motion, capture, and offline checks.
- Visually inspect all twelve slides and specifically reject an undersized tool catalog, unclear Skill activation, or missing architecture divider.
- Run the privacy scan before refreshing the private tailnet preview.

## Today’s explicit non-goals

- Do not revise the Product reveal-only solution notebook.
- Do not add pip-install cells.
- Do not require participants to run MCP Inspector.
- Do not create a public deployment or Tailscale Funnel.
- Do not publish filled learner solutions.
- Do not introduce ADK `AgentTool`; use the repository's verified `sub_agents` pattern.
