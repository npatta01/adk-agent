import assert from "node:assert/strict";
import test from "node:test";
import { expectedSlides } from "./deck-fixture.mjs";

let deckModule;
let deckModuleError;

try {
  deckModule = await import(new URL("../src/deck-model.js", import.meta.url));
} catch (error) {
  deckModuleError = error;
}

function requireDeckModule() {
  assert.ok(deckModule, `Expected the deck model at src/deck-model.js. ${deckModuleError?.message ?? ""}`);
  return deckModule;
}

test("publishes the exact ten-slide beginner story", () => {
  const { slides } = requireDeckModule();
  assert.deepEqual(slides, expectedSlides);
  assert.equal(new Set(slides.map(({ id }) => id)).size, 10);
  assert.equal(new Set(slides.map(({ visual }) => visual)).size, 10);
  assert.ok(slides.every(({ chips }) => chips.length <= 3));
});

test("keeps next, previous, Home, and End navigation within bounds", () => {
  const { createDeckState, reduceDeckState } = requireDeckModule();
  const initial = createDeckState();

  assert.deepEqual(initial, { currentIndex: 0, overviewOpen: false });
  assert.equal(reduceDeckState(initial, { type: "PREVIOUS" }).currentIndex, 0);
  assert.equal(reduceDeckState(initial, { type: "HOME" }).currentIndex, 0);
  assert.equal(reduceDeckState(initial, { type: "NEXT" }).currentIndex, 1);
  assert.equal(reduceDeckState({ currentIndex: 4, overviewOpen: false }, { type: "END" }).currentIndex, 9);
  assert.equal(reduceDeckState({ currentIndex: 9, overviewOpen: false }, { type: "NEXT" }).currentIndex, 9);
});

test("accepts only one-indexed hashes from one through ten", () => {
  const { createDeckState, getCanonicalSlideHash, getSlideHash, getSlideIndexFromHash } = requireDeckModule();

  assert.equal(getSlideIndexFromHash("#1"), 0);
  assert.equal(getSlideIndexFromHash("#9"), 8);
  assert.equal(getSlideIndexFromHash("#10"), 9);
  for (const invalid of ["#0", "#11", "#01", "#two", "", undefined]) {
    assert.equal(getSlideIndexFromHash(invalid), 0);
  }
  assert.equal(getSlideHash(0), "#1");
  assert.equal(getSlideHash(9), "#10");
  assert.equal(getSlideHash(99), "#10");
  assert.equal(getCanonicalSlideHash("#bogus"), "#1");
  assert.equal(createDeckState("#10").currentIndex, 9);
});

test("selects valid overview entries and rejects invalid entries", () => {
  const { reduceDeckState } = requireDeckModule();
  const open = reduceDeckState({ currentIndex: 3, overviewOpen: false }, { type: "OPEN_OVERVIEW" });
  assert.deepEqual(open, { currentIndex: 3, overviewOpen: true });

  assert.deepEqual(reduceDeckState(open, { type: "SELECT_OVERVIEW", index: 8 }), {
    currentIndex: 8,
    overviewOpen: false,
  });
  assert.deepEqual(reduceDeckState(open, { type: "SELECT_OVERVIEW", index: 10 }), open);
  assert.deepEqual(reduceDeckState(open, { type: "SELECT_OVERVIEW", index: -1 }), open);
});
