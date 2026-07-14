export function assertStandaloneHtml(html, expectedSlides) {
  if (!html.includes('<div id="root"></div>')) {
    throw new Error("Missing deck root");
  }

  if (!html.includes(`name="deck-slide-count" content="${expectedSlides}"`)) {
    throw new Error(`Missing ${expectedSlides}-slide metadata`);
  }

  if (/<script\b[^>]*\bsrc=/i.test(html)) {
    throw new Error("External script reference found");
  }

  if (/<link\b[^>]*\brel=["']stylesheet["']/i.test(html)) {
    throw new Error("External stylesheet reference found");
  }
}
