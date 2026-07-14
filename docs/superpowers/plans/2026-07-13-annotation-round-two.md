# Annotation Round Two Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Revise the deck to at least 42 slides with six chapters, larger accessible teaching content, clearer prompt/tool boundaries, a sub-agent comparison, and correctly sequenced callback instruction.

**Architecture:** Keep `slides-meta.mjs` as the source of truth for all slide and chapter order. Extend the existing synthetic-slide pattern for the new sub-agent comparison, reuse the current Lucide/React visual vocabulary, and make verification compute slide positions and total count from metadata. Begin with 42 slides; add further synthetic slides only when 1600×900 inspection shows that accessible type and one-idea-per-slide cannot coexist.

**Tech Stack:** React 19, Vite 6, Lucide React, PrismJS, CSS container units, Node test runner, Python unittest, Puppeteer.

## Global Constraints

- Preserve all 32 supplied `IMG_*` sources exactly once.
- Preserve the three existing beginner bridges.
- Use six chapters: Foundations; Prompt & Context; Tools & Tool Calling; Agent Patterns; Google ADK; Build & Finish.
- Keep all visuals editable React and CSS using the existing Lucide icon family.
- Use the full safe canvas before reducing type size; split dense teaching ideas when necessary.
- Keep horizontal chapter navigation, vertical in-section navigation, overview, hashes, swipe, keyboard, capture, print, reduced motion, and responsive bounds.
- Do not publish or change sharing permissions.
- This directory is not a Git repository; fresh verification replaces commit steps.

---

### Task 1: Six-chapter metadata and accessible slide expansion

**Files:**
- Modify: `tests/slides.test.mjs`
- Modify: `src/slides-meta.mjs`
- Modify: `src/slides.jsx`
- Modify: `src/App.jsx` only if metadata-aware labels need adjustment

**Interfaces:**
- Produces: `chapters` with six entries and synthetic source `bridge-subagent-comparison` after `IMG_0308`.
- Consumes: existing `slideMeta` assembly, bridge insertion, chapter divider, and `contentIndex` conventions.

- [x] **Step 1: Write failing metadata tests**

Assert six chapter titles, at least 42 total slides, 32 supplied sources, six dividers, three existing bridges, one sub-agent comparison, exact placement before/after prerequisite sources, and unique titles.

```js
assert.deepEqual(chapters.map(({ title }) => title), [
  "Foundations",
  "Prompt & Context",
  "Tools & Tool Calling",
  "Agent Patterns",
  "Google ADK",
  "Build & Finish",
]);
assert.ok(slideMeta.length >= 42);
assert.equal(slideMeta.filter(({ source }) => source.startsWith("IMG_")).length, 32);
assert.equal(slideMeta.filter(({ kind }) => kind === "divider").length, 6);
const subagent = slideMeta.findIndex(({ source }) => source === "IMG_0308");
assert.equal(slideMeta[subagent + 1].source, "bridge-subagent-comparison");
```

- [x] **Step 2: Run the metadata test and verify RED**

Run: `node --test tests/slides.test.mjs`

Expected: failure because the deck still has five chapters and no sub-agent comparison slide.

- [x] **Step 3: Implement six chapters and synthetic comparison metadata**

Rename chapter 02 to Prompt & Context, add chapter 03 at `IMG_0302`, and renumber later chapters 04–06. Add `bridge-subagent-comparison` with its own title, label, tone, and content index.

- [x] **Step 4: Add the synthetic content body placeholder with real approved copy**

Add the comparison slide body to `slideContent` so every new metadata entry resolves to visible content. Use the approved “Without a sub-agent” and “With a sub-agent” language; no filler or placeholder copy.

- [x] **Step 5: Run the metadata test and verify GREEN**

Run: `node --test tests/slides.test.mjs`

Expected: all metadata tests pass with at least 42 unique slides.

### Task 2: Chatbot, prompt, and context readability

**Files:**
- Modify: `scripts/verify_browser.mjs`
- Modify: `src/slides.jsx`
- Modify: `src/styles.css`

