# Integrate approved Part 3 memory slides — 2026-12-06

## Objective and scope

The user requested a PR for the reviewed memory integration. Stack it on open source PR #32, commit 9e38940daefef8b0517632ca3b0e29998c3e2c42. Merge #32 first, then retarget this PR to main. Keep its diff limited to the parent slides/ package; canonical section sources, notebooks, infrastructure and other chats' work remain unchanged.

## Result

The combined deck has 59 frames: 51 section-owned frames, seven clickable contents pages and one in-progress evaluation marker. The five approved memory slides follow contents-part3 and replace part3-in-progress. Preserve their source copy, styling, assets, Notes and Illustrative comparison footer. Retired memory/DoorDash bookmarks resolve to real memory frames.

The renderer copies referenced WebP assets, pins the approved Part 3 preview hash, and derives pending counts from configuration. Contents links, the full slide index, Notes, copy/select, recorded captures, themes, keyboard navigation and print remain available.

## Validation

The reviewed shared assembly passed 1,062 offline layout cases, 459 standalone-section comparisons, all 49 contents links and nine additional menu cases. The clean PR package also passed the full browser/menu checks, source-only portability and equality with the reviewed render apart from source-fingerprint metadata. Exact receipts and visual checks live in review/current-assembly/ and VERIFICATION.md.

## Delivery boundaries and next action

The Oatly comparison is illustrative. Before a live demo, fix the request, catalog, instructions and model across fresh chats for the same shopper, toggle retrieval, and inspect the fact sent to the model and selected item. Either run may select Oatly. No live memory/model/evaluator run or notebook/runtime/service change is part of this PR. Evaluation and the 90-minute rehearsal remain preparation work. The Part 0 divider wording follow-up from PR #31 remains with its owning section.

Review the integration after source PR #32; merge in that order. Keep the isolated checkout for feedback and preserve the shared checkout's local review history and legacy render modes.
