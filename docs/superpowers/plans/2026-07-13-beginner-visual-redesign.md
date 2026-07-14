# Beginner-Friendly Visual Storytelling Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Expand the deck to 40 slides and redesign eleven dense teaching slides with editable, icon-led visual explanations for beginners.

**Architecture:** Extend `slides-meta.mjs` with three explicit synthetic bridge entries while preserving all 32 supplied sources and five chapter dividers. Add a small reusable visual vocabulary to `slides.jsx` using Lucide React components, then replace only the annotated slide bodies and append three bridge bodies. Keep the existing deck reducer and navigation shell; make browser verification source-driven so inserted slides do not create brittle numeric tests.

**Tech Stack:** React 19, Vite 6, `lucide-react`, CSS container units, Node test runner, Puppeteer with Google Chrome.

## Global Constraints

- Keep all 32 supplied slides and five chapter dividers; add exactly three synthetic bridge slides for a total of 40.
- Use `lucide-react` as the only new dependency and icon family.
- Keep diagrams editable React and CSS; do not add bitmap illustrations, custom SVG, text-symbol arrows inside slide visuals, or decorative icon sets.
- Preserve the existing five chapter names, contents layout, two-axis navigation, compass, overview, hashes, swipe, keyboard, capture, print, and reduced motion.
- Keep one primary teaching idea and one worked example per redesigned slide.
- This directory is not a Git repository; fresh verification replaces commit steps.

---

### Task 1: Forty-slide metadata and source-driven verification

**Files:**
- Modify: `tests/slides.test.mjs`
- Modify: `src/slides-meta.mjs`
- Modify: `src/App.jsx`
- Modify: `scripts/verify_browser.mjs`

**Interfaces:**
- Produces: three metadata entries with `kind: "bridge"`, sources `bridge-stateless`, `bridge-context-growth`, and `bridge-tool-schema`, and content indices 32–34.
- Consumes: `slideMeta` from the application and verification script.

- [x] **Step 1: Write the failing metadata test**

Assert 40 total entries, 32 `IMG_*` sources, five dividers, three bridges, unique titles, and exact bridge placement immediately after `IMG_0293`, `IMG_0300`, and `IMG_0302`.

```js
assert.equal(slideMeta.length, 40);
assert.deepEqual(
  slideMeta.filter((slide) => slide.kind === "bridge").map((slide) => slide.source),
  ["bridge-stateless", "bridge-context-growth", "bridge-tool-schema"],
);
for (const [source, bridge] of [["IMG_0293", "bridge-stateless"], ["IMG_0300", "bridge-context-growth"], ["IMG_0302", "bridge-tool-schema"]]) {
  const sourceIndex = slideMeta.findIndex((slide) => slide.source === source);
  assert.equal(slideMeta[sourceIndex + 1].source, bridge);
}
```

- [x] **Step 2: Run the focused test to verify RED**

Run: `node --test tests/slides.test.mjs`

Expected: FAIL because the current deck has 37 entries and no bridges.

- [x] **Step 3: Add bridge metadata**

Define `bridgeSlides` with explicit titles, sources, labels, tones, and content indices. Insert each bridge after its `afterSource` while continuing to insert chapter dividers before chapter starts.

```js
export const bridgeSlides = [
  { afterSource: "IMG_0293", title: "One call at a time", source: "bridge-stateless", kind: "bridge", contentIndex: 32, label: "Bridge", tone: "cyan" },
  { afterSource: "IMG_0300", title: "Context grows with every turn", source: "bridge-context-growth", kind: "bridge", contentIndex: 33, label: "Bridge", tone: "amber" },
  { afterSource: "IMG_0302", title: "The model sees a tool description", source: "bridge-tool-schema", kind: "bridge", contentIndex: 34, label: "Bridge", tone: "lime" },
];
```

- [x] **Step 4: Make slide labels and tones metadata-aware**

In `App.jsx`, prefer `meta.label` and `meta.tone` for bridges before falling back to the supplied-slide arrays. Keep dividers driven by their chapter.

- [x] **Step 5: Run the focused test to verify GREEN**

Run: `node --test tests/slides.test.mjs`

