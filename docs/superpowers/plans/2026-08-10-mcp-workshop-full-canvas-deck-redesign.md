# MCP Workshop Full-Canvas Deck Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the current illustration-heavy MCP workshop deck with a dense full-canvas teaching board, deliver a verified thirteen-slide private preview, and finish the fifteen-slide deck after the instructor supplies the Inspector and Phoenix captures.

**Architecture:** Keep the existing React/Vite presentation shell and standalone build, but replace the slide data shape, page composition, visual registry, and CSS. The interim model contains thirteen complete image-independent slides; the final model inserts the real Inspector and Phoenix slides without publishing empty image frames.

**Tech Stack:** React 19.2.0, Vite 6.4.2, lucide-react, Node's built-in test runner, Puppeteer Core, vite-plugin-singlefile, private Tailscale Serve, OpenAI Sites.

## Global Constraints

- The final deck contains exactly fifteen slides and runs before `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`.
- The interim private preview contains exactly thirteen complete slides and omits the two screenshot slides.
- Use the approved light full-canvas teaching-board design: compact header, large teaching canvas, short takeaway footer.
- Remove all Animal Orders illustrations and repeated concept-chip rows.
- Use navy `#132238` on near-white `#f8fafc`; order teal, product blue, store orange, unrelated purple, Skill amber, and subagent coral.
- Titles are no larger than 52 px at 1600×900 and use at most two lines.
- Code is at least 22 px at 1600×900 and 16 px at 1333×1053, with no horizontal scrolling.
- `tools_weather.py` is simulated local logic; only `tools_order.py` is described as the hosted-service HTTP wrapper.
- Teach the exact boundary: tool filter = which tools; Skill = same-agent instructions/resources; subagent = separate prompt/tools/context/loop.
- The `/mcp-code` surface exposes only `execute`, and generated code calls prepared product tools inside a bounded sandbox.
- The final screenshot slides use only instructor-supplied captures and visible measured values.
- Preserve unrelated worktree changes and stage only this deck, its redesign documentation, and the sanitized private preview copy.
- Do not deploy a new OpenAI Sites version until the final fifteen-slide deck passes verification.

---

## File map

- `presentations/mcp-skills-subagents-intro/src/deck-model.js`: interim thirteen-slide data, then final fifteen-slide data and dynamic hash parsing.
- `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`: exact expected slide objects.
- `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`: content, uniqueness, navigation, and bounds.
- `presentations/mcp-skills-subagents-intro/src/App.jsx`: compact header, full-canvas visual region, footer, controls, and overview.
- `presentations/mcp-skills-subagents-intro/src/diagram-primitives.jsx`: reusable agent, tool, flow, panel, and code primitives.
- `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`: visual registry and thirteen conceptual compositions, then two screenshot figures.
- `presentations/mcp-skills-subagents-intro/src/styles.css`: full-canvas visual system, responsive behavior, capture, print, and reduced motion.
- `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`: source-level safety and renderer registration contracts.
- `presentations/mcp-skills-subagents-intro/tests/verify-deck-browser.mjs`: runtime copy, density, readability, navigation, and offline checks.
- `presentations/mcp-skills-subagents-intro/tests/browser-deck-contract.test.mjs`: invokes the runtime verifier.
- `presentations/mcp-skills-subagents-intro/public/images/mcp-inspector-orders.png`: final instructor-supplied Inspector capture.
- `presentations/mcp-skills-subagents-intro/public/images/phoenix-agent-trace.png`: final instructor-supplied Phoenix capture.
- `presentations/mcp-skills-subagents-intro/scripts/standalone-helpers.mjs`: final two-image embedding list.
- `presentations/mcp-skills-subagents-intro/tests/standalone-*.test.mjs`: standalone asset and sidecar contracts.
- `presentations/mcp-skills-subagents-intro/README.md`: final story, controls, verification, and delivery paths.

---

