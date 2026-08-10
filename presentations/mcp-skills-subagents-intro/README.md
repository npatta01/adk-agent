# MCP, Skills, and Subagents — Intro Deck

Present this ten-slide deck immediately before [Notebook 05 — complete instructor demo](../../notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb). It carries the workshop's conceptual story so MCP, Skills, and subagents do not get lost inside notebook cells.

The deck is intentionally gentle: it reuses the Animal Orders storybook language, explains one new layer at a time, and keeps setup code out of sight. The MCP Inspector slide is an instructor view; participants do not install or run Inspector.

## Story arc

1. Recap the agent participants already built: model + instructions + tools.
2. Preview today's path: MCP → Skill → subagents.
3. Introduce MCP as a standard doorway to remote tools.
4. Inspect the live server's tool names, descriptions, and inputs.
5. Connect ADK to filtered remote tools with `McpToolset`.
6. Introduce a Skill as the agent's reusable playbook.
7. Combine MCP capability with Skill procedure.
8. Introduce a subagent as a focused specialist with its own short loop.
9. Route one request through store-information and order specialists.
10. Transition into the completed order demo and product-search take-home.

## Presenting

- Right/Left Arrow, Page Down/Page Up, or Space: move through slides.
- Home/End: jump to the first or final slide.
- O or the Overview control: open the ten-slide chooser.
- Swipe or tap the left/right sides on a touch device.
- Direct links use `#1` through `#10`.

The standalone [MCP workshop intro deck](mcp-skills-subagents-intro.html) is self-contained and works offline in a modern browser.

The private hosted presentation is available at [mcp-skills-subagents-intro.npatta01.chatgpt.site](https://mcp-skills-subagents-intro.npatta01.chatgpt.site).

## Edit and verify

- `src/deck-model.js`: exact slide copy and navigation model.
- `src/SlideVisual.jsx`: editable concept diagrams.
- `src/styles.css`: responsive visual system, print, and reduced motion.
- `public/images/`: the three local teaching images and social-preview card.
- `mcp-skills-subagents-intro.html`: final standalone artifact.

```bash
npm run build
npm test
npm run test:sites
npm run verify:browser
```

The Sites build is emitted under `dist/`; only that sanitized output is published.