**Interfaces:**
- Produces: `.chatbot-sample-answer`, `.request-bundle-label`, `.previous-query`, and `.previous-tool-result`.
- Consumes: existing `scenario-row`, `message-stack`, `turn-columns`, Lucide icons, and source-driven browser helpers.

- [x] **Step 1: Add failing browser assertions**

Assert that `IMG_0297` contains a sample chatbot answer and three agent actions; `IMG_0298` contains “one model request” and four message rows; `IMG_0300` contains explicit previous-query and previous-tool-result elements. Assert increased computed font-size floors for the annotated regions.

- [x] **Step 2: Build and run browser verification to verify RED**

Run: `npm run build && TMPDIR=/home/npatta01/.cache/tmp CHROME=/home/npatta01/.cache/ms-playwright/chromium_headless_shell-1500787146/chrome-headless-shell-linux64/chrome-headless-shell node scripts/verify_browser.mjs`

Expected: failure on the first missing annotation-specific class or copy assertion.

- [x] **Step 3: Implement the sample answer and larger agent actions**

Replace “Text answer only” with a short quoted response that states the chatbot cannot verify live inventory or modify the cart. Increase action icon, label, and row sizing using the available panel height.

- [x] **Step 4: Clarify one request versus multiple turns**

Add a full-width bundle heading above the four message rows: `Framework assembles one model request`. Keep System, User, History, and Tool result as message types within that request.

- [x] **Step 5: Expand the previous-turn evidence**

Replace the single “Earlier turn” row with two larger rows containing the exact previous query and a concrete prior tool result summary. Preserve the current-turn row as a separate visual group.

- [x] **Step 6: Use the full canvas and verify GREEN**

Increase the body-area occupancy of the three annotated slides without clipping. Rebuild and rerun browser verification until all new assertions pass.

### Task 3: Tools chapter and model/framework boundary visual

**Files:**
- Modify: `scripts/verify_browser.mjs`
- Modify: `src/slides.jsx`
- Modify: `src/styles.css`

**Interfaces:**
- Produces: `.tool-actor-flow`, `.tool-actor`, `.model-does-not-execute`, and six-chapter contents/divider visuals.
- Consumes: chapter metadata, `Bot`, `Braces`, `Wrench`, `ArrowRight`, and existing code/highlighting components.

- [x] **Step 1: Add failing chapter and protocol assertions**

Assert six contents rows, six rail markers on contents/dividers, a Tools divider immediately before `IMG_0302`, three `.tool-actor` stages on `IMG_0303`, and visible copy `The LLM never runs the tool code.`

- [x] **Step 2: Run browser verification to verify RED**

Expected: failure because the current table of contents has five chapters and the protocol slide lacks the actor flow.

- [x] **Step 3: Update contents and divider layout for six chapters**

Preserve the clean section-name-only table of contents. Adjust row spacing and rail marker distribution so all six chapters use the safe canvas without crowding.

- [x] **Step 4: Implement the actor-led tool protocol**

Create three large stages: LLM requests, framework executes, result returns. Use visible actor labels and Lucide icons; keep code snippets subordinate to the actor story.

- [x] **Step 5: Add the execution-boundary statement**

Place `The LLM never runs the tool code.` as the main takeaway, with `It only requests a registered function.` as supporting copy.

- [x] **Step 6: Rebuild and verify GREEN**

Run the browser verifier and confirm chapter navigation still lands on all six dividers.

### Task 4: ReAct, sub-agent comparison, and code typography

**Files:**
- Modify: `scripts/verify_browser.mjs`
- Modify: `src/slides.jsx`
- Modify: `src/styles.css`

**Interfaces:**
- Produces: `.single-agent-path`, `.delegated-agent-path`, and larger computed typography for the ReAct storyboard and annotated code frames.
- Consumes: `bridge-subagent-comparison`, existing storyboard, code-frame, panel, and icon styles.

- [x] **Step 1: Add failing structure and typography assertions**

Assert both comparison paths on `bridge-subagent-comparison`, specialist-boundary copy, three delegation-benefit labels, and increased computed font-size floors for `IMG_0305`, `IMG_0309`, and `IMG_0312`.