### Task 1: Replace the content model with the thirteen-slide interim story ✅

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/deck-model.js`

**Interfaces:**
- Produces: `slides: Slide[]`, where `Slide` is `{ id, section, title, takeaway, next, visual }`.
- Preserves: `getSlideIndexFromHash`, `getSlideHash`, `getCanonicalSlideHash`, `createDeckState`, and `reduceDeckState`.

- [x] **Step 1: Write the exact interim fixture**

Use these records:

```js
export const expectedSlides = [
  ["Recap", "Agent = LLM + prompt + tools", "The LLM reasons, the prompt defines the job, and tools connect the agent to the world.", "Next: a real ADK agent", "agent-parts"],
  ["From last week", "A simple ADK order agent", "The agent declaration is small; the tool wrappers carry the service details.", "Next: why it stops scaling", "simple-adk"],
  ["Why change?", "Our first agent does not scale", "We need reusable capabilities—and a way to keep each agent focused.", "Next: publish once", "scaling-problems"],
  ["MCP", "Publish the capability once", "MCP publishes one reusable contract that many clients can call.", "Next: connect ADK", "mcp-reuse"],
  ["ADK + MCP", "ADK connects to the MCP server", "McpToolset adapts remote tools into the agent's familiar tool interface.", "Next: focus the tools", "adk-mcp"],
  ["Focus", "Keep the agent focused", "The server may offer many tools; each agent should receive only the relevant subset.", "Next: MCP Code", "tool-focus"],
  ["MCP Code", "One execution tool, a small program", "The agent composes prepared calls inside one bounded sandbox program.", "Next: Skills", "mcp-code"],
  ["Skills", "What is a Skill?", "A Skill packages how to do the job; tools still perform the actions.", "Next: same-agent focus", "skill-definition"],
  ["Skill path", "Focus the same agent", "Use a Skill when the same agent needs a reusable procedure and supporting context.", "Next: compare boundaries", "skill-path"],
  ["Choose a boundary", "Two ways to focus", "Choose same-agent guidance or a separate-agent boundary.", "Next: subagents", "focus-choices"],
  ["Subagents", "What is a subagent?", "A subagent is another agent—not another tool.", "Next: delegation", "subagent-definition"],
  ["Delegation", "One coordinator, two specialists", "The coordinator owns the conversation; specialists own focused jobs.", "Next: your design", "coordinator-delegation"],
  ["Your turn", "How would you build our agent?", "Connect capabilities, focus the context, and choose the right boundary.", "Next: live order demo", "invitation"],
].map(([section, title, takeaway, next, visual], index) => ({
  id: `slide-${String(index + 1).padStart(2, "0")}`,
  section,
  title,
  takeaway,
  next,
  visual,
}));
```

- [x] **Step 2: Update model contracts before production data**

Assert exact fixture equality, thirteen unique ids, thirteen unique visual keys, non-empty section/title/takeaway/next fields, `END` landing on index 12, `#13` mapping to index 12, and rejection of `#0`, `#14`, `#01`, and non-numeric hashes.

- [x] **Step 3: Run the model test and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:deck`

Expected: FAIL because the current model still has the old fields and story.

- [x] **Step 4: Implement the exact fixture and thirteen-slide hash parser**

Use `/^#([1-9]|1[0-3])$/` for the interim parser. Keep reducer bounds based on `slides.length`.

- [x] **Step 5: Run the model test and verify GREEN**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:deck`

Expected: all content and navigation tests PASS.

- [x] **Step 6: Commit the interim story**

```bash
git add presentations/mcp-skills-subagents-intro/src/deck-model.js presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs
git commit -m "feat: define full-canvas MCP workshop story"
```

---

### Task 2: Replace the slide shell with the full-canvas teaching board ✅

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/App.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`

**Interfaces:**
- Consumes: the new `Slide` fields from Task 1.
- Produces: stable selectors `[data-slide-header]`, `[data-slide-visual]`, `[data-slide-footer]`, `[data-deck-action]`, and `[data-deck-overview]`.

