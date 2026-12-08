import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { chapters, slideMeta } from "../src/slides-meta.mjs";

test("the deck maps every supplied source image exactly once", () => {
  assert.equal(slideMeta.length, 43);
  const suppliedSlides = slideMeta.filter((slide) => slide.source.startsWith("IMG_"));
  assert.deepEqual(
    suppliedSlides.map((slide) => slide.source),
    Array.from({ length: 32 }, (_, index) => `IMG_${String(index + 291).padStart(4, "0")}`),
  );
  assert.equal(new Set(slideMeta.map((slide) => slide.title)).size, slideMeta.length);
});

test("three beginner bridge slides follow their prerequisite concepts", () => {
  const sources = slideMeta.map((slide) => slide.source);
  for (const bridge of ["bridge-stateless", "bridge-context-growth", "bridge-tool-schema"]) {
    assert.equal(sources.includes(bridge), true);
  }
  for (const [source, bridge] of [
    ["IMG_0293", "bridge-stateless"],
    ["IMG_0300", "bridge-context-growth"],
    ["IMG_0302", "bridge-tool-schema"],
  ]) {
    const sourceIndex = slideMeta.findIndex((slide) => slide.source === source);
    assert.equal(slideMeta[sourceIndex + 1].source, bridge);
  }
});

test("the sub-agent comparison follows the sub-agent explanation", () => {
  const sourceIndex = slideMeta.findIndex((slide) => slide.source === "IMG_0308");
  assert.equal(slideMeta[sourceIndex + 1].source, "bridge-subagent-comparison");
});

test("the web-research problem precedes the sub-agent explanation", () => {
  const sourceIndex = slideMeta.findIndex((slide) => slide.source === "IMG_0308");
  assert.equal(slideMeta[sourceIndex - 1].source, "bridge-subagent-problem");
});

test("six chapter dividers precede their source sections", () => {
  assert.deepEqual(chapters.map((chapter) => chapter.title), [
    "Foundations",
    "Prompt & Context",
    "Tools & Tool Calling",
    "Agent Patterns",
    "Google ADK",
    "Build & Finish",
  ]);
  assert.equal(slideMeta.filter((slide) => slide.kind === "divider").length, 6);
  for (const chapter of chapters) {
    const sourceIndex = slideMeta.findIndex((slide) => slide.source === chapter.startSource);
    assert.equal(slideMeta[sourceIndex - 1].source, `chapter-${chapter.id}`);
    assert.equal(slideMeta[sourceIndex - 1].chapter.id, chapter.id);
  }
});

test("contents and dividers are the only slides that use the chapter rail", () => {
  const railSlides = slideMeta.filter((slide) => slide.showChapterRail);
  assert.equal(railSlides.length, 7);
  assert.equal(railSlides[0].kind, "contents");
  assert.equal(railSlides.slice(1).every((slide) => slide.kind === "divider"), true);
});

test("the missing original slide is documented rather than invented", () => {
  assert.equal(slideMeta.some((slide) => slide.title === "ADK: Tool types"), false);
  assert.equal(slideMeta.at(-1).title, "Where to go next");
});

test("the closing slide is product-neutral", async () => {
  const source = await readFile(new URL("../src/slides.jsx", import.meta.url), "utf8");
  assert.doesNotMatch(source, /sparky/i);
});

test("active sub-agent teaching uses the ADK 2.6.3 single-turn pattern", async () => {
  const slides = await readFile(new URL("../src/slides.jsx", import.meta.url), "utf8");
  const manifest = await readFile(new URL("../source_manifest.md", import.meta.url), "utf8");
  const activeSource = `${slides}\n${manifest}`;

  assert.doesNotMatch(activeSource, /AgentTool/);
  assert.match(slides, /mode="single_turn"/);
  assert.match(slides, /sub_agents=\[web_agent\]/);
  assert.match(slides, /model="gemini-3\.1-flash-lite"/);
  assert.match(manifest, /single-turn/);
  assert.match(manifest, /sub_agents/);
});
