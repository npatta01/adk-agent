# Part 4 — Diagnose and evaluate

[Earlier main preview](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part4/preview/part4-preview.html) · [Start at the answer example](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part4/preview/opening.html) · [Optional supporting walkthrough](preview/supporting-walkthrough.html) · [Industry sources](review/industry-evaluation-sources.md).

**Current revision — 2026-12-10:** The seven-slide chapter includes two valid TV recommendations, a pair of responses with the same meaning, valid trajectories, the availability gap, generic checks, and the Notebook 5 handoff. The eight supporting frames remain outside normal main navigation. This is a reviewable revision, not full-section approval.

1. Diagnose and evaluate
2. Different agent answers can be valid
3. Same answer, different wording
4. Different agent trajectories can be valid
5. An agent answer can still be incomplete
6. What can we check in a run?
7. Notebook 5 · `05_evaluate.ipynb`

The answer opener uses the earlier TCL 55Q51K ($248, 4.4★, 11,451 reviews) and Hisense 55M7SG ($318, 4.7★, 80 reviews) records. Its authored/human-label provenance is in Notes. The historical availability omission is on slide 5. Slide 6 gives framework-independent check questions. Slide 7 follows the Notebook 1 handoff layout. The original 13-frame source/preview is preserved under review/before-five-slide-core-2026-12-06/.

## Supporting material and preparation

content/supporting-slides.html owns the eight optional frames: code checks, LLM rubric/verdict, cases, recovery, evaluator controls and results. Its separate preview has a return link to main slide 6. Existing slide-ID bookmarks route to the appropriate preview. The Workshop shell, art, themes, selectable code and Notes remain.

The complete offline content/examples/validate_detail_call.py checks required detail calls and returned-ID membership. Three negative controls fail as expected, and reversing the two valid independent calls passes. These checks concern invocation requests, not successful returned records or overall task success.

The submitted tutorial still promises a small LLM evaluator. Prepare that actual notebook demonstration and capture its input/rubric/reason before delivery; the supporting verdict remains illustrative. This content work does not run the shopping agent or judge, implement notebooks, certify ADK Web/TLJH or resolve timing.

## Build and limits

```
python3 build_preview.py
python3 verify_sources.py
```

Source/label/hash checks, offline grader controls and byte-identical portable rebuilds of all four entries pass. See verification.json and review/five-slide-core-revision.json. Browser rendering remains unverified under the earlier local-file policy rejection; no alternate browser route is attempted. Source checks do not establish appearance or interactions.

Only part4/ and the two owned Part 4 outline/review files change. The parent retains shared-deck integration and timing. No new advisor, model, catalog, telemetry or credential action occurs. Everything stays local/private.

## Requested save point — 2026-12-06

The user requested a scoped PR and handoff to the main slides chat. See [HANDOFF.md](HANDOFF.md) for the six main IDs, optional-support boundary and remaining evaluator preparation. This authorizes saving the section in the existing private repository; it does not request a merge or main-deck integration here. Current sources/previews and the two selected review notes are packaged. Historical preview snapshots and advisor logs remain local under ignored review/ paths.

[PR #34](https://github.com/npatta01/adk-agent/pull/34) is open and unmerged. Its 29-file scope was checked against the package, and the isolated worktree reproduces the source previews exactly.
