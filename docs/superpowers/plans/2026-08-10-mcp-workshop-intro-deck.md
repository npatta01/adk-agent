# MCP Workshop Intro Deck Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build, verify, and publish a separate ten-slide, beginner-friendly MCP → Skill → subagents opening deck beside the Animal Orders deck.

**Architecture:** Create `presentations/mcp-skills-subagents-intro/` as a sibling Vite/React presentation that reuses the proven Animal Orders navigation, accessibility, standalone-build, and Sites packaging patterns. Keep slide copy in a pure `deck-model.js`, render editable diagrams through a focused `SlideVisual.jsx`, and embed only three local PNG assets in the offline artifact: the Animal Orders tools scene, the real MCP Inspector capture, and the Animal Orders success scene.

**Tech Stack:** React 19.2.0, Vite 6.4.2, lucide-react, Node's built-in test runner, Puppeteer Core, vite-plugin-singlefile, OpenAI Sites static hosting.

## Global Constraints

- The deck contains exactly ten slides and is presented before `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`.
- The teaching sequence is recap → MCP → Inspector → ADK `McpToolset` → Skill → MCP + Skill → subagent → two-specialist coordinator → notebook handoff.
- Use approachable Animal Orders visual language, progressive editable diagrams, concise copy, and emoji as optional wayfinding only.
- Do not include setup code, transport plumbing, tracing configuration, participant Inspector installation, or full notebook code.
- Label MCP Inspector as an instructor view; participants do not run it.
- The coordinator owns no direct tools and routes to `store_information_specialist` and `order_specialist`.
- Use local assets only; the standalone deck must make no external runtime requests.
- Preserve all pre-existing uncommitted repository changes and do not alter existing Animal Orders behavior.
- Publish only the sanitized deck build; do not expose notebooks, credentials, raw logs, private paths, or unrelated files.

---

## File map

- `presentations/mcp-skills-subagents-intro/src/deck-model.js`: exact slide copy, metadata, and pure navigation reducer.
- `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`: editable concept diagrams selected by each slide's `visual` key.
- `presentations/mcp-skills-subagents-intro/src/App.jsx`: accessible deck shell, controls, overview, keyboard/touch navigation, and slide composition.
- `presentations/mcp-skills-subagents-intro/src/styles.css`: Animal Orders-derived visual system, responsive layouts, print, capture mode, and reduced motion.
- `presentations/mcp-skills-subagents-intro/public/images/`: three copied local PNG assets used by slides 1, 4, and 10.
- `presentations/mcp-skills-subagents-intro/scripts/`: standalone embedding/finalization and Sites packaging.
- `presentations/mcp-skills-subagents-intro/tests/`: exact content, reducer, standalone, browser, and Sites contracts.
- `presentations/mcp-skills-subagents-intro/worker/index.js`: static asset fallback worker.
- `presentations/mcp-skills-subagents-intro/.openai/hosting.json`: static Sites declaration.
- `presentations/mcp-skills-subagents-intro/README.md`: presentation order, local artifact, controls, verification, and published URL.
- `README.md`: add the new deck to the workshop artifact list without changing unrelated guidance.

---

### Task 1: Establish the ten-slide content and navigation contract

**Files:**
- Create: `presentations/mcp-skills-subagents-intro/package.json`
- Create: `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`
- Create: `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`
- Create: `presentations/mcp-skills-subagents-intro/src/deck-model.js`

**Interfaces:**
- Produces: `slides: Slide[]`, `getSlideIndexFromHash(hash): number`, `getSlideHash(index): string`, `getCanonicalSlideHash(hash): string`, `createDeckState(hash): DeckState`, and `reduceDeckState(state, action): DeckState`.
- `Slide` fields are `{ id, title, message, takeaway, chips, visual }`; `visual` is one of `recap`, `roadmap`, `mcp-doorway`, `inspector`, `adk-bridge`, `skill-playbook`, `capability-procedure`, `specialist`, `coordinator`, or `handoff`.

- [ ] **Step 1: Create the package shell and exact expected-slide fixture**

Create `package.json` with the Animal Orders dependency baseline and commands adapted to the new artifact name:

