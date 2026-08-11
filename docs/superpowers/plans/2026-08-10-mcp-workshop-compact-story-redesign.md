# MCP Workshop Compact Story Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the current thirteen-slide preview with an eleven-slide compact ecommerce-agent story and republish the verified tailnet-only preview.

**Architecture:** Keep the existing React/Vite deck shell and standalone artifact, but replace the slide fixture, hash bounds, teaching visuals, and density contracts. Reuse the existing diagram primitives with compact variants, add dependency-free Python token rendering, and preserve the image-free interim build; the final two evidence slides remain deferred.

**Tech Stack:** React 19.2.0, Vite 6.4.2, lucide-react, Node test runner, Puppeteer Core, vite-plugin-singlefile, private Tailscale Serve.

## Global Constraints

- Use `ecommerce_agent` as the parent agent for orders, product search/details, and store information.
- The interim deck contains exactly eleven slides and rejects hashes above `#11`.
- The final deck contains thirteen slides after inserting real Inspector and Phoenix captures.
- Keep the light teaching-board shell, compact header, large teaching canvas, and takeaway footer.
- Use content-sized nodes, ribbons, meters, and flows; do not stretch small ideas into full-height rectangles.
- Use mostly neutral surfaces with restrained order teal, product blue, store orange, Skill amber, and subagent coral accents.
- Slides 2 and 7 use Python syntax highlighting and code of at least 22 px at 1600×900 and 16 px at 1333×1053.
- The `/mcp-code` surface exposes only `execute(code)`; its bounded program calls prepared order tools.
- Tool filtering chooses exposure; Skills guide the same agent; subagents own separate prompts, tools, contexts, and loops.
- The interim standalone deck contains no image elements or embedded image data URLs.
- Do not deploy a new Sites version until both real evidence captures exist and the final thirteen-slide deck passes verification.
- Preserve unrelated worktree changes and stage only deck files, this plan, and the sanitized private preview copy.

---

## File map

- `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`: exact eleven-slide story.
- `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`: model and hash bounds.
- `presentations/mcp-skills-subagents-intro/src/deck-model.js`: production story and navigation model.
- `presentations/mcp-skills-subagents-intro/src/python-code.jsx`: dependency-free tokenized Python display.
- `presentations/mcp-skills-subagents-intro/src/diagram-primitives.jsx`: compact and regular nodes.
- `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`: eleven visual compositions.
- `presentations/mcp-skills-subagents-intro/src/styles.css`: compact diagrams, neutral palette, syntax tokens, responsiveness.
- `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`: renderer, naming, syntax, and image-free contracts.
- `presentations/mcp-skills-subagents-intro/tests/verify-deck-browser.mjs`: runtime density, readability, navigation, and offline verification.
- `presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html`: rebuilt standalone artifact.
- `/home/npatta01/codex-rendered/plans/mcp-skills-subagents-intro.html`: derived private preview.
- `/home/npatta01/codex-rendered/index.html`: private portal description.

---

### Task 1: Replace the model with the eleven-slide ecommerce story ✅

