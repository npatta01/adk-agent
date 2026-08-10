# MCP, Skills, and Subagents Intro Deck Design

## Objective

Create a separate fourteen-slide opening deck for the live MCP workshop. The deck carries the conceptual story so essential ideas are not buried in notebook narration. It should feel like a gentle sequel to the Animal Orders intro: friendly, visual, ecommerce-specific, and reassuring to participants who may find agent infrastructure intimidating.

The deck is presented immediately before `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb` and is published alongside the existing Animal Orders deck.

## Teaching outcome

By the end of the deck, participants should be able to say:

- an agent combines a model, instructions, and tools;
- local Python tool files can hide service-specific HTTP details, while MCP publishes portable tool contracts;
- MCP provides a standard connection to remote capabilities;
- an agent should receive only the MCP tools relevant to its job;
- a Skill provides reusable operating instructions for those capabilities;
- a subagent is an isolated specialist with its own loop;
- a coordinator can route one request to multiple specialists; and
- MCP Code can expose one bounded execution tool whose sandboxed program calls prepared tools; and
- a Phoenix trace reveals the agent's model, tool, and subagent spans together with measured token usage.

The deck introduces these distinctions without teaching setup, transport plumbing, tracing configuration, or MCP client implementation.

## Story approach

Use the playful, approachable visual language of `presentations/orders-agent-intro`: friendly animal customers, generous spacing, short sentences, warm ecommerce scenarios, and progressive reveals. Reuse existing local character artwork where it supports continuity. Use simple editable diagrams for the technical relationships and the existing real MCP Inspector screenshot for the inspection slide.

Use the instructor-supplied Phoenix screenshot for the observability slide. Crop it around the trace tree and token-usage details, then add lightweight callouts. Preserve the measured values shown in the capture; do not invent or estimate missing token or cost data.

Do not use dense code blocks. The deck may show short labels such as `McpToolset`, `SKILL.md`, `order_specialist`, and `store_information_specialist`. The MCP Code slide may include one tiny pseudocode-like Python example that demonstrates `await call_tool(...)`; setup and sandbox implementation remain outside the deck.

Emoji serve as friendly wayfinding markers rather than decoration. Every slide retains a clear text title, so meaning never depends on emoji alone.

## Slide sequence

1. **🛠️ You already built an agent**  
   Recap the familiar mental model: model + instructions + tools. Reconnect to the earlier order-agent exercise and celebrate that the audience already understands the foundation.

2. **🧭 Where we are going today**  
   Show one calm path: MCP → Skill → subagents. Explain that each step adds one idea to the same agent rather than replacing everything participants learned.

3. **📄 Before MCP: tools lived in separate files**
   Reconnect to last week's `tools_weather.py` and `tools_order.py`. Show that the order file manually hides HTTP calls, validation, timeouts, and service errors for one client. Do not imply that every earlier tool called an external service: weather was simulated, while the order wrapper called the hosted Orders API.

4. **🔌 With MCP: the server publishes tools**
   Show the agent on one side, the MCP connection in the middle, and ecommerce tools on the other. Use the sentence “MCP tells clients what tools exist and how to call them.” Contrast the standard tool names, descriptions, and schemas with the client-owned HTTP wrapper from the previous slide.

5. **👀 See what the MCP server offers**
   Use the real Inspector screenshot with three lightweight callouts: tool name, description, and input shape. Label this as an instructor view; participants do not install or run Inspector.

6. **🤖 ADK connects the agent to MCP**
   Introduce `McpToolset` as the ADK adapter. Show only the relationship: agent → filtered MCP toolset → order tools. Emphasize that the agent uses remote tools like its familiar local tools.

7. **🧰 An agent does not need every MCP tool**
   Show one MCP server offering several tools, then narrow them for the order agent. Teach three separate responsibilities explicitly: a tool filter chooses **which tools** the agent receives; a Skill records **how to use them**; and a subagent decides **which specialist owns them**. This slide is the conceptual bridge into Skills and subagents.

