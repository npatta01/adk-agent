# Two-Axis Navigation Compass Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a persistent, clickable four-direction navigation compass that makes the deck's horizontal section movement and vertical in-section movement discoverable.

**Architecture:** Render one `NavigationCompass` beside the existing stage in `App.jsx`. Reuse the already-computed horizontal and vertical targets and dispatch the same reducer actions as the keyboard and bottom controls, so no new navigation state or model is introduced. Style the compass in `styles.css`, hide it from capture and print, and verify behavior through the existing Puppeteer browser suite.

**Tech Stack:** React 19, Vite 6, CSS, Node test runner, Puppeteer with Google Chrome.

## Global Constraints

- Preserve all 37 slides and the existing two-axis reducer behavior.
- Keep the compass outside the editable 16:9 slide canvas.
- Reuse the active slide tone; do not add gradients, rounded pills, decorative icons, section counts, or new dependencies.
- Preserve keyboard, Page Up/Down, Space, Home/End, swipe, overview, hashes, bottom controls, capture mode, print, and reduced motion.
- This directory is not a Git repository; fresh verification replaces commit steps.

---

### Task 1: Browser interaction contract

**Files:**
- Modify: `scripts/verify_browser.mjs`

**Interfaces:**
- Consumes: `.navigation-compass`, four `button[data-direction]` elements, and the existing `.counter`.
- Produces: regression coverage for visibility, labels, disabled boundaries, click navigation, focus retention, capture hiding, and mobile bounds.

- [x] **Step 1: Add failing desktop compass assertions**

After loading divider slide 24, assert one visible compass, center copy `Enter section`, an enabled down button, a disabled up button, and accessible labels. Click down and assert slide 25, `Slides`, and focus remains on the down button. Click up and assert slide 24. Click right and assert the next horizontal root.

```js
await page.goto(`${baseUrl}/#24`, { waitUntil: "networkidle0" });
assert.equal(await page.$eval(".navigation-compass", (node) => getComputedStyle(node).display !== "none"), true);
assert.equal(await page.$eval(".compass-label", (node) => node.textContent.trim()), "Enter section");
assert.equal(await page.$eval('[data-direction="up"]', (node) => node.disabled), true);
assert.equal(await page.$eval('[data-direction="down"]', (node) => node.disabled), false);
await page.click('[data-direction="down"]');
assert.equal(await page.$eval(".counter", (node) => node.textContent.trim()), "25 / 37");
assert.equal(await page.$eval(".compass-label", (node) => node.textContent.trim()), "Slides");
assert.equal(await page.evaluate(() => document.activeElement?.dataset.direction), "down");
await page.click('[data-direction="up"]');
assert.equal(await page.$eval(".counter", (node) => node.textContent.trim()), "24 / 37");
await page.click('[data-direction="right"]');
assert.equal(await page.$eval(".counter", (node) => node.textContent.trim()), "33 / 37");
```

- [x] **Step 2: Add failing capture and compact-viewport assertions**

Load `?capture=1#24` and assert the compass is hidden. At 390 × 844, measure the compass rectangle and assert every edge stays inside the viewport and `document.body.scrollWidth <= innerWidth`.

- [x] **Step 3: Run the browser suite to verify RED**

Run: `node scripts/verify_browser.mjs`

Expected: FAIL because `.navigation-compass` does not exist.

### Task 2: Accessible compass behavior and styling

**Files:**
- Modify: `src/App.jsx`
- Modify: `src/styles.css`
- Test: `scripts/verify_browser.mjs`

**Interfaces:**
- Consumes: `state.index`, `slideMeta`, `previousChapter`, `nextChapter`, `previousSlide`, `nextSlide`, `dispatch`, `horizontalRootIndices`, and `dividerIndices`.
- Produces: `NavigationCompass({ isDivider, previousChapter, nextChapter, previousSlide, nextSlide, currentIndex, dispatch })`.

- [x] **Step 1: Add the minimal React compass**

