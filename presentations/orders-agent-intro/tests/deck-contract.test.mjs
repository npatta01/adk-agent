import assert from "node:assert/strict";
import { access } from "node:fs/promises";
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
  assert.ok(
    deckModule,
    `Expected the public deck model at src/deck-model.js. ${deckModuleError?.message ?? ""}`,
  );
  return deckModule;
}

test("publishes the exact eight-slide story and tool chips", async () => {
  const { slides } = requireDeckModule();

  assert.deepEqual(
    slides.map(({ id, title, message, chips, image, alt }) => ({ id, title, message, chips, image, alt })),
    expectedSlides,
  );

  for (const slide of slides) {
    await access(new URL(`../public${slide.image}`, import.meta.url));
  }
});

test("keeps next, previous, Home, and End navigation within the slide bounds", () => {
  const { createDeckState, reduceDeckState } = requireDeckModule();

  const initial = createDeckState();
  assert.equal(initial.currentIndex, 0);
  assert.equal(initial.overviewOpen, false);
  assert.equal(reduceDeckState(initial, { type: "PREVIOUS" }).currentIndex, 0);
  assert.equal(reduceDeckState(initial, { type: "HOME" }).currentIndex, 0);
  assert.equal(reduceDeckState(initial, { type: "NEXT" }).currentIndex, 1);
  assert.equal(
    reduceDeckState({ currentIndex: 3, overviewOpen: false }, { type: "END" }).currentIndex,
    7,
  );
  assert.equal(
    reduceDeckState({ currentIndex: 7, overviewOpen: false }, { type: "NEXT" }).currentIndex,
    7,
  );
});

test("accepts only the approved one-indexed slide hashes", () => {
  const { createDeckState, getCanonicalSlideHash, getSlideIndexFromHash, getSlideHash } = requireDeckModule();

  assert.equal(getSlideIndexFromHash("#1"), 0);
  assert.equal(getSlideIndexFromHash("#8"), 7);
  assert.equal(getSlideIndexFromHash("#0"), 0);
  assert.equal(getSlideIndexFromHash("#9"), 0);
  assert.equal(getSlideIndexFromHash("#01"), 0);
  assert.equal(getSlideIndexFromHash("#two"), 0);
  assert.equal(getSlideHash(0), "#1");
  assert.equal(getSlideHash(7), "#8");
  assert.equal(createDeckState("#8").currentIndex, 7);
  assert.equal(createDeckState("#not-a-slide").currentIndex, 0);
  assert.equal(getCanonicalSlideHash("#1"), "#1");
  assert.equal(getCanonicalSlideHash("#bogus"), "#1");
});

test("selects a valid overview slide and rejects an out-of-range selection", () => {
  const { reduceDeckState } = requireDeckModule();
  const overview = reduceDeckState({ currentIndex: 2, overviewOpen: false }, { type: "OPEN_OVERVIEW" });

  assert.equal(overview.currentIndex, 2);
  assert.equal(overview.overviewOpen, true);

  const selected = reduceDeckState(overview, { type: "SELECT_OVERVIEW", index: 6 });
  assert.equal(selected.currentIndex, 6);
  assert.equal(selected.overviewOpen, false);

  const beyondEnd = reduceDeckState(overview, { type: "SELECT_OVERVIEW", index: 8 });
  assert.equal(beyondEnd.currentIndex, 2);
  assert.equal(beyondEnd.overviewOpen, true);

  const beforeStart = reduceDeckState(overview, { type: "SELECT_OVERVIEW", index: -1 });
  assert.equal(beforeStart.currentIndex, 2);
  assert.equal(beforeStart.overviewOpen, true);
});
