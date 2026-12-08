import { readFile, rm, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { slideMeta } from "../src/slides-meta.mjs";
import { assertStandaloneHtml } from "./standalone-utils.mjs";

const buildDirectory = resolve(".standalone-build");
const source = resolve(buildDirectory, "index.html");
const destination = resolve("agent-foundations.html");

const html = await readFile(source, "utf8");
assertStandaloneHtml(html, slideMeta.length);
await writeFile(destination, html, "utf8");
await rm(buildDirectory, { recursive: true, force: true });

console.log(`Wrote ${destination} (${slideMeta.length} slides)`);
