#!/usr/bin/env node
import { readFile, rename, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { embedStandaloneScenes, encodeStandaloneScenes } from "./standalone-helpers.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const temporaryBuild = path.join(root, ".standalone-build");
const source = path.join(temporaryBuild, "index.html");
const destination = path.join(root, "orders-agent-intro.html");
const temporaryDestination = `${destination}.tmp-${process.pid}`;

try {
  const html = await readFile(source, "utf8");
  const embedded = embedStandaloneScenes(html, encodeStandaloneScenes());

  await writeFile(temporaryDestination, embedded, "utf8");
  await rename(temporaryDestination, destination);
  console.log("Built standalone deck: orders-agent-intro.html");
} finally {
  await rm(temporaryDestination, { force: true });
  await rm(temporaryBuild, { recursive: true, force: true });
}
