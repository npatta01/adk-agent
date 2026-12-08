# Part 1 integration handoff

The user requested a Part 1 PR and main-chat handoff on 2026-12-04 after the slide-specific revisions. This saves the standalone section; the parent chat owns full-deck integration and notebook allocation.

## Section and sources

- 20 frames. Start with the centered **Part 1 — Agents and function tools** divider, then the LLM/agent comparison. Exact current IDs/order are in [preview-manifest.json](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part1/preview-manifest.json).
- Editable audience copy is in [content/introduction.html](content/introduction.html) and [content/slides.html](content/slides.html). The HTML preview is derived and self-contained.
- Preserve the numbered four-step tool exchange and six-step shopping walkthrough from [content/sequences.json](content/sequences.json) and their builder helper/styles.
- Preserve `part0-agent` and `part0-loop` as actual Part 1 frames. The first is the early static loop; the second is the final result-to-model step after the former dense explanation was split. Do not import Part 0 bookmark redirects into the integrated deck.
- The framework comparison keeps the takeaway and all five actual-logo alternatives in its right-hand column. ADK is the selected implementation. Official unmodified logo sources/hashes are in [assets/framework-logos.json](assets/framework-logos.json).
- Keep the accepted Workshop theme, original crew art, selectable highlighted code, theme controls, notes and recorded-capture dialogs. Renumber footers only when integrating the full deck.

## Code and evidence contract

The source is [the archived product notebook](https://github.com/npatta01/adk-agent/blob/de2376cd99a0239925d5b057b14155d353c1e95b/future/product/notebooks/02_product_function_tools_phoenix.ipynb) with `workshop/catalog.py`. `search_products` accepts only `query`; `get_product_details` receives a product ID from returned search data. Reuse the same `function_tools_runner` and session across both turns. `workshop.run_agent()` creates a new runner per call and cannot replace that retained conversation.

The notebook uses direct Gemini; shared-workshop OpenRouter alignment remains with the notebook owner. Keep visible code faithful to the selected notebook until that owner resolves it. Tracing begins in Part 0 and continues here.

All shown tool calls, result fields, model answers and Phoenix captures are saved historical evidence. Printed candidate/detail dictionaries are truncated; the model shortlist/comparison is not a claim of current catalog values or a complete grounding check. No new model, catalog or telemetry run was performed. Broader ecommerce examples include order details/status, but no order tool was added to the TV agent. Part 2 reuses the familiar shopping task with MCP and Skills; durable preferences and evaluation remain later lessons.

## Rebuild and verification

Run `python3 build_preview.py` from this directory. It reads only the bounded local source snapshot. The optional `prepare_sources.py` needs the full repository and is not part of normal rebuilds.

The saved preview passed 360 offline layout/theme checks across 20 frames, six viewports and three themes, plus navigation, source/art/logo fidelity, numbered routes, capture dialogs, print and system appearance. The complete bundle rebuilt byte-for-byte identically outside the repository. [verification.json](verification.json) records the exact HTML hash. Representative screenshots/contact sheet are included; the verifier regenerates the full screenshot set locally. Earlier review archives remain in the shared local checkout and are excluded from this PR.

No shared main-deck builder/source, other section, notebook, runtime, service or infrastructure change is included. This PR does not merge or deploy the section.
