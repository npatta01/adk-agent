import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import test from "node:test";

const artifactUrl = new URL("../mcp-skills-subagents-intro.html", import.meta.url);
const fingerprintPaths = [
  "../src/deck-model.js",
  "../src/SlideVisual.jsx",
  "../src/styles.css",
];

test("builds one image-independent offline artifact", async () => {
  const html = await readFile(artifactUrl, "utf8");

  assert.match(html, /<!doctype html>/i);
  assert.equal(html.match(/data:image\/png;base64,[A-Za-z0-9+/=]+/g)?.length ?? 0, 0);
  assert.doesNotMatch(html, /<img\b/i);
  assert.doesNotMatch(html, /<(?:script|link)\b[^>]+\b(?:src|href)=["']/i);
  assert.doesNotMatch(html, /@import\b|url\(\s*["']?https?:/i);
});

test("standalone artifact matches the current deck sources", async () => {
  const html = await readFile(artifactUrl, "utf8");
  const fingerprint = createHash("sha256");
  for (const sourcePath of fingerprintPaths) {
    fingerprint.update(sourcePath.replace(/^\.\.\//, ""));
    fingerprint.update("\0");
    fingerprint.update(await readFile(new URL(sourcePath, import.meta.url)));
    fingerprint.update("\0");
  }
  assert.match(html, new RegExp(`<meta name="deck-source-sha256" content="${fingerprint.digest("hex")}">`));
});
