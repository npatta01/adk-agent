# MCP Workshop Deck 16-Slide Responsive Revision Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Expand the MCP workshop deck to 16 slides, clarify context flow and the Skills-to-subagents transition, and eliminate title-rule overlap in wide, short browsers.

**Architecture:** Keep the existing data-driven React deck and CSS teaching-board system. Add one visual key and one slide-model entry, revise three existing diagram components, and extend the Puppeteer verifier with geometry assertions that reproduce the reported viewport failure.

**Tech Stack:** React 19, Vite 6, Node test runner, Puppeteer Core, CSS Grid, standalone HTML build.

## Global Constraints

- The deck contains exactly 16 slides.
- No raster illustrations are added.
- The external-browser regression viewport is 2048×835.
- Existing keyboard navigation, overview, reduced-motion behavior, offline runtime, and tailnet-only hosting remain intact.
- Notebook and MCP-service behavior do not change.

## File structure

- `src/deck-model.js`: canonical slide order, labels, takeaways, next cues, and hash bounds.
- `src/SlideVisual.jsx`: semantic diagram markup for overload, cumulative context, transition, and subagent slides.
- `src/styles.css`: responsive geometry, connected flows, cumulative sizing, and title-rule separation.
- `tests/deck-fixture.mjs`: expected 16-slide story.
- `tests/deck-contract.test.mjs`: slide count, navigation, and hash bounds.
- `tests/verify-deck-browser.mjs`: browser geometry and content regression checks.
- `tests/ui-source-contract.test.mjs`: source-level registration for the new visual.
- `mcp-skills-subagents-intro.html`: generated standalone artifact.
- `$HOME/codex-rendered/plans/mcp-skills-subagents-intro.html`: private derived portal copy.

---

### Task 1: Lock down the 16-slide story and reported layout failures

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/verify-deck-browser.mjs`

**Interfaces:**
- Consumes: `slides`, `getSlideIndexFromHash`, and rendered `data-slide-*` attributes.
- Produces: a failing 16-slide contract and geometry checks for the implementation tasks.

- [ ] **Step 1: Add the transition slide to the expected fixture**

Insert this entry between Skill architecture and Why subagents:

```js
["Choose a boundary", "Skills focus one agent; subagents create another", "Use a Skill to load a procedure into the same agent. Use a subagent when the work deserves its own prompt, tools, context, and loop.", "Next: why subagents", "skill-subagent-transition"],
```

- [ ] **Step 2: Change navigation and hash expectations to 16**

Update the contract names and assertions so `#16` maps to index 15, `#17` is rejected, and `END` stops at index 15.

```js
assert.equal(getSlideIndexFromHash("#16"), 15);
assert.equal(getSlideHash(99), "#16");
assert.equal(reduceDeckState({ currentIndex: 15, overviewOpen: false }, { type: "NEXT" }).currentIndex, 15);
```

- [ ] **Step 3: Add red-capable browser measurements**

Collect these values from the active slide:

```js
const headerTitle = slide.querySelector("h1").getBoundingClientRect();
const headerRuleY = Number.parseFloat(getComputedStyle(header).borderBottomWidth) > 0
  ? header.getBoundingClientRect().bottom
  : null;
const contextFlow = visual.querySelector(".agent-context-flow");
const stages = [...visual.querySelectorAll(".context-stage")].map((node) => ({
  height: node.getBoundingClientRect().height,
  layers: node.querySelectorAll(".context-layer").length,
}));
const delegationLabel = visual.querySelector(".delegation-arrow-label");
```

Assert that the title bottom stays above the rule, slide 5 contains `.agent-context-flow`, slide 8 has layer counts `[2, 3, 4]` with strictly increasing heights, and the delegation label has horizontal writing mode with at least 16px computed font size.

- [ ] **Step 4: Add the reported viewport**

Add `{ width: 2048, height: 835 }` to the desktop viewport loop and update overview-count and completion-copy assertions from 15 to 16.

- [ ] **Step 5: Run the targeted tests and verify they fail**

Run:

```bash
npm test
npm run build
npm run verify:browser
```

Expected: model/source tests fail because slide 16 and the new visual do not exist; browser checks fail on the missing connected flow, cumulative sizing, or title separation.

### Task 2: Implement the slide story and visual semantics

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/src/deck-model.js`
- Modify: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`

**Interfaces:**
- Consumes: existing `CompactAgent`, `FlowArrow`, `ToolPill`, and icon primitives.
- Produces: `skill-subagent-transition`, `.agent-context-flow`, `.context-progression-arrow`, and `.delegation-arrow-label` markup for CSS and browser tests.

- [ ] **Step 1: Add the canonical transition slide and extend hash parsing**

Insert the fixture entry into `slides` and change the hash regex to accept 1–16:

```js
const match = /^#([1-9]|1[0-6])$/.exec(hash ?? "");
```

