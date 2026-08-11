# MCP Workshop Compact Story Redesign

**Date:** 2026-08-10

**Status:** Approved conversational design; awaiting written-spec review

## Objective

Revise the current MCP workshop deck into a twelve-slide teaching sequence that uses compact, content-sized diagrams and tells one coherent ecommerce-agent story. The final deck will contain fourteen slides after the instructor supplies the real MCP Inspector and Phoenix trace captures.

The deck runs immediately before the live order-agent notebook. It must introduce concepts gently, keep setup code out of view, and give workshop participants enough architecture context that the ideas are not hidden only in the notebook.

## Parent agent and domains

Use `ecommerce_agent` as the parent agent throughout the second half of the deck. It supports three ecommerce domains:

- orders;
- product search and product details; and
- store information and hours.

The Skill and subagent sections must show the same parent-agent requirement implemented with two different boundaries. This makes the comparison architectural rather than decorative.

## Interim twelve-slide sequence

### 1. Agent = LLM + prompt + tools

Use one large vertical **AGENT** container. Inside it, stack three compact rows for the LLM, prompt, and tools. Each row gets an icon and one-line definition. The outer box makes it immediately clear that these are parts of one agent, not four independent services.

Takeaway: “The LLM reasons, the prompt defines the job, and tools connect the agent to the world.”

### 2. A simple ADK order agent

Show only the complete minimal declaration:

```python
order_agent = Agent(
    model=MODEL,
    name="order_agent",
    instruction="Help customers check orders.",
    tools=[list_orders, get_order],
)
```

Use real Python syntax highlighting: function/class name, strings, names, punctuation, and tool names must be visually differentiated. Keep the surrounding panel neutral so the code coloring—not competing card colors—carries attention.

Below it, retain one compact path: customer question → `order_agent` → `get_order` → grounded status.

Takeaway: “The declaration is small; the wrappers carry the service details.”

### 3. Problem one: every client rebuilds the wrapper

Show two or three agents, each with its own `tools_order.py`, pointing to the same hosted Orders API. Make validation, timeouts, HTTP calls, and error translation visible as duplicated responsibilities. Use content-sized nodes and a duplicate-code motif rather than large bordered panels.

Takeaway: “Another agent should not require another copy of the service wrapper.”

### 4. Problem two: the agent sees too many tools

Show one order question entering an agent whose prompt is crowded by approximately one hundred tool schemas. Make the tool catalog the largest element and group it by realistic ecommerce domains:

- Orders: `list_orders`, `get_order`;
- Product Search: `search_products`, `get_product`;
- Store: `find_store`, `get_store_hours`; and
- Recipe: `search_recipes`, `get_recipe`, `build_shopping_list`.

Remove the animal-fact tool. Label this as a broad company catalog so it is not confused with the smaller five-tool workshop MCP server. Keep the two order tools visually relevant and de-emphasize the other domains. Visualize context consumption explicitly with a context bar or schema-count meter.

Takeaway: “Irrelevant tool schemas consume context and make selection harder.”

### 5. Move the shared capability into an MCP server

Make the transition explicit:

```text
Before: each agent → tools_order.py → Orders API
After: many agents → one MCP server → Orders API
```

Explain that the MCP server owns the reusable tool implementation and publishes discoverable contracts containing name, description, input schema, and call behavior. Show the Orders API behind the server so MCP is not mistaken for the underlying business service.

Takeaway: “The MCP server publishes one reusable capability for many clients.”

### 6. ADK connects and selects the relevant tools

Combine the prior ADK-connection and tool-filter slides into one flow:

```text
ADK order agent
  → McpToolset(url="…/mcp", tool_filter=["list_orders", "get_order"])
  → MCP server catalog
```

Show the five direct MCP tools using restrained domain accents, then show only the two order tools crossing the filter boundary. State directly: the connection provides remote capabilities; the filter chooses which tools enter this agent.

Takeaway: “Connect to the server, then expose only the tools this agent needs.”

### 7. Direct tool calls return through agent context

Show the normal multi-call sequence for an order question:

```text
agent -> list_orders -> many matching orders -> agent context
agent -> get_order -> detailed order payload -> agent context
```

Make the context visibly grow after each response. Explain that tool schemas, intermediate list results, and detailed results all pass through the model's working context. This is the transition into MCP Code, not a claim that direct tools are wrong.

Takeaway: “With direct calls, every intermediate result returns through the agent context.”

### 8. MCP Code: compose order work through one execution tool

Introduce the transition before the code: direct tools work well for individual calls; MCP Code is useful when the agent needs to compose several prepared operations in one bounded program.

Use the order domain instead of product search. The visible MCP surface contains only `execute(code)`. The large syntax-highlighted program must call prepared order tools, for example:

```python
orders = await call_tool("list_orders", {"status": "shipped"})
order_id = orders["orders"][0]["order_id"]
return await call_tool("get_order", {"order_id": order_id})
```

Show `execute(code)` between the agent and the bounded sandbox. The program and one final result enter the agent context, while intermediate `list_orders` and `get_order` payloads remain inside the bounded execution. State that the sandbox has prepared tools but no arbitrary network, filesystem, environment, or subprocess access. Do not claim that MCP Code uses zero context.

