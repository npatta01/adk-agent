# Part 1 — Agents and function tools

[Open the standalone HTML slides](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part1/preview/part1-preview.html) · [Integration handoff](HANDOFF.md)

This 20-frame local preview follows the five conceptual topics discussed in the Part 1 chat and a recorded two-turn TV-shopping example. The latest revision adds a centered Part 1 section title first, then uses actual framework/company logos and five alternatives on the framework slide, as requested on 2026-12-04. Visual/copy review remains open and separate from full-deck integration.

The comparison now includes model/tool/result icons. ADK is expanded as Agent Development Kit and introduced as Google's framework, with its actual logo. The shared-loop takeaway and five linked alternatives sit beneath ADK in the right-hand framework column: LangGraph, OpenAI Agents SDK, Microsoft Agent Framework, CrewAI and Pydantic AI. Shared **Step 1–4** headers connect the tool-exchange slides. A new working-example overview and shared **Step 1–6** headers connect definition, search, shortlist, details, comparison and trace. Original comment-target IDs and the preview path remain stable.

Use the arrow keys or **Slides** chooser to navigate. **Notes** contains presenter cues and source/preparation notes. Workshop, light, dark and system themes are available. Code stays selectable and has a copy control. The trace slide can open its original recorded Phoenix captures.

## Source and rebuilding

- Introduction copy/layouts: [content/introduction.html](content/introduction.html). Framework and worked-example copy: [content/slides.html](content/slides.html).
- Shared numbered routes: [content/sequences.json](content/sequences.json), rendered into the slide headers by the builder. Preserve this data/helper when integrating the section.
- Frozen transferred references: [content/transferred-slides.html](content/transferred-slides.html). `part0-agent` remains the full static loop; `part0-loop` is retained as the revised result-to-model frame after splitting its former dense exchange. Both remain real frame IDs.
- Sanitized local evidence: [assets/evidence/notebook-evidence.json](assets/evidence/notebook-evidence.json) and [assets/code-excerpts.json](assets/code-excerpts.json).
- Original approved artwork, icons and styles: [source provenance](assets/source-provenance.json).
- Unmodified official framework/company logos, source URLs and hashes: [framework-logos.json](assets/framework-logos.json). Assets are local and embedded in the HTML.
- Build: [build_preview.py](build_preview.py). Verification: [verify_preview.cjs](verify_preview.cjs).

From this directory:

```sh
python3 build_preview.py
node verify_preview.cjs
```

The build uses Python's standard library and only this bundle's source files. The HTML embeds its styles, scripts, artwork and captures, and needs no network connection. Browser verification uses Playwright; set `PLAYWRIGHT_MODULE` and optionally `BROWSER_PATH` when they are not installed at their default locations.

`prepare_sources.py` is an optional, explicit refresh of the bounded snapshot from the selected notebook/catalog source in the full repository. It reads saved sources/outputs and two PNG attachments; it does not execute notebook cells, load credentials or call any model/catalog/telemetry service. Rebuilding a reviewed preview does not silently refresh that snapshot.

## Evidence boundaries

The source notebook is [the archived product notebook](https://github.com/npatta01/adk-agent/blob/de2376cd99a0239925d5b057b14155d353c1e95b/future/product/notebooks/02_product_function_tools_phoenix.ipynb); the local catalog functions are in `workshop/catalog.py`.

Recorded tool requests, selected search-response fields, model answers and trace captures are labelled separately. The saved printed search response truncates its candidate dictionaries, and full printed detail responses are unavailable. The shortlist and comparison therefore remain labelled historical **model output**, not verified current catalog values or a grounding assessment. The preview never imports raw event/signature fields.

The selected notebook uses direct Gemini. Alignment with the shared OpenRouter preparation remains with the notebook owner. The two turns reuse one `function_tools_runner` and session. No new model/catalog/telemetry run is claimed, and no order tool has been added.

## Verification

[verification.json](verification.json) records 360 successful offline layout/theme checks across 20 slides at six viewport sizes, including the user's 1268×889 review viewport, plus numbered-route consistency/current-step labels, navigation, notes, code-copy/source fidelity, original-art hashes, transferred bookmarks, capture-dialog, print and system-theme checks. No page errors, layout issues or network requests were observed.

The complete revised source bundle also rebuilt byte-for-byte identically in a temporary directory outside the repository. The section title, actual framework logos, numbered headers, example overview and affected phone/dark views were inspected. Exact bytes and official links for all six logo assets were verified. See [review/contact-sheet.png](review/contact-sheet.png). The prior 18-frame source/receipt are archived under `review/revisions/2026-12-02-v2/`; the initial 14-frame record remains under `review/initial-preview/`. Current HTML is rebuilt at the original path.

Framework references were checked against the official [ADK](https://adk.dev/), [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) and [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) documentation on 2026-12-04. The framework slide now uses actual logos from official repositories/sites. Company marks identify the OpenAI and Microsoft offerings; the framework names remain selectable. See the local logo manifest for exact asset sources and hashes. Additional official references are [Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/overview), [CrewAI](https://docs.crewai.com/en/introduction) and [Pydantic AI](https://ai.pydantic.dev/).

No shared main-deck source, notebook, service or infrastructure was changed. The user authorized a PR in the existing private repository and a main-chat handoff on 2026-12-04. No public deployment or sharing change is included.

Earlier review archives stay in the shared local checkout and are excluded from the PR. The verifier regenerates the full screenshot set; the PR includes the current contact sheet and representative title/framework views.
