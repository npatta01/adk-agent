# Animal Orders Intro — Editable HTML Deck

Play this eight-slide, one-to-two-minute storybook immediately before [Notebook 04 — orders-agent exercise](../../notebooks/04_orders_agent_exercise_phoenix.ipynb). It introduces Otter, Owl, Panda, and Fox, then pays off with the ADK Squad: the team equips the agent with `list_orders` and `get_order` so the animals' orders can be resolved. The notebooks remain unchanged.

## Story arc

1. Our animal friends need help.
2. The agent is trying its best.
3. Forecast: 100% frustration.
4. Calling all Agent Experts.
5. Will you answer the call?
6. Help is on the way — the ADK Squad arrives.
7. New tools unlocked — `list_orders` and `get_order`.
8. Orders resolved — thank you, ADK Squad!

## Develop and verify

From this directory:

```bash
npm install --prefer-offline --no-audit --no-fund
npm run dev
npm run build
npm test
npm run verify:browser
npm run test:sites
```

Use `npm run dev` for local editing. Use the remaining commands as build and verification steps. The standalone, self-contained offline output is `orders-agent-intro.html`. To view it offline, open that file directly in a browser with **File → Open**; no local server or network connection is required.

## Edit the deck

- `src/`: editable React content, navigation behavior, and styles.
- `public/images/`: final local scene artwork and the character reference.
- `design-references/storyboard-art-selected.png`: selected storyboard reference.

The illustrations are locally generated. All visible prose remains editable semantic HTML; artwork may use the original ADK shield and the exact short labels `list_orders` and `get_order`, but contains no real-company logos, trademarks, trade dress, or watermarks.

## Presenting, access, and print

- Use keyboard navigation, click/tap navigation, or left/right swipe to move through the deck.
- Use the overview control to jump between slides; close it with Escape.
- Semantic text overlays, useful image descriptions, and reduced-motion behavior support accessible presentation.
- Use the browser print command in landscape orientation; print styles place one slide on each page.
- The built standalone HTML embeds its local assets and is intended to work offline.

## Distribution

The committed standalone HTML is self-contained and safe to download or serve as a static file. It has no external runtime dependencies; rebuild it from the editable project whenever the source or scene artwork changes.
