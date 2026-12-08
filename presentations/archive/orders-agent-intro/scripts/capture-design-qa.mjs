#!/usr/bin/env node
/**
 * Capture and machine-check the self-contained Animal Orders deck.
 *
 * Usage:
 *   node scripts/capture-design-qa.mjs --artifact orders-agent-intro.html --out artifacts
 *
 * Each navigation deliberately uses `?capture=1#N`: query parameters precede
 * the hash so standalone file URLs retain a deterministic capture marker.
 */
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import process from "node:process";
import { fileURLToPath, pathToFileURL } from "node:url";
import puppeteer from "puppeteer-core";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);

function option(name) {
  const index = args.indexOf(name);
  return index === -1 ? undefined : args[index + 1];
}

const artifactArg = option("--artifact");
const outArg = option("--out");
if (!artifactArg || !outArg) {
  throw new Error("Usage: capture-design-qa.mjs --artifact <path-or-file-url> --out <output-directory>");
}

const artifactUrl = artifactArg.startsWith("file:")
  ? new URL(artifactArg)
  : pathToFileURL(path.resolve(root, artifactArg));
const outDir = path.resolve(root, outArg);
const evidencePath = path.join(outDir, "qa-evidence.json");
const viewports = [
  { name: "desktop", width: 1600, height: 900 },
  { name: "tablet", width: 1024, height: 768 },
  { name: "mobile", width: 390, height: 844 },
];
const evidence = {
  artifact: artifactUrl.href,
  chrome: "/usr/bin/google-chrome",
  generatedAt: new Date().toISOString(),
  viewports,
  captures: [],
  checks: [],
  failures: [],
  status: "running",
};

const targetUrl = (slideNumber, capture = true) => {
  const url = new URL(artifactUrl);
  url.search = capture ? "?capture=1" : "?capture=0";
  url.hash = `#${slideNumber}`;
  return url.href;
};

function addFailure(check, detail, severity = "P1") {
  const failure = { check, detail, severity };
  evidence.failures.push(failure);
  return failure;
}

async function saveEvidence() {
  evidence.status = evidence.failures.length ? "failed" : "passed";
  await mkdir(outDir, { recursive: true });
  await writeFile(evidencePath, `${JSON.stringify(evidence, null, 2)}\n`);
}

async function inspectSlide(page, viewport, slideNumber) {
  const consoleErrors = [];
  const pageErrors = [];
  const onConsole = (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  };
  const onPageError = (error) => pageErrors.push(error.message);
  page.on("console", onConsole);
  page.on("pageerror", onPageError);
  try {
    await page.setViewport({ width: viewport.width, height: viewport.height, deviceScaleFactor: 1 });
    await page.goto(targetUrl(slideNumber), { waitUntil: "networkidle0" });
    await page.waitForSelector('main.deck[aria-label="Animal orders story deck"]');
    await page.waitForFunction(
      () => [...document.querySelectorAll('img[data-slide-image]')].every((image) => image.naturalWidth > 0 && image.naturalHeight > 0),
      { timeout: 10_000 },
    );
    const result = await page.evaluate((expectedSlide) => {
      const allSlides = [...document.querySelectorAll('section[aria-roledescription="slide"]')];
      const rendered = allSlides.filter((slide) => {
        const style = getComputedStyle(slide);
        const rect = slide.getBoundingClientRect();
        return style.display !== "none" && style.visibility !== "hidden" && rect.width > 0 && rect.height > 0;
      });
      const active = allSlides.find((slide) => !slide.hidden);
      const root = document.documentElement;
      const copyPanel = active?.querySelector(".copy-panel")?.getBoundingClientRect();
      const controls = document.querySelector(".deck-controls")?.getBoundingClientRect();
      const inViewport = (rect) => Boolean(rect)
        && rect.left >= -1 && rect.right <= innerWidth + 1 && rect.top >= -1 && rect.bottom <= innerHeight + 1;
      return {
        slideCount: allSlides.length,
        activeLabel: active?.getAttribute("aria-label") ?? null,
        expectedLabel: `Slide ${expectedSlide} of 8`,
        renderedSlideCount: rendered.length,
        renderedSlideIds: rendered.map((slide) => slide.id),
        bodyOverflow: {
          width: Math.max(document.body.scrollWidth, root.scrollWidth),
          height: Math.max(document.body.scrollHeight, root.scrollHeight),
          viewportWidth: innerWidth,
          viewportHeight: innerHeight,
        },
        geometry: {
          activeInViewport: inViewport(active?.getBoundingClientRect()),
          copyPanelInViewport: inViewport(copyPanel),
          controlsInViewport: inViewport(controls),
        },
        imagesLoaded: allSlides.every((slide) => {
          const image = slide.querySelector("img[data-slide-image]");
          return image && image.naturalWidth > 0 && image.naturalHeight > 0;
        }),
      };
    }, slideNumber);
    return { ...result, consoleErrors, pageErrors };
  } finally {
    page.off("console", onConsole);
    page.off("pageerror", onPageError);
  }
}

