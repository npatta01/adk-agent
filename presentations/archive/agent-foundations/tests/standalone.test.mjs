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
  assert.throws(
    () => assertStandaloneHtml(valid.replace("<script>", '<script src="app.js">'), 43),
    /External script reference/,
  );
  assert.throws(
    () => assertStandaloneHtml(valid.replace("<style>", '<link rel="stylesheet" href="app.css"><style>'), 43),
    /External stylesheet reference/,
  );
});

test("standalone HTML requires the root and slide-count metadata", () => {
  assert.throws(() => assertStandaloneHtml(valid.replace('<div id="root"></div>', ""), 43), /Missing deck root/);
  assert.throws(() => assertStandaloneHtml(valid.replace('content="43"', 'content="42"'), 43), /43-slide metadata/);
});
