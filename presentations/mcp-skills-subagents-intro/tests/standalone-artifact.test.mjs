import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

const artifactUrl = new URL("../mcp-skills-subagents-intro.html", import.meta.url);

test("builds one image-independent offline artifact", async () => {
  const html = await readFile(artifactUrl, "utf8");

  assert.match(html, /<!doctype html>/i);
  assert.equal(html.match(/data:image\/png;base64,[A-Za-z0-9+/=]+/g)?.length ?? 0, 0);
  assert.doesNotMatch(html, /<img\b/i);
  assert.doesNotMatch(html, /<(?:script|link)\b[^>]+\b(?:src|href)=["']/i);
  assert.doesNotMatch(html, /@import\b|url\(\s*["']?https?:/i);
});
