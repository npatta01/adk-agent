# Chapter Navigation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a simplified five-chapter contents screen, five concept-focused chapter dividers, scoped vertical rails, and chapter-aware transitions to the editable HTML deck.

**Architecture:** Define the complete 37-slide sequence and chapter metadata in `slides-meta.mjs`, then render slide-specific shells from `App.jsx`. Keep source slide bodies in `slides.jsx`, inserting divider bodies through a small metadata-driven component so synthetic slides do not disturb the supplied-content mapping.

**Tech Stack:** React 19, Vite 6, CSS container units, Node test runner, Puppeteer/Chrome visual verification.

## Global Constraints

- Preserve all 32 supplied source slides and document synthetic dividers with stable `chapter-*` sources.
- Show the rail only on contents and divider slides.
- Contents contains section names only: no descriptions, ranges, slide counts, individual titles, or jump affordances.
- No new dependencies and no public deployment.
- This directory is not a Git repository; verification replaces commit steps.

---

### Task 1: Deck sequence and chapter metadata

**Files:**
- Modify: `src/slides-meta.mjs`
- Test: `tests/slides.test.mjs`

**Interfaces:**
- Produces: `chapters`, `slideMeta`, and source-slide mapping fields used by the renderer.

- [ ] **Step 1: Write the failing metadata tests**

Assert a 37-slide sequence, five `kind: "divider"` entries, preserved ordering of all 32 `IMG_*` sources, and divider positions immediately before original slides 3, 8, 14, 21, and 29.

- [ ] **Step 2: Run the focused test and verify RED**

Run: `node --test tests/slides.test.mjs`

Expected: failure because the deck still has 32 entries and no divider metadata.

- [ ] **Step 3: Add the minimal metadata model**

Define five chapter objects with `id`, `number`, `title`, `tone`, `objective`, `concepts`, and `startSource`. Build `slideMeta` by inserting divider entries before the matching source slides while retaining each original slide's `contentIndex`.

- [ ] **Step 4: Run the focused test and verify GREEN**

Run: `node --test tests/slides.test.mjs`

Expected: all metadata tests pass.

### Task 2: Contents, dividers, rails, and transitions

**Files:**
- Modify: `src/slides.jsx`
- Modify: `src/App.jsx`
- Modify: `src/styles.css`
- Test: `tests/slides.test.mjs`
- Test: `scripts/verify_browser.mjs`

**Interfaces:**
- Consumes: `slideMeta` entries with `kind`, `contentIndex`, and `chapter`.
- Produces: accessible rendered contents/divider states and chapter-aware slide classes.

- [ ] **Step 1: Add failing structure assertions**

Assert that the contents model has exactly the five approved names and that browser verification finds six rails total, no rail on a regular slide, and 37 overview items.

- [ ] **Step 2: Run tests and browser verification to verify RED**

Run: `npm test` and `node scripts/verify_browser.mjs`

Expected: failures for the old 32-slide structure and missing rails/dividers.

- [ ] **Step 3: Implement the minimal React structure**

Render `slideContent[meta.contentIndex]` for supplied slides. Render a `ChapterDivider` for divider entries. Replace the old contents grid with five chapter-name rows. Add a presentational `ChapterRail` only when `meta.kind` is `contents` or `divider`. Apply direction and divider classes without changing reducer semantics.

- [ ] **Step 4: Implement the selected visual system**

Add CSS for the linear contents list, five-marker rail, oversized divider typography, concept list, horizontal slide transition, divider fade-and-rise, responsive scaling, capture mode, print, and reduced motion.

- [ ] **Step 5: Run focused and full tests to verify GREEN**

Run: `npm test && npm run build && node scripts/verify_browser.mjs`

Expected: all tests pass, build exits 0, browser reports 37 slides and zero console errors.

### Task 3: Visual QA and handoff verification

**Files:**
- Modify: `scripts/render_deck.mjs`
- Modify: `design-qa.md`
- Generate: `renders/slide-01.png` through `renders/slide-37.png`
- Generate: `renders/contact-sheet.png`
- Generate: `renders/chapter-qa-comparison.png`

**Interfaces:**
- Consumes: selected contents and divider mockups plus captured implementation states.
- Produces: evidence-backed `design-qa.md` with `final result: passed` or `blocked`.

- [ ] **Step 1: Update render expectations and capture all states**

Run: `node scripts/render_deck.mjs`

Expected: 37/37 slide screenshots.

- [ ] **Step 2: Build comparison evidence**

Place the selected contents mock beside the implementation contents capture and the selected divider mock beside the first divider capture in one comparison image.

- [ ] **Step 3: Inspect full and focused views**

Check typography, spacing, tokens, copy, rail scope, controls, transition states, and overflow. Fix any P0/P1/P2 issue and recapture.

- [ ] **Step 4: Complete the QA report**

Record the source and implementation paths, viewport, interaction checks, comparison history, and exact final result.

- [ ] **Step 5: Run fresh completion verification**

Run: `npm test && npm run build && node scripts/verify_browser.mjs && rg -n "final result: passed" design-qa.md`

Expected: all commands exit 0, 37 slides verify, and QA is passed.
