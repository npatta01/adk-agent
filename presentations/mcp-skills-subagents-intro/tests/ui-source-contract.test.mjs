import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import { expectedSlides } from "./deck-fixture.mjs";

test("keeps the deck semantic, approachable, and free of setup code", async () => {
  const [app, visuals] = await Promise.all([
    readFile(new URL("../src/App.jsx", import.meta.url), "utf8"),
    readFile(new URL("../src/SlideVisual.jsx", import.meta.url), "utf8"),
  ]);

  assert.match(app, /aria-label="MCP, Skills, and Subagents intro deck"/);
  assert.match(app, /aria-roledescription="slide"/);
  assert.match(app, /data-slide-visual/);
  assert.match(app, /prefers-reduced-motion/);
  assert.match(app, /data-deck-overview/);
  assert.doesNotMatch(`${app}\n${visuals}`, /pip install|npm install|BRIGHTDATA_API_KEY/i);

  for (const key of expectedSlides.map((slide) => slide.visual)) {
    assert.ok(visuals.includes(`"${key}"`), `SlideVisual must implement ${key}`);
  }
});

test("renders the wrapper, focused-tool, and bounded MCP Code concepts", async () => {
  const visuals = await readFile(new URL("../src/SlideVisual.jsx", import.meta.url), "utf8");

  assert.match(visuals, /tools_weather\.py/);
  assert.match(visuals, /tools_order\.py/);
  assert.match(visuals, /execute\(code\)/);
  assert.match(visuals, /await call_tool/);
  assert.match(visuals, /search_walmart_products/);
  assert.match(visuals, /get_walmart_product/);
});

test("labels Inspector as instructor-only and preserves the two-specialist boundary", async () => {
  const visuals = await readFile(new URL("../src/SlideVisual.jsx", import.meta.url), "utf8");

  assert.match(visuals, /Instructor view/);
  assert.match(visuals, /support_coordinator/);
  assert.match(visuals, /store_information_specialist/);
  assert.match(visuals, /order_specialist/);
  assert.match(visuals, /get_store_hours/);
  assert.match(visuals, /MCP order tools/);
});
