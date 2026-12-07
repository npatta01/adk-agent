# PyData workshop review deck

Open [the latest 65-slide compact preview](pydata-shopping-agent-20261206-feedback-6.html#opening-title) (4.57 MB). [Canonical compact copy](pydata-shopping-agent-preview.html#opening-title) has the same bytes; [full-quality current HTML](pydata-shopping-agent.html#opening-title) retains the original image resolution.

| Slides | Chapter | Contents |
| --- | --- | --- |
| 1–8 | Setup | 5 |
| 9–16 | LLM calls and context | 9 |
| 17–29 | Agents and function tools | 17 |
| 30–39 | Agent flow · TV journey | 30 |
| 40–48 | MCP and Skills | 40 |
| 49–54 | Memory and personalization | 49 |
| 55–60 | Diagnose and evaluate | 55 |
| 61–65 | Conclusion and questions | 61 |

This three-comment revision replaces the human with an expert fox on the audience slide and returns to that fox for Q&A. The requested advisor critique led to a new MCP/Skills composition: one open editable Search guidance card beside the familiar robot on a shared workbench, with separate server/tool-call/result lanes. The handheld book is removed. The large Conclusion checkout remains intact. The other 62 slides, code, evidence, stable IDs and reference URLs are preserved.

See [the feedback map and artwork prompts](FEEDBACK-REVISION-6.md), [advisor critique](review/feedback-6-20261206/advisor-synthesis.md), [the complete outline](DECK-MAP.md), [verification](VERIFICATION.md) and [workshop materials](WORKSHOP-MATERIALS.md). Earlier dated files remain historical reviews. Original source artwork stays intact; large illustrations are compressed only in the compact delivery copy. Automated browser rendering remains unverified under the existing local-deck boundary.

## Source and build

Sibling section directories own the editable copy, code, CSS and art. assembly.json owns routes, counts and source pins. Rendered HTML and dated review copies are derived. Original section approvals and earlier art remain historical; this is a new review revision.

    python3 build.py --compact
    python3 scripts/verify_assembly_sources.py
    python3 scripts/verify_two_story.py

The compact option uses Pillow for image encoding; the normal full-quality build remains available with `python3 build.py`.

The deck keeps Notes, all eight chapter routes, themes, highlighted/selectable code and recorded captures. The removed basics-prerequisites bookmark redirects to opening-audience. Part 4 keeps five main and eight separate supporting frames.

## Notebook 0 handoff

The approved current Notebook 0 comes from [PR #37](https://github.com/npatta01/adk-agent/pull/37): four cells, 17 visible code lines, with notebook0_utils.py beside it. Its main-based snapshot ran in 13.15 seconds and confirmed the exact model trace before printing the final green check. The earlier eight-check scores describe retired versions. PR #37 is merged and synced locally at 9b41133. The four tracked Notebook 0 files match main; deployment remains separate. Teaching notebooks 01–05 and their execution receipts belong to the separate notebook review workstream; see ../WORKSTREAMS.md.

Browser appearance/interactions remain unverified under the existing local-file policy boundary. No alternate browser route or headless workaround was attempted. Actual attendee launch/access, deployment and whole-session pacing remain separate workshop preparation.
