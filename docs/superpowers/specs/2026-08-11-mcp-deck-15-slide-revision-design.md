# MCP Workshop Final Polish: Service, Notebooks, and 15-Slide Deck

**Date:** 2026-08-11  
**Status:** Approved concept; awaiting written-spec review  
**Artifacts:** `services/ecommerce-demo-api/`, `notebooks/`, and `presentations/mcp-skills-subagents-intro/`

## Objective

Finish the workshop as one coherent generic ecommerce story across the deployed MCP service, instructor and learner notebooks, and slides. Remove learner-facing Walmart branding, correct the Order MCP Code failure exposed by the executed notebook, separate architecture composition from the Order progression, render Skills cleanly, and revise the deck so participants can follow agent anatomy through MCP, Skills, and subagents.

## Generic Ecommerce MCP Contract

- The FastMCP server title is **Ecommerce Teaching Demo**.
- Rename the two public Product tools everywhere in active code, tests, Skills, notebooks, slides, and documentation:
  - `search_walmart_products` → `search_products`
  - `get_walmart_product` → `product_details`
- Tool descriptions use generic language such as “catalog product ID”; they do not refer to a Walmart item ID.
- `/mcp` exposes exactly `search_products`, `product_details`, `list_orders`, `get_order`, and `get_random_animal_fact`.
- `/mcp-code` continues to expose only `execute`; its prepared internal tools use the same generic Product names plus the two Order names.
- Keep the existing Cloud Run service and route contract so this remains a redeploy rather than a parallel public service. The legacy infrastructure slug may remain internal; learner-facing titles, tools, instructions, and rendered artifacts are generic.

## Notebook Structure

### Notebook 05 — completed Order progression

The instructor Order notebook contains only:

1. MCP discovery;
2. direct Order MCP;
3. Order MCP Code; and
4. Order Skill.

Remove the existing mixed Store/Order subagent section. The notebook must execute top-to-bottom and export named Phoenix traces for the three agent paths.

### Notebook 06 — instructor architecture comparison

Create `06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb`, a separate completed notebook that runs the same mixed Order + Store request through two architectures:

1. one ecommerce agent with Order and Store Skills; and
2. one ecommerce parent with Order and Store specialist subagents.

The notebook provides every Skill, instruction, agent definition, runner, prompt, and cleanup cell. It sends both runs to distinct Phoenix traces and asks the instructor to compare model calls, tool visibility, context boundaries, delegation, and token usage. This notebook is the live bridge into slides 11–15.

### Learner notebooks

- Rename the Product direct-MCP versus Product Skill learner exercise to `07_product_mcp_skill_takehome_exercise_phoenix.ipynb` and update it to `search_products` and `product_details`.
- Rename the after-session Order + Product architecture exercise to `08_ecommerce_composition_takehome_exercise_phoenix.ipynb` and update it to the generic Product tool names.
- Update the deferred, unlisted Product solution only as required to keep the generic tool contract functional; do not add it to the learner journey or private portal.
- Keep learner source notebooks output-free. Filled copies remain disposable verification artifacts only.

## Order MCP Code Correction

The current executed preview is a real functional failure: the model-generated program called `print(...)`, so `execute` returned no final value even though the tool itself reported `isError=False`. Correct it at both teaching and contract boundaries:

- Use a natural system instruction that explains the customer-support job first.
- Explicitly require the generated program to end with a JSON-serializable `return` value and never use `print` as its result.
- Update the `execute` tool description with the same return-value contract.
- Add a regression test proving an Order Code Mode program returns a non-empty structured result.
- Execute the notebook and verify the final answer contains the selected order's status, total, item names, and quantities.
- Assign notebook calls such as `_ = await run_traced_turn(...)` so Jupyter does not render the raw ADK `Event(...)` list. Keep the readable verbose transcript and final answer.

## Skill Loading and Rendering

- Do not render the full `SKILL.md` file as Markdown because YAML frontmatter becomes a malformed heading.
- Parse the Skill once and display a compact metadata summary followed by the instruction body without frontmatter.
- Keep the prepared Order Skill concise and natural: job, procedure, and grounding rules.
- In the Order notebook, remove the redundant `order_skill = load_order_skill()` assignment when only `load_order_skill_tools()` is consumed. The toolset helper remains the single loading boundary for the agent.
- The architecture-comparison notebook may load Skill objects explicitly only when it needs to compose multiple Skills into one `SkillToolset`.

