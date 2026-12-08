# AI Agents & Google ADK — Editable HTML Deck

This project recreates the 32 supplied slide photographs as editable HTML, CSS, and React content, with editable contents, bridge, and chapter-divider slides added for accessible sequencing and pacing. The 43-slide production build is static and does not require a backend.

## View locally

Use Node.js 22.12 or newer and install the checked-in lockfile with `npm ci`.

Source-image preparation and its Python tests also require Python 3.12 or newer and `python -m pip install -r requirements.txt`.

Open `agent-foundations.html` directly for the final self-contained deck.

The preview is served at `http://localhost:4173/` while the local preview process is running.

To restart it later:

```bash
npm ci
npm run build
npm run build:standalone
npm run preview -- --host 0.0.0.0 --port 4173 --strictPort
```

## Controls

- Right / Left Arrow: next / previous section
- Down / Up Arrow: next / previous slide inside the current section
- Page Down / Page Up or Space: vertical slide navigation
- Home / End: first / last slide
- O: toggle overview
- Escape: close overview
- Swipe left or right on touch devices
- Direct links use `#1` through `#43`

## Edit the deck

- `src/slides.jsx`: slide content and code examples
- `src/slides-meta.mjs`: slide titles and source-image mapping
- `src/styles.css`: visual tokens, layouts, responsive behavior, and print styles
- `src/App.jsx`: navigation, overview, touch, and accessibility behavior
- `source_manifest.md`: extraction map for all supplied photographs
- `agent-foundations.html`: final standalone deck with embedded CSS and JavaScript

## Verify

```bash
npm test
npm run build
npm run build:standalone
node scripts/verify_browser.mjs
node scripts/render_deck.mjs
```

The rendered slides and QA contact sheets are in `renders/`. The detailed comparison record is in `design-qa.md`.

## Print or export

Use the browser's print command and select landscape orientation. Print CSS places one 16:9 slide on each page.
