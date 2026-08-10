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
  assert.doesNotMatch(`${app}\n${visuals}`, /<pre|<code|pip install|npm install/i);

  for (const key of expectedSlides.map((slide) => slide.visual)) {
    assert.ok(visuals.includes(`"${key}"`), `SlideVisual must implement ${key}`);
  }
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
