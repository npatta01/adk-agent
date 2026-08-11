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

test("provides compact content-sized primitives and syntax-highlighted Python", async () => {
  const [python, primitives, styles] = await Promise.all([
    readFile(new URL("../src/python-code.jsx", import.meta.url), "utf8"),
    readFile(new URL("../src/diagram-primitives.jsx", import.meta.url), "utf8"),
    readFile(new URL("../src/styles.css", import.meta.url), "utf8"),
  ]);

  assert.match(python, /export function PythonCode/);
  assert.match(python, /<pre/);
  assert.match(python, /<code>/);
  for (const kind of ["keyword", "call", "name", "string", "punctuation", "operator", "plain"]) {
    assert.match(python, new RegExp(`token-\\$\\{kind\\}|token-${kind}`));
    assert.match(styles, new RegExp(`\\.token-${kind}\\b`));
  }
  assert.match(primitives, /compact/);
  assert.match(primitives, /is-compact/);
  assert.match(styles, /\.is-compact/);
  assert.match(styles, /align-self:\s*center/);
});

test("registers every teaching visual and keeps the interim deck image-independent", async () => {
  const visuals = await readFile(new URL("../src/SlideVisual.jsx", import.meta.url), "utf8");

  for (const key of expectedSlides.map(({ visual }) => visual)) {
    assert.ok(visuals.includes(`"${key}"`), `SlideVisual must implement ${key}`);
  }
  assert.match(visuals, /agent-anatomy-board/);
  assert.match(visuals, /agent-boundary/);
  assert.match(visuals, /company-tool-catalog/);
  assert.match(visuals, /Product Search/);
  assert.match(visuals, /Store/);
  assert.match(visuals, /Recipe/);
  assert.match(visuals, /context-growth-board/);
  assert.match(visuals, /agent-context-flow/);
  assert.match(visuals, /context-progression-arrow/);
  assert.match(visuals, /skill-subagent-transition/);
  assert.match(visuals, /delegation-arrow-label/);
  assert.match(visuals, /Intermediate results enter agent context/);
  assert.match(visuals, /Intermediate payloads stay inside execution/);
  assert.match(visuals, /One final result returns/);
  assert.match(visuals, /Available Skills/);
  assert.match(visuals, /Loaded for this order question/);
  assert.match(visuals, /Not loaded/);
  assert.match(visuals, /choice-divider/);
  assert.match(visuals, /order_agent/);
  assert.match(visuals, /list_orders/);
  assert.match(visuals, /get_order/);
  const orderCode = visuals.match(/const orderCodeLines = \[[\s\S]*?\n\];/)?.[0] ?? "";
  assert.match(orderCode, /list_orders[\s\S]*t\("name", "order_id"\)[\s\S]*t\("name", "orders"\)[\s\S]*get_order[\s\S]*t\("string", '"order_id"'\)[\s\S]*t\("name", "order_id"\)/);
  assert.match(visuals, /same agent/i);
  assert.match(visuals, /separate agent/i);
  assert.match(visuals, /tools_order\.py/);
  assert.match(visuals, /\+ 92 more/);
  assert.match(visuals, /execute\(code\)/);
  assert.match(visuals, /await/);
  assert.match(visuals, /call_tool/);
  assert.match(visuals, /ecommerce_agent/);
  assert.match(visuals, /order-support Skill/);
  assert.match(visuals, /product-shopping Skill/);
  assert.match(visuals, /store-information Skill/);
  assert.match(visuals, /Order specialist/);
  assert.match(visuals, /Product-search specialist/);
  assert.match(visuals, /Store specialist/);
  assert.doesNotMatch(visuals, /<img\b/i);
  assert.doesNotMatch(visuals, /\banimal\b/i);
  assert.doesNotMatch(visuals, /pip install|npm install|BRIGHTDATA_API_KEY/i);
});

test("documents the seventeen-slide ecommerce artifact without retired metadata", async () => {
  const [index, readme] = await Promise.all([
    readFile(new URL("../index.html", import.meta.url), "utf8"),
    readFile(new URL("../README.md", import.meta.url), "utf8"),
  ]);
  const copy = `${index}\n${readme}`;
  assert.match(copy, /seventeen-slide/i);
  assert.match(readme, /#1` through `#17/);
  assert.doesNotMatch(copy, /ten-slide|twelve-slide|Animal Orders|three local teaching images/i);
});
