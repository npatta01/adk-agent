# Repository Structure and Standalone Deck Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the editable deck into `presentations/agent-foundations/`, remove committed host-specific paths, and commit a reproducible single-file `agent-foundations.html` artifact.

**Architecture:** Keep the repository root focused on the broader AI Agents and Google ADK project. The presentation remains a self-contained Vite/React package under `presentations/agent-foundations/`; a separate single-file Vite configuration inlines its runtime and styles, and a small finalizer validates and writes the committed HTML artifact.

**Tech Stack:** Git, Node.js 26, React 19, Vite 6, `vite-plugin-singlefile`, Node's built-in test runner, Python `unittest`, systemd user service.

## Global Constraints

- The final deck is `presentations/agent-foundations/agent-foundations.html`.
- The final HTML contains its JavaScript and CSS and needs no adjacent asset directory.
- Editable source, tests, scripts, deck documentation, and design references remain beside the final artifact.
- No committed file contains a host-specific home-directory or attachment path.
- Generated dependencies, caches, renders, source previews, and ordinary Vite output remain ignored.
- The deck remains exactly 43 slides with its current navigation and responsive behavior.
- Do not create empty future directories such as `examples/` or `agents/`.

---

### Task 1: Add a tested standalone-HTML build pipeline

**Files:**
- Create: `scripts/standalone-utils.mjs`
- Create: `scripts/finalize-standalone.mjs`
- Create: `tests/standalone.test.mjs`
- Create: `vite.single.config.mjs`
- Modify: `package.json`
- Modify: `package-lock.json`
- Modify: `index.html`

**Interfaces:**
- `assertStandaloneHtml(html: string, expectedSlides: number): void` throws when the HTML references external script or stylesheet assets, lacks the root mount point, or lacks the expected slide-count metadata.
- `finalize-standalone.mjs` reads `.standalone-build/index.html`, validates it, writes `agent-foundations.html`, and removes `.standalone-build/`.
- `npm run build:standalone` produces the committed artifact from the editable source.

- [ ] **Step 1: Write the failing standalone validation tests**

```js
import test from "node:test";
import assert from "node:assert/strict";
import { assertStandaloneHtml } from "../scripts/standalone-utils.mjs";

const valid = `<!doctype html><html><head>
  <meta name="deck-slide-count" content="43">
  <style>body{margin:0}</style>
</head><body><div id="root"></div><script>window.deck=true</script></body></html>`;

test("standalone HTML accepts an embedded 43-slide deck", () => {
  assert.doesNotThrow(() => assertStandaloneHtml(valid, 43));
});

test("standalone HTML rejects external runtime assets", () => {
  assert.throws(() => assertStandaloneHtml(valid.replace("<script>", '<script src="app.js">'), 43));
  assert.throws(() => assertStandaloneHtml(valid.replace("<style>", '<link rel="stylesheet" href="app.css"><style>'), 43));
});
```

- [ ] **Step 2: Run the test and verify the missing module failure**

Run: `node --test tests/standalone.test.mjs`

Expected: FAIL with `ERR_MODULE_NOT_FOUND` for `scripts/standalone-utils.mjs`.

- [ ] **Step 3: Implement validation and finalization**

```js
// scripts/standalone-utils.mjs
export function assertStandaloneHtml(html, expectedSlides) {
  if (!html.includes('<div id="root"></div>')) throw new Error("Missing deck root");
  if (!html.includes(`name="deck-slide-count" content="${expectedSlides}"`)) {
    throw new Error(`Missing ${expectedSlides}-slide metadata`);
  }
  if (/<script\b[^>]*\bsrc=/i.test(html)) throw new Error("External script reference found");
  if (/<link\b[^>]*\brel=["']stylesheet["']/i.test(html)) throw new Error("External stylesheet reference found");
}
```

`finalize-standalone.mjs` must import `slideMeta`, call `assertStandaloneHtml(html, slideMeta.length)`, write `agent-foundations.html`, and remove the temporary directory using `fs/promises`.

- [ ] **Step 4: Configure the single-file build**

Install `vite-plugin-singlefile` as a development dependency. Add `vite.single.config.mjs` with React and `viteSingleFile()` plugins, `base: "./"`, `cssCodeSplit: false`, `assetsInlineLimit: 100000000`, and `outDir: ".standalone-build"`. Add this metadata to `index.html`:

```html
<meta name="deck-slide-count" content="43" />
```

Add the package script:

```json
"build:standalone": "vite build --config vite.single.config.mjs && node scripts/finalize-standalone.mjs"
```

- [ ] **Step 5: Run the tests and standalone build**

Run: `npm test && npm run build:standalone`

Expected: 20 Node tests and 2 Python tests pass, and `agent-foundations.html` exists with no `.standalone-build/` directory.

- [ ] **Step 6: Commit the standalone pipeline**

```bash
git add package.json package-lock.json index.html vite.single.config.mjs scripts/standalone-utils.mjs scripts/finalize-standalone.mjs tests/standalone.test.mjs agent-foundations.html
git commit -m "Add standalone HTML deck build"
```

---

### Task 2: Move the presentation under a scalable repository structure

**Files:**
- Create: `README.md` at the repository root with repository-level navigation.
- Move: deck-owned files into `presentations/agent-foundations/`.
- Keep: `docs/superpowers/specs/2026-07-13-repository-structure-and-standalone-deck-design.md` at repository root.
- Keep: `docs/superpowers/plans/2026-07-13-repository-structure-and-standalone-deck.md` at repository root.
- Modify: `.gitignore` at repository root.

