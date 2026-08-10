# MCP Workshop Intro Deck Expansion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Expand the existing MCP workshop intro deck from ten to fourteen slides so wrapper files, focused tool exposure, MCP Code, and Phoenix trace/token usage are taught explicitly rather than left to notebook narration.

**Architecture:** Keep the existing React deck shell and pure slide model. Add four editable diagram renderers for the wrapper-to-MCP story, tool focusing, and MCP Code; add the Phoenix slide only when the instructor's real screenshot is available, then embed that image in the standalone artifact and redeploy the existing private Sites project.

**Tech Stack:** React 19.2.0, Vite 6.4.2, lucide-react, Node's built-in test runner, Puppeteer Core, vite-plugin-singlefile, OpenAI Sites static hosting.

## Global Constraints

- The final deck contains exactly fourteen slides and runs before `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`.
- During the image-waiting phase, the locally verified deck contains thirteen complete slides and omits the Phoenix slide; the currently published ten-slide deck remains unchanged.
- Teach the exact distinction: a tool filter chooses **which tools** the agent receives, a Skill records **how to use them**, and a subagent decides **which specialist owns them**.
- `tools_weather.py` is simulated local logic; only `tools_order.py` is described as the client-side HTTP wrapper around the hosted Orders API.
- The direct `/mcp` server exposes `search_walmart_products`, `get_walmart_product`, `list_orders`, `get_order`, and `get_random_animal_fact`.
- The `/mcp-code` server exposes only `execute`; its bounded program calls prepared product tools through `await call_tool(...)`.
- MCP Code is described as sandboxed and bounded, without arbitrary network, filesystem, environment, or subprocess access.
- The Phoenix slide uses only the real instructor-supplied screenshot and values visible in it; do not invent token, latency, or cost measurements.
- Use local assets only; the standalone deck makes no external runtime requests.
- Preserve unrelated worktree changes and stage only files under `presentations/mcp-skills-subagents-intro/` plus this plan.
- Build and verify the thirteen-slide intermediate artifact locally, but do not publish or change the live Sites version until the Phoenix screenshot has been integrated and all fourteen slides pass verification.

---

## File map

- `presentations/mcp-skills-subagents-intro/src/deck-model.js`: thirteen-slide intermediate story, then the final fourteen-slide story and hash bounds.
- `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`: exact expected copy, chips, and visual keys for each phase.
- `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`: dynamic slide-count, uniqueness, chip, reducer, and hash contracts.
- `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`: wrapper files, published MCP contract, focused tool catalog, MCP Code, and final Phoenix visual renderers.
- `presentations/mcp-skills-subagents-intro/src/styles.css`: desktop/mobile layout for the five new visual keys.
- `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`: renderer coverage and MCP Code content safety.
- `presentations/mcp-skills-subagents-intro/public/images/phoenix-agent-trace.png`: cropped instructor-supplied Phoenix capture.
- `presentations/mcp-skills-subagents-intro/scripts/standalone-helpers.mjs`: final four-image embedding list.
- `presentations/mcp-skills-subagents-intro/tests/standalone-*.test.mjs`: exact Phoenix image embedding contract.
- `presentations/mcp-skills-subagents-intro/tests/verify-deck-browser.mjs`: all-slide desktop/mobile checks.
- `presentations/mcp-skills-subagents-intro/README.md`: final fourteen-slide arc and observability note.

---

### Task 1: Expand the complete, image-independent story to thirteen slides

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/deck-model.js`

**Interfaces:**
- Produces: thirteen unique `Slide` records with fields `{ id, title, message, takeaway, chips, visual }`.
- Produces: hash navigation accepting `#1` through `#13`, rejecting zero-padded and out-of-range hashes.

- [x] **Step 1: Replace the fixture with the exact thirteen-slide intermediate story**

Use these records, in order:

