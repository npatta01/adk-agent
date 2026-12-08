# Part 0 standalone preview

**Objective:** deliver the user-requested six-slide, LLM-only Part 0 preview using the accepted Workshop Trail style.

**Current scope and authorization:** the user confirmed that former slides 6 and 7 belong in Part 1, then explicitly requested their removal from this preview and an LLM-only notebook handoff covering history, tokens and tracing. Visual acceptance remains pending.

**Ownership:** only this `part0/` bundle, the assigned `../slides/content/part0-outline.md` and optional review note. Preserve concurrent work. No Part 1/shared-plan/main-deck/notebook/runtime/service/infra edits.

## Completed

- [x] Preserve the two transferred frames under `transfers/`: original IDs, exact outline/Notes, rendered editable section fragments, renderer fragment and style snapshot.
- [x] Remove those sections from the active outline, HTML, manifest sequence and chooser. Keep the five retained teaching frames and their IDs.
- [x] Make the notebook handoff: direct LLM call → follow-up with retained history → inspect per-call input/output tokens and traces. Keep the provided-cell instruction and Part 1 transition; omit the no-tool ADK activity.
- [x] Keep source/preparation and timing in Notes. Retained concept targets total 2:15; activity target remains 4:00, subject to rehearsal and parent reconciliation.
- [x] Redirect old standalone bookmarks for the transferred slides to the current handoff. Main-deck integration must preserve the actual transferred IDs in Part 1 rather than adopt these local redirects.
- [x] Verify six frames across three themes and seven widths, including 866 × 889, and inspect the notebook at the review viewport, phone width and in dark mode.

## Verification

All 126 offline frame/theme/viewport checks pass with zero layout/contrast issues, JavaScript errors or HTTP requests. Checks include the six-frame boundary, LLM-only activity, history prompt, usage/trace labels, transferred-source preservation, code copying, artwork, old bookmarks, navigation, chooser, Notes, system appearance and print. The permanent receipt also records source alignment, portability, unchanged accepted theme/art and the scoped credential-pattern check.

The removed frames are preserved references for Part 1, not a newly implemented or accepted Part 1 preview. No image/video production is needed. Retired movie assets remain local and are not used.

## Next action and dependencies

Review the six-slide HTML with the user. The already-authorized parent chat has received the updated preview status and transfer paths. Notebook implementation/captures, final entry point, rehearsal and main integration remain with their owners. Do not retry the previously blocked in-app file-tab access; deliver the verified local HTML for normal reload/reopen.


## PR created — 2026-12-01

At the user's explicit request, [PR #27](https://github.com/npatta01/adk-agent/pull/27) saves the six-slide Part 0 bundle, the owned outline/review files and the Part 1 transfer references. Branch `codex/pydata-part0-slides-20261201`, commit `8b4d406822fe795f6d619532b1787294a95b07a2`, based on main `4429a275ae87bd6587cbec50aecfb59efdebf09f`. The clean checkout passes all 126 offline checks and reproduces the reviewed HTML. The PR is open and mergeable/CLEAN; no merge was performed. The main chat has received the link and scope/validation handoff.

The isolated clean checkout is `.worktrees/part0-pr-checkout`; managed-worktree creation stalled before checkout, so a local clean clone was used. Shared working files and staging were not changed. Retired media and unrelated concurrent work are excluded from the PR. Reconcile the original untracked copies before syncing a future merge.
