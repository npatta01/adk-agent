import assert from "node:assert/strict";
import { readFile, stat } from "node:fs/promises";
import test from "node:test";
import { embeddedSceneData, scenePaths, validateStandaloneHtml, verifyStandaloneScenes } from "../scripts/standalone-helpers.mjs";

const artifactUrl = new URL("../orders-agent-intro.html", import.meta.url);

test("embeds compact copies of all eight scenes in story order", async () => {
  const html = await readFile(artifactUrl, "utf8");
  assert.match(html, /<!doctype html>/i);
  validateStandaloneHtml(html);
  assert.doesNotMatch(html, /data:image\/png;base64,/, "unexpected PNG payload in the compact deck");

  const scenes = embeddedSceneData(html);
  assert.equal(scenes.length, scenePaths.length);
  verifyStandaloneScenes(scenes);

  const sizes = await Promise.all(scenePaths.map(async (path) => {
    const scene = await stat(new URL("../public" + path, import.meta.url));
    return scene.size;
  }));
  const sourceBytes = sizes.reduce((total, size) => total + size, 0);
  const compressedBytes = scenes.reduce((total, url) => {
    return total + Buffer.from(url.split(",")[1], "base64").length;
  }, 0);
  assert.ok(compressedBytes < sourceBytes, "the compressed scenes must be smaller than the PNG sources");
});