```js
export const expectedSlides = [
  ["🛠️ You already built an agent", "Model + instructions + tools — you already know the foundation.", "The agent chooses; tools do the work.", ["model", "instructions", "tools"], "recap"],
  ["🧭 Where we are going today", "We will connect tools, focus the job, guide the workflow, and delegate to specialists.", "MCP → focus → Skill → subagents", ["connect", "focus", "delegate"], "roadmap"],
  ["📄 Before MCP: tools lived in separate files", "tools_order.py hid HTTP calls, validation, timeouts, and service errors for the hosted Orders API.", "Useful—but each client carried service-specific wrapper code.", ["tools_weather.py", "tools_order.py", "Orders API"], "wrapper-files"],
  ["🔌 With MCP, the server publishes tools", "MCP standardizes each tool's name, description, input schema, and call.", "Clients connect to a contract instead of rewriting each service wrapper.", ["name", "description", "schema"], "mcp-published"],
  ["👀 See what the MCP server offers", "The Inspector shows each tool's name, description, and input shape.", "Instructor view — participants do not install this.", [], "inspector"],
  ["🤖 ADK connects the agent to MCP", "McpToolset makes remote MCP tools feel familiar to an ADK agent.", "Filter the connection to only the tools this agent needs.", ["McpToolset", "list_orders", "get_order"], "adk-bridge"],
  ["🧰 An agent does not need every MCP tool", "The server offers order, product, and animal tools—but the order agent should see only order tools.", "Filter which tools; use a Skill for how; use a subagent for who owns them.", ["which tools", "how to work", "who owns it"], "tool-focus"],
  ["🧑‍💻 MCP Code: one execution tool, a small program", "Instead of exposing each product tool directly, /mcp-code offers one execute(code) tool.", "The agent writes one bounded program that calls prepared tools inside a sandbox.", ["execute(code)", "call_tool", "sandbox"], "mcp-code"],
  ["📘 A Skill is the agent's playbook", "Tools provide actions. A Skill provides the operating procedure.", "List first. Inspect details second. Never invent missing facts.", ["SKILL.md"], "skill-playbook"],
  ["✨ MCP + Skill = capability + procedure", "MCP supplies what the agent can call; the Skill explains how it should work.", "Connection plus procedure produces a grounded workflow.", ["can call", "how to work"], "capability-procedure"],
  ["🧑‍🤝‍🧑 A subagent is a specialist teammate", "A subagent has focused instructions, focused tools, and its own short loop.", "Use separation when the work deserves its own context.", ["focused", "isolated", "single turn"], "specialist"],
  ["🏪📦 One coordinator, two specialists", "The coordinator routes store and order questions, then combines the answers.", "The coordinator owns no direct tools.", ["store_information_specialist", "order_specialist"], "coordinator"],
  ["🚀 Now watch the pieces come together", "Connect with MCP. Focus the tools. Guide with a Skill. Delegate with subagents.", "Next: the completed order demo — then your product-search take-home.", ["connect", "guide", "delegate"], "handoff"],
].map(([title, message, takeaway, chips, visual], index) => ({
  id: `slide-${String(index + 1).padStart(2, "0")}`,
  title,
  message,
  takeaway,
  chips,
  visual,
}));
```

- [x] **Step 2: Make the contract test derive bounds from `expectedSlides.length`**

Assert exact fixture equality, unique ids, unique visual keys, at most three chips, `END` landing on index 12, `NEXT` bounded at index 12, `#13` mapping to index 12, and rejection of `#0`, `#14`, `#01`, and non-numeric hashes.

- [x] **Step 3: Run the model test and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:deck`

Expected: FAIL because the model still contains ten slides and accepts hashes only through `#10`.

- [x] **Step 4: Update `deck-model.js` to match the fixture and use a dynamic hash parser**

Replace the fixed regular expression with:

```js
export function getSlideIndexFromHash(hash) {
  const match = /^#([1-9]|1[0-3])$/.exec(hash ?? "");
  return match ? Number(match[1]) - 1 : 0;
}
```

- [x] **Step 5: Run the model test and verify GREEN**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:deck`

Expected: all model and navigation tests PASS for thirteen slides.

- [x] **Step 6: Commit the expanded content model**

```bash
git add presentations/mcp-skills-subagents-intro/src/deck-model.js presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs
git commit -m "feat: expand MCP workshop story"
```

---

### Task 2: Add the wrapper, published-tool, tool-focus, and MCP Code visuals

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`
- Modify: `presentations/mcp-skills-subagents-intro/tests/browser-deck-contract.test.mjs`