**Status:** Complete in commit `dd96f94`.

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/deck-model.js`

**Interfaces:**
- Produces: `slides: Array<{id, section, title, takeaway, next, visual}>`.
- Preserves: `getSlideIndexFromHash`, `getSlideHash`, `getCanonicalSlideHash`, `createDeckState`, and `reduceDeckState`.

- [ ] **Step 1: Write the exact failing fixture**

Use these records:

```js
export const expectedSlides = [
  ["Recap", "Agent = LLM + prompt + tools", "The LLM reasons, the prompt defines the job, and tools connect the agent to the world.", "Next: a real ADK agent", "agent-parts"],
  ["From last week", "A simple ADK order agent", "The declaration is small; the wrappers carry the service details.", "Next: duplicated wrappers", "simple-adk"],
  ["Problem 1", "Every client rebuilds the wrapper", "Another agent should not require another copy of the service wrapper.", "Next: too many tools", "duplicate-wrappers"],
  ["Problem 2", "The agent sees too many tools", "Irrelevant tool schemas consume context and make selection harder.", "Next: publish once", "tool-overload"],
  ["MCP server", "Move the shared capability to the server", "The MCP server publishes one reusable capability for many clients.", "Next: connect ADK", "mcp-transition"],
  ["ADK + MCP", "Connect, then select the relevant tools", "Connect to the server, then expose only the tools this agent needs.", "Next: compose calls", "adk-filter"],
  ["MCP Code", "Compose order work through one execution tool", "One bounded program can compose several prepared order operations.", "Next: Skills", "mcp-code-orders"],
  ["Skills", "What is a Skill?", "A Skill packages reusable guidance for the same agent.", "Next: multiple Skills", "skill-definition"],
  ["Skill architecture", "One ecommerce agent, multiple Skills", "Use multiple Skills when one agent can own the work and load the right procedure.", "Next: specialist agents", "ecommerce-skills"],
  ["Subagent architecture", "One ecommerce agent, multiple subagents", "Use subagents when each domain deserves its own prompt, tools, context, and loop.", "Next: choose a boundary", "ecommerce-subagents"],
  ["Your turn", "How would you build the ecommerce agent?", "Choose the boundary that keeps the work understandable and focused.", "Next: live order demo", "architecture-choice"],
].map(([section, title, takeaway, next, visual], index) => ({
  id: `slide-${String(index + 1).padStart(2, "0")}`,
  section, title, takeaway, next, visual,
}));
```

- [ ] **Step 2: Update navigation assertions before production data**

Require eleven unique ids and visuals, `END` → index 10, `#11` → index 10, and rejection of `#0`, `#12`, `#01`, and nonnumeric hashes.

