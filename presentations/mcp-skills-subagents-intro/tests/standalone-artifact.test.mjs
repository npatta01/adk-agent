import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

const artifactUrl = new URL("../mcp-skills-subagents-intro.html", import.meta.url);
const assetUrls = [
  new URL("../public/images/animal-tools.png", import.meta.url),
  new URL("../public/images/mcp-inspector-orders.png", import.meta.url),
  new URL("../public/images/animal-success.png", import.meta.url),
];

async function readArtifact() {
  try {
    return await readFile(artifactUrl, "utf8");
  } catch (error) {
    assert.fail(`Expected the standalone build artifact mcp-skills-subagents-intro.html. ${error.message}`);
  }
}

test("builds one offline artifact with exactly the three approved local PNGs", async () => {
  const html = await readArtifact();

  assert.match(html, /<!doctype html>/i);
  const embeddedPngs = html.match(/data:image\/png;base64,[A-Za-z0-9+/=]+/g) ?? [];
  assert.equal(embeddedPngs.length, 3);

  for (const assetUrl of assetUrls) {
    const expectedDataUrl = `data:image/png;base64,${(await readFile(assetUrl)).toString("base64")}`;
    assert.ok(html.includes(expectedDataUrl), `${assetUrl.pathname} must be embedded byte-for-byte`);
  }

  assert.doesNotMatch(html, /<(?:script|link)\b[^>]+\b(?:src|href)=["']/i);
  assert.doesNotMatch(html, /<img\b[^>]+\bsrc=["'](?!data:image\/png;base64,)/i);
  assert.doesNotMatch(html, /@import\b|url\(\s*["']?https?:/i);
});