Create a presentational component with four native buttons. Use `data-direction="up|down|left|right"`, arrow glyphs as visible content, and exact accessible names `Previous slide in section`, `Next slide in section`, `Previous section`, and `Next section`. Disable a direction when its target equals `currentIndex`. Add `data-emphasized` to down only when `isDivider` and down is enabled.

```jsx
function NavigationCompass({ isDivider, currentIndex, previousChapter, nextChapter, previousSlide, nextSlide, dispatch }) {
  const action = (axis, delta) => axis === "horizontal"
    ? { type: axis, delta, rootIndices: horizontalRootIndices }
    : { type: axis, delta, dividerIndices };
  return (
    <nav className="navigation-compass" aria-label="Two-axis slide navigation">
      <button className="compass-up" data-direction="up" aria-label="Previous slide in section"
        disabled={previousSlide === currentIndex} onClick={() => dispatch(action("vertical", -1))}>↑</button>
      <button className="compass-left" data-direction="left" aria-label="Previous section"
        disabled={previousChapter === currentIndex} onClick={() => dispatch(action("horizontal", -1))}>←</button>
      <span className="compass-label">{isDivider ? "Enter section" : "Slides"}</span>
      <button className="compass-right" data-direction="right" aria-label="Next section"
        disabled={nextChapter === currentIndex} onClick={() => dispatch(action("horizontal", 1))}>→</button>
      <button className="compass-down" data-direction="down" aria-label="Next slide in section"
        data-emphasized={isDivider && nextSlide !== currentIndex || undefined}
        disabled={nextSlide === currentIndex} onClick={() => dispatch(action("vertical", 1))}>↓</button>
    </nav>
  );
}
```

Render it once after `.stage`, using `slideMeta[state.index].kind === "divider"` for `isDivider`.

- [x] **Step 2: Add existing-system visual styles**

Position the compass fixed beside the stage, use a 3 × 3 grid with 44px minimum targets, square corners, charcoal surfaces, thin borders, and `var(--active-accent)` emphasis derived from the active slide tone. Add disabled, hover, and focus-visible states. At `max-width: 700px`, tighten spacing while preserving 40px minimum targets and viewport containment. Hide `.navigation-compass` in `.capture` and `@media print` alongside the existing controls.

- [x] **Step 3: Run browser verification to verify GREEN**

Run: `node scripts/verify_browser.mjs`

Expected: PASS with compass interaction, capture hiding, mobile containment, and zero console errors.

- [x] **Step 4: Run the full automated suite and production build**

Run: `npm test && npm run build`

Expected: all tests pass and Vite exits 0.

### Task 3: Visual QA and evidence

**Files:**
- Modify: `design-qa.md`
- Generate: `renders/navigation-compass-divider.png`
- Generate: `renders/navigation-compass-content.png`

**Interfaces:**
- Consumes: the live interactive divider and content states at 1600 × 900.
- Produces: visual evidence and a QA record for the navigation compass.

- [x] **Step 1: Capture interactive divider and content states**

Use Chrome at 1600 × 900 to capture slide 24 with `Enter section` and slide 25 with `Slides`. Capture without `?capture` so the compass is present.

- [x] **Step 2: Inspect the full viewport and focused compass region**

Confirm no overlap with the stage, bottom controls, chapter rail, slide copy, footer, or viewport edge. Confirm the down emphasis is clear on slide 24 and the four buttons remain legible on slide 25.

- [x] **Step 3: Update the QA report**

Add the two evidence paths, interaction states, responsive checks, capture/print exclusion, and any resolved findings to `design-qa.md`. Keep `final result: passed` only if no P0, P1, or P2 finding remains.

- [x] **Step 4: Run fresh completion verification**

Run: `npm test && npm run build && node scripts/verify_browser.mjs && node scripts/render_deck.mjs && rg -n "final result: passed" design-qa.md`

Expected: all commands exit 0, browser verification reports the compass and zero console errors, and 37/37 captures render.
