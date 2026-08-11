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

test("publishes the exact sixteen-slide ecommerce story", () => {
  const { slides } = requireDeckModule();
  assert.deepEqual(slides, expectedSlides);
  assert.equal(new Set(slides.map(({ id }) => id)).size, expectedSlides.length);
  assert.equal(new Set(slides.map(({ visual }) => visual)).size, expectedSlides.length);
  assert.ok(
    slides.every(({ section, title, takeaway, next }) =>
      [section, title, takeaway, next].every((value) => typeof value === "string" && value.trim().length > 0),
    ),
  );
});

test("keeps next, previous, Home, and End navigation within bounds", () => {
  const { createDeckState, reduceDeckState } = requireDeckModule();
  const initial = createDeckState();

  assert.deepEqual(initial, { currentIndex: 0, overviewOpen: false });
  assert.equal(reduceDeckState(initial, { type: "PREVIOUS" }).currentIndex, 0);
  assert.equal(reduceDeckState(initial, { type: "HOME" }).currentIndex, 0);
  assert.equal(reduceDeckState(initial, { type: "NEXT" }).currentIndex, 1);
  assert.equal(reduceDeckState({ currentIndex: 4, overviewOpen: false }, { type: "END" }).currentIndex, 15);
  assert.equal(reduceDeckState({ currentIndex: 15, overviewOpen: false }, { type: "NEXT" }).currentIndex, 15);
});

test("accepts only one-indexed hashes from one through sixteen", () => {
  const { createDeckState, getCanonicalSlideHash, getSlideHash, getSlideIndexFromHash } = requireDeckModule();

  assert.equal(getSlideIndexFromHash("#1"), 0);
  assert.equal(getSlideIndexFromHash("#9"), 8);
  assert.equal(getSlideIndexFromHash("#10"), 9);
  assert.equal(getSlideIndexFromHash("#11"), 10);
  assert.equal(getSlideIndexFromHash("#12"), 11);
  assert.equal(getSlideIndexFromHash("#15"), 14);
  assert.equal(getSlideIndexFromHash("#16"), 15);
  for (const invalid of ["#0", "#17", "#01", "#two", "", undefined]) {
    assert.equal(getSlideIndexFromHash(invalid), 0);
  }
  assert.equal(getSlideHash(0), "#1");
  assert.equal(getSlideHash(15), "#16");
  assert.equal(getSlideHash(99), "#16");
  assert.equal(getCanonicalSlideHash("#bogus"), "#1");
  assert.equal(createDeckState("#16").currentIndex, 15);
});

test("selects valid overview entries and rejects invalid entries", () => {
  const { reduceDeckState } = requireDeckModule();
  const open = reduceDeckState({ currentIndex: 3, overviewOpen: false }, { type: "OPEN_OVERVIEW" });
  assert.deepEqual(open, { currentIndex: 3, overviewOpen: true });

  assert.deepEqual(reduceDeckState(open, { type: "SELECT_OVERVIEW", index: 15 }), {
    currentIndex: 15,
    overviewOpen: false,
  });
  assert.deepEqual(reduceDeckState(open, { type: "SELECT_OVERVIEW", index: 16 }), open);
  assert.deepEqual(reduceDeckState(open, { type: "SELECT_OVERVIEW", index: -1 }), open);
});
