import assert from "node:assert/strict";
import test from "node:test";
import { assetPaths, embedStandaloneAssets, validateStandaloneHtml } from "../scripts/standalone-helpers.mjs";

const input = "<!doctype html><html><head><style>body{margin:0}</style></head><body><main>deck</main><script>globalThis.deckReady=true</script></body></html>";

test("keeps the interim standalone deck image-independent", () => {
  assert.deepEqual(assetPaths, []);
  const result = embedStandaloneAssets(input, []);
  assert.equal(result.match(/data:image\/png;base64,/g)?.length ?? 0, 0);
  assert.doesNotMatch(result, /<img\b/i);
  assert.doesNotThrow(() => validateStandaloneHtml(result));
});

test("rejects unexpected data URLs and runtime sidecars", () => {
  assert.throws(() => validateStandaloneHtml(input.replace("deck", '<img src="data:image/png;base64,YQ==">')), /exactly 0 embedded PNGs/i);
  assert.throws(() => embedStandaloneAssets(input, ["data:image/png;base64,YQ=="]), /exactly 0 asset data URLs/i);
  assert.throws(() => validateStandaloneHtml(input.replace("</head>", '<script src="deck.js"></script></head>')), /sidecar script or stylesheet/i);
});
