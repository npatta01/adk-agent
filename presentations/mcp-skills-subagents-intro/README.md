# MCP, Skills, and Subagents — Intro Deck

Present this seventeen-slide deck before [Notebook 03 — order optimizations](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/notebooks/03_order_agent_optimizations.ipynb) and [Notebook 04 — agent architectures](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/notebooks/04_agent_design_architectures.ipynb). It carries the workshop's conceptual story so MCP, Skills, MCP Code, and subagents do not get lost inside notebook cells.

The deck is intentionally gentle and ecommerce-focused. It explains one new layer at a time, uses compact technical diagrams, and keeps setup code out of sight. MCP discovery is demonstrated by the instructor; participants do not install or run Inspector.

## Story arc

1. Recap the LLM, prompt, tools, loop, session, and hooks inside one Agent boundary.
2. Show the minimal ADK Order agent participants already built.
3. Name the two scaling problems: duplicate wrappers and overloaded tool context.
4. Expose duplicated service wrappers vertically under each client agent.
5. Show context pressure when one agent sees a large company tool catalog.
6. Introduce MCP as a shared publish, discover, and call contract.
7. Move shared capability behind one MCP contract.
8. Connect ADK to an explicitly filtered view of the live MCP server.
9. Show how sequential direct tool results grow conversation history.
10. Introduce MCP Code as one bounded execution with one final result.
11. Define a Skill as reusable procedure for the same agent.
12. Explain lightweight Skill discovery and on-demand full instructions.
13. Show one Order question activating only the Order Skill and tools.
14. Transition from same-agent Skills to separate-agent subagents.
15. Explain a subagent's separate prompt, tools, context, loop, and tradeoff.
16. Show an ecommerce parent with specialist subagents and its ADK definition.
17. Compare one agent with multiple Skills against one parent with multiple subagents.

## Presenting

- Right/Left Arrow, Page Down/Page Up, or Space: move through slides.
- Home/End: jump to the first or final slide.
- O or the Overview control: open the seventeen-slide chooser.
- Swipe or tap the left/right sides on a touch device.
- Direct links use `#1` through `#17`.

The standalone [MCP workshop intro deck](mcp-skills-subagents-intro.html) is self-contained and works offline in a modern browser.

The private tailnet preview is refreshed during workshop delivery; the committed standalone file remains the canonical offline artifact.

## Edit and verify

Use Node.js 22.12 or newer and install the checked-in lockfile with `npm ci`.

- `src/deck-model.js`: exact slide copy and navigation model.
- `src/SlideVisual.jsx`: editable concept diagrams.
- `src/styles.css`: responsive visual system, print, and reduced motion.
- `mcp-skills-subagents-intro.html`: final standalone artifact.

```bash
npm ci
npm run build
npm test
npm run test:sites
npm run verify:browser
```

The Sites-compatible build is emitted under `dist/`; workshop delivery uses the private tailnet preview unless public publishing is separately authorized.
