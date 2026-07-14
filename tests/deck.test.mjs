import test from "node:test";
import assert from "node:assert/strict";
import {
  clampIndex,
  hashForIndex,
  horizontalTarget,
  indexFromHash,
  verticalTarget,
  deckReducer,
} from "../src/deck.mjs";

test("clampIndex keeps navigation inside the deck", () => {
  assert.equal(clampIndex(-1, 32), 0);
  assert.equal(clampIndex(14, 32), 14);
  assert.equal(clampIndex(32, 32), 31);
});

test("hash helpers use one-based slide numbers", () => {
  assert.equal(indexFromHash("#1", 32), 0);
  assert.equal(indexFromHash("#32", 32), 31);
  assert.equal(indexFromHash("#nope", 32), 0);
  assert.equal(hashForIndex(0), "#1");
  assert.equal(hashForIndex(31), "#32");
});

test("deckReducer supports bounded navigation and overview", () => {
  const initial = { index: 0, count: 32, overview: false };
  assert.equal(deckReducer(initial, { type: "previous" }).index, 0);
  assert.deepEqual(deckReducer(initial, { type: "next" }), { ...initial, index: 1, direction: "vertical-forward" });
  assert.equal(deckReducer(initial, { type: "end" }).direction, "horizontal-forward");
  assert.equal(deckReducer(initial, { type: "go", index: 99 }).direction, "horizontal-forward");
  assert.equal(deckReducer({ ...initial, index: 12 }, { type: "go", index: 4 }).direction, "horizontal-backward");
  assert.equal(deckReducer(initial, { type: "toggleOverview" }).overview, true);
  assert.equal(deckReducer(initial, { type: "go", index: 8, direction: "horizontal-forward" }).direction, "horizontal-forward");
});

test("horizontal navigation moves across title, contents, and chapter dividers", () => {
  const roots = [0, 1, 2, 8, 15, 23, 32];
  assert.equal(horizontalTarget(0, -1, roots), 0);
  assert.equal(horizontalTarget(0, 1, roots), 1);
  assert.equal(horizontalTarget(1, 1, roots), 2);
  assert.equal(horizontalTarget(4, -1, roots), 1);
  assert.equal(horizontalTarget(4, 1, roots), 8);
  assert.equal(horizontalTarget(10, -1, roots), 2);
  assert.equal(horizontalTarget(10, 1, roots), 15);
  assert.equal(horizontalTarget(36, 1, roots), 36);
});

test("vertical navigation stays inside the active chapter", () => {
  const dividers = [2, 8, 15, 23, 32];
  assert.equal(verticalTarget(1, 1, dividers, 37), 1);
  assert.equal(verticalTarget(2, 1, dividers, 37), 3);
  assert.equal(verticalTarget(7, 1, dividers, 37), 7);
  assert.equal(verticalTarget(8, -1, dividers, 37), 8);
  assert.equal(verticalTarget(10, -1, dividers, 37), 9);
  assert.equal(verticalTarget(36, 1, dividers, 37), 36);
});