- [ ] **Step 2: Connect the overload agent to its context**

Wrap the question, agent, connector, and meter in `.agent-context-flow`. Use a downward `FlowArrow` between the agent and meter so the visual reads as one causal path.

- [ ] **Step 3: Make direct-call context semantically cumulative**

Keep layer counts 2, 3, and 4. Add `.context-progression-arrow` elements between the three stages and stage modifiers `stage-start`, `stage-list`, and `stage-detail` so CSS can grow each state while retaining every earlier layer.

- [ ] **Step 4: Add the horizontal boundary transition visual**

Implement `SkillSubagentTransition` as two full-width horizontal lanes:

```jsx
<section className="boundary-lane boundary-skill">same agent + selected Skill</section>
<section className="boundary-lane boundary-subagent">parent agent → separate specialist agent</section>
```

The center message reads: “Same agent boundary when a procedure is enough. Separate agent boundary when a domain needs isolation.”

- [ ] **Step 5: Make delegation text explicit and readable**

Replace the rotated generic `FlowArrow` in `SubagentBenefits` with a dedicated horizontal `.delegation-arrow` containing `.delegation-arrow-label` and a right arrow icon.

- [ ] **Step 6: Register the new visual**

Add `"skill-subagent-transition": SkillSubagentTransition` to the visual map and assert its source registration in `ui-source-contract.test.mjs`.

- [ ] **Step 7: Run model and source tests**

Run:

```bash
npm test
```

Expected: slide/content contracts pass; browser verification may still fail until CSS is updated.

### Task 3: Implement responsive geometry and the overlap fix

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`

**Interfaces:**
- Consumes: semantic classes created in Task 2.
- Produces: non-overlapping headers, connected context flow, cumulative stages, horizontal transition lanes, and readable delegation.

- [ ] **Step 1: Fix title and divider geometry**

Remove fixed/minimum header assumptions that allow wrapped text to cross the divider. Give `.slide-header` content-driven block sizing, a positive bottom gap, and a border that participates in normal layout. Keep `h1` line-height at or above `1.02` and prevent the slide number from affecting title height.

- [ ] **Step 2: Style the connected overload flow**

Make `.agent-context-flow` one bordered grid region with rows for request/agent, vertical connector, and context meter. The meter must sit directly below the agent and occupy the same visual column.

- [ ] **Step 3: Style cumulative context growth**

Use a five-column desktop grid: stage, arrow, stage, arrow, stage. Set progressively larger minimum heights and widths for `stage-start`, `stage-list`, and `stage-detail`, while preserving the 2/3/4-layer stacks. At widths below 900px, stack stages vertically and rotate only arrow icons—not text.

- [ ] **Step 4: Style the transition and delegation slides**

Use wide horizontal bands for `.boundary-lane`; visually contrast same-boundary Skill flow from separate-boundary subagent flow. Keep `.delegation-arrow-label` horizontal, at least 16px, and place it between parent and specialist without rotation.

- [ ] **Step 5: Run the full deck verification**

Run:

```bash
npm run build
npm test
npm run test:sites
npm run verify:browser
```

Expected: all checks pass, including 2048×835, three existing desktop sizes, two stacked sizes, and all 16 slides.

### Task 4: Publish the revised private artifact and update the PR

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html`
- Modify: `$HOME/codex-rendered/plans/mcp-skills-subagents-intro.html` (derived copy, not committed)

**Interfaces:**
- Consumes: passing production standalone build.
- Produces: updated tailnet-only deck and PR commits.

- [ ] **Step 1: Confirm the standalone artifact is current**

Run:

```bash
npm run build
npm test
npm run test:sites
npm run verify:browser
```

Expected: zero failures and browser completion text reports 16 slides.

- [ ] **Step 2: Copy only the sanitized standalone artifact to the portal**

Copy `mcp-skills-subagents-intro.html` to `$HOME/codex-rendered/plans/mcp-skills-subagents-intro.html`. Do not copy source files, logs, environment files, or notebook data.

- [ ] **Step 3: Verify the live private URL**

Run:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://npatta01-framework.tail481212.ts.net/plans/mcp-skills-subagents-intro.html
tailscale serve status
```

Expected: HTTP 200 and an existing tailnet-only Serve mapping with no Funnel.

- [ ] **Step 4: Commit only deck files and push**

Stage the presentation source, tests, generated standalone artifact, and this plan. Do not stage unrelated dirty worktree files.

```bash
git add docs/superpowers/plans/2026-08-11-mcp-deck-16-slide-responsive-revision.md presentations/mcp-skills-subagents-intro
git commit -m "fix(deck): clarify context and subagent transitions"
git push
```

- [ ] **Step 5: Verify PR 12 contains the new commit**

Run:

```bash
gh pr view 12 --json url,state,isDraft,headRefOid
```

Expected: draft PR 12 remains open and its head commit matches local `HEAD`.