function recordChecks(viewport, slideNumber, result) {
  const prefix = `${viewport.name}/slide-${String(slideNumber).padStart(2, "0")}`;
  const checks = [
    ["required-selectors", result.slideCount === 8, `expected 8 slide sections, got ${result.slideCount}`],
    ["hash-navigation", result.activeLabel === result.expectedLabel, `expected ${result.expectedLabel}, got ${result.activeLabel}`],
    ["one-visible-slide", result.renderedSlideCount === 1, `expected one rendered slide, got ${result.renderedSlideCount}: ${result.renderedSlideIds.join(", ")}`],
    ["geometry", Object.values(result.geometry).every(Boolean), JSON.stringify(result.geometry)],
    ["overflow", result.bodyOverflow.width <= result.bodyOverflow.viewportWidth + 1 && result.bodyOverflow.height <= result.bodyOverflow.viewportHeight + 1, JSON.stringify(result.bodyOverflow)],
    ["images-loaded", result.imagesLoaded, "each semantic slide image must have decoded natural dimensions"],
    ["console-errors", result.consoleErrors.length === 0 && result.pageErrors.length === 0, JSON.stringify({ consoleErrors: result.consoleErrors, pageErrors: result.pageErrors })],
  ];
  for (const [name, passed, detail] of checks) {
    evidence.checks.push({ viewport: viewport.name, slide: slideNumber, check: name, passed, detail });
    if (!passed) addFailure(`${prefix}/${name}`, detail, name === "one-visible-slide" ? "P0" : "P1");
  }
}

async function verifyOverview(page) {
  await page.setViewport({ width: 1600, height: 900, deviceScaleFactor: 1 });
  await page.goto(targetUrl(1, false), { waitUntil: "networkidle0" });
  const overview = await page.$('button[aria-label="Open overview"]');
  if (!overview) throw new Error("Missing Open overview control");
  await overview.focus();
  await overview.click();
  await page.waitForSelector("[data-deck-overview]");
  await page.screenshot({ path: path.join(outDir, "overview.png") });
  evidence.captures.push("overview.png");
  await page.keyboard.press("Escape");
  await page.waitForSelector("[data-deck-overview]", { hidden: true });
  const restored = await page.evaluate(() => document.activeElement?.getAttribute("aria-label") === "Open overview");
  evidence.checks.push({ viewport: "desktop", slide: 1, check: "overview-escape-focus-restoration", passed: restored, detail: "Escape must restore focus to Open overview" });
  if (!restored) addFailure("desktop/overview-escape-focus-restoration", "Escape did not restore focus to the triggering Open overview button", "P2");
}

async function verifyMobileControls(page) {
  const viewport = { width: 390, height: 844 };
  for (const slideNumber of [4, 7]) {
    await page.setViewport({ ...viewport, deviceScaleFactor: 1 });
    await page.goto(targetUrl(slideNumber, false), { waitUntil: "networkidle0" });
    await page.waitForFunction(
      (expected) => document.querySelector('section[aria-roledescription="slide"]:not([hidden])')?.getAttribute("data-slide-index") === String(expected),
      {},
      slideNumber,
    );
    const result = await page.evaluate(() => {
      const active = document.querySelector('section[aria-roledescription="slide"]:not([hidden])');
      const copy = active?.querySelector("[data-slide-copy]")?.getBoundingClientRect();
      const chips = active?.querySelector(".tool-chips")?.getBoundingClientRect();
      const controls = document.querySelector(".deck-controls")?.getBoundingClientRect();
      const intersects = (a, b) => Boolean(a && b)
        && a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
      const inViewport = (rect) => Boolean(rect)
        && rect.width > 0 && rect.height > 0
        && rect.left >= -1 && rect.right <= innerWidth + 1
        && rect.top >= -1 && rect.bottom <= innerHeight + 1;
      return {
        copyInViewport: inViewport(copy),
        chipsInViewport: inViewport(chips),
        controlsInViewport: inViewport(controls),
        controlsIntersectCopy: intersects(controls, copy),
        controlsIntersectChips: intersects(controls, chips),
        copyBottom: copy?.bottom ?? null,
        chipsBottom: chips?.bottom ?? null,
        controlsTop: controls?.top ?? null,
      };
    });
    const passed = result.copyInViewport
      && result.chipsInViewport
      && result.controlsInViewport
      && !result.controlsIntersectCopy
      && !result.controlsIntersectChips;
    const detail = JSON.stringify(result);
    evidence.checks.push({ viewport: "mobile-normal", slide: slideNumber, check: "controls-clear-copy-and-chips", passed, detail });
    if (!passed) addFailure(`mobile-normal/slide-${String(slideNumber).padStart(2, "0")}/controls-clear-copy-and-chips`, detail, "P2");

    const filename = path.join("states", `mobile-normal-slide-${String(slideNumber).padStart(2, "0")}.png`);
    const target = path.join(outDir, filename);
    await mkdir(path.dirname(target), { recursive: true });
    await page.screenshot({ path: target });
    evidence.captures.push(filename);
  }
}

