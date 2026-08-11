# MCP Workshop Twelve-Slide Revision Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Revise the private MCP workshop deck into the approved twelve-slide ecommerce story, including direct-call context growth, on-demand Skill activation, and clearer architecture layouts.

**Architecture:** Keep the existing React/Vite standalone deck. Update the slide fixture and model first, then implement each semantic visual through `SlideVisual.jsx` and narrowly scoped CSS classes; preserve the existing navigation, overview, build, capture, and private publishing pipeline.

**Tech Stack:** React 19, Vite 6, Node test runner, Puppeteer browser verification, standalone HTML, Tailscale Serve.

## Global Constraints

- The interim model contains exactly twelve slides and rejects hashes above `#12`.
- The final evidence deck will contain fourteen slides only after real Inspector and Phoenix captures are supplied.
- Use `ecommerce_agent` for the Skills, subagents, and final comparison slides.
- Slide 1 uses one large vertical AGENT container with LLM, prompt, and tools inside.
- Slide 4 uses a large company catalog grouped into Orders, Product Search, Store, and Recipe; no animal-fact tool.
- Slide 7 shows direct-tool intermediate responses growing agent context.
- Slide 8 shows MCP Code retaining intermediate results inside the bounded execution and returning one final result.
- Slide 10 distinguishes lightweight Skill discovery from activated instructions and dynamically declared tools.
- Slide 12 uses two equal paths separated by a strong vertical divider.
- Keep the light teaching-board shell, responsive navigation, overview, reduced-motion behavior, offline standalone artifact, and image-independent interim deck.
- Do not deploy a new Sites version; update only the authorized private tailnet preview.

---

### Task 1: Publish the twelve-slide model contract

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/deck-model.js`

**Interfaces:**
- Produces: `slides: Slide[]` with twelve unique visual keys, including `direct-call-context` at index 6 and `mcp-code-orders` at index 7.
- Produces: hash parsing for `#1` through `#12`, clamped navigation through index 11.

- [ ] **Step 1: Write the failing fixture and navigation assertions**

Insert this record before MCP Code in `deck-fixture.mjs` and renumber the remaining expectations implicitly through the existing mapper:

```js
["Direct tool calls", "Every result returns through agent context", "With direct calls, every intermediate result returns through the agent context.", "Next: keep intermediate work bounded", "direct-call-context"],
["MCP Code", "Compose order work through one execution tool", "One bounded program can compose several prepared order operations.", "Next: Skills", "mcp-code-orders"],
```

Update the first, overload, Skill architecture, and final records to use the approved takeaways. Change the contract names and bounds to twelve, including `END === 11`, `#12 === 11`, and rejection of `#13`.

- [ ] **Step 2: Run the deck contract and verify RED**

Run: `npm run test:deck`

Expected: FAIL because `src/deck-model.js` still publishes eleven slides and rejects `#12`.

- [ ] **Step 3: Implement the twelve-slide model**

Mirror the fixture records exactly in `src/deck-model.js`, then change hash parsing to:

```js
const match = /^#([1-9]|1[0-2])$/.exec(hash ?? "");
```

- [ ] **Step 4: Run the deck contract and verify GREEN**

Run: `npm run test:deck`

Expected: all deck contract tests pass.

- [ ] **Step 5: Commit the model contract**

```bash
git add presentations/mcp-skills-subagents-intro/src/deck-model.js presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs
git commit -m "feat: expand MCP workshop to twelve slides"
```

### Task 2: Implement the five reviewed visual revisions

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`

**Interfaces:**
- Produces: `visuals["agent-parts"]` as a vertical containing diagram.
- Produces: `visuals["tool-overload"]` as grouped ecommerce catalog plus context meter.
- Produces: `visuals["direct-call-context"]` as a two-call context-growth sequence.
- Produces: `visuals["mcp-code-orders"]` as code/sandbox/final-result flow.
- Produces: `visuals["ecommerce-skills"]` as available versus active Skill state.
- Produces: `visuals["architecture-choice"]` with `.choice-divider` between equal paths.

- [ ] **Step 1: Write failing source-contract assertions**

Add assertions for the new semantic labels and CSS hooks:

```js
assert.match(visuals, /Company ecommerce tool catalog/);
assert.match(visuals, /Product Search/);
assert.match(visuals, /Recipe/);
assert.doesNotMatch(visuals, /animal_fact|get_random_animal_fact/i);
assert.match(visuals, /direct-call-context/);
assert.match(visuals, /Intermediate results enter agent context/);
assert.match(visuals, /One final result returns/);
assert.match(visuals, /Available Skills/);
assert.match(visuals, /Loaded for this order question/);
assert.match(visuals, /Not loaded/);
assert.match(styles, /\.agent-parts-box/);
assert.match(styles, /\.company-tool-catalog/);
assert.match(styles, /\.context-growth-board/);
assert.match(styles, /\.choice-divider/);
```

- [ ] **Step 2: Run the UI contract and verify RED**

Run: `node --test --test-isolation=none tests/ui-source-contract.test.mjs`

Expected: FAIL on the new labels/classes and missing `direct-call-context` visual.

- [ ] **Step 3: Build the large vertical Agent box**

Replace the horizontal recap ribbon with one `.agent-parts-box` containing three stacked compact rows:

```jsx
<div className="compact-board agent-parts-box" aria-label="An agent contains an LLM, a prompt, and tools">
  <DiagramGroup title="AGENT" subtitle="one reasoning and action loop" className="agent-shell">
    <PartRow icon={Bot} title="LLM" detail="reasons" />
    <PartRow icon={MessageSquare} title="Prompt" detail="defines the job" />
    <PartRow icon={Wrench} title="Tools" detail="connect to the world" />
  </DiagramGroup>