- [x] **Step 1: Write the failing shell contract**

Assert that `App.jsx` renders `slide.section`, `slide.title`, `slide.takeaway`, and `slide.next`; contains header/visual/footer selectors; and no longer renders `slide.message`, `slide.chips`, or `concept-chips`. Assert that source and CSS contain none of `animal-tools.png`, `animal-success.png`, `Georgia`, or `--plum`.

- [x] **Step 2: Run the source contract and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && node --test tests/ui-source-contract.test.mjs`

Expected: FAIL because the old two-column shell and editorial visual system remain.

- [x] **Step 3: Implement the new semantic slide composition**

Render each slide as:

```jsx
<section aria-roledescription="slide" data-slide-frame>
  <header className="slide-header" data-slide-header>
    <div><span className="section-label">{slide.section}</span><h1>{slide.title}</h1></div>
    <span className="slide-number">{String(index + 1).padStart(2, "0")}</span>
  </header>
  <SlideVisual visual={slide.visual} />
  <footer className="slide-footer" data-slide-footer>
    <strong>{slide.takeaway}</strong><span>{slide.next}</span>
  </footer>
</section>
```

Preserve the existing keyboard, tap, swipe, hash, overview focus trap, progress, capture, and reduced-motion behavior.

- [x] **Step 4: Replace the visual system CSS**

Use a slide grid of `minmax(96px, 13vh) 1fr minmax(64px, 10vh)`, near-white background, navy headers, and `padding: clamp(16px, 2.2vw, 34px)`. Set the visual region to at least `min-height: 0`, `width: 100%`, and internal panels to stretch. Keep controls compact in the lower-right corner above the footer edge. At `max-width: 760px`, allow vertical scrolling while preserving readable code and stacked panels.

- [x] **Step 5: Run the source contract and verify GREEN**

Run: `cd presentations/mcp-skills-subagents-intro && node --test tests/ui-source-contract.test.mjs`

Expected: shell and style contracts PASS.

- [x] **Step 6: Commit the teaching-board shell**

```bash
git add presentations/mcp-skills-subagents-intro/src/App.jsx presentations/mcp-skills-subagents-intro/src/styles.css presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs
git commit -m "feat: add full-canvas deck shell"
```

---

### Task 3: Build the thirteen image-independent teaching visuals ✅

**Files:**
- Create: `presentations/mcp-skills-subagents-intro/src/diagram-primitives.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`
- Modify: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/verify-deck-browser.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/browser-deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/scripts/standalone-helpers.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/standalone-finalizer.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/standalone-artifact.test.mjs`

**Interfaces:**
- Produces: `ToolPill({ domain, children, muted })`, `AgentCard({ title, detail, tone })`, `FlowArrow()`, `TeachingPanel({ title, meta, children })`, and `CodeSample({ children, className })`.
- Produces: one registered renderer for every interim visual key.

- [x] **Step 1: Write failing renderer and browser contracts**

The source contract must require every fixture visual key in `SlideVisual.jsx`, the exact ADK declaration strings `order_agent = Agent(` and `tools=[list_orders, get_order]`, the exact distinction phrases `same agent` and `separate agent`, and absence of `<img` in the interim renderer.

The interim standalone contracts must require an empty `assetPaths` list, exactly zero embedded image data URLs, and no runtime `<img>` elements.

Extend the browser verifier to assert:

```text
13 exact slides at 1600×900 and 1333×1053
header, visual, and footer do not overlap
visual width >= 80% of slide width
visual height >= 58% of slide height
titles use at most two rendered lines
important card labels use at most two rendered lines
slide 2 contains the complete ADK Agent declaration
slide 7 code font >= 22 px at 1600×900 and >= 16 px at 1333×1053
slide 7 code scrollWidth == clientWidth
no interim slide contains an img element
overview contains 13 reachable entries
```

