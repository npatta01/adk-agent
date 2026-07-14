import test from "node:test";
import assert from "node:assert/strict";
import { captureUrl, outputName } from "../scripts/render-utils.mjs";

test("captureUrl selects one slide in capture mode", () => {
  assert.equal(captureUrl("http://127.0.0.1:4173", 0), "http://127.0.0.1:4173/?capture=1#1");
  assert.equal(captureUrl("http://127.0.0.1:4173/", 31), "http://127.0.0.1:4173/?capture=1#32");
});

test("outputName is zero-padded", () => {
  assert.equal(outputName(0), "slide-01.png");
  assert.equal(outputName(31), "slide-32.png");
});
