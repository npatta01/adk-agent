# Part 0 review and preview

## December 10 sequence revision

The combined deck and standalone preview pair each turn’s diagram with its Python example, followed by Notebook 1. The first diagram introduces the input roles, token definition, example counts, and saved exchange. The second Python slide spells out the four messages it sends. The assistant entry uses the reply from the first call, with an example value shown below the code. Former `part0-call` and `part0-request` bookmarks open `part0-history`.

The standalone preview passed 105 checks across seven viewport widths and three themes. The combined deck passed its source and repeat-build checks, including the new order and the bookmark alias.

## December 1 standalone review

**Status at that review:** the requested six-slide Part 0 preview is implemented and verified. The former agent/tool slides have moved out of the active sequence, and the notebook handoff is LLM-only. Visual acceptance and notebook implementation remain separate.

## December 1 deliverable

[Six-slide standalone HTML](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part0/preview/part0-preview.html), with [source/rebuild instructions](../sections/part0/README.md) and a [verification receipt](../sections/part0/verification.json). The canonical outline and the standalone source snapshot match.

December 1 IDs/order: `part0-call`, `part0-request`, `part0-code`, `part0-history`, `part0-history-turn2`, `part0-notebook`.

## Confirmed boundary applied

The user explicitly moved former slide 6 (`part0-agent`, An LLM agent runs a loop) and slide 7 (`part0-loop`, What happens between model calls?) to Part 1, requested parent notification, then asked this chat to remove them from the Part 0 preview. The parent was notified of the decision; its NOTEBOOK-ALLOCATION.md and AGENTS.md reflect the LLM-only first notebook and first function-tool ADK agent in Part 1. After this update, the already-authorized parent chat was also sent the six-frame preview status and new transfer-source paths.

Both transferred frames are preserved in [the transfer reference](../sections/part0/transfers/README.md): exact outline and Notes, editable rendered section fragments, original Python rendering fragment and a frozen style snapshot. Keep their stable IDs when importing them into Part 1. Introductory sentences stay in Notes on the transferred overview; its visible content is the title and enlarged static diagram. The detailed tool frame retains separately bordered instruction/tool-definition inputs and the actual query-only search contract. No Part 1 file or shared integration record is edited by this chat.

The current standalone Part 0 redirects old links to those removed IDs to the notebook handoff. Those local aliases must not be copied into the main deck, where the actual IDs belong to Part 1.

## Revised notebook handoff

The visible activity now asks participants to run supplied cells in order:

1. Make an LLM call using the ecommerce instruction and What does 4K mean? question.
2. Send How does that compare with 1080p? with the earlier conversation retained.
3. Inspect each call's input, response and input/output token counts in its trace.

The Next line says Build an agent with Python function tools in Part 1. The separate no-tool ADK exercise is omitted. This is slide copy only: no notebook cells, tracing setup, usage capture or live model output have been implemented or verified here.

## Preserved review decisions

- The first five teaching frames retain their reviewed wording and IDs, including separate static Turn 1 / Turn 2 explanations.
- Labelled LLM blocks replace the rejected brain icon. No media/animation or recurring illustrative captions are embedded.
- Round 20/30 and 60-token examples remain explicitly labelled; the notebook should inspect reported usage, not reproduce those numbers.
- The exact approved shopping crew appears only on the notebook handoff. Code remains selectable, highlighted and copyable; Notes, themes and responsive layouts remain.
- Notebook 0 remains environment validation. This preview does not add a setup/code walkthrough or duplicate the approved Part 0 divider.

## Verification

All 126 offline frame/theme/viewport checks pass for six frames across three themes and seven widths, including 866 × 889 and 390-pixel phone width. No layout/contrast issues, JavaScript errors or HTTP requests occurred. The exact six-frame sequence, absence of the transferred sections, LLM-only activity, retained-history follow-up, token/trace labels, transfer files, old-link redirects, code/art fidelity, navigation, chooser, Notes, system appearance and print were checked. The notebook was visually inspected at the review viewport, phone width and in dark mode. Portability, source alignment, accepted theme/art hashes and the scoped credential-pattern scan are recorded in the permanent receipt.

The earlier Browser Use attempt to refresh the in-app file tab was blocked by file URL policy and was not retried or bypassed. Fresh headless offline checks pass; the user can reload/reopen the local file normally.

## Timing and dependencies

The retained per-slide targets total 2:15; the notebook activity keeps a provisional 4:00 target, for 6:15 in this section. These targets are unrehearsed. The parent owns reconciliation of the transferred 0:30 and 1:15 material, overall workshop timing, notebook allocation and main-deck integration.

The notebook owner must still supply the final filename/link, complete two-call/history cells, direct-call tracing and separate usage capture. Tracing starts with the first LLM run and continues through the later agent activities. No live model/catalog request, credential access, paid generation, publication or sharing change is part of this update. Only assigned Part 0 sources and its review record are edited.


## PR save point — 2026-12-01

The user requested a PR and main-chat handoff. [PR #27](https://github.com/npatta01/adk-agent/pull/27) saves the six-frame source at commit `8b4d406822fe795f6d619532b1787294a95b07a2`. It includes only the Part 0 bundle and this section's two outline/review files, with the preserved Part 1 transfer references; retired media and unrelated edits are excluded. Fresh clean-checkout verification passes all 126 offline checks. The PR is open, non-draft and mergeable/CLEAN, not merged. Its link, exact commit, source paths and validation were sent to the already-authorized main chat.
