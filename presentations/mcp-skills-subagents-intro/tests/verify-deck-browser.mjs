import assert from "node:assert/strict";
import { access } from "node:fs/promises";
import process from "node:process";
import puppeteer from "puppeteer-core";
import { expectedSlides } from "./deck-fixture.mjs";

const artifactFlag = process.argv.indexOf("--artifact");
const artifact = artifactFlag === -1 ? undefined : process.argv[artifactFlag + 1];
assert.ok(artifact, "Pass --artifact <path-or-file-url> to verify the standalone deck");

const artifactUrl = artifact.startsWith("file:") ? new URL(artifact) : new URL(artifact, `file://${process.cwd()}/`);
await access(artifactUrl);

async function activeSlide(page) {
  return page.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide) => ({
    id: slide.id,
    ariaLabel: slide.getAttribute("aria-label"),
    title: slide.querySelector("h1")?.textContent?.trim(),
    message: slide.querySelector(".slide-message")?.textContent?.trim(),
    takeaway: slide.querySelector(".takeaway")?.textContent?.replace(/^Remember:\s*/, "").trim(),
    chips: [...slide.querySelectorAll(".concept-chips li")].map((chip) => chip.textContent.trim()),
    visual: slide.getAttribute("data-slide-visual"),
    images: [...slide.querySelectorAll("img")].map((image) => ({ src: image.src, alt: image.getAttribute("alt") })),
  }));
}

async function expectSlide(page, index) {
  const expected = expectedSlides[index];
  const expectedLabel = `Slide ${index + 1} of ${expectedSlides.length}`;
  await page.waitForFunction(
    (label) => document.querySelector('section[aria-roledescription="slide"]:not([hidden])')?.getAttribute("aria-label") === label,
    {},
    expectedLabel,
  );
  const actual = await activeSlide(page);

  assert.equal(actual.id, expected.id);
  assert.equal(actual.ariaLabel, expectedLabel);
  assert.equal(actual.title, expected.title);
  assert.equal(actual.message, expected.message);
  assert.equal(actual.takeaway, expected.takeaway);
  assert.deepEqual(actual.chips, expected.chips);
  assert.equal(actual.visual, expected.visual);
  assert.ok(actual.images.every(({ src, alt }) => src.startsWith("data:image/png;base64,") && alt?.trim()), `slide ${index + 1} images need embedded data and useful alt text`);

  const visibleSlides = await page.$$eval('section[aria-roledescription="slide"]', (slides) => slides.filter((slide) => {
    const style = getComputedStyle(slide);
    const bounds = slide.getBoundingClientRect();
    return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0" && bounds.width > 0 && bounds.height > 0;
  }).map((slide) => slide.id));
  assert.deepEqual(visibleSlides, [expected.id]);

  assert.deepEqual(await page.$eval('progress[aria-label="Slide progress"]', (progress) => ({
    value: Number(progress.value),
    max: Number(progress.max),
  })), { value: index + 1, max: expectedSlides.length });
  assert.equal(await page.$eval('output[aria-live="polite"]', (output) => output.textContent.trim()), expectedLabel);
}

async function assertViewportLayout(page, label) {
  const result = await page.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide) => {
    const controls = document.querySelector(".deck-controls").getBoundingClientRect();
    const slideBounds = slide.getBoundingClientRect();
    const copy = slide.querySelector("[data-slide-copy]").getBoundingClientRect();
    const visual = slide.querySelector(".slide-visual").getBoundingClientRect();
    const overlap = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
    const withinHorizontalViewport = (bounds) => bounds.left >= -1 && bounds.right <= innerWidth + 1;
    return {
      slideWithinViewport: slideBounds.left >= -1 && slideBounds.right <= innerWidth + 1,
      copyWithinViewport: withinHorizontalViewport(copy),
      visualWithinViewport: withinHorizontalViewport(visual),
      controlsOverlapCopy: overlap(controls, copy),
      controlsOverlapVisual: overlap(controls, visual),
      visualHeight: visual.height,
    };
  });
  assert.equal(result.slideWithinViewport, true, `${label}: slide must fit horizontally`);
  assert.equal(result.copyWithinViewport, true, `${label}: copy must fit horizontally`);
  assert.equal(result.visualWithinViewport, true, `${label}: visual must fit horizontally`);
  assert.equal(result.controlsOverlapCopy, false, `${label}: controls cannot overlap copy`);
  assert.equal(result.controlsOverlapVisual, false, `${label}: controls cannot overlap visual`);
  assert.ok(result.visualHeight >= 1, `${label}: visual needs visible height`);
}