- [x] **Step 2: Run browser verification to verify RED**

Expected: failure on missing comparison paths or old typography floors.

- [x] **Step 3: Increase ReAct storyboard readability**

Increase step label, explanation, and inline-code type. Use more of the available card height while retaining the 2×3 story sequence.

- [x] **Step 4: Implement the new comparison slide**

Render two side-by-side flows with the same start/end task. The delegated path visibly isolates the specialist prompt, context, tools, and loop, then returns only a summary.

- [x] **Step 5: Increase annotated code sizes**

Increase code type and line height on the sub-agent wiring and framework comparison slides. Reduce redundant adjacent prose or split a slide if necessary rather than shrinking code.

- [x] **Step 6: Rebuild and verify GREEN**

Confirm all comparison and typography assertions pass with no overflow.

### Task 5: Callback sequencing

**Files:**
- Modify: `scripts/verify_browser.mjs`
- Modify: `src/slides.jsx`

**Interfaces:**
- Produces: an early `LlmAgent` example without callback parameters.
- Consumes: dedicated callback lesson and examples later in the Google ADK chapter.

- [x] **Step 1: Add the failing sequencing assertion**

On source `IMG_0313`, assert that the visible Python block does not include `before_model_callback` or `before_tool_callback`. Also assert that the later callback lesson still contains callback terminology.

- [x] **Step 2: Run browser verification to verify RED**

Expected: failure because callbacks currently appear in the early definition example.

- [x] **Step 3: Remove premature callback configuration**

Keep model, name, instruction, and tools in the early example. Add only a short `Lifecycle hooks come later` note if the available layout benefits from it.

- [x] **Step 4: Rebuild and verify GREEN**

Confirm the early example is callback-free and the dedicated callback lesson remains intact.

### Task 6: Adaptive accessibility pass and final verification

**Files:**
- Modify as evidence requires: `src/slides-meta.mjs`, `src/slides.jsx`, `src/styles.css`, `tests/slides.test.mjs`, `scripts/verify_browser.mjs`
- Modify: `design-qa.md`
- Generate: `renders/slide-*.png`
- Generate: `renders/annotation-round-two-contact.png`

**Interfaces:**
- Consumes: metadata-defined final slide count and all annotation-specific classes.
- Produces: source-driven automated verification and full-view visual evidence.

- [x] **Step 1: Run the full automated suite**

Run: `npm test && npm run build && TMPDIR=/home/npatta01/.cache/tmp CHROME=/home/npatta01/.cache/ms-playwright/chromium_headless_shell-1500787146/chrome-headless-shell-linux64/chrome-headless-shell node scripts/verify_browser.mjs`

Expected: all tests pass, build exits 0, browser checks the metadata-defined total, responsive bounds pass, and console errors equal zero.

- [x] **Step 2: Render every slide**

Run: `TMPDIR=/home/npatta01/.cache/tmp CHROME=/home/npatta01/.cache/ms-playwright/chromium_headless_shell-1500787146/chrome-headless-shell-linux64/chrome-headless-shell node scripts/render_deck.mjs`

Expected: `Rendered <final>/<final> slides`, where `<final>` is read from metadata.

- [x] **Step 3: Inspect all annotated slides at 1600×900**

Compare full slides rather than isolated annotations. Check body occupancy, type size, hierarchy, line wrapping, clipping, and teaching sequence. If a slide remains dense after using the safe canvas, add a synthetic continuation slide with its own metadata and browser assertions.

- [x] **Step 4: Inspect the 390×844 shell and navigation states**

Confirm contents, six-chapter rail, compass, controls, overview, and active slide stay within viewport bounds.

- [x] **Step 5: Update design QA**

Record the final slide count, six-chapter structure, all twelve annotation resolutions, any accessibility-driven extra slides, and the focused montage path. Keep `final result: passed` only when no P0/P1/P2 finding remains.

- [x] **Step 6: Run fresh completion verification**

Run the full test, build, browser, render, and `rg -n "final result: passed" design-qa.md` chain again. Every command must exit 0 before handoff.