Takeaway: “One bounded program can compose several prepared order operations.”

### 9. What is a Skill?

Show a Skill as instructions and optional supporting resources loaded into the same agent. Connect the order-support Skill to a concrete procedure: list matching orders → inspect one order → answer only from returned fields. Tools remain actions; the Skill explains how to do the job.

Do not depict a Skill as a tool and do not claim that a Skill enforces tool exposure.

Takeaway: “A Skill packages reusable guidance for the same agent.”

### 10. One ecommerce agent with multiple Skills

Show `ecommerce_agent` at the center with a broad ecommerce tool catalog available through MCP. Around it, show three Skills that can be loaded as needed:

- order-support Skill;
- product-shopping Skill; and
- store-information Skill.

The diagram must make the same-agent boundary explicit: one prompt/context/loop. Show a lightweight available-Skills discovery layer, then depict only the selected Skill as active. Its full instructions and Skill-declared additional tools enter the current invocation; unselected Skill instructions and domain tools remain dormant. For an order question, activate the order-support Skill and its two order tools while leaving Product and Store visibly unloaded. This reflects ADK 2.6.3 `SkillToolset` behavior and must not imply that every Skill or every tool is loaded at startup.

Takeaway: “Load only the Skill—and focused tools—the current job needs.”

### 11. One ecommerce agent with multiple subagents

Show `ecommerce_agent` as the visibly larger coordinator. It delegates bounded jobs to three smaller specialist agents:

- order specialist with order prompt, context, and tools;
- product-search specialist with product prompt, context, and tools; and
- store specialist with store prompt, context, and tools.

Each specialist has its own prompt, focused tools, context, and reason → act → return loop. Results return to the parent, which owns the user conversation and combines the answer. This slide replaces the previous separate subagent-definition and two-specialist slides.

Takeaway: “Use subagents when each domain deserves its own prompt, tools, context, and loop.”

### 12. How would you build the ecommerce agent?

Use two equal architecture paths with the same starting requirement. Separate the paths with a strong vertical divider that remains visible at the review viewport:

```text
ecommerce_agent → order/product/store Skills
ecommerce_agent → order/product/store subagents
```

The Skill path must visibly contain one agent with multiple Skills. The subagent path must visibly contain one parent agent with multiple smaller agents. End with the decision question: “Should this work share one agent context, or deserve a separate specialist boundary?”

Takeaway: “Choose the boundary that keeps the work understandable and focused.”

## Final evidence slides

After the instructor supplies both captures, insert:

1. a real MCP Inspector catalog slide immediately after slide 5; and
2. a real Phoenix trace/token slide immediately before the final invitation.

The final deck therefore contains fourteen slides. Do not publish empty screenshot placeholders or invented measurements.

## Visual system changes

- Preserve the light teaching-board shell, navy typography, compact header, teaching canvas, and takeaway footer.
- Replace stretch-to-fill cards with content-sized nodes, ribbons, flows, meters, and compact grouped regions.
- Use whitespace to separate relationships, not to inflate rectangles.
- Use mostly neutral surfaces. Domain accents identify meaning: order teal, product blue, store orange, Skill amber, and subagent coral.
- Avoid assigning a different saturated panel color to every adjacent region.
- Use Python syntax highlighting on slides 2 and 7. Code remains at least 22 px at 1600×900 and 16 px at 1333×1053.
- Keep titles to at most two rendered lines and card labels to at most two rendered lines.
- Use arrows and transition labels to explain why the next architecture exists.
- Do not restore Animal Orders illustrations.

## Model and implementation boundaries

The interim slide model contains exactly twelve records and rejects hashes above `#12`. The final model contains exactly fourteen records and rejects hashes above `#14`.

Keep the existing React/Vite standalone architecture, keyboard/tap/swipe navigation, overview, capture mode, reduced-motion behavior, private Tailscale preview, and private Sites packaging. Reuse diagram primitives, but allow compact variants so visual containers size to their content rather than filling the canvas.

The interim standalone artifact remains image-independent. The final artifact embeds exactly the two sanitized instructor captures.

## Verification

Before republishing the interim private preview:

- assert exact equality with the twelve-slide fixture;
- verify all twelve visual renderers exist;
- verify slide 2 and slide 8 contain syntax-highlighted Python code;
- verify slide 7 contrasts direct-call context growth with slide 8's bounded execution;
- verify slides 10–12 contain the exact `ecommerce_agent` architecture distinctions;
- verify no interim slide contains an image;
- run desktop checks at 1600×900 and 1333×1053;
- run mobile, navigation, overview, reduced-motion, and offline checks;
- measure that compact content does not overlap headers or footers;
- visually inspect slides 1–12 at the 1333×1053 review viewport;
- run the privacy scan before copying the artifact; and
- verify the live HTTPS artifact matches the local standalone file and remains tailnet-only.

Do not deploy a new public/private Sites version until the final fourteen-slide deck contains both real evidence captures and passes the final gate.