```json
{
  "name": "mcp-skills-subagents-intro",
  "version": "0.0.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build && node scripts/prepare-sites-build.mjs && vite build --config vite.standalone.config.mjs && node scripts/finalize-standalone-build.mjs",
    "preview": "vite preview",
    "test": "node --test --test-isolation=none tests/deck-contract.test.mjs tests/ui-source-contract.test.mjs tests/standalone-finalizer.test.mjs tests/standalone-artifact.test.mjs tests/browser-deck-contract.test.mjs",
    "test:deck": "node --test --test-isolation=none tests/deck-contract.test.mjs",
    "test:sites": "node --test tests/sites-worker.test.mjs",
    "verify:browser": "node tests/verify-deck-browser.mjs --artifact mcp-skills-subagents-intro.html"
  },
  "dependencies": {
    "@vitejs/plugin-react": "5.0.4",
    "lucide-react": "^1.27.0",
    "react": "19.2.0",
    "react-dom": "19.2.0",
    "vite": "6.4.2",
    "vite-plugin-singlefile": "^2.3.3"
  },
  "devDependencies": {
    "puppeteer-core": "^25.3.0"
  }
}
```

Use this exact slide sequence in `tests/deck-fixture.mjs`:

```js
export const expectedSlides = [
  ["🛠️ You already built an agent", "Model + instructions + tools — you already know the foundation.", "The agent chooses; tools do the work.", ["model", "instructions", "tools"], "recap"],
  ["🧭 Where we are going today", "We will add one idea at a time to the agent you already built.", "MCP → Skill → subagents", ["MCP", "Skill", "subagents"], "roadmap"],
  ["🔌 MCP is a standard doorway to tools", "MCP tells clients what tools exist and how to call them.", "One connection can expose many remote capabilities.", ["list_orders", "get_order"], "mcp-doorway"],
  ["👀 See what the MCP server offers", "The Inspector shows each tool's name, description, and input shape.", "Instructor view — participants do not install this.", [], "inspector"],
  ["🤖 ADK connects the agent to MCP", "McpToolset makes remote MCP tools feel familiar to an ADK agent.", "Filter the connection to only the tools this agent needs.", ["McpToolset", "list_orders", "get_order"], "adk-bridge"],
  ["📘 A Skill is the agent's playbook", "Tools provide actions. A Skill provides the operating procedure.", "List first. Inspect details second. Never invent missing facts.", ["SKILL.md"], "skill-playbook"],
  ["✨ MCP + Skill = capability + procedure", "MCP supplies what the agent can call; the Skill explains how it should work.", "Connection plus procedure produces a grounded workflow.", ["can call", "how to work"], "capability-procedure"],
  ["🧑‍🤝‍🧑 A subagent is a specialist teammate", "A subagent has focused instructions, focused tools, and its own short loop.", "Use separation when the work deserves its own context.", ["focused", "isolated", "single turn"], "specialist"],
  ["🏪📦 One coordinator, two specialists", "The coordinator routes store and order questions, then combines the answers.", "The coordinator owns no direct tools.", ["store_information_specialist", "order_specialist"], "coordinator"],
  ["🚀 Now watch the pieces come together", "Connect with MCP. Guide with a Skill. Delegate with subagents.", "Next: the completed order demo — then your product-search take-home.", ["connect", "guide", "delegate"], "handoff"],
].map(([title, message, takeaway, chips, visual], index) => ({
  id: `slide-${String(index + 1).padStart(2, "0")}`,
  title,
  message,
  takeaway,
  chips,
  visual,
}));
```

- [ ] **Step 2: Write reducer and content contract tests**

Assert exact fixture equality, ten unique ids/visual keys, valid hashes only from `#1` through `#10`, bounded next/previous/Home/End behavior, and valid overview selection. Include explicit rejection checks for `#0`, `#11`, `#01`, and non-numeric hashes.

- [ ] **Step 3: Run the contract test and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:deck`

Expected: FAIL because `src/deck-model.js` does not exist.

- [ ] **Step 4: Implement the exact slide model and pure reducer**

Export the fixture-equivalent `slides` data and adapt the existing Animal Orders reducer to use `slides.length`, accepting only `/^#(10|[1-9])$/`.