async function assertReadableNodeLabels(page, label) {
  const lineCounts = await page.$$eval('section[aria-roledescription="slide"]:not([hidden]) .node-card strong', (labels) => labels.map((node) => {
    const range = document.createRange();
    range.selectNodeContents(node);
    return new Set([...range.getClientRects()].map((rect) => Math.round(rect.top))).size;
  }));
  assert.ok(lineCounts.every((count) => count <= 2), `${label}: node labels must use at most two lines; got ${lineCounts.join(", ")}`);
}

async function dispatchSwipe(page, startX, endX) {
  await page.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide, points) => {
    const [from, to] = points;
    slide.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, clientX: from, clientY: 300, pointerId: 1, pointerType: "touch" }));
    slide.dispatchEvent(new PointerEvent("pointerup", { bubbles: true, clientX: to, clientY: 300, pointerId: 1, pointerType: "touch" }));
  }, [startX, endX]);
}

let browser;
const terminateBrowser = () => {
  void browser?.close();
  setTimeout(() => process.exit(1), 250);
};
process.once("SIGINT", terminateBrowser);
process.once("SIGTERM", terminateBrowser);

try {
  browser = await puppeteer.launch({
    executablePath: process.env.CHROME_BIN ?? "/usr/bin/google-chrome",
    headless: true,
    args: ["--no-sandbox", "--disable-gpu"],
  });

  const page = await browser.newPage();
  const observedRequests = [];
  page.on("request", (request) => {
    if (!request.url().startsWith("data:")) observedRequests.push(request.url());
  });
  await page.setViewport({ width: 1600, height: 900, hasTouch: true, isMobile: false });
  await page.goto(artifactUrl.href, { waitUntil: "networkidle0" });
  await page.waitForSelector('main[aria-label="MCP, Skills, and Subagents intro deck"]');

  await page.evaluate(() => { window.location.hash = "#bogus"; });
  await page.waitForFunction(() => window.location.hash === "#1");
  await expectSlide(page, 0);
  await assertViewportLayout(page, "desktop slide 1");

  for (let index = 0; index < expectedSlides.length; index += 1) {
    await expectSlide(page, index);
    await assertViewportLayout(page, `desktop slide ${index + 1}`);
    if (["mcp-published", "tool-focus", "mcp-code"].includes(expectedSlides[index].visual)) {
      await assertReadableNodeLabels(page, `desktop slide ${index + 1}`);
    }
    if (index < expectedSlides.length - 1) await page.keyboard.press("ArrowRight");
  }
  await page.keyboard.press("ArrowRight");
  await expectSlide(page, expectedSlides.length - 1);
  await page.keyboard.press("Home");
  await expectSlide(page, 0);
  await page.keyboard.press("ArrowLeft");
  await expectSlide(page, 0);

  await dispatchSwipe(page, 1200, 300);
  await expectSlide(page, 1);
  await dispatchSwipe(page, 300, 1200);
  await expectSlide(page, 0);
  await page.click('[data-deck-tap-zone="next"]');
  await expectSlide(page, 1);
  await page.click('[data-deck-tap-zone="previous"]');
  await expectSlide(page, 0);

  const overviewControl = await page.$('[data-deck-action="overview"]');
  await overviewControl.focus();
  await page.keyboard.press("Space");
  await page.waitForSelector("[data-deck-overview]");
  assert.equal(await page.$eval(".deck-stage", (stage) => stage.hasAttribute("inert") && stage.getAttribute("aria-hidden") === "true"), true);
  assert.equal(await page.$$eval('[data-deck-overview] button[data-slide-index]', (entries) => entries.length), expectedSlides.length);
  await page.keyboard.down("Shift");
  await page.keyboard.press("Tab");
  await page.keyboard.up("Shift");
  assert.equal(await page.evaluate(() => document.activeElement?.getAttribute("data-slide-index")), String(expectedSlides.length - 1));
  await page.keyboard.press("Tab");
  assert.equal(await page.evaluate(() => document.activeElement?.getAttribute("data-slide-index")), "0");
  await page.keyboard.press("Escape");
  await page.waitForSelector("[data-deck-overview]", { hidden: true });
  assert.equal(await page.evaluate(() => document.activeElement?.getAttribute("data-deck-action")), "overview");

  const directPage = await browser.newPage();
  const directUrl = new URL(artifactUrl);
  directUrl.hash = `#${expectedSlides.length}`;
  await directPage.goto(directUrl.href, { waitUntil: "networkidle0" });
  await expectSlide(directPage, expectedSlides.length - 1);
  await directPage.close();

  const capturePage = await browser.newPage();
  const captureUrl = new URL(artifactUrl);
  captureUrl.search = "?capture=1";
  captureUrl.hash = "#5";
  await capturePage.goto(captureUrl.href, { waitUntil: "networkidle0" });
  await expectSlide(capturePage, 4);
  assert.equal(await capturePage.$eval(".deck", (deck) => deck.getAttribute("data-capture-mode")), "true");
  assert.equal(await capturePage.$eval(".deck-controls", (controls) => getComputedStyle(controls).display), "none");
  await capturePage.close();

  const mobilePage = await browser.newPage();
  await mobilePage.setViewport({ width: 390, height: 844, hasTouch: true, isMobile: true });
  for (const slideNumber of [1, 3, 4, 5, 7, 8, 9, 12, 13]) {
    const mobileUrl = new URL(artifactUrl);
    mobileUrl.hash = `#${slideNumber}`;
    await mobilePage.goto(mobileUrl.href, { waitUntil: "networkidle0" });
    await expectSlide(mobilePage, slideNumber - 1);
    await assertViewportLayout(mobilePage, `mobile slide ${slideNumber}`);
  }
  const codeUrl = new URL(artifactUrl);
  codeUrl.hash = "#8";
  await mobilePage.goto(codeUrl.href, { waitUntil: "networkidle0" });
  assert.equal(await mobilePage.$eval(".mcp-code-sample", (sample) => sample.textContent.includes("await call_tool")), true);
  await mobilePage.close();

  const shortPage = await browser.newPage();
  await shortPage.setViewport({ width: 320, height: 568, hasTouch: true, isMobile: true });
  await shortPage.goto(artifactUrl.href, { waitUntil: "networkidle0" });
  await shortPage.click('[data-deck-action="overview"]');
  await shortPage.waitForSelector("[data-deck-overview]");
  const overviewGeometry = await shortPage.$eval(".overview-card", (card) => {
    const bounds = card.getBoundingClientRect();
    const style = getComputedStyle(card);
    return { top: bounds.top, bottom: bounds.bottom, viewportHeight: innerHeight, scrollHeight: card.scrollHeight, clientHeight: card.clientHeight, overflowY: style.overflowY };
  });
  assert.ok(overviewGeometry.top >= 0 && overviewGeometry.bottom <= overviewGeometry.viewportHeight);
  assert.ok(overviewGeometry.scrollHeight > overviewGeometry.clientHeight);
  assert.match(overviewGeometry.overflowY, /auto|scroll/);
  const finalIndex = expectedSlides.length - 1;
  const finalEntry = await shortPage.$(`[data-deck-overview] button[data-slide-index="${finalIndex}"]`);
  await finalEntry.evaluate((entry) => { entry.scrollIntoView({ block: "nearest" }); entry.focus(); });
  assert.equal(await shortPage.evaluate(() => document.activeElement?.getAttribute("data-slide-index")), String(finalIndex));
  await shortPage.close();

  await page.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: "reduce" }]);
  await page.waitForFunction(() => document.querySelector("[data-deck-motion]")?.getAttribute("data-deck-motion") === "reduced");
  assert.equal(await page.$$eval("*", (elements) => elements.some((element) => {
    const style = getComputedStyle(element);
    return style.transitionDuration.split(",").some((value) => Number.parseFloat(value) > 0)
      || style.animationDuration.split(",").some((value) => Number.parseFloat(value) > 0);
  })), false, "reduced motion must remove non-zero transition and animation durations");

  const runtimeRequests = observedRequests.filter((url) => !url.startsWith("file:"));
  assert.deepEqual(runtimeRequests, [], `standalone deck made external requests: ${runtimeRequests.join(", ")}`);

  console.log(`Browser deck verification passed: ${expectedSlides.length} slides, desktop/mobile layouts, controls, overview, reduced motion, and offline assets.`);
} finally {
  await browser?.close();
}