**Interfaces:**
- The deck package root becomes `presentations/agent-foundations/`.
- Root README links to `presentations/agent-foundations/README.md` and `presentations/agent-foundations/agent-foundations.html`.

- [ ] **Step 1: Capture the pre-move test baseline**

Run: `npm test`

Expected: all Node and Python tests pass.

- [ ] **Step 2: Move tracked deck files with Git history**

Create `presentations/agent-foundations/` and use `git mv` for `AGENTS.md`, the existing deck README, `design-qa.md`, `design-references/`, `index.html`, package files, scripts, source, tests, Vite configs, source manifest, standalone HTML, and all deck-specific plans/specs. Leave the repository-structure spec and plan under root `docs/`.

- [ ] **Step 3: Move ignored local deck artifacts**

Move local `node_modules/`, `dist/`, `renders/`, `source-preview/`, `.npm-cache/`, and `.npmrc` into `presentations/agent-foundations/` when present. Keep them ignored. Make the local `.npmrc` cache value relative:

```ini
cache=.npm-cache
fund=false
audit=false
```

- [ ] **Step 4: Write repository-level documentation**

The new root README must identify the repository as AI Agents and Google ADK work, link to the editable presentation package, link to the standalone HTML, and avoid duplicating package-level development commands.

- [ ] **Step 5: Verify the moved package**

Run from `presentations/agent-foundations/`:

```bash
npm test
npm run build
npm run build:standalone
```

Expected: tests pass, Vite build succeeds, and the standalone artifact regenerates.

- [ ] **Step 6: Commit the repository reorganization**

```bash
git add -A
git commit -m "Organize deck under presentations"
```

---

### Task 3: Remove host-specific committed paths

**Files:**
- Modify: `presentations/agent-foundations/design-qa.md`
- Modify: deck-specific plan and spec Markdown files under `presentations/agent-foundations/docs/`
- Modify: `presentations/agent-foundations/scripts/prepare_sources.py`
- Modify: `presentations/agent-foundations/tests/test_prepare_sources.py`

**Interfaces:**
- `prepare_sources.py SOURCE_DIR [OUTPUT_DIR]` reads `IMG_*` files from an explicit source directory and writes previews to `OUTPUT_DIR`, defaulting to `source-preview`.
- Documentation references deck files relative to the presentation package.

- [ ] **Step 1: Add a failing CLI-path test**

Add a test that calls the preparation script with a temporary input directory and output directory, then asserts the preview and manifest use the supplied paths rather than a module-level attachment path.

- [ ] **Step 2: Run the focused Python test**

Run: `python -m unittest tests/test_prepare_sources.py`

Expected: FAIL because the script does not yet accept the required positional input directory.

- [ ] **Step 3: Parameterize the source-preparation script**

Use `argparse` with required `source_dir` and optional `output_dir` arguments. Resolve the inputs at runtime and remove the hard-coded attachment directory.

- [ ] **Step 4: Replace committed local paths**

Use package-relative paths such as `design-references/contents-selected.png` and `renders/slide-02.png`. Simplify historical verification commands to `node scripts/verify_browser.mjs` and `node scripts/render_deck.mjs` rather than recording host-specific Chrome or temporary-directory locations.

- [ ] **Step 5: Verify path portability and tests**

Run from the repository root:

```bash
python - <<'PY'
from pathlib import Path
import subprocess

needles = [
    b"/" + b"home" + b"/",
    b"/" + b"Users" + b"/",
    b"npatta01" + b"/data",
    b".codex" + b"/attachments",
]
tracked = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
matches = [name for name in tracked if name and any(needle in Path(name.decode()).read_bytes() for needle in needles)]
assert not matches, matches
PY
cd presentations/agent-foundations && npm test
```

Expected: the grep prints nothing and all tests pass.

- [ ] **Step 6: Commit the portability cleanup**

```bash
git add presentations/agent-foundations
git commit -m "Remove machine-specific deck paths"
```

---

### Task 4: Restore the persistent preview and verify the published repository

**Files:**
- Modify: transient user service `adk-agent-slides.service` working directory and command.
- Update: `presentations/agent-foundations/agent-foundations.html` if the final source build changed.

**Interfaces:**
- Preview listens on `0.0.0.0:4173` from the moved package.
- `origin/main` contains the final structure and standalone artifact.

- [ ] **Step 1: Restart the user service from the moved package**

Stop the old transient service and create `adk-agent-slides.service` with `WorkingDirectory` set to the absolute local path ending in `presentations/agent-foundations`. Launch Vite with the absolute NVM Node executable and the moved Vite binary, retaining `Restart=always` and port `4173`.

- [ ] **Step 2: Verify the live service**

Run:

```bash
systemctl --user status adk-agent-slides.service --no-pager -l
curl -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:4173/
```

Expected: service is active and curl returns `200`.

- [ ] **Step 3: Run complete repository verification**

From `presentations/agent-foundations/`, run:

```bash
npm test
npm run build
npm run build:standalone
```

Then verify `agent-foundations.html` contains no external script or stylesheet references and includes slide-count metadata `43`.

- [ ] **Step 4: Push and compare local and remote commits**

```bash
git push origin main
git fetch origin main
test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"
git status -sb
```

Expected: local and remote SHAs match and the tracked working tree is clean.
