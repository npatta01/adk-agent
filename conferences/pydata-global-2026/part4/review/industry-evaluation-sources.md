# Short ending: industry examples and evaluation tools

Checked 2026-12-06. Private Part 4 preparation; no model or catalog calls.

## Recommendation for this tutorial

End the core slides at **5 — Choose a check for each requirement**. The opening already explains valid answer variation, valid action paths and incomplete answers. A metric catalog would add another lesson. Framework links and the two industry examples below fit in Notes and further reading.

Suggested spoken close: “These checks can be automated. We still have to define what success means for our agent.”

Keep a small notebook demonstration of a Python check and an actual LLM rubric, with input, reason and evidence. That demonstration remains preparation; an illustrative verdict does not fulfill it. Former slides 6–13 are optional supporting material.

## Verified first-party examples

| Source and evidence type | Useful mechanism or criteria | Limit and teaching use |
| --- | --- | --- |
| [DoorDash — Ask DoorDash, Part 3: Evaluation](https://careersatdoordash.com/blog/building-ask-doordash-part-three-evaluation/), 2026-06-30. Company engineering account of its deployed assistant. | Task-specific criteria include constraints, requested shopping-list actions, item relevance, variety and truthful claims. The judge uses conversation and relevant tool evidence, is calibrated on human labels, and skips inapplicable criteria. | Company-reported practice. Fixed tool responses support repeatable scenarios, not identical model outputs. Closest match to the shopping lesson; no reported performance numbers adopted. |
| [Spotify — Honk, Part 3: Feedback loops](https://engineering.atspotify.com/2025/12/feedback-loops-background-coding-agents-part-3), 2025-12-09. Company engineering account of background coding agents. | Format/build/test verifiers run before an LLM reviews the proposed diff against the original request to catch scope drift. | Coding-agent feedback during execution, rather than a shopping evaluation benchmark. The authors explicitly say they had not yet evaluated their judge. Useful evidence for combining code checks and semantic judgment, not proof of judge accuracy. |

## Verified framework primitives

Official documentation accessed 2026-12-06. This is a narrow capability check, not a maintenance ranking or a tested workshop integration.

| Tool | Documented support relevant here | Boundary |
| --- | --- | --- |
| [Google ADK criteria](https://adk.dev/evaluate/criteria/) | Expected tool-call matching with exact, in-order or any-order modes; LLM rubrics for answer, tool use and multi-turn trajectory quality. | Choose the matching policy required by the task. No local judge-provider or ADK Web claim follows from documentation. |
| [DeepEval Tool Correctness](https://deepeval.com/docs/metrics-tool-correctness) and [G-Eval](https://deepeval.com/docs/metrics-llm-evals) | Reference tool-call matching, optional arguments/order constraints, and custom LLM evaluation criteria. | Tool correctness also has an LLM selection check when available tools are supplied. Avoid calling the entire metric purely deterministic. |
| [Phoenix experiment evaluators](https://arize.com/docs/phoenix/datasets-and-experiments/how-to-experiments/using-evaluators) | Code functions and LLM judges can grade experiment runs. | The relevant records must reach each evaluator. Documentation does not certify this workshop's score-to-trace display or multi-user deployment. |

## What we infer for the slides

Slide 5 can close the explanation without extra framework slides. Sources support defining criteria from the application and combining complementary graders. They do not supply one universal agent-quality score. Human feedback, observed interaction and explicit rubrics should remain distinct from an inferred “frustration” score.

The earlier code/judge/recovery walkthrough remains available separately, with authored data and illustrative outputs labeled. No main-deck count, section timing or notebook implementation is approved by this source note.
