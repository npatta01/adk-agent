# MCP Workshop Full-Canvas Deck Redesign

## Objective

Replace the current editorial, illustration-heavy MCP workshop deck with a dense fifteen-slide technical teaching board. Essential concepts must be visible in the deck rather than depending on notebook narration. The redesigned deck remains approachable, but uses space for diagrams, readable code, and real evidence instead of oversized titles, decorative animals, and repeated chips.

The deck runs immediately before `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`. It prepares participants for the completed order-agent demonstration and the product-search take-home.

## Teaching outcome

By the end, participants should understand that:

- an agent combines an LLM, a prompt, and tools;
- a minimal ADK order agent is a short `Agent(...)` declaration;
- client-owned HTTP wrappers become duplicated when multiple agents need the same service;
- loading many irrelevant tool schemas consumes context and makes tool selection harder;
- MCP publishes reusable tool contracts that multiple clients can discover and call;
- an MCP tool filter controls **which tools** an agent receives;
- a Skill gives the same agent reusable instructions and supporting context for **how to do a job**;
- a subagent is a separate specialist with its own prompt, tools, context, and execution loop;
- MCP Code presents one bounded `execute(code)` tool whose sandboxed program calls prepared tools; and
- Phoenix traces reveal what ran, how long it took, and the measured token usage.

## Technical accuracy

- `tools_weather.py` is simulated local logic. `tools_order.py` is the client-side HTTP wrapper around the hosted Orders API.
- MCP makes capabilities reusable, but it does not automatically decide which tools every agent should receive.
- A tool filter chooses tool exposure. A Skill does not enforce tool access; it packages instructions and resources that guide the current agent. A subagent creates a separate agent boundary with its own tool set and context.
- The direct `/mcp` surface exposes five tools: `search_walmart_products`, `get_walmart_product`, `list_orders`, `get_order`, and `get_random_animal_fact`.
- The `/mcp-code` surface exposes only `execute`. Its program calls prepared product tools with `await call_tool(...)` inside a bounded sandbox without arbitrary network, filesystem, environment, or subprocess access.
- Screenshot slides reproduce only values visible in the supplied captures. Do not invent token, latency, or cost measurements.

## Visual system

Use the approved light full-canvas teaching-board direction.

- Background: near-white `#f8fafc`; primary text and structural headers: navy `#132238`.
- Domain colors: order teal, product blue, store orange, unrelated/other purple.
- Concept colors: Skill amber and subagent coral, used consistently from introduction through the final comparison.
- Each slide has three vertical regions: a compact header, a large teaching canvas, and a short takeaway footer.
- The header occupies approximately 13% of the slide. It contains a small section label, a title no larger than 52 px at 1600×900, and the slide number.
- The teaching canvas occupies approximately 74% of the slide and uses at least 80% of the available width. One large diagram or two large teaching panels fill the canvas.
- The footer occupies approximately 13% and contains one sentence plus an optional next-step badge.
- Remove the Animal Orders illustrations from this deck. The only raster images are the instructor-supplied MCP Inspector and Phoenix captures.
- Remove the repeated concept-chip row. Labels and legends belong inside the diagram they explain.
- Code is a primary teaching element, not decoration: at least 22 px at 1600×900 and 16 px at 1333×1053, with no horizontal scrolling at those sizes.
- Tool names wrap only at underscores. Important card labels use no more than two lines.
- Navigation remains compact and does not compete with the footer.

## Slide sequence

### 1. Recap: Agent = LLM + prompt + tools

Use four large modules across the canvas: LLM (reasons), prompt (defines the job), tools (take actions), and agent (chooses what happens next). No characters or decorative scene.

Takeaway: “The LLM reasons, the prompt defines the job, and tools connect the agent to the world.”

### 2. A simple ADK order agent

Show a large, minimal implementation:

```python
order_agent = Agent(
    model=MODEL,
    name="order_agent",
    instruction="Help customers check orders.",
    tools=[list_orders, get_order],
)
```

Beside or below it, show one compact execution path: “Where is `WM-DEMO-1004`?” → order agent → `get_order` → grounded status. Do not include installation, imports, tracing setup, runner setup, or session plumbing.

Takeaway: “The agent declaration is small; the tool wrappers carry the service details.”

### 3. Why change? Our first agent does not scale

Use the approved two-panel full-canvas composition.

- Left: Order agent and support agent each own a duplicate `tools_order.py` wrapper containing HTTP, validation, timeout, and error logic before reaching the same Orders service.
- Right: a customer asks an order question while the agent receives 100 tool schemas. Color-code the known direct tools by domain, keep `list_orders` and `get_order` prominent, fade unrelated tools, and show `+ 92 more`.

Takeaway: “We need reusable capabilities—and a way to keep each agent focused.”

### 4. MCP makes capabilities reusable

Reverse the duplicate-wrapper picture. Show the order agent, support agent, and product agent connecting through one MCP contract to the hosted service. The server publishes tool name, description, input schema, and call behavior once.

Takeaway: “Publish the capability once; connect from many clients.”

### 5. Inspect the MCP catalog

Use the instructor-supplied MCP Inspector screenshot across nearly the full teaching canvas. Add no more than three callouts: tool name, description, and input schema. Label it as an instructor view; participants do not install Inspector.