- [ ] **Step 5: Run the contract test and verify GREEN**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:deck`

Expected: all content and reducer contracts PASS.

- [ ] **Step 6: Commit the content model**

```bash
git add presentations/mcp-skills-subagents-intro/package.json presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs presentations/mcp-skills-subagents-intro/src/deck-model.js
git commit -m "feat: define MCP workshop intro story"
```

---

### Task 2: Build the accessible story-first deck UI

**Files:**
- Create: `presentations/mcp-skills-subagents-intro/index.html`
- Create: `presentations/mcp-skills-subagents-intro/src/main.jsx`
- Create: `presentations/mcp-skills-subagents-intro/src/App.jsx`
- Create: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`
- Create: `presentations/mcp-skills-subagents-intro/src/styles.css`
- Create: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Copy: `presentations/orders-agent-intro/public/images/slide-07.png` → `presentations/mcp-skills-subagents-intro/public/images/animal-tools.png`
- Copy: `notebooks/assets/mcp-workshop/mcp-inspector-orders.png` → `presentations/mcp-skills-subagents-intro/public/images/mcp-inspector-orders.png`
- Copy: `presentations/orders-agent-intro/public/images/slide-08.png` → `presentations/mcp-skills-subagents-intro/public/images/animal-success.png`

**Interfaces:**
- Consumes: `slides` and reducer helpers from Task 1.
- Produces: `<SlideVisual visual={string} />`, one semantic active slide, and stable selectors `data-slide-frame`, `data-slide-copy`, `data-slide-visual`, `data-deck-action`, and `data-deck-overview` for browser verification.

- [ ] **Step 1: Write a failing source contract**

The test reads `App.jsx` and `SlideVisual.jsx` and asserts:

```js
assert.match(app, /aria-label="MCP, Skills, and Subagents intro deck"/);
assert.match(app, /aria-roledescription="slide"/);
assert.match(app, /data-slide-visual/);
assert.match(app, /prefers-reduced-motion/);
assert.doesNotMatch(`${app}\n${visuals}`, /<pre|<code|pip install|npm install/i);
for (const key of expectedSlides.map((slide) => slide.visual)) {
  assert.match(visuals, new RegExp(`\\b${key.replace("-", "[-_]?")}\\b`, "i"));
}
```

- [ ] **Step 2: Run the source test and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && node --test tests/ui-source-contract.test.mjs`

Expected: FAIL because the UI source files do not exist.

- [ ] **Step 3: Implement the deck shell**

Adapt the Animal Orders `App.jsx` navigation and overview behavior. Render each slide as:

```jsx
<section aria-roledescription="slide" data-slide-frame hidden={index !== state.currentIndex}>
  <div className="slide-copy" data-slide-copy>
    <span className="eyebrow">Agent Workshop · {String(index + 1).padStart(2, "0")}</span>
    <h1>{slide.title}</h1>
    <p>{slide.message}</p>
    <ul className="concept-chips">…</ul>
    <p className="takeaway"><strong>Remember:</strong> {slide.takeaway}</p>
  </div>
  <SlideVisual visual={slide.visual} />