- [x] **Step 2: Run source and browser checks and verify RED**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
node --test tests/ui-source-contract.test.mjs
node --test tests/standalone-finalizer.test.mjs
npm run build
npm run verify:browser
```

Expected: source and browser checks FAIL because the new renderers and density rules are not implemented.

- [x] **Step 3: Implement shared diagram primitives**

Use semantic `<article>`, `<section>`, `<strong>`, and `<code>` elements. `ToolPill` maps domains to `tool-order`, `tool-product`, `tool-store`, and `tool-other`; muted pills add `is-muted`. `CodeSample` renders `<pre><code>` and accepts only display content.

- [x] **Step 4: Implement slides 1–7**

Build these exact compositions:

```text
agent-parts: LLM | prompt | tools | agent
simple-adk: large Agent(...) code + question → order agent → get_order → grounded status
scaling-problems: duplicate wrappers panel + 100-tool context panel
mcp-reuse: order/support/product agents → one MCP contract → hosted service
adk-mcp: ADK order agent → McpToolset(url, two-tool filter) → MCP server
tool-focus: five color-coded direct tools → filter funnel → list_orders + get_order
mcp-code: 60% large program + agent → execute(code) → bounded sandbox → prepared tools
```

Use the exact ADK code from the specification and the exact MCP Code program from the specification. On the scaling slide, show two copies of `tools_order.py`, `+ 92 more`, and only the two order tools at full opacity.

- [x] **Step 5: Implement slides 8–13**

Build these exact compositions:

```text
skill-definition: Skill folder with SKILL.md + references/resources → list → inspect → grounded answer
skill-path: same agent before/after loading order-support Skill and focused order MCP tools
focus-choices: equal lanes for Skill (same agent) and subagent (separate agent)
subagent-definition: large coordinator → smaller specialist containing prompt, tools, reason → act → return
coordinator-delegation: mixed request → large coordinator → two smaller specialists → combined answer
invitation: Skill path and subagent path ending at focused MCP tools, plus “How would you build our agent?”
```

Do not describe a Skill as a tool or claim that a Skill enforces tool exposure.

- [x] **Step 6: Add dense responsive styling**

Use full-height grid panels, internal legends, and domain color classes. At 1333×1053, preserve the full-canvas density and minimum code size. At phone widths, stack lanes and panels, allow slide scrolling, and keep footer controls reachable.

Remove the old illustration embedding list from `standalone-helpers.mjs`. The interim artifact must be entirely image-independent, so its finalizer and artifact tests require zero embedded image data URLs.

- [x] **Step 7: Build and verify GREEN**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm run build
npm test
npm run test:sites
npm run verify:browser
```

Expected: all thirteen-slide unit, standalone, Sites, desktop, review-viewport, mobile, navigation, accessibility, and offline checks PASS.

- [x] **Step 8: Commit the complete interim deck**

```bash
git add presentations/mcp-skills-subagents-intro/src presentations/mcp-skills-subagents-intro/tests presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
git commit -m "feat: build full-canvas MCP workshop deck"
```

---

### Task 4: Publish and verify the private thirteen-slide Tailscale preview ✅

**Files:**
- Copy mechanically: `presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html` → `/home/npatta01/codex-rendered/plans/mcp-skills-subagents-intro.html`
- Modify outside repository: `/home/npatta01/codex-rendered/index.html`
- Modify: `docs/superpowers/plans/2026-08-10-mcp-workshop-full-canvas-deck-redesign.md`

**Interfaces:**
- Produces: `https://npatta01-framework.tail481212.ts.net/plans/mcp-skills-subagents-intro.html` as a sanitized, tailnet-only preview.

- [x] **Step 1: Run the pre-copy privacy scan**

Run:

```bash
rg -n "AIza|sk-[A-Za-z0-9]|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|/home/npatta01|\.env" presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
```

Expected: no matches.

- [x] **Step 2: Replace the private rendered copy and update its portal description**

Copy the verified standalone artifact with mode `0644`. Describe it as the thirteen-slide full-canvas preview and state that Inspector and Phoenix slides will be inserted after their captures are supplied.