async function verifyShortOverview(page) {
  await page.setViewport({ width: 320, height: 568, deviceScaleFactor: 1 });
  await page.goto(targetUrl(1, false), { waitUntil: "networkidle0" });
  const overview = await page.$('button[aria-label="Open overview"]');
  if (!overview) throw new Error("Missing Open overview control at 320x568");
  await overview.click();
  await page.waitForSelector("[data-deck-overview]");

  const topCapture = path.join(outDir, "states", "overview-320x568-top.png");
  await mkdir(path.dirname(topCapture), { recursive: true });
  await page.screenshot({ path: topCapture });
  evidence.captures.push("states/overview-320x568-top.png");

  const initial = await page.evaluate(() => {
    const card = document.querySelector(".overview-card");
    const entries = [...document.querySelectorAll("[data-deck-overview] button[data-slide-index]")];
    const first = entries[0]?.getBoundingClientRect();
    const cardRect = card?.getBoundingClientRect();
    return {
      entryCount: entries.length,
      scrollHeight: card?.scrollHeight ?? 0,
      clientHeight: card?.clientHeight ?? 0,
      firstReachable: Boolean(first && cardRect && first.top >= cardRect.top - 1 && first.bottom <= cardRect.bottom + 1),
      horizontalOverflow: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) > innerWidth + 1,
    };
  });
  await page.$eval('[data-deck-overview] button[data-slide-index="7"]', (last) => last.scrollIntoView({ block: "nearest" }));
  const scrolled = await page.evaluate(() => {
    const card = document.querySelector(".overview-card");
    const last = document.querySelector('[data-deck-overview] button[data-slide-index="7"]');
    const cardRect = card?.getBoundingClientRect();
    const lastRect = last?.getBoundingClientRect();
    return {
      scrollTop: card?.scrollTop ?? 0,
      lastReachable: Boolean(lastRect && cardRect && lastRect.top >= cardRect.top - 1 && lastRect.bottom <= cardRect.bottom + 1),
    };
  });
  const bottomCapture = path.join(outDir, "states", "overview-320x568-bottom.png");
  await page.screenshot({ path: bottomCapture });
  evidence.captures.push("states/overview-320x568-bottom.png");

  const result = { ...initial, ...scrolled };
  const passed = result.entryCount === 8
    && result.scrollHeight > result.clientHeight
    && result.firstReachable
    && result.scrollTop > 0
    && result.lastReachable
    && !result.horizontalOverflow;
  const detail = JSON.stringify(result);
  evidence.checks.push({ viewport: "short-mobile", slide: null, check: "overview-scrollable-and-reachable", passed, detail });
  if (!passed) addFailure("short-mobile/overview-scrollable-and-reachable", detail, "P2");
}

async function verifyReducedMotion(page) {
  await page.setViewport({ width: 1600, height: 900, deviceScaleFactor: 1 });
  await page.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: "reduce" }]);
  await page.goto(targetUrl(7), { waitUntil: "networkidle0" });
  const motion = await page.evaluate(() => {
    const values = [...document.querySelectorAll("*")].flatMap((element) => {
      const style = getComputedStyle(element);
      return [style.animationDuration, style.animationDelay, style.transitionDuration, style.transitionDelay];
    });
    return values.every((value) => value.split(",").every((part) => Number.parseFloat(part) === 0));
  });
  evidence.checks.push({ viewport: "desktop", slide: 7, check: "reduced-motion-zero", passed: motion, detail: "all computed animation and transition times must be zero" });
  if (!motion) addFailure("desktop/slide-07/reduced-motion-zero", "Reduced-motion computed timing contains a non-zero duration or delay", "P2");
  await page.screenshot({ path: path.join(outDir, "slides", "desktop", "slide-07-reduced-motion.png") });
  evidence.captures.push("slides/desktop/slide-07-reduced-motion.png");
  await page.emulateMediaFeatures([]);
}

