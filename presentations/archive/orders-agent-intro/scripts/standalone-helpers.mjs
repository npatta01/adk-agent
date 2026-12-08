import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

export const scenePaths = Array.from(
  { length: 8 },
  (_, index) => `/images/slide-${String(index + 1).padStart(2, "0")}.png`,
);

const dataWebpPattern = /data:image\/webp;base64,[A-Za-z0-9+/=]+/g;
const validDataWebpPattern = /^data:image\/webp;base64,[A-Za-z0-9+/]+={0,2}$/;

const sceneEncoder = fileURLToPath(new URL("./pack-scenes.py", import.meta.url));
const sceneFiles = scenePaths.map((scenePath) => fileURLToPath(new URL(`../public${scenePath}`, import.meta.url)));

function invokeSceneEncoder(flags, input) {
  return execFileSync("python3", [sceneEncoder, ...flags, ...sceneFiles], {
    encoding: "utf8",
    input,
    maxBuffer: 16 * 1024 * 1024,
  });
}

export function encodeStandaloneScenes() {
  return JSON.parse(invokeSceneEncoder([]));
}

export function verifyStandaloneScenes(dataUrls) {
  invokeSceneEncoder(["--check"], JSON.stringify(dataUrls));
}

export function embeddedSceneData(html) {
  return html.match(dataWebpPattern) ?? [];
}

function occurrences(source, value) {
  return source.split(value).length - 1;
}

export function validateStandaloneHtml(html) {
  if (typeof html !== "string") throw new TypeError("Standalone HTML must be a string");

  const embeddedWebps = embeddedSceneData(html);
  if (embeddedWebps.length !== scenePaths.length) {
    throw new Error(`Standalone HTML must contain exactly ${scenePaths.length} embedded WebP scenes; found ${embeddedWebps.length}`);
  }
  if (/\/images\/slide-\d{2}\.png/.test(html)) {
    throw new Error("Standalone HTML contains an unresolved slide image path");
  }
  if (/<script\b[^>]*\bsrc\s*=|<link\b[^>]*\bhref\s*=/i.test(html)) {
    throw new Error("Standalone HTML contains a sidecar script or stylesheet");
  }
  if (/@import\b|url\(\s*["']?https?:/i.test(html)) {
    throw new Error("Standalone HTML contains an external stylesheet resource");
  }

  const imageSources = [...html.matchAll(/<img\b[^>]*\bsrc=["']([^"']+)["']/gi)].map((match) => match[1]);
  if (imageSources.some((source) => !validDataWebpPattern.test(source))) {
    throw new Error("Standalone HTML contains a non-data WebP image reference");
  }

  return html;
}

export function embedStandaloneScenes(html, dataUrls) {
  if (typeof html !== "string") throw new TypeError("Standalone build input must be a string");
  if (!Array.isArray(dataUrls) || dataUrls.length !== scenePaths.length) {
    throw new Error(`Expected exactly ${scenePaths.length} scene data URLs`);
  }

  let embedded = html;
  for (const [index, scenePath] of scenePaths.entries()) {
    const count = occurrences(embedded, scenePath);
    if (count !== 1) throw new Error(`${scenePath} must appear exactly once; found ${count}`);
    if (!validDataWebpPattern.test(dataUrls[index])) {
      throw new Error(`${scenePath} requires a valid WebP data URL`);
    }
    embedded = embedded.replace(scenePath, dataUrls[index]);
  }

  return validateStandaloneHtml(embedded);
}