Expected: all metadata tests pass with 40 unique titles.

### Task 2: Reusable editable visual vocabulary and Foundations redesign

**Files:**
- Modify: `package.json`
- Modify: `package-lock.json`
- Modify: `src/slides.jsx`
- Modify: `src/styles.css`
- Test: `scripts/verify_browser.mjs`

**Interfaces:**
- Produces: `IconTile`, `FlowArrow`, `MessageRow`, and icon-led diagram class names used by all redesigned slides.
- Consumes: Lucide icons imported from `lucide-react`.

- [x] **Step 1: Add failing browser structure assertions**

Assert that `bridge-stateless` exists and has two `.call-card` elements; `IMG_0294` has no visible skills copy; `IMG_0296` has four `.agent-part` elements; and `IMG_0297` has exactly one `.scenario-row`.

- [x] **Step 2: Run browser verification to verify RED**

Run: `node scripts/verify_browser.mjs`

Expected: FAIL because the metadata and visual classes are not rendered in the current production build.

- [x] **Step 3: Install the icon dependency**

Run: `npm install lucide-react`

Expected: one new production dependency and updated lockfile.

- [x] **Step 4: Add the shared visual components**

Create small presentational components in `slides.jsx` that render Lucide icons with adjacent text. Icons receive `aria-hidden="true"`; visible labels carry meaning.

```jsx
function IconTile({ icon: Icon, title, children, tone = "neutral", className = "" }) {
  return <article className={`icon-tile ${className}`} data-tone={tone}>
    <div className="icon-frame"><Icon aria-hidden="true" /></div>
    <div><h3>{title}</h3><p>{children}</p></div>
  </article>;
}
```

- [x] **Step 5: Implement the bridge and Foundations visuals**

Append the `bridge-stateless` body to `slideContent`. Replace `IMG_0294`, `IMG_0296`, and `IMG_0297` with the approved call-flow, agent architecture, and one-scenario comparison. Use `BrainCircuit`, `Wrench`, `RefreshCw`, `Database`, `MessageSquare`, `Search`, and `ShoppingCart`.

- [x] **Step 6: Add visual-system CSS**

Add square icon frames, flow connectors using Lucide components, scenario lanes, call cards, and responsive sizing. Reuse `--cyan`, `--lime`, `--amber`, `--violet`, `--coral`, `--surface-2`, and `--line`.

- [x] **Step 7: Build and run browser verification to verify GREEN**

Run: `npm run build && node scripts/verify_browser.mjs`

Expected: Foundations structure assertions pass without overflow or console errors.

### Task 3: Prompt, context, and tool visuals

**Files:**
- Modify: `src/slides.jsx`
- Modify: `src/styles.css`
- Test: `scripts/verify_browser.mjs`

**Interfaces:**
- Consumes: shared icon tiles, message rows, and bridge content slots 33–34.
- Produces: `.message-stack`, `.turn-columns`, `.context-growth`, `.context-concern-grid`, `.tool-definition-layout`, and `.tool-schema-layout`.

- [x] **Step 1: Add failing browser assertions**

Assert four message rows on `IMG_0298`; two turn columns on `IMG_0300`; three growth stacks on `bridge-context-growth`; three icon zones plus preview copy on `IMG_0301`; no `.language-json` block on `IMG_0302`; one `.tool-schema-layout` on `bridge-tool-schema`; and three protocol steps on `IMG_0303`.

- [x] **Step 2: Run browser verification to verify RED**

Expected: FAIL on the first missing redesigned class.

- [x] **Step 3: Implement message and turn visuals**

Use `ShieldCheck`, `User`, `MessagesSquare`, and `Wrench` for the prompt stack. Use the same row component in the Turn 1 / Turn 2 columns and mark the new Turn 2 message with a visible `New` label.

- [x] **Step 4: Implement context growth and concern visuals**

Append `bridge-context-growth` with three increasingly tall stacks. Replace `IMG_0301` with `CircleDollarSign`, `Gauge`, and `Focus` zones plus the exact preview: `Later: compaction summarizes old history; on-demand skills load detail only when needed.`

