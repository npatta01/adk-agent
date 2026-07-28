import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

const artifactUrl = new URL("../orders-agent-intro.html", import.meta.url);
const sceneUrls = Array.from(
  { length: 8 },
  (_, index) => new URL(`../public/images/slide-${String(index + 1).padStart(2, "0")}.png`, import.meta.url),
);
const characterReferenceUrl = new URL("../public/images/character-reference.png", import.meta.url);

async function readArtifact() {
  try {
    return await readFile(artifactUrl, "utf8");
  } catch (error) {
    assert.fail(`Expected the standalone build artifact orders-agent-intro.html. ${error.message}`);
  }
}

test("builds one offline deck artifact with all eight local PNG scenes embedded", async () => {
  const html = await readArtifact();

  assert.match(html, /<!doctype html>/i);
  const embeddedPngs = html.match(/data:image\/png;base64,[A-Za-z0-9+/=]+/g) ?? [];
  assert.equal(embeddedPngs.length, 8, "the artifact must embed exactly the eight story-scene PNGs");

  for (const sceneUrl of sceneUrls) {
    const expectedDataUrl = `data:image/png;base64,${(await readFile(sceneUrl)).toString("base64")}`;
    assert.ok(html.includes(expectedDataUrl), `${sceneUrl.pathname} must be embedded byte-for-byte in the artifact`);
  }

  try {
    const characterReferenceDataUrl = `data:image/png;base64,${(await readFile(characterReferenceUrl)).toString("base64")}`;
    assert.equal(
      html.includes(characterReferenceDataUrl),
      false,
      "character-reference.png is a production aid and must not be embedded in the deck",
    );
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }

  assert.doesNotMatch(
    html,
    /<(?:script|link)\b[^>]+\b(?:src|href)=["']/i,
    "the standalone artifact must not depend on a sidecar script or stylesheet",
  );
  assert.doesNotMatch(
    html,
    /<img\b[^>]+\bsrc=["'](?!data:image\/png;base64,)/i,
    "scene images must not reference a relative or remote file at runtime",
  );
  assert.doesNotMatch(html, /@import\b|url\(\s*["']?https?:/i, "CSS cannot fetch a remote resource");
});
