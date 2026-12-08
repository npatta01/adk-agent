# Part 2 handoff

[PR #29](https://github.com/npatta01/adk-agent/pull/29) · branch `codex/pydata-part2-slides-20261204`

The user approved the seven-slide section on 2026-12-04 and requested its PR
and handoff to the main slides chat. Approval covers this standalone section;
the PR does not integrate the full deck or certify notebook execution.

## Accepted sequence

| Order | Stable ID | Title |
| --- | --- | --- |
| 1 | part2-section | MCP and Skills |
| 2 | part2-implementation | Two problems to solve |
| 3 | part2-mcp | Model Context Protocol (MCP) |
| 4 | part2-mcp-python | Discover and call tools from Python |
| 5 | part2-skills | Give the agent a reusable procedure |
| 6 | part2-skill-mcp | Use the Skill with MCP tools |
| 7 | part2-adk | Give ADK the Skill and the MCP tools |

## Preserve during integration

- Evolve Part 1's existing function-tool agent; do not replay agents or function calling.
- Keep both motivations: client integration maintenance and reusable capability guidance.
- Skills guide the same agent; MCP supplies server-provided tool access. These compose.
- Slide 4 starts inside an initialized MCP session, prints discovered tool names,
  then calls one. Full connection setup is in Notes.
- Keep slide 6's diagram separate from slide 7's large 24px ADK code.
- Preserve the approved-style blue-vest/khaki robot, stable IDs, syntax highlighting,
  selectable text, theme chooser, keyboard controls and phone code scrolling.
- The HTML is a standalone derived preview. Use content/slides.html, src/part2.css,
  content/examples/ and build_preview.py as integration sources; retain source notes.

## Validation and preparation boundary

The section passes 126 offline layout/theme checks across seven slides, six
viewports and three themes, plus controls, Notes, exact code, phone keyboard
scrolling and print. The HTML and manifest rebuild byte-identically from source.
content/review-baseline.json freezes approved source hashes so clean-checkout
verification does not depend on local historical previews. Only compact historical
review-context receipts are packaged; superseded rasters and generated captures stay local.

The Python examples compile and use the actual query-only Product interfaces.
They are slide teaching sources, adapted from the current MCP service and Order
ADK wiring. No live Product model/catalog/MCP/evaluator run was performed.
Product notebook/helper, provider, Skill activation and cleanup rehearsal remain
with the notebook owners; the existing Code Mode solution is a distinct path.
Preserve the original two TV-shopping turns for any eventual comparison.

## PR scope

Only part2/ and slides/content/part2-outline.md plus part2-review.md belong in
this PR. Shared renderer/plans, other sections, notebooks, services and dependencies
are unchanged. The main chat owns integration; no merge is requested by this handoff.