</div>
```

Use the existing primitives or equivalent local markup; do not create another component file unless reuse requires it.

- [ ] **Step 4: Build the larger grouped tool catalog**

Make `.company-tool-catalog` occupy most of slide 4. Render four domain rows with the exact groups from the spec and a visible `100 tool schemas` context meter. Keep Orders saturated and Product Search, Store, and Recipe muted. Remove all animal-tool copy.

- [ ] **Step 5: Add the direct-call context-growth visual**

Register `"direct-call-context": DirectCallContextVisual`. Show:

```text
Order question -> list_orders -> matching-orders payload -> Context grows
               -> get_order   -> detailed-order payload  -> Context grows again
```

Label the accumulating region `Intermediate results enter agent context` and retain both tool schemas in the visible context inventory.

- [ ] **Step 6: Clarify the MCP Code contrast**

Keep the syntax-highlighted order program large. Add a compact agent-context result at the right labeled `One final result returns`; keep `list_orders` and `get_order` inside the bounded sandbox. State `Intermediate payloads stay inside execution` without claiming zero token use.

- [ ] **Step 7: Show on-demand Skill activation**

On slide 10, show `Available Skills` as a lightweight discovery strip. For the order question, visually activate `order-support Skill`, its instructions, and `list_orders`/`get_order`. Mark Product and Store `Not loaded`. Include the sentence `If the user never asks, that Skill's full context and domain tools are not loaded.`

- [ ] **Step 8: Add the final vertical divider**

Make slide 12 a three-column grid: equal Skill path, `.choice-divider`, equal subagent path. The divider must remain at least 2 px wide at 1333×1053 and collapse to a horizontal divider below the mobile breakpoint.

- [ ] **Step 9: Run UI and full unit contracts and verify GREEN**

Run: `npm test`

Expected: all configured Node tests pass with twelve registered visuals and no interim images.

- [ ] **Step 10: Commit the visual revision**

```bash
git add presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx presentations/mcp-skills-subagents-intro/src/styles.css presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs
git commit -m "feat: clarify context and Skill loading in MCP deck"
```

### Task 3: Verify and refresh the private artifact

**Files:**
- Regenerate: `presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html`
- Update derived copy: `$HOME/codex-rendered/plans/mcp-skills-subagents-intro.html`
- Update derived portal index description: `$HOME/codex-rendered/index.html`

**Interfaces:**
- Produces: a self-contained twelve-slide HTML deck at the existing private tailnet URL.

- [ ] **Step 1: Build both Sites and standalone artifacts**

Run: `npm run build`

Expected: Vite and standalone finalizer exit 0; the generated artifact contains twelve slides.

- [ ] **Step 2: Run all automated verification**

Run:

```bash
npm test
npm run test:sites
npm run verify:browser
```

Expected: all Node tests pass; browser verification passes at 1600×900 and 1333×1053, mobile, overview, keyboard navigation, reduced motion, capture mode, and offline mode.

- [ ] **Step 3: Capture and inspect all twelve slides**

Use the existing Puppeteer capture path at 1333×1053. Inspect slides 1, 4, 7, 8, 10, and 12 individually and the remaining slides in contact sheets. Reject overlap, unreadable code, undersized grouped tools, hidden divider, or content crossing the footer.

- [ ] **Step 4: Run the privacy and artifact checks**

Confirm the standalone HTML contains no API keys, `.env` values, raw logs, local filesystem paths, or unrelated repository content. Confirm it remains image-independent.

- [ ] **Step 5: Refresh the authorized private preview**

Copy the standalone HTML to `$HOME/codex-rendered/plans/`, update the portal description to twelve slides, and verify:

```bash
curl -fsS https://npatta01-framework.tail481212.ts.net/plans/mcp-skills-subagents-intro.html -o /tmp/mcp-deck-live.html
cmp -s /tmp/mcp-deck-live.html "$HOME/codex-rendered/plans/mcp-skills-subagents-intro.html"
tailscale serve status
```

Expected: live/local comparison succeeds and the existing mapping remains tailnet-only with no Funnel.

- [ ] **Step 6: Commit the regenerated source artifact**

```bash
git add presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
git commit -m "build: refresh twelve-slide MCP deck"
```

