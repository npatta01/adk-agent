# ReAct and Sub-Agent Story Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Expand the deck to 43 slides, replace the ReAct card grid with one continuous trace, and teach sub-agents through a concrete laptop-research problem, specialist workflow, and visible context-isolation benefit.

**Architecture:** Add one metadata-driven synthetic problem slide before `IMG_0308`. Keep the existing supplied slide order and chapter boundaries. Replace only the ReAct trace and sub-agent visual bodies, reusing Lucide React icons and CSS container units. Make browser verification address the new states by source identifier.

**Tech Stack:** React 19, Vite 6, Lucide React, PrismJS, CSS container units, Node test runner, Python unittest, Puppeteer.

## Global Constraints

- Final metadata count is 43 slides.
- Preserve all 32 supplied `IMG_*` sources exactly once, six chapter dividers, and all existing beginner bridges.
- Keep ReAct on one slide and remove the six-card grid.
- Use the approved current-laptop-benchmarks-and-reviews example for the sub-agent story.
- Keep all visuals editable React and CSS using the existing Lucide icon family.
- Preserve two-axis navigation, overview, hashes, swipe, keyboard, capture, print, reduced motion, syntax highlighting, and responsive bounds.
- Do not publish or change sharing permissions.
- This directory is not a Git repository; fresh verification replaces commit steps.

---

### Task 1: Add the problem-first slide

**Files:**
- Modify: `tests/slides.test.mjs`
- Modify: `src/slides-meta.mjs`
- Modify: `src/slides.jsx`

**Interfaces:**
- Produces: synthetic source `bridge-subagent-problem` with content index 36 after `IMG_0307`.
- Consumes: existing `bridgeSlides`, `bridgeByAfterSource`, `slideMeta`, and `slideContent` conventions.

- [x] **Step 1: Write the failing metadata test**

Assert exactly 43 slides and direct placement before `IMG_0308`.

```js
assert.equal(slideMeta.length, 43);
const definition = slideMeta.findIndex(({ source }) => source === "IMG_0308");
assert.equal(slideMeta[definition - 1].source, "bridge-subagent-problem");
```

- [x] **Step 2: Run the focused test and verify RED**

Run: `node --test tests/slides.test.mjs`

Expected: failure because the deck has 42 slides and no problem bridge.

- [x] **Step 3: Add metadata and approved problem content**

Add a violet synthetic bridge after `IMG_0307`. The visible request must read: `Compare these two laptops using current independent benchmarks and recent reviews. Which is better for video editing?`

- [x] **Step 4: Run the focused test and verify GREEN**

Run: `node --test tests/slides.test.mjs`

Expected: all metadata tests pass with 43 unique slides.

### Task 2: Replace the ReAct card grid with a continuous trace

**Files:**
- Modify: `scripts/verify_browser.mjs`
- Modify: `src/slides.jsx`
- Modify: `src/styles.css`

**Interfaces:**
- Produces: `.react-trace-path`, six `.trace-node` elements, `.trace-observation`, and `.trace-takeaway`.
- Removes: `.react-storyboard` and `.story-step` from `IMG_0305`.

- [x] **Step 1: Write failing browser assertions**

On `IMG_0305`, assert six `.trace-node` elements, zero `.story-step` elements, one highlighted observation, and takeaway copy matching `result changes what the agent does next`.

- [x] **Step 2: Build and run browser verification to verify RED**

Run: `npm run build && TMPDIR=/home/npatta01/.cache/tmp CHROME=/home/npatta01/.cache/ms-playwright/chromium_headless_shell-1500787146/chrome-headless-shell-linux64/chrome-headless-shell node scripts/verify_browser.mjs`

Expected: failure because the current slide still renders six cards.

- [x] **Step 3: Implement the six-node continuous journey**

Use one horizontal line with numbered circular nodes and Lucide icons. Alternate labels above and below the line. Keep tool calls in `Inline` code and highlight the returned prices at the center.

- [x] **Step 4: Add the bottom takeaway and responsive CSS**

Add `The result changes what the agent does next.` Use the safe width and prevent label collisions at 1600×900 and in the compact shell.

- [x] **Step 5: Rebuild and verify GREEN**

Expected: the source-driven ReAct assertions pass with no boxes or overflow.

### Task 3: Redesign the three-slide sub-agent story

**Files:**
- Modify: `scripts/verify_browser.mjs`
- Modify: `src/slides.jsx`
- Modify: `src/styles.css`

**Interfaces:**
- Produces: `.research-problem`, `.research-burden`, `.subagent-example-flow`, `.parent-context-area`, `.specialist-context-area`, and `.summary-return`.
- Consumes: `bridge-subagent-problem`, `IMG_0308`, and `bridge-subagent-comparison`.

- [x] **Step 1: Write failing browser assertions**

Assert the new problem slide contains the laptop request, at least four research-burden items, and the parent-context clutter takeaway. Assert the definition slide has one parent, one specialist, and one returned cited comparison. Assert the benefit slide has exactly two context areas and `Only the useful summary comes back.`

- [x] **Step 2: Run browser verification to verify RED**

Expected: failure because the problem slide and simplified context visuals do not exist.

- [x] **Step 3: Implement the problem slide**

Show the shopping agent’s compact existing context on one side and the web-research workload on the other: multiple sources, benchmarks, reviews, conflicting findings, and citations. Use one tension connector, not nested cards.

- [x] **Step 4: Rewrite the definition slide around the example**

Render a three-stage parent → research specialist → cited comparison flow. Include concrete request and result copy. Keep the separate-loop boundary visible without tall empty containers.

- [x] **Step 5: Replace the comparison with two context areas**

Show parent context and specialist workspace as two large message stacks. Connect them with one summary-return arrow and three short unboxed outcome labels.

- [x] **Step 6: Rebuild and verify GREEN**

Expected: all problem, definition, and benefit assertions pass with no console errors.

### Task 4: Visual QA and completion

**Files:**
- Modify: `design-qa.md`
- Generate: `renders/slide-01.png` through `renders/slide-43.png`
- Generate: `renders/react-subagent-contact.png`

**Interfaces:**
- Consumes: metadata-defined total and the four redesigned states.
- Produces: durable automated and visual evidence.

- [x] **Step 1: Run the full automated suite**

Run: `npm test && npm run build && TMPDIR=/home/npatta01/.cache/tmp CHROME=/home/npatta01/.cache/ms-playwright/chromium_headless_shell-1500787146/chrome-headless-shell-linux64/chrome-headless-shell node scripts/verify_browser.mjs`

Expected: all tests pass, browser reports 43 slides and zero console errors.

- [x] **Step 2: Render every slide**

Run: `TMPDIR=/home/npatta01/.cache/tmp CHROME=/home/npatta01/.cache/ms-playwright/chromium_headless_shell-1500787146/chrome-headless-shell-linux64/chrome-headless-shell node scripts/render_deck.mjs`

Expected: `Rendered 43/43 slides`.

- [x] **Step 3: Inspect the ReAct and sub-agent sequence at 1600×900**

Check line flow, label collisions, copy size, canvas use, context separation, clipping, and whether the benefit reads without explanation. Fix visible P0/P1/P2 issues and rerender.

- [x] **Step 4: Update QA and run fresh completion verification**

Record the 43-slide count and evidence path. Run the full test/build/browser/render chain plus `rg -n "final result: passed" design-qa.md`; every command must exit 0.
