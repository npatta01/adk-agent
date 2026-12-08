# Prototype Instructions

Run the local server yourself and open the preview in the browser available to this environment. Do not give the user server-start instructions when you can run it.

Before making substantial visual changes, use the Product Design plugin's `get-context` skill when the visual source is unclear or no longer matches the current goal. When the user gives durable prototype-specific design feedback, preferences, or decisions, record them in `AGENTS.md`.

When implementing from a selected generated mock, treat that image as the source of truth for layout, component anatomy, density, spacing, color, typography, visible content, and hierarchy.

Build app UI in `src/`. Keep `.openai/hosting.json`, `worker/index.js`, `scripts/prepare-sites-build.mjs`, and `tests/sites-worker.test.mjs` intact so the same local prototype can be handed to Sites. Before a Sites handoff, run `npm run build` and `npm run test:sites`; the build must leave `dist/client/index.html`, `dist/server/index.js`, and `dist/.openai/hosting.json`.

## Durable prototype decisions

- This is an eight-slide, one-to-two-minute storybook mini-deck that immediately precedes the orders-agent exercise.
- The recurring animal cast is Otter, Owl, Panda, and Fox; generated character clothing and proportions must stay consistent across all eight scenes.
- The approved visual direction is flat Saturday-morning-cartoon art with bold outlines, rounded shapes, minimal shading, sparse backgrounds, and exaggerated expressions.
- Slides 1–3 show animal shoppers waiting in line with receipts or order slips and visibly escalating frustration with the shopping agent's weather-only response.
- Slide 5 contains no engineer; slides 6–8 use exactly one consistent human ADK engineer. The engineer and compact van carry an original ADK shield in teal/coral/mustard; do not imitate any real company's branding or trade dress.
- Slide 7 is a friendly software-tool handoff using a laptop or oversized `list_orders` and `get_order` cards. Never depict surgery, an open robot body, wires, spider-like appendages, or complex machinery.
- Keep prose in semantic HTML. Artwork may contain only the short labels `ADK`, `list_orders`, and `get_order` when they render accurately; no other generated text or watermarks.
- Deliver a fully self-contained `orders-agent-intro.html` suitable for repository distribution and offline viewing. Any separate hosted deployment still requires explicit authorization.
