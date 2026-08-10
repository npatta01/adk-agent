export const assetPaths = [
  "/images/animal-tools.png",
  "/images/mcp-inspector-orders.png",
  "/images/animal-success.png",
];

const dataPngPattern = /data:image\/png;base64,[A-Za-z0-9+/=]+/g;
const validDataPngPattern = /^data:image\/png;base64,[A-Za-z0-9+/]+={0,2}$/;

function occurrences(source, value) {
  return source.split(value).length - 1;
}

export function validateStandaloneHtml(html) {
  if (typeof html !== "string") throw new TypeError("Standalone HTML must be a string");

  const embeddedPngs = html.match(dataPngPattern) ?? [];
  if (embeddedPngs.length !== assetPaths.length) {
    throw new Error(`Standalone HTML must contain exactly ${assetPaths.length} embedded PNGs; found ${embeddedPngs.length}`);
  }
  if (/\/images\/(?:animal-tools|mcp-inspector-orders|animal-success)\.png/.test(html)) {
    throw new Error("Standalone HTML contains an unresolved approved image path");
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

export function embedStandaloneAssets(html, dataUrls) {
  if (typeof html !== "string") throw new TypeError("Standalone build input must be a string");
  if (!Array.isArray(dataUrls) || dataUrls.length !== assetPaths.length) {
    throw new Error(`Expected exactly ${assetPaths.length} asset data URLs`);
  }

  let embedded = html;
  for (const [index, assetPath] of assetPaths.entries()) {
    const count = occurrences(embedded, assetPath);
    if (count !== 1) throw new Error(`${assetPath} must appear exactly once; found ${count}`);
    if (!validDataPngPattern.test(dataUrls[index])) {
      throw new Error(`${assetPath} requires a valid PNG data URL`);
    }
    embedded = embedded.replace(assetPath, dataUrls[index]);
  }

  return validateStandaloneHtml(embedded);
}