**Interfaces:**
- Consumes: visual keys `wrapper-files`, `mcp-published`, `tool-focus`, and `mcp-code` from Task 1.
- Produces: accessible diagram labels and one semantic `<pre><code>` example containing `await call_tool(...)`.

- [x] **Step 1: Extend the source test before adding renderers**

Assert that every fixture visual key appears in `SlideVisual.jsx`, the source contains both `tools_weather.py` and `tools_order.py`, and the MCP Code renderer contains all of:

```js
assert.match(visuals, /execute\(code\)/);
assert.match(visuals, /await call_tool/);
assert.match(visuals, /search_walmart_products/);
assert.match(visuals, /get_walmart_product/);
assert.doesNotMatch(`${app}\n${visuals}`, /pip install|npm install|BRIGHTDATA_API_KEY/i);
```

- [x] **Step 2: Run the source test and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && node --test tests/ui-source-contract.test.mjs`

Expected: FAIL because the four new visual renderers do not exist.

- [x] **Step 3: Implement the four accessible visual compositions**

Implement these data flows:

```text
wrapper-files:
  agent notebook → tools_weather.py → simulated data
                 → tools_order.py → HTTP → hosted Orders API

mcp-published:
  ADK client → MCP connection → server-published contracts
  contract labels: name · description · input schema

tool-focus:
  MCP server: five direct tools
      → McpToolset filter
      → order agent: list_orders + get_order
  footer: which = filter · how = Skill · who = subagent

mcp-code:
  agent → execute(code) → bounded sandbox
      → search_walmart_products
      → get_walmart_product
```

Use this exact short program:

```python
results = await call_tool(
    "search_walmart_products", {"query": "tablet"}
)
first = results["products"][0]
return await call_tool(
    "get_walmart_product", {"product_id": first["product_id"]}
)
```

Label MCP Code as one visible tool and the product functions as prepared tools callable only inside the sandbox.

- [x] **Step 4: Add responsive styles for the four new visual keys**

At desktop width, preserve the deck's two-column layout and use compact grouped cards. At `max-width: 760px`, stack wrapper branches, published contracts, filter flow, and code flow vertically; keep the code sample horizontally scrollable and at least `0.72rem`; prevent tool names from overflowing via `overflow-wrap: anywhere`.

- [x] **Step 5: Extend the browser contract for all thirteen slides**

Traverse `expectedSlides.length` rather than a hard-coded ten. At 1600×900, 390×844, and 320×568, assert every active slide's copy, visual, and controls have non-overlapping rectangles. Assert the overview contains thirteen reachable buttons and the MCP Code slide has one visible code sample.

- [x] **Step 6: Build and run the image-independent verification suite**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm run build
npm test
npm run test:sites
npm run verify:browser
```

Expected: the local standalone artifact is rebuilt with thirteen slides, all tests pass, and the published Sites version remains unchanged.

- [x] **Step 7: Commit the four new visuals**

```bash
git add presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx presentations/mcp-skills-subagents-intro/src/styles.css presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs presentations/mcp-skills-subagents-intro/tests/browser-deck-contract.test.mjs presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
git commit -m "feat: teach focused MCP tools and code mode"
```

---

### Task 3: Integrate the real Phoenix trace as slide thirteen

**Precondition:** The instructor has attached a Phoenix screenshot that visibly includes the trace tree and token-usage details. Do not execute this task before that file exists.

**Files:**
- Create: `presentations/mcp-skills-subagents-intro/public/images/phoenix-agent-trace.png`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/deck-model.js`
- Modify: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`
- Modify: `presentations/mcp-skills-subagents-intro/scripts/standalone-helpers.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/standalone-finalizer.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/standalone-artifact.test.mjs`

**Interfaces:**
- Produces: final slide 13 with visual key `phoenix-trace`; moves `handoff` to slide 14.
- Produces: exactly four embedded PNG data URLs in the standalone artifact.

