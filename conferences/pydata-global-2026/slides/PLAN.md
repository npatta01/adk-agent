# Combined PyData deck save point — 2026-12-05

## Objective and scope

Save the requested assembled deck with the clickable contents navigation. The user requested a PR after reviewing the local preview. Base this package on current main; preserve the shared checkout and independent section work.

The package contains the integration renderer, route model, controls/styles, opening presenter-cue data, two in-progress markers, generated offline HTML/configuration, logical deck map, focused documentation, verification scripts and compact review evidence. Section-owned sources already merged on main are reused without edits. Older drafts, research archives, other chats' unfinished lesson files, notebooks, runtime/services and infrastructure are excluded.

## Decisions

- Keep the current opening, Parts 0–2 and closing in sequence. Memory and diagnosis/evaluation have one clearly marked review slot each.
- Replace the opening agenda in the combined deck with clickable contents before Setup. Insert matching contents before each later section, highlighting that topic. Preserve existing section dividers and real IDs.
- Keep one shared toolbar with Contents, All slides, Notes, themes, copy/selection and recorded-capture controls. Preserve accepted section geometry and code/art; document the two narrow-phone adjustments.
- Build from editable section sources in temporary copies and check against each standalone preview. Do not turn rendered HTML into canonical source or mutate owning sections during assembly.
- Package the current build entry point only; historical local rendering modes are outside this PR.

## Status and evidence

The reviewed deck has 55 frames: 46 section-owned frames, seven contents frames and two in-progress slots. The clean package passed 990 offline layout checks, 414 section-reference comparisons, all 49 on-slide section links and nine additional menu cases. A source-only rebuild outside the repository reproduces its HTML and manifest byte-for-byte. Its render matches the reviewed deck; the HTML differs only in source-fingerprint metadata and a Notes-title fallback for frames without timing labels. All 108 snapshotted shared-checkout files remain byte-identical. Exact receipts are in review/current-assembly/. VERIFICATION.md distinguishes rendering checks from workshop execution.

## Review follow-up

The read-only integration review found no remaining implementation blockers after the Notes-title fallback. The independently owned opening divider still says “Part 0 — LLM calls and agents”, while the current lesson and navigation are LLM-only calls/context. Preserve that merged source copy in this save-point PR; reconcile the label in the next owning-section/cohesion pass. See review/current-assembly/review.json.

## Next action

Review and merge this save point. Continue the memory/evaluation lessons in their owning chats, then integrate the accepted sections and reconcile agenda/recap and the 90-minute budget. Prepare and rehearse the notebooks and attendee environment separately. No merge, deployment or live model/tool/evaluator run is part of this PR request.
