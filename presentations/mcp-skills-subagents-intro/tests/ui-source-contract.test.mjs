import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import { expectedSlides } from "./deck-fixture.mjs";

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

test("registers every teaching visual and keeps the interim deck image-independent", async () => {
  const visuals = await readFile(new URL("../src/SlideVisual.jsx", import.meta.url), "utf8");

  for (const key of expectedSlides.map(({ visual }) => visual)) {
    assert.ok(visuals.includes(`"${key}"`), `SlideVisual must implement ${key}`);
  }
  assert.match(visuals, /order_agent = Agent\(/);
  assert.match(visuals, /tools=\[list_orders, get_order\]/);
  assert.match(visuals, /same agent/i);
  assert.match(visuals, /separate agent/i);
  assert.match(visuals, /tools_order\.py/);
  assert.match(visuals, /\+ 92 more/);
  assert.match(visuals, /execute\(code\)/);
  assert.match(visuals, /await call_tool/);
  assert.doesNotMatch(visuals, /<img\b/i);
  assert.doesNotMatch(visuals, /pip install|npm install|BRIGHTDATA_API_KEY/i);
});