- [ ] **Step 1: Inspect, crop, and sanitize the supplied capture**

Preserve the trace tree and token-usage panel. Remove browser chrome, unrelated projects, account identity, query strings, API keys, and unrelated run names. Save the result as `public/images/phoenix-agent-trace.png` without changing the visible measured values.

- [ ] **Step 2: Add the exact Phoenix slide to the fixture before `handoff`**

```js
["🔎 Phoenix shows what happened", "A trace shows the model, tools, and subagents involved in one run.", "Use measured latency and token usage to explain behavior and consumption.", ["trace", "latency", "tokens"], "phoenix-trace"],
```

Update the hash parser to `/^#([1-9]|1[0-4])$/`, assert `#14` maps to index 13, and reject `#15`.

- [ ] **Step 3: Run model and source tests and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:deck && node --test tests/ui-source-contract.test.mjs`

Expected: FAIL until the slide model and renderer include `phoenix-trace`.

- [ ] **Step 4: Implement the Phoenix figure**

Render the sanitized image with alt text describing the visible trace tree and token panel. Add at most four callouts—agent span, tool/subagent spans, latency, tokens—and render a caption: `One run → what happened + what it consumed`. Do not reproduce measurements as separate text unless they are legible in the capture.

- [ ] **Step 5: Expand standalone embedding from three to four images**

Append `/images/phoenix-agent-trace.png` to `assetPaths`. Update tests to require four data URLs, byte-for-byte inclusion of all four local PNG files, and rejection when the Phoenix image is missing, duplicated, malformed, or still referenced by a relative path.

- [ ] **Step 6: Run focused tests and verify GREEN**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm run test:deck
node --test tests/ui-source-contract.test.mjs tests/standalone-finalizer.test.mjs
```

Expected: all fourteen-slide content, renderer, and embedding tests PASS.

- [ ] **Step 7: Commit the Phoenix slide and asset**

```bash
git add presentations/mcp-skills-subagents-intro/public/images/phoenix-agent-trace.png presentations/mcp-skills-subagents-intro/src presentations/mcp-skills-subagents-intro/tests presentations/mcp-skills-subagents-intro/scripts/standalone-helpers.mjs
git commit -m "feat: add Phoenix trace and token slide"
```

---

### Task 4: Rebuild, verify, document, and redeploy the final deck

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/README.md`
- Regenerate: `presentations/mcp-skills-subagents-intro/index.html`
- Regenerate: `presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html`
- Regenerate ignored output: `presentations/mcp-skills-subagents-intro/dist/`

**Interfaces:**
- Produces: a self-contained fourteen-slide artifact and a new private version of Sites project `appgprj_6a7a2181f1708191b983ff70b14055f1`.

- [ ] **Step 1: Update documentation for the final story**

List the fourteen-slide arc, describe the Phoenix screenshot as instructor evidence, and retain the existing controls, build commands, standalone-artifact instructions, and private published URL.

- [ ] **Step 2: Build and run the complete verification gate**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm test
npm run test:sites
npm run build
npm run verify:browser
rg -n "AIza|sk-[A-Za-z0-9]|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|/home/npatta01|\.env" dist mcp-skills-subagents-intro.html
```

Expected: all tests and browser checks PASS; the scan returns no matches; the standalone artifact contains exactly four embedded PNG data URLs and no external runtime assets.

- [ ] **Step 3: Commit the verified artifact and documentation**

```bash
git add presentations/mcp-skills-subagents-intro/README.md presentations/mcp-skills-subagents-intro/index.html presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
git commit -m "docs: package expanded MCP workshop deck"
```

- [ ] **Step 4: Deploy a new private Sites version**

Split `presentations/mcp-skills-subagents-intro/` into a temporary subtree commit, push that commit to the existing private Sites source repository with a fresh short-lived credential, package `dist`, save a new site version, deploy it privately, and poll until the deployment succeeds.

- [ ] **Step 5: Verify the live HTTPS deck**

Open `https://mcp-skills-subagents-intro.npatta01.chatgpt.site`, traverse slides 1–14, confirm the Phoenix screenshot and token panel are legible, and confirm the site remains private.
