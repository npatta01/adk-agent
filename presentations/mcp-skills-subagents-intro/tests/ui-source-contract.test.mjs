import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

test("renders each slide as a compact header, teaching canvas, and takeaway footer", async () => {
  const app = await readFile(new URL("../src/App.jsx", import.meta.url), "utf8");

  assert.match(app, /aria-label="MCP, Skills, and Subagents intro deck"/);
  assert.match(app, /aria-roledescription="slide"/);
  assert.match(app, /data-slide-header/);
  assert.match(app, /data-slide-visual/);
  assert.match(app, /data-slide-footer/);
  assert.match(app, /slide\.section/);
  assert.match(app, /slide\.title/);
  assert.match(app, /slide\.takeaway/);
  assert.match(app, /slide\.next/);
  assert.match(app, /prefers-reduced-motion/);
  assert.match(app, /data-deck-overview/);
  assert.doesNotMatch(app, /slide\.message|slide\.chips|concept-chips/);
});

test("uses the light teaching-board system without the retired illustration theme", async () => {
  const [app, styles] = await Promise.all([
    readFile(new URL("../src/App.jsx", import.meta.url), "utf8"),
    readFile(new URL("../src/styles.css", import.meta.url), "utf8"),
  ]);

  assert.doesNotMatch(`${app}\n${styles}`, /animal-tools\.png|animal-success\.png|Georgia|--plum/);
  assert.match(styles, /#132238/i);
  assert.match(styles, /#f8fafc/i);
});