8. **🧑‍💻 MCP Code: one execution tool, a small program**
   Contrast normal MCP, where the agent sees several individual tools, with the product take-home's `/mcp-code` surface, where the agent sees only `execute(code)`. Show a tiny sandboxed program calling prepared `search_walmart_products` and `get_walmart_product` tools with `await call_tool(...)`. State that execution is bounded and does not provide unrestricted Python, arbitrary network, filesystem, environment, or subprocess access.

9. **📘 A Skill is the agent's playbook**
   Contrast a capability with a procedure. The tools can list and inspect orders; the Skill says to list first, inspect details second, and never invent missing information.

10. **✨ MCP + Skill = capability + procedure**
   Combine the previous slides into a compact equation: MCP supplies “what the agent can call,” while the Skill supplies “how the agent should work.” Show the same order request becoming a grounded two-step workflow.

11. **🧑‍🤝‍🧑 A subagent is a specialist teammate**
   Introduce a specialist as a complete agent with focused instructions, focused tools, and its own short loop. State that subagents are useful when work deserves separation, not merely because another tool exists.

12. **🏪📦 One coordinator, two specialists**
   Show `support_coordinator` routing a mixed customer request to `store_information_specialist` and `order_specialist`, then combining their answers. The coordinator owns no direct tools.

13. **🔎 Phoenix shows what happened**
   Use the instructor-supplied trace screenshot to connect the conceptual architecture to one real run. Identify the parent agent span, tool or subagent child spans, latency, and input/output or total token usage visible in the capture. Explain that a trace answers both “what did the agent do?” and “what did the run consume?”

14. **🚀 Now watch the pieces come together**
   Summarize the three layers—connect, guide, delegate—and transition directly into the completed order demo. End with a small take-home preview: participants will apply MCP plus a scaffolded Skill to product search.

## Visual system

- Match the Animal Orders deck's storybook warmth and accessible density rather than the denser Agent Foundations deck.
- Use a restrained palette with one consistent color per concept: MCP/connection, Skill/procedure, and subagent/delegation.
- Prefer one diagram or focal illustration per slide, a few short labels, and one takeaway sentence. The tool-selection slide may show more tool labels when they are grouped as one visual inventory rather than presented as prose.
- Use progressive visual composition across slides 3–12 so the final coordinator diagram feels assembled rather than introduced all at once. Slide 13 switches from the conceptual visual language to evidence from the real run, then slide 14 returns to the friendly handoff artwork.
- Reuse local assets only; the published deck must have no runtime dependency on external images or fonts.

## Artifact and publishing model

Create a sibling presentation at `presentations/mcp-skills-subagents-intro/` using the same editable React and standalone-build pattern as `presentations/orders-agent-intro/`.

Deliver:

- editable React source and styles;
- keyboard, tap, swipe, overview, reduced-motion, and semantic slide support;
- a self-contained `mcp-skills-subagents-intro.html` artifact;
- local assets, including the copied Inspector image required by the standalone build;
- automated contract and browser checks; and
- a published route alongside the Animal Orders deck using the repository's existing static hosting approach.

The published route must not expose notebooks, credentials, raw logs, or unrelated repository files.

## Verification

Before publishing:

1. run presentation unit and contract tests;
2. build the editable and standalone artifacts;
3. verify all fourteen slides in a browser at presentation and mobile-like sizes;
4. verify keyboard navigation, overview focus behavior, useful image descriptions, and reduced motion;
5. verify the standalone HTML works without external runtime assets;
6. scan the built artifact for secrets and accidental private paths; and
7. verify the published HTTPS route renders the intended deck.

## Scope boundaries

- Do not modify the teaching behavior of Notebook 05 or Notebook 06 for this deck task.
- Do not add participant setup instructions for MCP Inspector.
- Do not turn the deck into MCP protocol documentation.
- Do not duplicate full code from the notebook.
- Do not publish the revised fourteen-slide artifact until the real Phoenix screenshot has replaced the pending observability visual.
- Do not alter the existing Animal Orders story or artwork unless a shared publishing index requires a new link.
