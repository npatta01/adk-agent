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

async function expectSlide(page, index, viewportLabel) {
  const expected = expectedSlides[index];
  const label = `Slide ${index + 1} of ${expectedSlides.length}`;
  await page.waitForFunction((value) => document.querySelector('section[aria-roledescription="slide"]:not([hidden])')?.getAttribute("aria-label") === value, {}, label);

  const result = await page.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide, expectedVisual) => {
    const header = slide.querySelector("[data-slide-header]");
    const visual = slide.querySelector("[data-slide-visual]");
    const footer = slide.querySelector("[data-slide-footer]");
    const controls = document.querySelector(".deck-controls");
    const title = header.querySelector("h1");
    const titleBounds = title.getBoundingClientRect();
    const headerBounds = header.getBoundingClientRect();
    const cards = [...visual.querySelectorAll(".agent-card > strong, .teaching-panel > header > strong")];
    const countLines = (element) => {
      const range = document.createRange();
      range.selectNodeContents(element);
      return new Set([...range.getClientRects()].map((rect) => Math.round(rect.top))).size;
    };
    const bounds = [header, visual, footer].map((node) => node.getBoundingClientRect());
    const controlsBounds = controls.getBoundingClientRect();
    const footerContentBounds = [...footer.children].map((node) => node.getBoundingClientRect());
    const overlap = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
    const code = visual.querySelector(".mcp-code-sample");
    const visualBounds = visual.getBoundingClientRect();
    const clippedDescendants = [...visual.querySelectorAll("*")].filter((node) => {
      const rect = node.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) return false;
      return rect.left < visualBounds.left - 1 || rect.right > visualBounds.right + 1 || rect.top < visualBounds.top - 1 || rect.bottom > visualBounds.bottom + 1;
    }).map((node) => node.className || node.tagName);
    const channel = (value) => {
      const normalized = value / 255;
      return normalized <= .04045 ? normalized / 12.92 : ((normalized + .055) / 1.055) ** 2.4;
    };
    const luminance = (color) => {
      const [red, green, blue] = color.match(/[\d.]+/g).slice(0, 3).map(Number);
      return .2126 * channel(red) + .7152 * channel(green) + .0722 * channel(blue);
    };
    const mutedContrasts = [...visual.querySelectorAll(".tool-pill.is-muted")].map((node) => {
      const style = getComputedStyle(node);
      const foreground = luminance(style.color);
      const background = luminance(style.backgroundColor);
      return (Math.max(foreground, background) + .05) / (Math.min(foreground, background) + .05);
    });
    const pythonTokens = visual.querySelectorAll(".python-code [class^='token-']").length;
    const compactHeights = [...visual.querySelectorAll(".is-compact:not(.code-panel)")].map((node) => node.getBoundingClientRect().height / bounds[1].height);
    const contextStages = [...visual.querySelectorAll(".context-stage")].map((node) => ({
      height: node.getBoundingClientRect().height,
      layers: node.querySelectorAll(".context-layer").length,
    }));
    const delegationLabel = visual.querySelector(".delegation-arrow-label");
    const specialistBoundary = visual.querySelector(".specialist-boundary");
    const specialistContext = visual.querySelector(".specialist-context-grid");
    const visualText = visual.textContent.replace(/\s+/g, " ").trim();
    return {
      id: slide.id,
      viewportWidth: window.innerWidth,
      label: slide.getAttribute("aria-label"),
      section: header.querySelector(".section-label")?.textContent.trim(),
      title: title.textContent.trim(),
      takeaway: footer.querySelector("strong")?.textContent.trim(),
      next: footer.querySelector("span")?.textContent.trim(),
      visual: visual.getAttribute("data-slide-visual"),
      widthRatio: bounds[1].width / slide.getBoundingClientRect().width,
      heightRatio: bounds[1].height / slide.getBoundingClientRect().height,
      overlaps: overlap(bounds[0], bounds[1]) || overlap(bounds[1], bounds[2]) || overlap(bounds[0], bounds[2]),
      controlsStayInFooter: controlsBounds.top >= bounds[2].top - 1 && controlsBounds.bottom <= bounds[2].bottom + 1,
      controlsCoverFooterCopy: footerContentBounds.some((rect) => overlap(controlsBounds, rect)),
      titleLines: countLines(title),
      titleRuleClear: titleBounds.bottom <= headerBounds.bottom - Number.parseFloat(getComputedStyle(header).borderBottomWidth) - 2,
      cardLines: cards.map(countLines),
      images: visual.querySelectorAll("img").length,
      visualMatches: visual.getAttribute("data-slide-visual") === expectedVisual,
      codeFont: code ? Number.parseFloat(getComputedStyle(code).fontSize) : null,
      codeFits: code ? code.scrollWidth === code.clientWidth : null,
      mcpCodeText: code?.textContent.replace(/\s+/g, " ").trim() ?? "",
      pythonTokens,
      compactHeights,
      slideTwoCode: expectedVisual === "simple-adk" ? visual.textContent.includes("order_agent = Agent(") && visual.textContent.includes("tools=[list_orders, get_order]") : true,
      visualText,
      hasAgentPartsShell: Boolean(visual.querySelector(".agent-anatomy-board .agent-boundary")),
      hasCompanyToolCatalog: Boolean(visual.querySelector(".company-tool-catalog")),
      hasContextGrowthBoard: Boolean(visual.querySelector(".context-growth-board")),
      hasAgentContextFlow: Boolean(visual.querySelector(".agent-context-flow")),
      contextStages,
      delegationLabel: delegationLabel ? {
        fontSize: Number.parseFloat(getComputedStyle(delegationLabel).fontSize),
        writingMode: getComputedStyle(delegationLabel).writingMode,
      } : null,
      specialistContextCoverage: specialistBoundary && specialistContext
        ? specialistContext.getBoundingClientRect().height / specialistBoundary.getBoundingClientRect().height
        : null,
      hasChoiceDivider: Boolean(visual.querySelector(".choice-divider")),
      contentFits: visual.scrollWidth <= visual.clientWidth + 1 && visual.scrollHeight <= visual.clientHeight + 1 && clippedDescendants.length === 0,
      clippedDescendants,
      mutedContrasts,
    };
  }, expected.visual);

  assert.equal(result.id, expected.id, `${viewportLabel}: slide id`);
  assert.equal(result.label, label, `${viewportLabel}: aria label`);
  assert.equal(result.section, expected.section, `${viewportLabel}: section`);
  assert.equal(result.title, expected.title, `${viewportLabel}: title`);
  assert.equal(result.takeaway, expected.takeaway, `${viewportLabel}: takeaway`);
  assert.equal(result.next, expected.next, `${viewportLabel}: next cue`);
  assert.equal(result.visualMatches, true, `${viewportLabel}: visual key`);
  assert.equal(result.overlaps, false, `${viewportLabel}: header, visual, and footer must not overlap`);
  assert.equal(result.controlsStayInFooter, true, `${viewportLabel}: controls must stay inside reserved footer space`);
  assert.equal(result.controlsCoverFooterCopy, false, `${viewportLabel}: controls must not cover footer copy`);
  assert.equal(result.contentFits, true, `${viewportLabel}: visual clips ${result.clippedDescendants.join(", ")}`);
  assert.ok(result.mutedContrasts.every((ratio) => ratio >= 4.5), `${viewportLabel}: muted tool contrast ${result.mutedContrasts.join(",")}`);
  assert.ok(result.widthRatio >= .8, `${viewportLabel}: visual width ratio ${result.widthRatio}`);
  assert.ok(result.heightRatio >= .58, `${viewportLabel}: visual height ratio ${result.heightRatio}`);
  assert.ok(result.titleLines <= 2, `${viewportLabel}: title uses ${result.titleLines} lines`);
  assert.equal(result.titleRuleClear, true, `${viewportLabel}: title must stay above the header rule`);
  assert.ok(result.cardLines.every((count) => count <= 2), `${viewportLabel}: card labels use ${result.cardLines.join(",")} lines`);
  assert.equal(result.images, 0, `${viewportLabel}: interim slides must not contain images`);
  assert.equal(result.slideTwoCode, true, `${viewportLabel}: slide 2 must show the complete Agent declaration`);
  if (index === 1 || index === 9 || index === 15) assert.ok(result.pythonTokens >= 8, `${viewportLabel}: slide ${index + 1} needs syntax-highlighted Python tokens`);
  assert.ok(result.compactHeights.every((ratio) => ratio <= .46), `${viewportLabel}: compact nodes must not stretch vertically; got ${result.compactHeights.join(",")}`);
  if (index === 9) {
    const minimum = viewportLabel.includes("1600×900") ? 22 : 16;
    assert.ok(result.codeFont >= minimum, `${viewportLabel}: MCP Code font ${result.codeFont}px must be at least ${minimum}px`);
    assert.equal(result.codeFits, true, `${viewportLabel}: MCP Code must not scroll horizontally`);
    assert.match(result.mcpCodeText, /list_orders[\s\S]*order_id\s*=\s*orders[\s\S]*get_order"\s*,\s*\{\s*"order_id"\s*:\s*order_id\s*\}/, `${viewportLabel}: slide 10 must pass the derived ID into get_order`);
  }
  if (index === 0) assert.equal(result.hasAgentPartsShell, true, `${viewportLabel}: slide 1 must include the Agent runtime boundary`);
  if (index === 4) {
    assert.equal(result.hasCompanyToolCatalog, true, `${viewportLabel}: slide 5 must include .company-tool-catalog`);
    assert.equal(result.hasAgentContextFlow, true, `${viewportLabel}: slide 5 must connect the agent to its active context`);
    assert.match(result.visualText, /\bProduct Search\b/, `${viewportLabel}: slide 5 should label Product Search tools`);
    assert.match(result.visualText, /\bStore\b/, `${viewportLabel}: slide 5 should label Store tools`);
    assert.match(result.visualText, /\bRecipe\b/, `${viewportLabel}: slide 5 should label Recipe tools`);
    assert.doesNotMatch(result.visualText, /\banimal\b/i, `${viewportLabel}: slide 5 must not mention animal copy`);
  }
  if (index === 8) {
    assert.equal(result.hasContextGrowthBoard, true, `${viewportLabel}: slide 9 must include .context-growth-board`);
    assert.match(result.visualText, /Intermediate results enter agent context/i, `${viewportLabel}: slide 9 should explain context growth`);
    assert.deepEqual(result.contextStages.map(({ layers }) => layers), [2, 3, 4], `${viewportLabel}: slide 9 context layers must compound`);
    if (result.viewportWidth >= 900) {
      assert.ok(result.contextStages[0].height < result.contextStages[1].height && result.contextStages[1].height < result.contextStages[2].height, `${viewportLabel}: slide 9 context boxes must grow with history; got ${result.contextStages.map(({ height }) => height).join(" < ")}`);
    }
  }
  if (index === 9) {
    assert.match(result.visualText, /Intermediate payloads stay inside execution/i, `${viewportLabel}: slide 10 should keep intermediate work inside execution`);
    assert.match(result.visualText, /One final result returns/i, `${viewportLabel}: slide 10 should explain the single returned result`);
  }
  if (index === 12) {
    assert.match(result.visualText, /Available Skills/i, `${viewportLabel}: slide 13 should show the available skills area`);
    assert.match(result.visualText, /Loaded for this order question/i, `${viewportLabel}: slide 13 should show the active skill state`);
    assert.match(result.visualText, /Not loaded/i, `${viewportLabel}: slide 13 should show unloaded skills`);
  }
  if (index === 14) {
    assert.ok(result.delegationLabel, `${viewportLabel}: slide 15 must label the delegation arrow`);
    assert.ok(result.delegationLabel.fontSize >= 16, `${viewportLabel}: delegation label must be at least 16px`);
    assert.match(result.delegationLabel.writingMode, /horizontal/, `${viewportLabel}: delegation label must remain horizontal`);
    if (result.viewportWidth >= 900) assert.ok(result.specialistContextCoverage >= .5, `${viewportLabel}: specialist regions should fill the separate boundary; got ${result.specialistContextCoverage}`);
  }
  if (index === 16) assert.equal(result.hasChoiceDivider, true, `${viewportLabel}: slide 17 must include .choice-divider`);

  const visible = await page.$$eval('section[aria-roledescription="slide"]', (slides) => slides.filter((slide) => getComputedStyle(slide).display !== "none").map((slide) => slide.id));
  assert.deepEqual(visible, [expected.id], `${viewportLabel}: only one slide is visible`);
}