- [ ] **Step 3: Run the model test and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:deck`

Expected: fixture equality and eleven-slide bounds FAIL against the thirteen-slide model.

- [ ] **Step 4: Implement the fixture and hash bound**

Copy the exact records into `deck-model.js` and change the parser to:

```js
const match = /^#([1-9]|1[01])$/.exec(hash ?? "");
```

- [ ] **Step 5: Run the model test and verify GREEN**

Run: `cd presentations/mcp-skills-subagents-intro && npm run test:deck`

Expected: all model and navigation tests PASS.

- [ ] **Step 6: Commit the eleven-slide model**

```bash
git add presentations/mcp-skills-subagents-intro/src/deck-model.js presentations/mcp-skills-subagents-intro/tests/deck-fixture.mjs presentations/mcp-skills-subagents-intro/tests/deck-contract.test.mjs
git commit -m "feat: define compact ecommerce MCP story"
```

---

### Task 2: Add compact primitives and syntax-highlighted Python ✅

**Status:** Complete in commit `d636c07`.

**Files:**
- Create: `presentations/mcp-skills-subagents-intro/src/python-code.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/diagram-primitives.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`

**Interfaces:**
- Produces: `PythonCode({ lines, className })`, where `lines` is an array of token arrays `{kind, value}`.
- Extends: `AgentCard({ ..., compact?: boolean })` and `TeachingPanel({ ..., compact?: boolean })`.
- Token kinds: `keyword`, `call`, `name`, `string`, `punctuation`, `operator`, and `plain`.

- [ ] **Step 1: Write failing source contracts**

Assert `python-code.jsx` exports `PythonCode`, maps every token kind to `token-${kind}`, and renders `<pre><code>`. Assert primitives accept `compact` and emit `is-compact`. Assert CSS defines all seven token classes and compact cards use `align-self: center` with no forced full-height body.

- [ ] **Step 2: Run the source test and verify RED**

Run: `cd presentations/mcp-skills-subagents-intro && node --test tests/ui-source-contract.test.mjs`

Expected: FAIL because `python-code.jsx` and compact variants do not exist.

- [ ] **Step 3: Implement `PythonCode`**

Render literal tokens without parsing or executing code:

```jsx
export function PythonCode({ lines, className = "" }) {
  return (
    <pre className={`code-sample python-code ${className}`.trim()}><code>
      {lines.map((line, lineIndex) => (
        <span className="python-line" key={lineIndex}>
          {line.map(({ kind = "plain", value }, tokenIndex) => (
            <span className={`token-${kind}`} key={`${lineIndex}-${tokenIndex}`}>{value}</span>
          ))}
          {lineIndex < lines.length - 1 ? "\n" : ""}
        </span>
      ))}
    </code></pre>
  );
}
```

- [ ] **Step 4: Implement compact primitive variants and neutral syntax CSS**

Compact cards must size to content, use padding `clamp(10px, 1vw, 16px)`, and avoid `min-height`. Use a single dark navy code surface with blue calls, green strings, amber keywords, pale names, and muted punctuation.

- [ ] **Step 5: Run source tests and verify GREEN**

Run: `cd presentations/mcp-skills-subagents-intro && node --test tests/ui-source-contract.test.mjs`

Expected: Python and compact primitive contracts PASS.

- [ ] **Step 6: Commit the compact visual foundation**

```bash
git add presentations/mcp-skills-subagents-intro/src/python-code.jsx presentations/mcp-skills-subagents-intro/src/diagram-primitives.jsx presentations/mcp-skills-subagents-intro/src/styles.css presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs
git commit -m "feat: add compact syntax-aware deck primitives"
```

---

### Task 3: Replace the eleven teaching visuals ✅

**Status:** Complete in commit `7ab654e`.

**Files:**
- Modify: `presentations/mcp-skills-subagents-intro/tests/ui-source-contract.test.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/src/SlideVisual.jsx`
- Modify: `presentations/mcp-skills-subagents-intro/src/styles.css`
- Modify: `presentations/mcp-skills-subagents-intro/tests/verify-deck-browser.mjs`
- Modify: `presentations/mcp-skills-subagents-intro/tests/browser-deck-contract.test.mjs`

**Interfaces:**
- Consumes: eleven fixture visual keys, `PythonCode`, compact primitives, `ToolPill`, and domain tones.
- Produces: one renderer for each exact visual key and no `<img>` elements.

- [ ] **Step 1: Write failing renderer and browser contracts**

Require all eleven fixture keys and exact strings `ecommerce_agent`, `tools_order.py`, `+ 92 more`, `execute(code)`, `list_orders`, `get_order`, `order-support Skill`, `product-shopping Skill`, `store-information Skill`, `Order specialist`, `Product-search specialist`, and `Store specialist`.

Update the runtime verifier to require eleven slides, overview length 11, `#11` direct navigation, zero images, no overlap, title/card two-line limits, and Python token spans on slides 2 and 7. At 1333×1053 and 1600×900, require every `.is-compact` node height to be no more than 46% of the teaching canvas unless it is a code panel.