async function capturePdf(page) {
  await page.setViewport({ width: 1600, height: 900, deviceScaleFactor: 1 });
  await page.goto(targetUrl(1), { waitUntil: "networkidle0" });
  await page.emulateMediaType("print");
  const printArt = await page.$$eval("img.slide-art[data-slide-image]", (images) => images.map((image) => {
    const style = getComputedStyle(image);
    const bounds = image.getBoundingClientRect();
    return {
      objectFit: style.objectFit,
      naturalWidth: image.naturalWidth,
      naturalHeight: image.naturalHeight,
      frameWidth: bounds.width,
      frameHeight: bounds.height,
    };
  }));
  for (const [index, art] of printArt.entries()) {
    const passed = art.objectFit === "contain"
      && art.naturalWidth > 0
      && art.naturalHeight > 0
      && art.frameWidth > 0
      && art.frameHeight > 0;
    const detail = JSON.stringify(art);
    evidence.checks.push({ viewport: "print", slide: index + 1, check: "source-art-contained", passed, detail });
    if (!passed) addFailure(`print/slide-${String(index + 1).padStart(2, "0")}/source-art-contained`, detail, "P1");
  }
  const pdf = await page.pdf({ format: "letter", landscape: true, printBackground: true, preferCSSPageSize: true });
  const pageCount = (Buffer.from(pdf).toString("latin1").match(/\/Type\s*\/Page\b/g) ?? []).length;
  const pdfPath = path.join(outDir, "orders-agent-intro-landscape.pdf");
  await writeFile(pdfPath, pdf);
  evidence.captures.push("orders-agent-intro-landscape.pdf");
  evidence.checks.push({ viewport: "print", slide: null, check: "landscape-pdf-eight-pages", passed: pageCount === 8, detail: `expected 8 pages, got ${pageCount}` });
  if (pageCount !== 8) addFailure("print/landscape-pdf-eight-pages", `expected exactly 8 pages, got ${pageCount}`, "P1");
  await page.emulateMediaType("screen");
}

let browser;
try {
  await mkdir(outDir, { recursive: true });
  browser = await puppeteer.launch({ executablePath: "/usr/bin/google-chrome", headless: true, args: ["--no-sandbox", "--disable-gpu"] });
  const page = await browser.newPage();

  // Preflight capture proves the first requested file URL and exposes the
  // one-visible-slide invariant before any full capture can be trusted.
  const first = await inspectSlide(page, viewports[0], 1);
  recordChecks(viewports[0], 1, first);
  const firstCapture = path.join(outDir, "slides", "desktop", "slide-01.png");
  await mkdir(path.dirname(firstCapture), { recursive: true });
  await page.screenshot({ path: firstCapture });
  evidence.captures.push("slides/desktop/slide-01.png");

  // Check a non-initial hash before proceeding; #1 alone cannot demonstrate
  // that the artifact accepts slide-addressable captures.
  const second = await inspectSlide(page, viewports[0], 2);
  recordChecks(viewports[0], 2, second);

  if (evidence.failures.length) {
    await saveEvidence();
    console.error(`QA stopped after objective preflight failures. Evidence: ${evidencePath}`);
    process.exitCode = 1;
  } else {
    for (const viewport of viewports) {
      for (let slideNumber = 1; slideNumber <= 8; slideNumber += 1) {
        const result = await inspectSlide(page, viewport, slideNumber);
        recordChecks(viewport, slideNumber, result);
        const shouldCapture = viewport.name === "desktop" || (slideNumber === 4 || slideNumber === 7);
        if (shouldCapture) {
          const filename = path.join("slides", viewport.name, `slide-${String(slideNumber).padStart(2, "0")}.png`);
          const target = path.join(outDir, filename);
          await mkdir(path.dirname(target), { recursive: true });
          await page.screenshot({ path: target });
          evidence.captures.push(filename);
        }
      }
    }
    if (!evidence.failures.length) {
      await verifyMobileControls(page);
      if (!evidence.failures.length) await verifyShortOverview(page);
      if (!evidence.failures.length) await verifyOverview(page);
      if (!evidence.failures.length) await verifyReducedMotion(page);
      if (!evidence.failures.length) await capturePdf(page);
    }
    await saveEvidence();
    if (evidence.failures.length) process.exitCode = 1;
  }
} catch (error) {
  addFailure("capture-runtime", error.stack ?? error.message, "P0");
  await saveEvidence();
  console.error(`QA capture failed. Evidence: ${evidencePath}`);
  console.error(error);
  process.exitCode = 1;
} finally {
  await browser?.close();
}