- [x] **Step 5: Separate tool definition, schema, and runtime**

Keep only Python plus a Wrench capability card on `IMG_0302`. Append `bridge-tool-schema` with function signature and generated schema. Keep `IMG_0303` as the three-stage model request → framework execution → result injection flow.

- [x] **Step 6: Add layout CSS and verify GREEN**

Run: `npm run build && node scripts/verify_browser.mjs`

Expected: all prompt/context/tool structure assertions pass with no clipping.

### Task 4: ReAct, skill, and sub-agent visuals

**Files:**
- Modify: `src/slides.jsx`
- Modify: `src/styles.css`
- Test: `scripts/verify_browser.mjs`

**Interfaces:**
- Produces: `.react-cycle`, `.react-storyboard`, `.skill-activation`, and `.subagent-flow`.

- [x] **Step 1: Add failing browser assertions**

Assert three nodes and three Lucide connectors on `IMG_0304`; six labeled storyboard steps and no monolithic code frame on `IMG_0305`; four capability documents with one active skill on `IMG_0306`; and a separate specialist boundary plus returned result on `IMG_0308`.

- [x] **Step 2: Run browser verification to verify RED**

Expected: FAIL because the visual classes do not exist.

- [x] **Step 3: Implement the ReAct cycle and storyboard**

Use `BrainCircuit`, `Wrench`, `Eye`, `RefreshCw`, and `ArrowRight`. Keep actual function calls in `Inline` components and all explanatory copy in normal text.

- [x] **Step 4: Implement skill activation**

Use `Bot`, `FileText`, `Utensils`, `Package`, `Undo2`, and `Search`. Render Recipe as the one active capability and show it entering the active context stack.

- [x] **Step 5: Implement the sub-agent boundary flow**

Use a parent `Bot`, an `AgentTool` connector, a violet specialist boundary, `Globe2` search capability, and a returned summary card. Keep the three approved facts as short labels.

- [x] **Step 6: Add layout CSS and verify GREEN**

Run: `npm run build && node scripts/verify_browser.mjs`

Expected: all agent-pattern assertions pass and browser console remains clean.

### Task 5: Source-driven navigation checks, visual QA, and handoff

**Files:**
- Modify: `scripts/verify_browser.mjs`
- Modify: `design-qa.md`
- Generate: `renders/slide-01.png` through `renders/slide-40.png`
- Generate: `renders/beginner-redesign-contact.png`

**Interfaces:**
- Consumes: `slideMeta` and all redesigned DOM classes.
- Produces: durable 40-slide verification and visual evidence.

- [x] **Step 1: Replace brittle display-number references**

Import `slideMeta` into `verify_browser.mjs` and add `numberFor(source)` / `urlFor(source)` helpers. Address teaching slides by source and assert counters using their computed one-based positions. Keep only intentional fixed checks for the first slide and total count.

- [x] **Step 2: Verify bridge navigation boundaries**

Assert down navigation crosses supplied → bridge → supplied within a chapter, horizontal navigation still lands on chapter dividers, divider down enters the first teaching slide, and the final counter is `40 / 40`.

- [x] **Step 3: Run full automated verification**

Run: `npm test && npm run build && node scripts/verify_browser.mjs`

Expected: all tests pass, Vite exits 0, browser reports 40 slides and zero console errors.

- [x] **Step 4: Render all 40 slides and inspect redesigned states**

Run: `node scripts/render_deck.mjs`

Expected: `Rendered 40/40 slides`. Inspect slides for the eleven annotated sources and three bridges at 1600 × 900, plus the 390 × 844 shell.

- [x] **Step 5: Update design QA**

Record the 14 redesigned/bridge evidence paths, icon-system consistency, beginner pacing, source preservation, navigation checks, responsive bounds, and any resolved findings. Keep `final result: passed` only if no P0/P1/P2 finding remains.

- [x] **Step 6: Run fresh completion verification**

Run: `npm test && npm run build && node scripts/verify_browser.mjs && node scripts/render_deck.mjs && rg -n "final result: passed" design-qa.md`

Expected: every command exits 0, 40/40 slides render, and QA remains passed.
