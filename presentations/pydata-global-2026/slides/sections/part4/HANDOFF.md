# Parent two-story integration — 2026-12-06

Current source includes the user-requested TV/milk cohesion and relevant action art. Canonical attendee notebooks are in ../notebooks/. The parent rehearsal executed all six notebooks in a disposable Hub snapshot and retrieved exact task traces; see ../notebooks/rehearsal-verification.json. The milk catalog/profile are explicit teaching fixtures, and supporting judge output remains illustrative. Original section-approval records below are historical; browser layout, actual deployment/access and overall pacing are not certified by this integration.

# Part 4 handoff

[PR #34](https://github.com/npatta01/adk-agent/pull/34) · branch `codex/pydata-part4-slides-20261206` · open and unmerged.

The user requested a scoped PR and handoff to the main slides chat on 2026-12-06. This saves the current section; it does not merge or integrate the full deck.

## Main sequence

| Order | Stable ID | Title |
| --- | --- | --- |
| 1 | part4-section | Diagnose and evaluate |
| 2 | part4-evaluation | Different agent answers can be valid |
| 3 | part4-same-meaning | Same answer, different wording |
| 4 | part4-variation | Different agent trajectories can be valid |
| 5 | part4-evidence | An agent answer can still be incomplete |
| 6 | part4-checks | What can we check in a run? |
| 7 | part4-criteria | Notebook 5 · `05_evaluate.ipynb` |

The main sequence has seven frames. The eight optional frames remain in content/supporting-slides.html and preview/supporting-walkthrough.html; do not append them to the main lesson automatically. Final wording, integration and timing remain subject to the main review.

## Preserve during integration

- Use content/slides.html, src/evaluation.css, build_preview.py and preview-manifest.json as the source package. The HTML preview is a derived offline viewing copy.
- Preserve the TV recommendation pair at slide 2, the same-meaning answer pair at slide 3, the matched trajectory pair at slide 4, the historical coverage example at slide 5, generic checks at slide 6, and the Notebook 5 handoff at slide 7. The unit-test detour and visible framework class names are removed from the audience sequence.
- Keep the Workshop shell, approved robot artwork, selectable text/code, themes, Notes, stable IDs and navigation. Supporting preview links and bookmark redirects are section-relative and need deliberate handling in the combined deck.
- Slide 6’s Notes contain generic verification approaches and the compact source matrix is review/industry-evaluation-sources.md; no extra framework survey slide is required. Slide 7’s Notes retain the six cases, constraints and optional supporting walkthrough.
- Keep the selected two-turn TV request and local/MCP tool names distinct. Alternative independent lookup order is valid. An empty result alone does not establish agent failure.

## Validation and remaining preparation

python3 build_preview.py and python3 verify_sources.py check seven main and eight supporting frames, source/preview hashes, labels, offline resources and portable identical builds. node --check src/deck.js checks JavaScript syntax. The offline Python grader rejects wrong tools, missing required calls and unreturned IDs; reversing the two valid independent calls passes.

Those checks do not certify browser appearance or interactions. Browser rendering remains unverified following the earlier local-file policy rejection; no alternate route was attempted.

The historical answer supports the narrow finding that requested availability was omitted from the complete saved comparison. Its full tool payloads are abbreviated; do not imply a verified grounding pass. Authored fixtures, illustrative judge outputs and historical output retain distinct labels.

The submitted tutorial still promises a small actual LLM evaluator. Its notebook case/input/rubric/verdict/reason remains preparation outside this content chat. Shortening the slides does not fulfill that demonstration. No live shopping-agent, catalog, judge or telemetry call was performed. ADK Web/TLJH testing remains in its separate chat.

## PR scope and local history

Only part4/ and slides/content/part4-outline.md plus part4-review.md belong in this PR. The main chat retains shared-deck integration, notebook allocation and timing. Other section sources, notebooks, runtime, services and dependencies are unchanged.

Current sources, four preview entries, bounded evidence, verification and two selected review notes are packaged. Superseded preview snapshots and advisor logs stay local under the ignored review/ paths; references to them in the chronological review record describe local history, not packaged files. No merge or public-site publication is requested.
