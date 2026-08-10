import assert from "node:assert/strict";
import test from "node:test";
import { assetPaths, embedStandaloneAssets, validateStandaloneHtml } from "../scripts/standalone-helpers.mjs";

const dataUrls = assetPaths.map((_, index) => `data:image/png;base64,${Buffer.from(`asset-${index + 1}`).toString("base64")}`);

function buildInput() {
  return `<!doctype html><html><head><style>body{margin:0}</style></head><body>${assetPaths
    .map((assetPath) => `<img src="${assetPath}" alt="visual">`)
    .join("")}<script>globalThis.deckReady=true</script></body></html>`;
}

test("embeds each approved asset exactly once", () => {
  const result = embedStandaloneAssets(buildInput(), dataUrls);
  assert.equal(result.match(/data:image\/png;base64,[A-Za-z0-9+/=]+/g)?.length, 3);
  for (const [index, assetPath] of assetPaths.entries()) {
    assert.equal(result.includes(assetPath), false);
    assert.equal(result.includes(dataUrls[index]), true);
  }
  assert.doesNotThrow(() => validateStandaloneHtml(result));
});

test("rejects missing and duplicate approved asset paths", () => {
  assert.throws(() => embedStandaloneAssets(buildInput().replace(assetPaths[2], ""), dataUrls), /animal-success\.png.*exactly once.*found 0/i);
  assert.throws(() => embedStandaloneAssets(buildInput().replace("</body>", `<img src="${assetPaths[1]}"></body>`), dataUrls), /mcp-inspector-orders\.png.*exactly once.*found 2/i);
});

test("rejects malformed PNG data and runtime sidecars", () => {
  const malformed = [...dataUrls];
  malformed[0] = "data:image/jpeg;base64,bm90LXBuZw==";
  assert.throws(() => embedStandaloneAssets(buildInput(), malformed), /valid PNG data URL/i);

  const sidecarInput = buildInput().replace("</head>", '<script src="deck.js"></script></head>');
  assert.throws(() => embedStandaloneAssets(sidecarInput, dataUrls), /sidecar script or stylesheet/i);
});
