# MCP, Skills, and Subagents — Intro Deck

Present this twelve-slide deck immediately before [Notebook 05 — complete instructor demo](../../notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb). It carries the workshop's conceptual story so MCP, Skills, MCP Code, and subagents do not get lost inside notebook cells.

The deck is intentionally gentle and ecommerce-focused. It explains one new layer at a time, uses compact technical diagrams, and keeps setup code out of sight. MCP discovery is demonstrated by the instructor; participants do not install or run Inspector.

## Story arc

1. Recap: an agent combines an LLM, prompt, and tools.
2. Show the minimal ADK Order agent participants already built.
3. Expose duplicated service wrappers as the first scaling problem.
4. Show context pressure when one agent sees a large company tool catalog.
5. Move shared capability behind one MCP contract.
6. Connect ADK to an explicitly filtered ecommerce view of the live MCP server.
7. Show how sequential direct tool results grow agent context.
8. Introduce MCP Code as one bounded execution with one final result.
9. Define a Skill as reusable procedure for the same agent.
10. Show that only the selected Skill's full procedure and tools enter context.
11. Define subagents as specialists with separate prompts, tools, contexts, and loops.
12. Compare one agent with multiple Skills against one parent with multiple subagents.

## Presenting

- Right/Left Arrow, Page Down/Page Up, or Space: move through slides.
- Home/End: jump to the first or final slide.
- O or the Overview control: open the twelve-slide chooser.
- Swipe or tap the left/right sides on a touch device.
- Direct links use `#1` through `#12`.

The standalone [MCP workshop intro deck](mcp-skills-subagents-intro.html) is self-contained and works offline in a modern browser.

The private tailnet preview is refreshed during workshop delivery; the committed standalone file remains the canonical offline artifact.

## Edit and verify

- `src/deck-model.js`: exact slide copy and navigation model.
- `src/SlideVisual.jsx`: editable concept diagrams.
- `src/styles.css`: responsive visual system, print, and reduced motion.
- `mcp-skills-subagents-intro.html`: final standalone artifact.

```bash
npm run build
npm test
npm run test:sites
npm run verify:browser
```

The Sites-compatible build is emitted under `dist/`; workshop delivery uses the private tailnet preview unless public publishing is separately authorized.