</section>
```

Retain hash navigation, left/right/Page/Home/End keys, swipe, tap zones, overview focus trap, progress, capture mode, and reduced-motion handling.

- [ ] **Step 4: Implement ten editable visual compositions**

Use semantic cards, arrows, and lucide icons. Slides 1 and 10 include the local Animal Orders images; slide 4 includes the real Inspector image and callouts. Slides 3–9 progressively reuse the same concept colors and labels so the coordinator diagram feels assembled. The coordinator visual must contain exactly these branches:

```text
support_coordinator
├── store_information_specialist → get_store_hours
└── order_specialist → Skill → MCP order tools
```

- [ ] **Step 5: Implement responsive Animal Orders-derived styling**

Use the existing dark plum, cream, teal, coral, and mustard palette; a two-column 16:9 stage; large readable titles; rounded concept cards; and at most three chips. At `max-width: 760px`, stack copy above visual and reserve space for controls. Add print rules, focus-visible treatment, capture-mode control hiding, and zero-duration reduced motion.

- [ ] **Step 6: Copy the three approved local assets and run the UI contract**

Run: `cd presentations/mcp-skills-subagents-intro && node --test tests/ui-source-contract.test.mjs`

Expected: PASS with no setup-code terms in rendered source.

- [ ] **Step 7: Commit the UI**

```bash
git add presentations/mcp-skills-subagents-intro/index.html presentations/mcp-skills-subagents-intro/src presentations/mcp-skills-subagents-intro/public presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs
git commit -m "feat: build approachable MCP workshop deck"
```

---

### Task 3: Add standalone, accessibility, and browser verification

**Files:**
- Create: `presentations/mcp-skills-subagents-intro/vite.config.mjs`
- Create: `presentations/mcp-skills-subagents-intro/vite.standalone.config.mjs`
- Create: `presentations/mcp-skills-subagents-intro/scripts/standalone-helpers.mjs`
- Create: `presentations/mcp-skills-subagents-intro/scripts/finalize-standalone-build.mjs`
- Create: `presentations/mcp-skills-subagents-intro/tests/standalone-finalizer.test.mjs`
- Create: `presentations/mcp-skills-subagents-intro/tests/standalone-artifact.test.mjs`
- Create: `presentations/mcp-skills-subagents-intro/tests/verify-deck-browser.mjs`
- Create: `presentations/mcp-skills-subagents-intro/tests/browser-deck-contract.test.mjs`
- Create: `presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html`
- Create mechanically: `presentations/mcp-skills-subagents-intro/package-lock.json`

**Interfaces:**
- Consumes: the three exact image paths and stable DOM selectors from Task 2.
- Produces: `embedStandaloneAssets(html, dataUrls): string`, `validateStandaloneHtml(html): string`, and the self-contained `mcp-skills-subagents-intro.html` artifact.

- [ ] **Step 1: Write standalone tests before the finalizer**

Assert exactly three embedded PNG data URLs; byte-for-byte inclusion of `animal-tools.png`, `mcp-inspector-orders.png`, and `animal-success.png`; no remote/relative image source; no script or stylesheet sidecar; and rejection of missing, duplicate, malformed, or extra assets.

- [ ] **Step 2: Run standalone tests and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && node --test tests/standalone-finalizer.test.mjs tests/standalone-artifact.test.mjs`

Expected: FAIL because helpers and the standalone artifact do not exist.

- [ ] **Step 3: Implement standalone embedding and build configuration**

Adapt the Animal Orders helpers with this exact asset list:

```js
export const assetPaths = [
  "/images/animal-tools.png",
  "/images/mcp-inspector-orders.png",
  "/images/animal-success.png",
];
```

The finalizer reads `.standalone-build/index.html`, replaces each exact path once with its PNG data URL, validates no sidecars/external URLs remain, writes atomically to `mcp-skills-subagents-intro.html`, and removes temporary output.

- [ ] **Step 4: Write browser verification before building**

Traverse all ten slides at 1600×900 and verify exact title/message/takeaway/chips/visual key, one active semantic slide, progress state, bounded keyboard/tap/swipe navigation, canonical hashes, overview focus trapping/restoration, capture mode, and reduced motion. At 390×844 and 320×568, verify copy/visual/controls do not overlap and the ten-entry overview remains scrollable and keyboard reachable. Record every browser request and fail if any non-file, non-data runtime request occurs.

- [ ] **Step 5: Install locked dependencies and build**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm install --prefer-offline --no-audit --no-fund
npm run build
```

Expected: Vite emits `dist/client`, the standalone finalizer emits `mcp-skills-subagents-intro.html`, and no dependency version differs from the Animal Orders package baseline.

- [ ] **Step 6: Run standalone and browser checks**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm test
npm run verify:browser
```

Expected: all unit, artifact, browser, responsive, and accessibility contracts PASS.

- [ ] **Step 7: Commit verified build infrastructure and artifact**

```bash
git add presentations/mcp-skills-subagents-intro/package-lock.json presentations/mcp-skills-subagents-intro/vite*.mjs presentations/mcp-skills-subagents-intro/scripts presentations/mcp-skills-subagents-intro/tests presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
git commit -m "test: verify standalone MCP workshop deck"
```

---

### Task 4: Package, document, and publish beside Animal Orders

