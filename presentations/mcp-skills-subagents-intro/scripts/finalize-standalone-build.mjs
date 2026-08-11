#!/usr/bin/env node
import { createHash } from "node:crypto";
import { readFile, rename, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { assetPaths, embedStandaloneAssets } from "./standalone-helpers.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const temporaryBuild = path.join(root, ".standalone-build");
const source = path.join(temporaryBuild, "index.html");
const destination = path.join(root, "mcp-skills-subagents-intro.html");
const temporaryDestination = `${destination}.tmp-${process.pid}`;
const fingerprintPaths = [
  "src/deck-model.js",
  "src/SlideVisual.jsx",
  "src/styles.css",
];

try {
  const html = await readFile(source, "utf8");
  const dataUrls = await Promise.all(assetPaths.map(async (assetPath) => {
    const bytes = await readFile(path.join(root, "public", assetPath));
    return `data:image/png;base64,${bytes.toString("base64")}`;
  }));
  const embedded = embedStandaloneAssets(html, dataUrls);
  const fingerprint = createHash("sha256");
  for (const sourcePath of fingerprintPaths) {
    fingerprint.update(sourcePath);
    fingerprint.update("\0");
    fingerprint.update(await readFile(path.join(root, sourcePath)));
    fingerprint.update("\0");
  }
  const fingerprinted = embedded.replace(
    "</head>",
    `<meta name="deck-source-sha256" content="${fingerprint.digest("hex")}"></head>`,
  );

  await writeFile(temporaryDestination, fingerprinted, "utf8");
  await rename(temporaryDestination, destination);
  console.log("Built standalone deck: mcp-skills-subagents-intro.html");
} finally {
  await rm(temporaryDestination, { force: true });
  await rm(temporaryBuild, { recursive: true, force: true });
}
