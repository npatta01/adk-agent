import assert from "node:assert/strict";
import { access, readFile } from "node:fs/promises";
import process from "node:process";
import puppeteer from "puppeteer-core";
import { expectedSlides } from "./deck-fixture.mjs";

const artifactFlag = process.argv.indexOf("--artifact");
const artifact = artifactFlag === -1 ? undefined : process.argv[artifactFlag + 1];

assert.ok(artifact, "Pass --artifact <path-or-file-url> to verify the standalone deck");
const artifactUrl = artifact.startsWith("file:") ? new URL(artifact) : new URL(artifact, `file://${process.cwd()}/`);
await access(artifactUrl);
const expectedImageDataUrls = await Promise.all(
  Array.from({ length: expectedSlides.length }, async (_, index) => {
    const sourceUrl = new URL(`../public/images/slide-${String(index + 1).padStart(2, "0")}.png`, import.meta.url);
    return `data:image/png;base64,${(await readFile(sourceUrl)).toString("base64")}`;
  }),
);

async function activeSlide(page) {
  return page.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide) => {
    const image = slide.querySelector("img");
    return {
      ariaLabel: slide.getAttribute("aria-label"),
      title: slide.querySelector("h1")?.textContent?.trim(),
      message: slide.querySelector("p")?.textContent?.trim(),
      chips: [...slide.querySelectorAll("ul li")].map((chip) => chip.textContent.trim()),
      imageSource: image?.src,
      alt: image?.getAttribute("alt"),
    };
  });
}

async function expectOnlyActiveScreenSlide(page, index) {
  const visibility = await page.$$eval('section[aria-roledescription="slide"]', (slides) => slides.map((slide) => {
    const style = getComputedStyle(slide);
    const bounds = slide.getBoundingClientRect();
    return {
      id: slide.id,
      display: style.display,
      visibility: style.visibility,
      opacity: style.opacity,
      width: bounds.width,
      height: bounds.height,
    };
  }));
  const visible = visibility.filter((slide) => slide.display !== "none"
    && slide.visibility !== "hidden"
    && slide.opacity !== "0"
    && slide.width > 0
    && slide.height > 0);
  assert.deepEqual(visible.map((slide) => slide.id), [expectedSlides[index].id], "screen rendering must expose only the active slide");
}

async function expectSlide(page, index) {
  const expected = expectedSlides[index];
  const expectedLabel = `Slide ${index + 1} of 8`;
  await page.waitForFunction(
    (label) => document.querySelector('section[aria-roledescription="slide"]:not([hidden])')?.getAttribute("aria-label") === label,
    {},
    expectedLabel,
  );
  const actual = await activeSlide(page);
  assert.equal(actual.ariaLabel, expectedLabel);
  assert.equal(actual.title, expected.title);
  assert.equal(actual.message, expected.message);
  assert.deepEqual(actual.chips, expected.chips);
  assert.equal(actual.alt, expected.alt);
  assert.equal(
    await page.$$eval('section[aria-roledescription="slide"]:not([hidden]) img[data-slide-image]', (images) => images.length),
    1,
    "the active slide must expose exactly one semantic scene image",
  );
  assert.equal(
    await page.$$eval('section[aria-roledescription="slide"]:not([hidden]) canvas[role="img"]', (canvases) => canvases.length),
    0,
    "the active slide must not duplicate image semantics with a canvas",
  );
  await expectOnlyActiveScreenSlide(page, index);
  assert.equal(
    actual.imageSource,
    expectedImageDataUrls[index],
    `slide ${index + 1} must render the exact bytes from its corresponding source PNG`,
  );
  assert.equal(
    await page.$eval('output[aria-live="polite"]', (output) => output.textContent.trim()),
    expectedLabel,
    "slide count announcement must update with the active scene",
  );
  assert.deepEqual(
    await page.$eval('progress[aria-label="Slide progress"]', (progress) => ({
      value: Number(progress.value),
      max: Number(progress.max),
    })),
    { value: index + 1, max: 8 },
    "progress value must track the active slide",
  );
}

async function clickNamedButton(page, matcher) {
  const buttons = await page.$$('button[aria-label], [role="button"][aria-label]');
  for (const button of buttons) {
    const label = await button.evaluate((element) => element.getAttribute("aria-label"));
    if (matcher.test(label ?? "")) {
      await button.click();
      return;
    }
  }
  assert.fail(`Expected a button named ${matcher}`);
}

