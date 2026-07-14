#!/usr/bin/env node

import assert from "node:assert/strict";
import puppeteer from "puppeteer-core";
import { chapters, slideMeta } from "../src/slides-meta.mjs";

const baseUrl = process.env.DECK_URL ?? "http://127.0.0.1:4173";
const total = slideMeta.length;
const chaptersExpected = chapters.length;
const numberFor = (source) => {
  const index = slideMeta.findIndex((slide) => slide.source === source);
  assert.notEqual(index, -1, `Unknown slide source: ${source}`);
  return index + 1;
};
const counterFor = (source) => `${numberFor(source)} / ${total}`;
const urlFor = (source, query = "") => `${baseUrl}/${query}#${numberFor(source)}`;

const browser = await puppeteer.launch({
  executablePath: process.env.CHROME ?? "/usr/bin/google-chrome",
  headless: true,
  args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
});

try {
  const page = await browser.newPage();
  const browserErrors = [];
  page.on("console", (message) => {
    if (message.type() === "error") browserErrors.push(message.text());
  });
  page.on("pageerror", (error) => browserErrors.push(error.message));

  const go = async (source) => {
    await page.goto(urlFor(source), { waitUntil: "networkidle0" });
    await page.waitForFunction(
      (expected) => document.querySelector(".counter")?.textContent.trim() === expected,
      {},
      counterFor(source),
    );
  };
  const waitForSource = (source) => page.waitForFunction(
    (expected) => document.querySelector(".slide.active")?.dataset.source === expected,
    {},
    source,
  );

  await page.setViewport({ width: 1600, height: 900, deviceScaleFactor: 1 });
  await go("IMG_0291");

  assert.equal(await page.$$eval(".slide", (nodes) => nodes.length), total);
  assert.equal(await page.$$eval(".slide", (nodes) => nodes.filter((node) => getComputedStyle(node).display !== "none").length), 1);
  assert.equal(await page.$$eval("footer", (nodes) => nodes.some((node) => /IMG_\d+/.test(node.textContent))), false);
  assert.equal(await page.$eval(".counter", (node) => node.textContent.trim()), `1 / ${total}`);
  assert.equal(await page.$$eval(".chapter-rail", (nodes) => nodes.length), chaptersExpected + 1);

  await page.keyboard.press("ArrowRight");
  await waitForSource("IMG_0292");
  assert.deepEqual(await page.$$eval(".slide.active .contents-list strong", (nodes) => nodes.map((node) => node.textContent.trim())), [
    "Foundations", "Prompt & Context", "Tools & Tool Calling", "Agent Patterns", "Google ADK", "Build & Finish",
  ]);
  assert.equal(await page.$$(".slide.active .contents-list p").then((nodes) => nodes.length), 0);

  await go("chapter-foundations");
  assert.equal(await page.$eval(".slide.active", (node) => node.dataset.kind), "divider");
  assert.equal(await page.$eval(".slide.active .chapter-concepts", (node) => node.children.length), 5);
  assert.ok(await page.$eval(".slide.active .chapter-concepts", (node) => Number.parseFloat(getComputedStyle(node).fontSize) >= 20));
  await page.keyboard.press("ArrowDown");
  await waitForSource("IMG_0293");
  await page.keyboard.press("ArrowDown");
  await waitForSource("bridge-stateless");
  await page.keyboard.press("ArrowDown");
  await waitForSource("IMG_0294");
  await page.keyboard.press("ArrowUp");
  await waitForSource("bridge-stateless");
  await page.keyboard.press("ArrowRight");
  await waitForSource("chapter-prompt-context-tools");
  await page.keyboard.press("ArrowLeft");
  await waitForSource("chapter-foundations");

  assert.deepEqual(await page.$$eval("#controls button", (nodes) => nodes.map((node) => node.textContent.trim())), [
    "Previous section", "Previous slide", "Overview", "Next slide", "Next section",
  ]);

  // Beginner bridge and Foundations visuals.
  await go("bridge-stateless");
  assert.equal(await page.$$eval(".slide.active .call-card", (nodes) => nodes.length), 2);
  await go("IMG_0294");
  assert.equal(await page.$eval(".slide.active", (node) => /skill/i.test(node.textContent)), false);
  assert.equal(await page.$$eval(".slide.active .stateless-consequence", (nodes) => nodes.length), 2);
  await go("IMG_0296");
  assert.equal(await page.$$eval(".slide.active .agent-part", (nodes) => nodes.length), 4);
  await go("IMG_0297");
  assert.equal(await page.$$eval(".slide.active .scenario-row", (nodes) => nodes.length), 1);
  assert.match(await page.$eval(".slide.active .chatbot-sample-answer", (node) => node.textContent), /cannot verify live inventory/i);
  assert.equal(await page.$$eval(".slide.active .agent-path li", (nodes) => nodes.length), 3);
  assert.ok(await page.$eval(".slide.active .agent-path li", (node) => Number.parseFloat(getComputedStyle(node).fontSize) >= 18));

  // Prompt, context, and tools visuals.
  await go("IMG_0298");
  assert.equal(await page.$$eval(".slide.active .message-row", (nodes) => nodes.length), 4);
  assert.match(await page.$eval(".slide.active .request-bundle-label", (node) => node.textContent), /one model request/i);
  assert.ok(await page.$eval(".slide.active .message-stack", (node) => Number.parseFloat(getComputedStyle(node).fontSize) >= 17));
  await go("IMG_0300");
  assert.equal(await page.$$eval(".slide.active .turn-column", (nodes) => nodes.length), 2);
  assert.match(await page.$eval(".slide.active .previous-query", (node) => node.textContent), /organic milk under \$4/i);
  assert.match(await page.$eval(".slide.active .previous-tool-result", (node) => node.textContent), /Great Value|Horizon/i);
  assert.ok(await page.$eval(".slide.active .previous-query", (node) => Number.parseFloat(getComputedStyle(node).fontSize) >= 17));
  await go("bridge-context-growth");
  assert.equal(await page.$$eval(".slide.active .growth-stack", (nodes) => nodes.length), 3);
  await go("IMG_0301");
  assert.equal(await page.$$eval(".slide.active .context-concern", (nodes) => nodes.length), 3);
  assert.match(await page.$eval(".slide.active", (node) => node.textContent), /compaction summarizes old history/i);
  await go("IMG_0302");
  assert.equal(await page.$$(".slide.active code.language-json").then((nodes) => nodes.length), 0);
  assert.ok(await page.$eval(".slide.active code.language-python", (node) => node.querySelectorAll(".token.keyword").length > 0));
  await go("bridge-tool-schema");
  assert.equal(await page.$$eval(".slide.active .tool-schema-layout", (nodes) => nodes.length), 1);
  assert.ok(await page.$eval(".slide.active code.language-json", (node) => node.querySelectorAll(".token.property").length > 0));
  await go("IMG_0303");
  assert.equal(await page.$$eval(".slide.active .tool-actor", (nodes) => nodes.length), 3);
  assert.match(await page.$eval(".slide.active .model-does-not-execute", (node) => node.textContent), /LLM never runs the tool code/i);

  // Agent-pattern visuals.
  await go("IMG_0304");
  assert.equal(await page.$$eval(".slide.active .react-node", (nodes) => nodes.length), 3);
  assert.equal(await page.$$eval(".slide.active .react-connector", (nodes) => nodes.length), 3);
  await go("IMG_0305");
  assert.equal(await page.$$eval(".slide.active .trace-node", (nodes) => nodes.length), 6);
  assert.equal(await page.$$eval(".slide.active .story-step", (nodes) => nodes.length), 0);
  assert.equal(await page.$$(".slide.active .code-frame").then((nodes) => nodes.length), 0);
  assert.equal(await page.$$eval(".slide.active .trace-observation", (nodes) => nodes.length), 1);
  assert.match(await page.$eval(".slide.active .trace-takeaway", (node) => node.textContent), /result changes what the agent does next/i);
  await go("IMG_0306");
  assert.equal(await page.$$eval(".slide.active .skill-document", (nodes) => nodes.length), 4);
  assert.equal(await page.$$eval(".slide.active .skill-document.active", (nodes) => nodes.length), 1);
  await go("bridge-subagent-problem");
  assert.match(await page.$eval(".slide.active .research-request", (node) => node.textContent), /laptops.*independent benchmarks.*recent reviews/is);
  assert.equal(await page.$$eval(".slide.active .research-burden li", (nodes) => nodes.length), 4);
  assert.match(await page.$eval(".slide.active .research-problem-takeaway", (node) => node.textContent), /clutter the parent.s context/i);
  await go("IMG_0308");
  assert.equal(await page.$$eval(".slide.active .subagent-example-flow", (nodes) => nodes.length), 1);
  assert.equal(await page.$$eval(".slide.active .example-parent", (nodes) => nodes.length), 1);
  assert.equal(await page.$$eval(".slide.active .example-specialist", (nodes) => nodes.length), 1);
  assert.match(await page.$eval(".slide.active .returned-comparison", (node) => node.textContent), /cited comparison|sources/i);
  await go("bridge-subagent-comparison");
  assert.equal(await page.$$eval(".slide.active .parent-context-area", (nodes) => nodes.length), 1);
  assert.equal(await page.$$eval(".slide.active .specialist-context-area", (nodes) => nodes.length), 1);
  assert.match(await page.$eval(".slide.active .summary-return", (node) => node.textContent), /Only the useful summary comes back/i);

  // Typography and syntax highlighting remain presentation-safe.
  await go("IMG_0312");
  const typography = await page.evaluate(() => ({
    body: Number.parseFloat(getComputedStyle(document.querySelector(".slide.active .slide-body")).fontSize),
    code: Number.parseFloat(getComputedStyle(document.querySelector(".slide.active pre code")).fontSize),
  }));
  assert.ok(typography.body >= 16, `Body copy is too small: ${typography.body}px`);
  assert.ok(typography.code >= 14, `Code copy is too small: ${typography.code}px`);
  assert.doesNotMatch(await page.$eval(".slide.active code.language-python", (node) => node.textContent), /before_(model|tool)_callback/);

  for (const source of ["IMG_0309", "IMG_0311", "IMG_0312"]) {
    await go(source);
    assert.ok(await page.$eval(".slide.active pre code", (node) => Number.parseFloat(getComputedStyle(node).fontSize) >= 14), `${source} code is too small`);
  }

  await go("IMG_0302");
  const pythonHighlighting = await page.evaluate(() => {
    const code = document.querySelector(".slide.active code.language-python");
    const tokenColor = (selector) => getComputedStyle(code.querySelector(selector)).color;
    return {
      keyword: code.querySelectorAll(".token.keyword").length,
      functionName: code.querySelectorAll(".token.function").length,
      string: code.querySelectorAll(".token.string").length,
      builtin: code.querySelectorAll(".token.builtin").length,
      baseColor: getComputedStyle(code).color,
      keywordColor: tokenColor(".token.keyword"),
      stringColor: tokenColor(".token.string"),
    };
  });
  assert.ok(pythonHighlighting.keyword > 0 && pythonHighlighting.functionName > 0 && pythonHighlighting.string > 0 && pythonHighlighting.builtin > 0);
  assert.notEqual(pythonHighlighting.keywordColor, pythonHighlighting.baseColor);
  assert.notEqual(pythonHighlighting.stringColor, pythonHighlighting.keywordColor);

  // Compass behavior remains source-driven after insertions.
  await go("chapter-google-adk");
  assert.equal(await page.$$eval(".navigation-compass", (nodes) => nodes.length), 1);
  assert.equal(await page.$eval(".compass-label", (node) => node.textContent.trim()), "Enter section");
  assert.equal(await page.$eval('[data-direction="up"]', (node) => node.disabled), true);
  assert.equal(await page.$eval('[data-direction="down"]', (node) => node.disabled), false);
  assert.equal(await page.$eval('[data-direction="down"]', (node) => node.hasAttribute("data-emphasized")), true);
  await page.click('[data-direction="down"]');
  await waitForSource("IMG_0311");
  assert.equal(await page.$eval(".compass-label", (node) => node.textContent.trim()), "Slides");
  assert.equal(await page.evaluate(() => document.activeElement?.dataset.direction), "down");
  await page.click('[data-direction="up"]');
  await waitForSource("chapter-google-adk");
  await page.click('[data-direction="right"]');
  await waitForSource("chapter-build-finish");

  const capturePage = await browser.newPage();
  await capturePage.setViewport({ width: 1600, height: 900, deviceScaleFactor: 1 });
  await capturePage.goto(urlFor("chapter-google-adk", "?capture=1"), { waitUntil: "networkidle0" });
  assert.equal(await capturePage.$eval(".navigation-compass", (node) => getComputedStyle(node).display), "none");
  await capturePage.close();

  await page.evaluate(() => [...document.querySelectorAll("button")].find((node) => node.textContent.trim() === "Overview").click());
  assert.equal(await page.$eval(".overview", (node) => node.getAttribute("role")), "dialog");
  assert.equal(await page.$$eval(".overview li", (nodes) => nodes.length), total);
  await page.evaluate(() => [...document.querySelectorAll(".overview button")].find((node) => node.textContent.includes("The context window")).click());
  assert.equal(await page.$eval(".slide.active", (node) => node.dataset.source), "IMG_0300");

  await go("IMG_0322");
  assert.equal(await page.$eval(".counter", (node) => node.textContent.trim()), `${total} / ${total}`);

  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await go("chapter-google-adk");
  const mobile = await page.evaluate(() => {
    const controls = document.querySelector(".controls").getBoundingClientRect();
    const compassNode = document.querySelector(".navigation-compass");
    const compass = compassNode.getBoundingClientRect();
    const compassButtonsInside = [...compassNode.querySelectorAll("button")].every((button) => {
      const rect = button.getBoundingClientRect();
      return rect.left >= compass.left && rect.right <= compass.right && rect.top >= compass.top && rect.bottom <= compass.bottom;
    });
    return {
      viewport: window.innerWidth,
      bodyWidth: document.body.scrollWidth,
      controlsLeft: controls.left,
      controlsRight: controls.right,
      controlsTop: controls.top,
      controlsBottom: controls.bottom,
      compassLeft: compass.left,
      compassRight: compass.right,
      compassTop: compass.top,
      compassBottom: compass.bottom,
      compassButtonsInside,
    };
  });
  assert.ok(mobile.bodyWidth <= mobile.viewport);
  assert.ok(mobile.controlsLeft >= 0 && mobile.controlsRight <= mobile.viewport && mobile.controlsBottom <= 844);
  assert.ok(mobile.compassLeft >= 0 && mobile.compassRight <= mobile.viewport);
  assert.ok(mobile.compassTop >= 0 && mobile.compassBottom <= 844);
  assert.equal(mobile.compassButtonsInside, true);
  assert.ok(mobile.compassBottom + 2 <= mobile.controlsTop);
  assert.deepEqual(browserErrors, []);

  console.log(`Browser verification passed: ${total} slides, six chapters, accessible annotation visuals, two-axis navigation, mobile bounds, 0 console errors`);
} finally {
  await browser.close();
}