## Visual Direction

- Keep the existing light teaching-board design, compact header, large teaching canvas, and dark takeaway footer.
- Use the attached dark slides only as hierarchy and information-density references; do not copy their theme or artwork.
- Prefer diagrams, labeled flows, and readable Python over decorative illustrations.
- Keep domain colors consistent: Order teal, Product blue, Store orange, general/context purple, and warnings red.
- Avoid large empty cards. Containers should size around their information and use the full teaching canvas.
- Preserve keyboard navigation, overview mode, reduced-motion behavior, offline standalone delivery, and responsive stacked layouts.

## Story and Slide Contract

The deck contains exactly 15 slides, addressable as `#1` through `#15`.

### 1. Agent anatomy

Title: **Agent = LLM + prompt + tools + loop**

Show one large vertical Agent boundary containing:

- LLM: decides the next useful step;
- prompt/instructions: defines role and rules;
- tools: act on external systems;
- loop: reads results and decides again;
- session context: carries useful history; and
- hooks/callbacks: observe or influence execution.

The visual must communicate that these are parts of the agent, not separate boxes that produce an agent afterward.

### 2. Minimal ADK Order agent

Show readable syntax-highlighted Python defining `order_agent` with model, name, instruction, and the two Order tools. Include a small user → agent → tools → grounded answer flow.

### 3. Two scaling problems

Introduce the current design problem before explaining either symptom:

1. every client reimplements service plumbing; and
2. loading every available tool consumes context and complicates selection.

Use a compact split visual with clear “duplicate implementation” and “context overload” previews.

### 4. Problem 1: duplicate wrappers

Show three vertical lanes. Each lane stacks an agent above its own `tools_order.py` wrapper. All three wrappers connect to the same Hosted Orders API. Label the repeated wrapper responsibilities: HTTP, validation, timeouts, and error translation.

### 5. Problem 2: too many tools

Show an order question entering an agent. Place the prompt, conversation, and tool-schema context visibly beneath or inside the agent, with an arrow showing that the full catalog enters its working context. Group tools by Orders, Product Search, Store, and Recipe. Orders are relevant; the other groups are muted. Do not include animal-fact tools.

### 6. MCP publishes the capability once

Show the transition from client-owned wrappers to one MCP server that owns the shared capability and publishes tool names, descriptions, input schemas, and calls. Multiple agents connect through the same MCP contract to the hosted service.

### 7. ADK connects and filters

Show `McpToolset` connecting an ADK Order agent to the MCP server and filtering to `list_orders` and `get_order`. Remove all numerical “4 of 5” language. The slide should distinguish connection from tool selection.

### 8. Direct tool calls grow agent context

Use the complete request:

> Find my most recent order from July 1 through July 31, 2026. Tell me its status, total, and every item's name and quantity.

Show the required sequence:

1. prompt and instructions enter conversation context;
2. `list_orders` returns summaries into conversation history;
3. the agent chooses an ID and calls `get_order`;
4. full order details return into conversation history; and
5. the agent produces the answer.

Each stage must visibly add a context layer. The point is not that tool definitions are insufficient; it is that several direct calls repeatedly return intermediate payloads through the agent context.

### 9. MCP Code keeps intermediate work bounded

Use the same Order request and readable Python. The agent sees one `execute(code)` tool. Inside the bounded execution, the program calls `list_orders`, selects an ID, and calls `get_order`. Intermediate payloads stay inside execution and one final result returns to the agent. Retain the sandbox-limit explanation.

### 10. What is a Skill?

Define a Skill as an on-demand procedure and supporting knowledge used by the same agent. Show `SKILL.md`, optional references/resources, the Order procedure, and the matching tools. State clearly: tools provide actions; the Skill explains how to perform the job.

### 11. Why Skills are useful

Show the two-tier pattern without unsupported exact token counts:

- lightweight discovery: Skill name and short description remain available; and
- on demand: full instructions, references, and matching tools load only after selection.

Show three benefits:

- context efficiency: unrelated procedures stay out of the active context;
- Markdown ownership: behavior changes through reviewable files without Python wiring changes; and
- domain ownership: subject-matter experts can maintain procedures and grounding rules.

