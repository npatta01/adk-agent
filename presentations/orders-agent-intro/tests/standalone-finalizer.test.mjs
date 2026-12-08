import assert from "node:assert/strict";
import test from "node:test";
import { embedStandaloneScenes, scenePaths, validateStandaloneHtml } from "../scripts/standalone-helpers.mjs";

const dataUrls = scenePaths.map((_, index) => `data:image/webp;base64,${Buffer.from(`scene-${index + 1}`).toString("base64")}`);

function buildInput() {
  return `<!doctype html><html><head><style>body{margin:0}</style></head><body>${scenePaths
    .map((scenePath) => `<img src="${scenePath}" alt="scene">`)
    .join("")}<script>globalThis.deckReady=true</script></body></html>`;
}

test("embeds each exact scene once and validates the standalone result", () => {
  const result = embedStandaloneScenes(buildInput(), dataUrls);

  assert.equal(result.match(/data:image\/webp;base64,[A-Za-z0-9+/=]+/g)?.length, 8);
  for (const [index, scenePath] of scenePaths.entries()) {
    assert.equal(result.includes(scenePath), false);
    assert.equal(result.includes(dataUrls[index]), true);
  }
  assert.doesNotThrow(() => validateStandaloneHtml(result));
});

test("rejects a build missing one required scene path", () => {
  const input = buildInput().replace(scenePaths[7], "");
  assert.throws(() => embedStandaloneScenes(input, dataUrls), /slide-08\.png.*exactly once.*found 0/i);
});

test("rejects a build containing a duplicated scene path", () => {
  const input = buildInput().replace("</body>", `<img src="${scenePaths[3]}"></body>`);
  assert.throws(() => embedStandaloneScenes(input, dataUrls), /slide-04\.png.*exactly once.*found 2/i);
});

test("rejects malformed scene data and residual runtime sidecars", () => {
  const malformedData = [...dataUrls];
  malformedData[0] = "data:image/jpeg;base64,bm90LXBuZw==";
  assert.throws(() => embedStandaloneScenes(buildInput(), malformedData), /valid WebP data URL/i);

  const sidecarInput = buildInput().replace("</head>", '<script src="deck.js"></script></head>');
  assert.throws(() => embedStandaloneScenes(sidecarInput, dataUrls), /sidecar script or stylesheet/i);
});
