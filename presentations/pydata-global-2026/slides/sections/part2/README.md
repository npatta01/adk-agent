# Part 2: MCP and Skills

User-approved standalone section, 2026-12-04. See [HANDOFF.md](HANDOFF.md) for main-deck integration and preparation boundaries.

[Open the seven-slide HTML preview](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part2/preview/part2-preview.html)

1. MCP and Skills.
2. Two problems to solve.
3. Model Context Protocol (MCP).
4. Discover and call tools from Python.
5. Give the agent a reusable procedure.
6. Use the Skill with MCP tools.
7. Give ADK the Skill and the MCP tools.

Slide 4 now begins inside an initialized MCP session, displays discovered tool names and calls one tool. Connection setup is in Notes. The other six slides and approved-style robot are preserved. A concrete Skill file shows the reusable procedure. The diagram remains on slide 6; ADK wiring has its own slide 7 with larger 24px code.

Use arrow keys, **Slides**, **Notes** and the theme controls. Text and highlighted code are selectable. On a phone, swipe code horizontally or focus it and use the arrow keys. The HTML embeds all viewing assets for offline use.

## Edit and rebuild

- Layout/copy: [content/slides.html](content/slides.html); styling: [src/part2.css](src/part2.css).
- Canonical code and Skill: [content/examples/](content/examples/README.md). Edit these files; `python3 build_preview.py` refreshes the syntax-checked excerpts and HTML. `content/snippets.json` is generated.
- Browser checks: `node verify_preview.cjs`; set `PLAYWRIGHT_MODULE` and `BROWSER_PATH` for the installed runtime.
- Scope: [PLAN.md](PLAN.md). Provenance: [sources.json](sources.json). Checks: [verification.json](verification.json).

The new teaching functions adapt repository source. Their complete setup, imports, cleanup and source references are in Notes. No agent model, catalog, MCP or evaluator call was executed; syntax and source checks do not certify Product notebook readiness. Existing Product exercise/helper and provider preparation gaps remain in the owned review record. No notebooks or runtime were changed.

Verified with **126 offline layout/theme checks**, plus controls, notes, exact displayed source, phone keyboard scrolling and print. No issues or network requests. Python syntax and actual server contracts pass; HTML and manifest rebuild byte-identically from a source-only temporary directory.

The preceding seven-slide version is preserved in [review/before-mcp-client-simplification/](review/before-mcp-client-simplification/review-context.json). The diagram and its illustrative flow are separate from the dedicated code slide. Artwork [prompt/provenance](assets/divider-agent-associate-v2-prompt.md) is retained.

PR packaging retains current source, active assets, the offline HTML and compact review receipts. Full historical previews/captures and superseded rasters remain local. `content/review-baseline.json` freezes approved source hashes; browser verification works without the historical files.