Takeaway: “The client can discover what exists before it makes a call.”

### 6. ADK connects to the MCP server

Use one large trimmed flow:

```text
ADK order agent → McpToolset(url="…/mcp", tool_filter=[…]) → MCP server
```

Show only `list_orders` and `get_order` in the filter. Do not render nested cards, tiny icons, setup code, or transport internals.

Takeaway: “ADK adapts the remote MCP tools into the agent's familiar tool interface.”

### 7. Keep the agent focused

Show the five direct MCP tools grouped by domain color. A large filter funnel selects teal order tools and gives only `list_orders` and `get_order` to the order agent. A compact legend identifies order, product, and unrelated tools.

Takeaway: “The server may offer many tools; each agent should receive only the relevant subset.”

### 8. MCP Code: one execution tool, a small program

Give approximately 60% of the teaching canvas to a large readable program:

```python
results = await call_tool(
    "search_walmart_products",
    {"query": "tablet"},
)
product_id = results["products"][0]["product_id"]
return await call_tool(
    "get_walmart_product",
    {"product_id": product_id},
)
```

Use the remaining space for one simple flow: agent → `execute(code)` → bounded sandbox → prepared search/details tools. Put the sandbox restrictions in one readable footer line.

Takeaway: “The agent sees one execution tool and composes several prepared calls inside a bounded sandbox.”

### 9. What is a Skill?

Show a Skill folder as three large layers: `SKILL.md` instructions, optional references/resources, and one repeatable workflow. Connect it to the same order agent rather than depicting the Skill as another tool.

Use the order workflow as the concrete example: list matching orders → inspect one order → answer only from returned fields.

Takeaway: “A Skill packages how to do the job; tools still perform the actions.”

### 10. Skill path: focus the same agent

Show one agent before and after loading the order-support Skill. The after state has a small working set: the order procedure plus the filtered order MCP tools. Make the same-agent boundary visually explicit.

Takeaway: “Use a Skill when the same agent needs a reusable procedure and supporting context.”

### 11. Two ways to focus: Skill or subagent

Use two equal full-height lanes.

- Skill lane: same agent → load instructions/resources → call focused MCP tools.
- Subagent lane: coordinator → delegate bounded job → separate specialist with its own prompt/tools/context → return result.

State the boundary directly: a Skill organizes work inside the same agent; a subagent isolates work in another agent.

Takeaway: “Choose same-agent guidance or a separate-agent boundary.”

### 12. What is a subagent?

Show a visibly larger coordinator delegating one bounded order task to a smaller specialist agent. The specialist contains three labeled regions: focused prompt, focused tools, and its own reason → act → return loop. The returned result flows back to the coordinator.

Takeaway: “A subagent is another agent—not another tool.”

### 13. One coordinator, two specialists

Show the larger support coordinator at the top receiving one mixed customer request. It delegates store-hours work to `store_information_specialist` and order work to `order_specialist`; both return concise results that the coordinator combines. Do not use “no direct tools” as the main visual label.

Takeaway: “The coordinator owns the conversation; specialists own focused jobs.”

### 14. Phoenix shows what happened

Use the instructor-supplied Phoenix screenshot across nearly the full teaching canvas. Call out the parent agent span, tool or subagent child spans, latency, and input/output or total token usage visible in the capture.

Takeaway: “A trace explains both what the agent did and what the run consumed.”

### 15. How would you build our agent?

Use two large invitation paths:

- Skill path: user → agent + Skill → focused MCP tools.
- Subagent path: user → coordinator → specialist → focused MCP tools.

End with the question “How would you build our agent?” and transition to the completed order demo and product-search take-home.

Takeaway: “Connect capabilities, focus the context, and choose the right boundary.”

## Asset and delivery phases

The redesign has two safe phases:

1. Build and privately preview the thirteen complete image-independent slides. Slides 5 and 14 are omitted rather than shown with fake screenshots or empty frames.
2. After the instructor supplies both captures, insert the Inspector slide as slide 5 and Phoenix slide as slide 14, producing the final fifteen-slide deck.

The private Tailscale preview may be updated after the thirteen-slide phase passes verification. Do not deploy a new OpenAI Sites version until all fifteen slides and both real screenshots pass verification.

## Verification

- Exact model tests cover the thirteen-slide interim sequence and final fifteen-slide sequence.
- Browser verification covers 1600×900, the review viewport 1333×1053, 390×844, and 320×568.
- At presentation sizes, titles use at most two lines, important node labels use at most two lines, code requires no horizontal scrolling, and the teaching canvas visibly fills the slide.
- Screenshots have useful alt text and legible callouts.
- Keyboard, tap, swipe, overview, focus restoration, reduced motion, print, and capture mode remain functional.
- The standalone artifact makes no external runtime requests and embeds every local image exactly once.
- Secret and private-path scans return no matches.
- The Tailscale preview remains tailnet-only.

## Scope boundaries

- Do not modify notebook teaching behavior as part of the deck redesign.
- Do not add participant installation or infrastructure setup instructions.
- Do not show full ADK runner, session, tracing, MCP transport, or sandbox implementation code.
- Do not reuse the Animal Orders illustrations in this deck.
- Do not publish missing-image frames or fabricated observability values.