- [ ] **Step 2: Run checks and verify RED**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
node --test tests/ui-source-contract.test.mjs
npm run build
npm run verify:browser
```

Expected: renderer and eleven-slide browser contracts FAIL against the old compositions/artifact.

- [ ] **Step 3: Implement slides 1–4**

Use these exact structures:

```text
agent-parts: compact LLM + prompt + tools ribbon → agent result
simple-adk: neutral PythonCode declaration + compact question → agent → get_order → answer
duplicate-wrappers: three content-sized agents, each owning tools_order.py → one Orders API
tool-overload: one question + context meter labeled “100 tool schemas” + two relevant and faded irrelevant tools
```

The duplicate-wrapper slide must name HTTP, validation, timeouts, and error translation once per wrapper branch.

- [ ] **Step 4: Implement slides 5–7**

Use these exact structures:

```text
mcp-transition: Before/After lanes; many wrappers become one MCP server in front of Orders API
adk-filter: ADK agent → McpToolset connection/filter → five-tool catalog, with only order tools crossing
mcp-code-orders: transition note + large highlighted order program + agent → execute(code) → bounded sandbox
```

Tokenize and display this exact order program:

```python
orders = await call_tool("list_orders", {"status": "shipped"})
order_id = orders["orders"][0]["order_id"]
return await call_tool("get_order", {"order_id": order_id})
```

- [ ] **Step 5: Implement slides 8–11**

Use these exact structures:

```text
skill-definition: Skill instructions/resources → same order agent → list → inspect → grounded answer
ecommerce-skills: one ecommerce_agent with three surrounding Skills and one shared prompt/context/loop boundary
ecommerce-subagents: large ecommerce_agent coordinator with three smaller specialist agents, each containing prompt/tools/context/loop
architecture-choice: same ecommerce requirement shown as one agent + three Skills versus one parent + three subagents
```

Slide 11 ends with: “Should this work share one agent context, or deserve a separate specialist boundary?”

- [ ] **Step 6: Replace stretch-heavy visual CSS**

Use content-sized rows and centered diagram groups. Cards may stretch horizontally within a lane, but compact cards must not stretch vertically. Reduce saturated panel headers; domain color appears in borders, icons, and pills. Keep all transition labels readable at 1333×1053.

- [ ] **Step 7: Build and verify GREEN**

Run:

```bash
cd presentations/mcp-skills-subagents-intro
npm run build
npm test
npm run test:sites
npm run verify:browser
```

Expected: eleven-slide unit, standalone, Sites, desktop, review-viewport, mobile, navigation, accessibility, reduced-motion, and offline checks PASS.

- [ ] **Step 8: Visually inspect the complete review viewport**

Capture all eleven slides at 1333×1053 with `?capture=1`. Confirm no oversized empty rectangles, no glaring adjacent panel colors, readable Python syntax, explicit MCP transition, order-domain MCP Code, and clear multiple-Skills/multiple-subagents diagrams.

- [ ] **Step 9: Commit the revised deck**

```bash
git add presentations/mcp-skills-subagents-intro/src presentations/mcp-skills-subagents-intro/tests presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
git commit -m "feat: revise MCP deck around ecommerce agent"
```

---

### Task 4: Republish and verify the private preview ✅

**Status:** Complete. The HTTPS artifact matches the local standalone file byte-for-byte and Tailscale Serve exposes only the existing tailnet mapping.

**Files:**
- Copy mechanically: `presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html` → `/home/npatta01/codex-rendered/plans/mcp-skills-subagents-intro.html`
- Modify outside repository: `/home/npatta01/codex-rendered/index.html`
- Modify: `docs/superpowers/plans/2026-08-10-mcp-workshop-compact-story-redesign.md`

**Interfaces:**
- Produces: `https://npatta01-framework.tail481212.ts.net/plans/mcp-skills-subagents-intro.html` as the tailnet-only eleven-slide preview.

- [ ] **Step 1: Run the privacy scan**

Run:

```bash
rg -n "AIza|sk-[A-Za-z0-9]|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|/home/npatta01|\.env" presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html
```

Expected: no matches.

- [ ] **Step 2: Replace the private rendered copy and portal description**

Copy with mode `0644`. Describe it as an eleven-slide compact ecommerce-agent preview and state that the real Inspector and Phoenix slides remain pending.

- [ ] **Step 3: Verify the live artifact and access boundary**

Fetch the HTTPS artifact and compare it byte-for-byte with the local standalone file. Verify the live copy contains `ecommerce_agent`, `Every client rebuilds the wrapper`, `Compose order work through one execution tool`, and `One ecommerce agent, multiple subagents`. Run `tailscale serve status --json`; require HTTPS 443 mapped to `/home/npatta01/codex-rendered` and no Funnel configuration.

- [ ] **Step 4: Record the checkpoint and commit**

Mark Tasks 1–4 complete in this plan and commit only the plan file:

```bash
git add docs/superpowers/plans/2026-08-10-mcp-workshop-compact-story-redesign.md
git commit -m "docs: record compact MCP deck checkpoint"
```