**Files:**
- Create: `presentations/mcp-skills-subagents-intro/.openai/hosting.json`
- Create: `presentations/mcp-skills-subagents-intro/worker/index.js`
- Create: `presentations/mcp-skills-subagents-intro/scripts/prepare-sites-build.mjs`
- Create: `presentations/mcp-skills-subagents-intro/tests/sites-worker.test.mjs`
- Create: `presentations/mcp-skills-subagents-intro/README.md`
- Modify: `README.md`
- Generate: `presentations/mcp-skills-subagents-intro/dist/` (ignored build output, not committed)

**Interfaces:**
- Consumes: `dist/client/index.html` from the main Vite build.
- Produces: `dist/server/index.js`, `dist/.openai/hosting.json`, a sanitized deployable Sites bundle, and a verified HTTPS deck URL.

- [ ] **Step 1: Write the Sites packaging and worker tests**

Adapt the Animal Orders tests to assert that existing assets pass through, unknown HTML routes fall back to `/index.html`, missing API/write requests remain 404, and the build emits:

```text
dist/client/index.html
dist/server/index.js
dist/.openai/hosting.json
```

- [ ] **Step 2: Run Sites tests and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:sites`

Expected: FAIL because the worker and Sites package files do not exist.

- [ ] **Step 3: Implement static Sites packaging**

Reuse the Animal Orders asset-only worker and `{ "d1": null, "r2": null }` hosting declaration. Extend `npm run build` so `prepare-sites-build.mjs` copies the worker and hosting declaration into `dist` before the standalone build.

- [ ] **Step 4: Write concise presentation documentation**

Document that this deck runs before Notebook 05, list the ten-slide story arc, explain controls and offline artifact use, record build/test commands, and state that Inspector is instructor-only. Add the deck path to the root README workshop materials list. Add the published URL only after deployment succeeds.

- [ ] **Step 5: Run the complete cheap verification gate**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm test
npm run test:sites
npm run build
npm run verify:browser
rg -n "AIza|sk-[A-Za-z0-9]|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|/home/npatta01|\.env" dist mcp-skills-subagents-intro.html
```

Expected: all tests/builds PASS and the secret/private-path scan returns no matches.

- [ ] **Step 6: Publish with the repository's Sites hosting workflow**

Use the `sites:sites-hosting` workflow on `presentations/mcp-skills-subagents-intro/dist`. Publish it as the MCP workshop companion beside the existing Animal Orders presentation, without changing public access beyond the chosen Sites presentation deployment.

- [ ] **Step 7: Verify the live artifact**

Confirm the HTTPS URL returns 200, shows slide 1, supports a direct `#10` link, loads no external runtime assets, and exposes no repository paths or unrelated files. Add the verified URL to the deck README and rebuild once so source documentation and the artifact agree.

- [ ] **Step 8: Commit the packaging and documentation**

```bash
git add README.md presentations/mcp-skills-subagents-intro/.openai presentations/mcp-skills-subagents-intro/README.md presentations/mcp-skills-subagents-intro/package.json presentations/mcp-skills-subagents-intro/scripts/prepare-sites-build.mjs presentations/mcp-skills-subagents-intro/tests/sites-worker.test.mjs presentations/mcp-skills-subagents-intro/worker
git commit -m "docs: publish MCP workshop intro deck"
```

---

### Task 5: Final scope and regression verification

**Files:**
- Verify only; no planned source changes.

**Interfaces:**
- Consumes: all artifacts from Tasks 1–4.
- Produces: final evidence that the new deck is complete and existing presentation behavior remains intact.

- [ ] **Step 1: Verify the new deck from a clean build output**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm run build
npm test
npm run test:sites
npm run verify:browser
```

Expected: all checks PASS.

- [ ] **Step 2: Run the existing Animal Orders regression suite**

Run:

```bash
cd presentations/orders-agent-intro
npm test
npm run test:sites
npm run verify:browser
```

Expected: all checks PASS without modifying the existing deck.

- [ ] **Step 3: Confirm git scope**

Run:

```bash
git status --short
git diff --stat origin/main...HEAD
git log --oneline origin/main..HEAD
```

Expected: new committed work is limited to the approved design/plan, the new presentation, and the intentional root README link; all pre-existing dirty workshop changes remain unstaged and preserved.

- [ ] **Step 4: Report the handoff**

Provide the verified HTTPS presentation URL, standalone HTML path, editable source path, test totals, and any remaining publishing caveat. Do not claim publication unless the live HTTPS check passed.