async function dispatchSwipe(page, startX, endX) {
  await page.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide, points) => {
    slide.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, clientX: points[0], clientY: 300, pointerId: 1, pointerType: "touch" }));
    slide.dispatchEvent(new PointerEvent("pointerup", { bubbles: true, clientX: points[1], clientY: 300, pointerId: 1, pointerType: "touch" }));
  }, [startX, endX]);
}

let browser;
try {
  browser = await puppeteer.launch({ executablePath: process.env.CHROME_BIN ?? "/usr/bin/google-chrome", headless: true, args: ["--no-sandbox", "--disable-gpu"] });
  const observedRequests = [];

  for (const viewport of [{ width: 2048, height: 835 }, { width: 1600, height: 900 }, { width: 1333, height: 1053 }, { width: 920, height: 1000 }]) {
    const page = await browser.newPage();
    page.on("request", (request) => { if (!request.url().startsWith("data:")) observedRequests.push(request.url()); });
    await page.setViewport({ ...viewport, hasTouch: true, isMobile: false });
    await page.goto(artifactUrl.href, { waitUntil: "networkidle0" });
    await page.waitForSelector('main[aria-label="MCP, Skills, and Subagents intro deck"]');
    const viewportLabel = `${viewport.width}×${viewport.height}`;

    await page.evaluate(() => { window.location.hash = "#bogus"; });
    await page.waitForFunction(() => window.location.hash === "#1");
    for (let index = 0; index < expectedSlides.length; index += 1) {
      await expectSlide(page, index, `${viewportLabel} slide ${index + 1}`);
      if (index < expectedSlides.length - 1) await page.keyboard.press("ArrowRight");
    }

    await page.keyboard.press("Home");
    await expectSlide(page, 0, `${viewportLabel} Home`);
    await dispatchSwipe(page, 1200, 300);
    await expectSlide(page, 1, `${viewportLabel} swipe next`);
    await dispatchSwipe(page, 300, 1200);
    await expectSlide(page, 0, `${viewportLabel} swipe previous`);

    const overview = await page.$('[data-deck-action="overview"]');
    await overview.focus();
    await page.keyboard.press("Space");
    await page.waitForSelector("[data-deck-overview]");
    assert.equal(await page.$$eval('[data-deck-overview] button[data-slide-index]', (entries) => entries.length), 17);
    assert.equal(await page.$eval(".deck-stage", (stage) => stage.hasAttribute("inert")), true);
    await page.keyboard.press("Escape");
    await page.waitForSelector("[data-deck-overview]", { hidden: true });
    await page.close();
  }

  for (const viewport of [{ width: 820, height: 1000, isMobile: false }, { width: 390, height: 844, isMobile: true }]) {
    const mobile = await browser.newPage();
    await mobile.setViewport({ ...viewport, hasTouch: true });
    for (const number of [1, 2, 3, 4, 5, 6, 9, 10, 12, 13, 14, 15, 16, 17]) {
      const url = new URL(artifactUrl);
      url.hash = `#${number}`;
      await mobile.goto(url.href, { waitUntil: "networkidle0" });
      const mobileFit = await mobile.$eval('section[aria-roledescription="slide"]:not([hidden])', (slide) => {
      const nestedOverflow = [...slide.querySelectorAll("[data-slide-visual], [data-slide-visual] *")].filter((node) => node.scrollWidth > node.clientWidth + 1).map((node) => node.className || node.tagName);
      const footer = slide.querySelector("[data-slide-footer]");
      const slideBounds = slide.getBoundingClientRect();
      const footerBounds = footer.getBoundingClientRect();
      return {
        horizontalOverflow: slide.scrollWidth > slide.clientWidth + 1,
        nestedOverflow,
        footerReachable: footerBounds.bottom - slideBounds.top <= slide.scrollHeight + 1,
      };
      });
      const label = `${viewport.width}×${viewport.height} slide ${number}`;
      assert.equal(mobileFit.horizontalOverflow, false, `${label}: no horizontal overflow`);
      assert.deepEqual(mobileFit.nestedOverflow, [], `${label}: nested horizontal overflow`);
      assert.equal(mobileFit.footerReachable, true, `${label}: footer must be reachable in slide scroll area`);
    }
    await mobile.close();
  }

  const motion = await browser.newPage();
  await motion.goto(artifactUrl.href, { waitUntil: "networkidle0" });
  await motion.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: "reduce" }]);
  await motion.waitForFunction(() => document.querySelector("[data-deck-motion]")?.getAttribute("data-deck-motion") === "reduced");
  assert.equal(await motion.$$eval("*", (elements) => elements.some((element) => Number.parseFloat(getComputedStyle(element).transitionDuration) > 0 || Number.parseFloat(getComputedStyle(element).animationDuration) > 0)), false);
  await motion.close();

  const runtimeRequests = observedRequests.filter((url) => !url.startsWith("file:"));
  assert.deepEqual(runtimeRequests, [], `standalone deck made external requests: ${runtimeRequests.join(", ")}`);
  console.log("Browser deck verification passed: 17 compact slides, four desktop review viewports, two stacked viewports, navigation, overview, reduced motion, and offline runtime.");
} finally {
  await browser?.close();
}
