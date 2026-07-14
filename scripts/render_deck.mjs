#!/usr/bin/env node

import { mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer-core";
import { slideMeta } from "../src/slides-meta.mjs";
import { captureUrl, outputName } from "./render-utils.mjs";

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const outputDir = join(root, "renders");
const baseUrl = process.env.DECK_URL ?? "http://127.0.0.1:4173";
const chrome = process.env.CHROME ?? "/usr/bin/google-chrome";

mkdirSync(outputDir, { recursive: true });

const browser = await puppeteer.launch({
  executablePath: chrome,
  headless: true,
  args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
});

try {
  for (let index = 0; index < slideMeta.length; index += 1) {
    const page = await browser.newPage();
    await page.setViewport({ width: 1600, height: 900, deviceScaleFactor: 1 });
    const output = join(outputDir, outputName(index));
    await page.goto(captureUrl(baseUrl, index), { waitUntil: "networkidle0" });
    await page.waitForFunction(
      (expected) => document.querySelector(".counter")?.textContent.trim().startsWith(`${expected} /`),
      {},
      index + 1,
    );
    await page.screenshot({ path: output });
    if (statSync(output).size < 10_000) throw new Error(`Empty capture: ${output}`);
    await page.close();
  }
} finally {
  await browser.close();
}

console.log(`Rendered ${slideMeta.length}/${slideMeta.length} slides`);
