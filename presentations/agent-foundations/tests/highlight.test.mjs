import test from "node:test";
import assert from "node:assert/strict";

import { highlightCode } from "../src/highlight.mjs";

test("Python highlighting identifies core syntax categories", () => {
  const html = highlightCode(
    '# explain\n@decorator\ndef greet(name: str, count=2):\n    return f"Hello {name}"',
    "python",
  );

  assert.match(html, /token comment/);
  assert.match(html, /token decorator/);
  assert.match(html, /token keyword/);
  assert.match(html, /token function/);
  assert.match(html, /token builtin/);
  assert.match(html, /token number/);
  assert.match(html, /token string/);
});

test("JSON highlighting stays JSON-specific", () => {
  const html = highlightCode('{"tool": "search", "count": 2}', "json");

  assert.match(html, /token property/);
  assert.match(html, /token string/);
  assert.match(html, /token number/);
  assert.doesNotMatch(html, /token keyword/);
});

test("Plain code is escaped without syntax tokens", () => {
  const html = highlightCode("A < B && B > C", "plain");

  assert.equal(html, "A &lt; B &amp;&amp; B &gt; C");
});