### 12. Skill activation for an Order question

Begin with the full Order question entering `ecommerce_agent`. Show a lightweight catalog containing Order, Product, and Store Skills. Then show:

1. the agent selects and reads the Order Skill;
2. the Order procedure enters the active context;
3. `list_orders` and `get_order` become the focused toolset; and
4. Product and Store Skills remain unloaded.

The architecture should resemble the final comparison slide's ecommerce-agent-with-multiple-Skills path while adding the activation sequence.

### 13. Why use a subagent?

Define a subagent as another agent with its own prompt, tools, context, and reasoning loop. Show the ecommerce parent delegating one bounded job to an Order specialist and receiving a compact result. Explain four benefits: context isolation, focused tool selection, specialist ownership, and separately readable traces. State that subagents cost additional model turns and should be used when the boundary earns that cost.

### 14. Subagent architecture in ADK

Show `ecommerce_agent` above Order, Product-search, and Store specialists. Pair the architecture with readable syntax-highlighted Python defining the parent with:

```python
ecommerce_agent = Agent(
    name="ecommerce_agent",
    model=MODEL,
    instruction="Route each bounded job to the right specialist.",
    sub_agents=[order_agent, product_agent, store_agent],
)
```

The parent owns the customer conversation; each specialist owns its domain prompt, tools, context, and loop; compact results return to the parent.

### 15. Choose the boundary

Retain the equal, vertically divided comparison:

- one ecommerce agent with multiple Skills and shared agent context; versus
- one ecommerce parent with multiple subagents and separate specialist contexts.

End with the question: **Should this work share one agent context, or deserve a separate specialist boundary?**

## Content Accuracy Rules

- Use the real workshop tool names: `list_orders`, `get_order`, `search_products`, `product_details`, and store examples where needed.
- Do not claim measured token counts unless a supplied trace supports them.
- Describe Skill discovery as lightweight and full Skill loading as on demand.
- Describe direct tool results as entering the agent's conversation/working context.
- Describe MCP Code as one bounded execution tool with prepared internal operations, not arbitrary local code execution.
- Describe subagents as separate agent contexts and loops, not merely grouped tools.

## Responsive and Accessibility Requirements

- Classroom desktop layouts must use the teaching canvas without oversized empty rectangles.
- Code must remain readable at 1369×1053 and 1600×900.
- At narrow widths, vertical agent/wrapper lanes, context stages, and architecture comparisons stack in narrative order.
- No required information may depend on color alone.
- Every slide keeps a semantic heading, meaningful labels, keyboard navigation, and overview access.
- The standalone HTML remains image-independent, offline-capable, and free of secrets or local paths.

## Verification

- Update service, Skill, notebook-builder, notebook-contract, deck-model, visual-registry, README, and standalone-manifest tests for the generic names and revised notebook sequence.
- Run a repository-wide check that the exact active identifiers `search_walmart_products` and `get_walmart_product` no longer occur outside historical design records or explicitly documented migration notes.
- Run the complete service suite, deploy the existing Cloud Run service, then verify both MCP endpoints and one generic Product Code Mode program live.
- Execute the revised Order and architecture-comparison instructor notebooks, plus filled disposable learner copies, against the live service and verify Phoenix flushes.
- Render only successful, sanitized instructor outputs; learner previews remain output-free.
- Verify Skill preview HTML contains a clean title and body without raw YAML frontmatter.
- Verify rendered notebook HTML contains no raw `Event(...)` object dump and no “No orders found” response for the fixed Order request.
- Update the deck model, visual registry, tests, README metadata, and standalone source manifest for exactly 15 slides.
- Add rendered-contract assertions for the new transition, Skill-benefit, Skill-activation, subagent-benefit, and subagent-code visuals.
- Verify the revised Order prompt and context layers on slide 8.
- Verify slide 7 contains no numeric live-tool count.
- Run unit, Sites-worker, browser, responsive, reduced-motion, overview, navigation, and offline standalone checks.
- Refresh only the existing private tailnet preview and confirm the live artifact matches the local standalone file.

## Out of Scope

- Renaming or replacing the existing Cloud Run service resource, changing the upstream catalog provider, deleting the existing service, new illustrations, exact token benchmarking, public hosting, and a second slide deck are excluded.