async function dispatchSwipe(page, startX, endX) {
  await page.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide, coordinates) => {
    const [from, to] = coordinates;
    slide.dispatchEvent(new PointerEvent("pointerdown", {
      bubbles: true,
      clientX: from,
      clientY: 360,
      pointerId: 1,
      pointerType: "touch",
    }));
    slide.dispatchEvent(new PointerEvent("pointerup", {
      bubbles: true,
      clientX: to,
      clientY: 360,
      pointerId: 1,
      pointerType: "touch",
    }));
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
    if (request.url().startsWith("data:")) return;
    observedRequests.push({
      url: request.url(),
      resourceType: request.resourceType(),
      navigation: request.isNavigationRequest(),
    });
  });
  await page.setViewport({ width: 1600, height: 900, hasTouch: true, isMobile: false });
  await page.goto(artifactUrl.href, { waitUntil: "networkidle0" });
  await page.waitForSelector('main[aria-label*="deck" i]');

  assert.equal(await page.$$eval('main[aria-label*="deck" i]', (mains) => mains.length), 1, "deck needs one named main landmark");
  assert.equal(
    await page.$$eval('section[aria-roledescription="slide"]', (slides) => slides.filter((slide) => !slide.hidden).length),
    1,
    "deck exposes one active semantic slide in screen mode",
  );

  assert.equal(await page.$eval('progress[aria-label="Slide progress"]', (progress) => {
    const style = getComputedStyle(progress);
    return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0";
  }), true, "normal mode must render the progress indicator visibly");

  await page.evaluate(() => { window.location.hash = "#bogus"; });
  await page.waitForFunction(() => window.location.hash === "#1");
  await expectSlide(page, 0);

  const overviewControl = await page.$('[data-deck-action="overview"]');
  await overviewControl.focus();
  await page.keyboard.press("Space");
  await page.waitForSelector("[data-deck-overview]");
  await expectSlide(page, 0);
  await page.keyboard.press("Escape");
  await page.waitForSelector('[data-deck-overview]', { hidden: true });
  assert.equal(await page.evaluate(() => document.activeElement?.getAttribute("data-deck-action")), "overview");
  await page.keyboard.press("ArrowRight");
  await expectSlide(page, 1);
  await page.keyboard.press("ArrowLeft");
  await expectSlide(page, 0);
  const nextControl = await page.$('[data-deck-action="next"]');
  await nextControl.focus();
  await page.keyboard.press("Space");
  await expectSlide(page, 1);
  await page.keyboard.press("PageDown");
  await expectSlide(page, 2);
  const previousControl = await page.$('[data-deck-action="previous"]');
  await previousControl.focus();
  await page.keyboard.press("Enter");
  await expectSlide(page, 1);
  await page.keyboard.press("Home");
  await expectSlide(page, 0);

  const captureUrl = new URL(artifactUrl);
  captureUrl.search = "?capture=1";
  captureUrl.hash = "#2";
  const capturePage = await browser.newPage();
  await capturePage.setViewport({ width: 1600, height: 900, hasTouch: true, isMobile: false });
  await capturePage.goto(captureUrl.href, { waitUntil: "networkidle0" });
  await capturePage.waitForFunction(() => document.querySelector('section[aria-roledescription="slide"]:not([hidden])')?.id === "slide-02");
  assert.equal(await capturePage.$eval(".deck", (deck) => deck.getAttribute("data-capture-mode")), "true", "capture query must enable capture mode");
  assert.equal(await capturePage.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide) => slide.getAttribute("data-slide-index")), "2");
  assert.equal(await capturePage.$eval('[data-slide-frame]', (frame) => Boolean(frame)), true);
  assert.equal(await capturePage.$eval('[data-slide-copy]', (copy) => Boolean(copy)), true);
  assert.equal(await capturePage.$eval('.deck-controls', (controls) => getComputedStyle(controls).display), "none", "capture mode must hide controls");
  assert.equal(await capturePage.$eval('.deck-progress', (progress) => getComputedStyle(progress).display), "none", "capture mode must hide visible progress");
  await capturePage.keyboard.press("ArrowRight");
  await capturePage.waitForFunction(() => window.location.hash === "#3");
  await capturePage.close();

  const mobilePage = await browser.newPage();
  await mobilePage.setViewport({ width: 390, height: 844, hasTouch: true, isMobile: true });
  for (const slideNumber of [4, 7]) {
    const mobileUrl = new URL(artifactUrl);
    mobileUrl.hash = `#${slideNumber}`;
    await mobilePage.goto(mobileUrl.href, { waitUntil: "networkidle0" });
    await mobilePage.waitForFunction((expected) => document.querySelector('section[aria-roledescription="slide"]:not([hidden])')?.getAttribute("data-slide-index") === String(expected), {}, slideNumber);
    const intersections = await mobilePage.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide) => {
      const controls = document.querySelector(".deck-controls").getBoundingClientRect();
      const content = [slide.querySelector("h1"), slide.querySelector("p"), slide.querySelector("ul")].filter(Boolean);
      const intersects = (first, second) => first.left < second.right && first.right > second.left && first.top < second.bottom && first.bottom > second.top;
      return content.map((element) => ({ tag: element.tagName, intersects: intersects(controls, element.getBoundingClientRect()) }));
    });
    assert.equal(intersections.some(({ intersects }) => intersects), false, `mobile controls must not overlap slide ${slideNumber} copy or chips: ${JSON.stringify(intersections)}`);
  }
  await mobilePage.close();

  const shortPage = await browser.newPage();
  await shortPage.setViewport({ width: 320, height: 568, hasTouch: true, isMobile: true });
  await shortPage.goto(artifactUrl.href, { waitUntil: "networkidle0" });
  await shortPage.click('[data-deck-action="overview"]');
  await shortPage.waitForSelector("[data-deck-overview]");
  const overviewGeometry = await shortPage.$eval(".overview-card", (card) => {
    const bounds = card.getBoundingClientRect();
    const style = getComputedStyle(card);
    return {
      top: bounds.top,
      bottom: bounds.bottom,
      viewportHeight: innerHeight,
      scrollHeight: card.scrollHeight,
      clientHeight: card.clientHeight,
      overflowY: style.overflowY,
    };
  });
  assert.ok(overviewGeometry.top >= 0 && overviewGeometry.bottom <= overviewGeometry.viewportHeight, `short overview must stay within viewport: ${JSON.stringify(overviewGeometry)}`);
  assert.ok(overviewGeometry.scrollHeight > overviewGeometry.clientHeight, `short overview must provide a scrollable region: ${JSON.stringify(overviewGeometry)}`);
  assert.match(overviewGeometry.overflowY, /auto|scroll/);
  const lastEntry = await shortPage.$('[data-deck-overview] button[data-slide-index="7"]');
  await lastEntry.evaluate((entry) => { entry.scrollIntoView({ block: "nearest" }); entry.focus(); });
  assert.equal(await shortPage.evaluate(() => {
    const entry = document.activeElement;
    const bounds = entry?.getBoundingClientRect();
    return entry?.getAttribute("data-slide-index") === "7" && bounds.top >= 0 && bounds.bottom <= innerHeight;
  }), true, "the final overview entry must be reachable, visible, and focusable at 320×568");
  await shortPage.close();

  await page.keyboard.press("Home");
  await clickNamedButton(page, /next/i);
  await expectSlide(page, 1);
  await clickNamedButton(page, /previous/i);
  await expectSlide(page, 0);
  await clickNamedButton(page, /previous/i);
  await expectSlide(page, 0);
  await page.keyboard.press("End");
  await clickNamedButton(page, /next/i);
  await expectSlide(page, 7);

  await page.keyboard.press("Home");
  for (let index = 0; index < expectedSlides.length; index += 1) {
    await expectSlide(page, index);
    if (index < expectedSlides.length - 1) await page.keyboard.press("ArrowRight");
  }

  await page.keyboard.press("ArrowRight");
  await page.keyboard.press("End");
  await expectSlide(page, 7);
  await page.keyboard.press("ArrowLeft");
  await expectSlide(page, 6);
  await page.keyboard.press("PageDown");
  await expectSlide(page, 7);
  await page.keyboard.press("Home");
  await expectSlide(page, 0);
  await page.keyboard.press("ArrowLeft");
  await page.keyboard.press("PageUp");
  await expectSlide(page, 0);

  await page.click('[data-deck-tap-zone="next"]');
  await expectSlide(page, 1);
  const previousZone = await page.$('[data-deck-tap-zone="previous"]');
  assert.ok(previousZone, "previous tap zone must be visible");
  const previousBounds = await previousZone.boundingBox();
  assert.ok(previousBounds, "previous tap zone must have a tappable bounding box");
  await page.touchscreen.tap(previousBounds.x + previousBounds.width / 2, previousBounds.y + previousBounds.height / 2);
  await expectSlide(page, 0);

  await dispatchSwipe(page, 1200, 300);
  await expectSlide(page, 1);
  await dispatchSwipe(page, 300, 1200);
  await expectSlide(page, 0);

  await clickNamedButton(page, /overview/i);
  await page.waitForSelector('[data-deck-overview]');
  assert.equal(await page.$eval('.deck-stage', (stage) => stage.hasAttribute("inert") && stage.getAttribute("aria-hidden") === "true"), true, "overview must inert and hide background content");
  assert.deepEqual(
    await page.$$eval('[data-deck-overview] button[data-slide-index]', (entries) => entries.map((entry) => ({
      index: Number(entry.getAttribute("data-slide-index")),
      label: entry.getAttribute("aria-label"),
      title: entry.textContent.trim(),
    }))),
    expectedSlides.map((slide, index) => ({
      index,
      label: `Go to slide ${index + 1}: ${slide.title}`,
      title: slide.title,
    })),
    "overview must render exactly eight named slide entries",
  );
  await page.keyboard.down("Shift");
  await page.keyboard.press("Tab");
  await page.keyboard.up("Shift");
  assert.equal(await page.evaluate(() => document.activeElement?.getAttribute("data-slide-index")), "7", "focus must wrap backward within overview entries");
  await page.keyboard.press("Tab");
  assert.equal(await page.evaluate(() => document.activeElement?.getAttribute("data-slide-index")), "0", "focus must wrap forward within overview entries");
  await page.keyboard.press("Escape");
  await page.waitForSelector('[data-deck-overview]', { hidden: true });
  assert.equal(await page.evaluate(() => document.activeElement?.getAttribute("data-deck-action")), "overview", "Escape must restore focus to the overview opener");
  await clickNamedButton(page, /overview/i);
  await page.click('[data-deck-overview] button[data-slide-index="4"]');
  await page.waitForSelector('[data-deck-overview]', { hidden: true });
  await expectSlide(page, 4);

  const motionBearingIds = await page.evaluate(() => {
    const hasNonZeroTime = (value) => value
      .split(",")
      .some((part) => Number.parseFloat(part) !== 0);
    return [...document.querySelectorAll("*")]
      .filter((element) => {
        const style = getComputedStyle(element);
        return style.animationName.split(",").some((name) => name.trim() !== "none")
          || hasNonZeroTime(style.animationDuration)
          || hasNonZeroTime(style.transitionDuration);
      })
      .map((element, index) => {
        const id = `motion-${index}`;
        element.setAttribute("data-verifier-motion-id", id);
        return id;
      });
  });
  assert.ok(motionBearingIds.length > 0, "the normal deck must expose the elements that carry its slide motion");

  await page.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: "reduce" }]);
  await page.waitForFunction(
    () => document.querySelector("[data-deck-motion]")?.getAttribute("data-deck-motion") === "reduced",
  );
  assert.equal(
    await page.$eval("[data-deck-motion]", (deck) => deck.getAttribute("data-deck-motion")),
    "reduced",
    "reduced-motion mode must be exposed on the rendered deck",
  );
  const reducedMotionStyles = await page.$$eval("[data-verifier-motion-id]", (elements) => elements.map((element) => {
    const style = getComputedStyle(element);
    return {
      id: element.getAttribute("data-verifier-motion-id"),
      animationName: style.animationName,
      animationDuration: style.animationDuration,
      animationDelay: style.animationDelay,
      animationIterationCount: style.animationIterationCount,
      transitionDuration: style.transitionDuration,
      transitionDelay: style.transitionDelay,
    };
  }));
  assert.equal(reducedMotionStyles.length, motionBearingIds.length);
  const cssTimesAreZero = (value) => value
    .split(",")
    .every((part) => Number.parseFloat(part) === 0);
  for (const style of reducedMotionStyles) {
    assert.ok(cssTimesAreZero(style.animationDuration), `${style.id} animation duration must be zero in reduced-motion mode`);
    assert.ok(cssTimesAreZero(style.animationDelay), `${style.id} animation delay must be zero in reduced-motion mode`);
    assert.ok(cssTimesAreZero(style.transitionDuration), `${style.id} transition duration must be zero in reduced-motion mode`);
    assert.ok(cssTimesAreZero(style.transitionDelay), `${style.id} transition delay must be zero in reduced-motion mode`);
    const names = style.animationName.split(",").map((value) => value.trim());
    const durations = style.animationDuration.split(",").map((value) => Number.parseFloat(value));
    const iterations = style.animationIterationCount.split(",").map((value) => value.trim());
    assert.ok(
      iterations.every((iteration, index) => iteration === "0"
        || names[index % names.length] === "none"
        || durations[index % durations.length] === 0),
      `${style.id} animation iteration must be effectively zero or none in reduced-motion mode`,
    );
  }

  await page.emulateMediaType("print");
  const printRules = await page.evaluate(() => [...document.styleSheets].flatMap((sheet) => {
    try {
      return [...sheet.cssRules].map((rule) => rule.cssText);
    } catch {
      return [];
    }
  }).join("\n"));
  assert.match(printRules, /@page\s*\{[^}]*size:\s*landscape/i, "print stylesheet must request landscape pages");
  const printableSlides = await page.$$eval('section[aria-roledescription="slide"]', (slides) => slides.map((slide) => {
    const style = getComputedStyle(slide);
    const bounds = slide.getBoundingClientRect();
    return {
      id: slide.id,
      ariaLabel: slide.getAttribute("aria-label"),
      title: slide.querySelector("h1")?.textContent?.trim(),
      visible: style.display !== "none"
        && style.visibility !== "hidden"
        && style.opacity !== "0"
        && bounds.width > 0
        && bounds.height > 0,
    };
  }));
  assert.deepEqual(
    printableSlides,
    expectedSlides.map((slide, index) => ({
      id: slide.id,
      ariaLabel: `Slide ${index + 1} of 8`,
      title: slide.title,
      visible: true,
    })),
    "print mode must expose all eight slides visibly and in story order",
  );
  const printableArt = await page.$$eval("img.slide-art[data-slide-image]", (images) => images.map((image) => {
    const style = getComputedStyle(image);
    const bounds = image.getBoundingClientRect();
    return {
      id: image.closest('section[aria-roledescription="slide"]')?.id,
      objectFit: style.objectFit,
      naturalWidth: image.naturalWidth,
      naturalHeight: image.naturalHeight,
      frameWidth: bounds.width,
      frameHeight: bounds.height,
    };
  }));
  assert.equal(printableArt.length, expectedSlides.length, "print mode must render one source image for each slide");
  for (const art of printableArt) {
    assert.ok(art.naturalWidth > 0 && art.naturalHeight > 0, `${art.id} print art must retain decoded source dimensions`);
    assert.ok(art.frameWidth > 0 && art.frameHeight > 0, `${art.id} print art frame must have positive dimensions`);
    assert.equal(art.objectFit, "contain", `${art.id} print art must contain the full source image without cropping`);
  }
  const pdf = await page.pdf({ format: "letter", landscape: true, printBackground: true });
  assert.ok(pdf.byteLength > 1000, "landscape print rendering must produce a substantive PDF");
  assert.equal(
    (Buffer.from(pdf).toString("latin1").match(/\/Type\s*\/Page\b/g) ?? []).length,
    8,
    "landscape PDF must contain exactly one page for each story slide",
  );
  assert.deepEqual(
    observedRequests,
    [{ url: artifactUrl.href, resourceType: "document", navigation: true }],
    "Chrome must make only the initial file navigation: no stylesheet, script, image/srcset, frame, media, or dynamic-runtime request is allowed",
  );
} finally {
  process.removeListener("SIGINT", terminateBrowser);
  process.removeListener("SIGTERM", terminateBrowser);
  await browser?.close();
}

console.log("browser deck verification passed");