- [x] **Step 3: Verify the private HTTPS artifact and access boundary**

Run `tailscale serve status --json` and confirm HTTPS port 443 maps `/` to `/home/npatta01/codex-rendered`. Fetch the deck and portal over HTTPS, verify the new title `Agent = LLM + prompt + tools`, the ADK implementation, the Skill/subagent comparison, and the portal link. Confirm no Funnel or public listener exists.

- [x] **Step 4: Record the checkpoint and commit the plan status**

Mark Tasks 1–4 complete in this plan and commit only the plan file:

```bash
git add docs/superpowers/plans/2026-08-10-mcp-workshop-full-canvas-deck-redesign.md
git commit -m "docs: record full-canvas deck checkpoint"
```

---

### Task 5: Insert the two real screenshot slides and finalize fifteen slides

**Precondition:** The instructor has supplied both the MCP Inspector capture and the Phoenix trace/token capture. Do not execute this task before both files exist.

**Files:**
- Replace: `presentations/mcp-skills-subagents-intro/public/images/mcp-inspector-orders.png`
- Create: `presentations/mcp-skills-subagents-intro/public/images/phoenix-agent-trace.png`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/deck-model.js`
- Modify: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`
- Modify: `presentations/mcp-skills-subagents-intro/scripts/standalone-helpers.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/standalone-finalizer.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/standalone-artifact.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/README.md`

**Interfaces:**
- Produces: final slide 5 `inspector` and slide 14 `phoenix-trace`; moves `invitation` to slide 15.
- Produces: exactly two embedded PNG data URLs and no runtime image paths.

- [ ] **Step 1: Inspect, crop, and sanitize both supplied captures**

Retain only the relevant MCP catalog and Phoenix trace/token panels. Remove unrelated projects, identity, query strings, credentials, and unrelated run names. Preserve visible measured values.

- [ ] **Step 2: Extend the fixture to fifteen slides before production changes**

Insert after `mcp-reuse`:

```js
["Inspect", "Inspect the MCP catalog", "The client can discover what exists before it makes a call.", "Next: connect ADK", "inspector"]
```

Insert before `invitation`:

```js
["Observe", "Phoenix shows what happened", "A trace explains both what the agent did and what the run consumed.", "Next: choose your design", "phoenix-trace"]
```

Update the parser to `/^#([1-9]|1[0-5])$/`, assert `#15` maps to index 14, and reject `#16`.

- [ ] **Step 3: Run final model, source, and standalone tests and verify RED**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm run test:deck
node --test tests/ui-source-contract.test.mjs tests/standalone-finalizer.test.mjs
```

Expected: FAIL until the final model, two renderers, and two-image embedding list exist.

- [ ] **Step 4: Implement the full-canvas screenshot figures**

Each figure fills the teaching canvas and has useful alt text, a compact caption, and no more than three callouts. Inspector callouts identify tool name, description, and input schema. Phoenix callouts identify parent span, child spans, and visible latency/token usage.

- [ ] **Step 5: Update standalone embedding and final documentation**

Set `assetPaths` to the exact Inspector and Phoenix image paths. Require exactly two embedded PNG data URLs and byte-for-byte inclusion. Update the README to list the fifteen-slide sequence and both instructor-evidence slides.

- [ ] **Step 6: Run the final verification gate**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm test
npm run test:sites
npm run build
npm run verify:browser
rg -n "AIza|sk-[A-Za-z0-9]|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|/home/npatta01|\.env" dist mcp-skills-subagents-intro.html
```

Expected: all fifteen-slide tests PASS and the privacy scan returns no matches.

- [ ] **Step 7: Commit and deploy the final private Sites version**

Commit the final source, two sanitized captures, tests, artifact, and README. Push an exact subtree commit to the existing private Sites source repository, package the matching build, save a version, deploy it privately, poll to success, and verify slides 1–15 at the production URL.
