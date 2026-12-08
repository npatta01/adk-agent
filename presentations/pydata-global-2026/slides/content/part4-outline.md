# Part 4 — Diagnose and evaluate

**Shorter core proposed — 2026-12-06.** The user explicitly questions slides 6–13 and considers ending at slide 5. The [main preview](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part4/preview/part4-preview.html) now has five frames. The remaining eight are in a separate [supporting walkthrough](../sections/part4/preview/supporting-walkthrough.html). This is a reviewable revision, not final approval or a new timing commitment.

## Main teaching story

**Valid answers → valid trajectories → incomplete answers → choose checks.**

| Frame | Audience-facing title | Purpose |
| --- | --- | --- |
| 1 | Diagnose and evaluate | Transition from running the familiar shopping agent to checking requirements. |
| 2 | Different agent answers can be valid | Two authored ways to acknowledge missing availability; same evidence requirement. |
| 3 | Different agent trajectories can be valid | Two schematic orders for independent detail lookups; same dependencies. |
| 4 | An agent answer can still be incomplete | The complete historical TV comparison omits requested availability. |
| 5 | Choose a check for each requirement | Final answer, trajectory and interaction; example code/rubric choices. |

Audience-facing text and diagrams in these five frames are preserved. The matched pair at 2–3 remains. The unit-test detour stays removed. Slide 5 can close the explanation; no separate library/metric survey is added.

## Notes and optional reading

Slide 5’s Notes link [DoorDash’s evaluation account](https://careersatdoordash.com/blog/building-ask-doordash-part-three-evaluation/), [Spotify’s verifier/judge account](https://engineering.atspotify.com/2025/12/feedback-loops-background-coding-agents-part-3), and official ADK/DeepEval/Phoenix primitives. Verified claims, dates and limits are captured in [the local source matrix](../sections/part4/review/industry-evaluation-sources.md). These are company-reported examples and documented capabilities, not tested workshop integrations or independent accuracy results.

Suggested closing cue: “These checks can be automated. We still have to define what success means for our agent.” The optional supporting walkthrough preserves code invocation checks, judge input/rubric/verdict, cases/recovery, judge controls and findings without adding them to normal main navigation.

## Notebook handoff still required

The attendee promise includes a small actual LLM evaluator. Keep a supplied case, a Python check and an actual LLM rubric/input/output/reason in the notebook handoff; compare the reason against the record. That remains preparation outside this chat. Neither an illustrative supporting verdict nor framework links fulfill the runnable demonstration. No notebook or infrastructure implementation is performed here.

## Evidence boundaries and verification

Use the selected two-turn TV story and actual tool contracts. Independent detail calls can swap; exact order is required only where the task depends on it. Do not send the comparison follow-up after an empty result. The historical full answer establishes the narrow coverage omission; selected table rows alone do not. Authored missing-data examples are not recovered tool payloads, and a judge verdict is fallible.

Current source is part4/content/slides.html (main) and part4/content/supporting-slides.html (supporting). The earlier 13-frame version is retained under part4/review/before-five-slide-core-2026-12-06/. Source/hash/label checks, offline grader controls and portable builds pass; see [verification](../sections/part4/verification.json). Browser appearance/interaction remain unverified under the earlier file-policy denial, with no workaround attempted. Parent-owned timing, integration and rehearsal remain open. No new model, catalog, judge, advisor or telemetry call occurs; everything stays local/private.
