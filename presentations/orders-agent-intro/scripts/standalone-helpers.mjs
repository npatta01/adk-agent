export const scenePaths = Array.from(
  { length: 8 },
  (_, index) => `/images/slide-${String(index + 1).padStart(2, "0")}.png`,
);

const dataPngPattern = /data:image\/png;base64,[A-Za-z0-9+/=]+/g;
const validDataPngPattern = /^data:image\/png;base64,[A-Za-z0-9+/]+={0,2}$/;

function occurrences(source, value) {
  return source.split(value).length - 1;
}

export function validateStandaloneHtml(html) {
  if (typeof html !== "string") throw new TypeError("Standalone HTML must be a string");

  const embeddedPngs = html.match(dataPngPattern) ?? [];
  if (embeddedPngs.length !== scenePaths.length) {
    throw new Error(`Standalone HTML must contain exactly ${scenePaths.length} embedded PNGs; found ${embeddedPngs.length}`);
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
  if (imageSources.some((source) => !validDataPngPattern.test(source))) {
    throw new Error("Standalone HTML contains a non-data PNG image reference");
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
    if (!validDataPngPattern.test(dataUrls[index])) {
      throw new Error(`${scenePath} requires a valid PNG data URL`);
    }
    embedded = embedded.replace(scenePath, dataUrls[index]);
  }

  return validateStandaloneHtml(embedded);
}
