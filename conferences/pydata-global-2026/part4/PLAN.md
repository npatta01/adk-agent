# Part 4 preview plan

**Goal:** A short evaluation/validation lesson in editable, private HTML matching the workshop deck.
**Source:** ../slides/content/part4-outline.md. The user authorized standalone previews on 2026-12-05; latest feedback explicitly considers ending the section after slide 5.
**Ownership:** Only part4/ and the two owned slides/content/part4-{outline,review}.md files. Preserve concurrent edits elsewhere; no main integration, notebooks, services, runtime or live model/catalog/judge calls. On 2026-12-06 the user explicitly requested a scoped PR and main-chat handoff; commits and a branch push to the existing private repository are authorized for that save point. No merge or public-site publication is requested.

## Current decision for review — 2026-12-06

The main sequence now has five slides: transition → valid answers → valid trajectories → incomplete answer → choose checks. Preserve their audience-facing content. Move former slides 6–13 into a separate eight-frame supporting walkthrough with a return path. Put verified industry examples and framework links in slide 5’s Notes; avoid adding another catalog of metrics.

The core lesson is shorter, but the small actual LLM evaluator remains a promised notebook demonstration. A captured input/rubric/verdict is still preparation. The authored supporting verdict is not an executed result. No new time allocation is inferred.

## Work and evidence

- [x] Preserve the prior 13-frame sources/preview and review records in review/before-five-slide-core-2026-12-06/.
- [x] Separate main and supporting sources/navigation while preserving stable IDs, Workshop shell, art, themes, code and Notes.
- [x] Check first-party DoorDash/Spotify accounts and current official ADK/DeepEval/Phoenix evaluation documentation; capture a bounded source matrix in review/industry-evaluation-sources.md.
- [x] Verify five main/eight supporting frames, evidence labels, source/preview hashes, offline grader controls, return links, JavaScript syntax and portable byte-identical builds.
- [ ] Inspect desktop/phone rendering, themes, keyboard/copy/Notes and print when permitted. Browser file navigation was denied; no workaround is attempted.
- [ ] Notebook owner: prepare actual evaluator demonstration and captured evidence. Outside this chat’s implementation scope.
- [ ] User review of the shorter section; parent reconciliation/integration and rehearsal afterward.

## Boundaries to preserve

Valid alternatives must not fail an unnecessarily exact trajectory or reference answer. Keep historical evidence separate from authored fixtures and judge illustrations. An empty search can have correct recovery. Tool-call requests do not establish successful results or grounded final claims. Source and portable-build checks do not establish rendered appearance, deployed integration, evaluator accuracy or reliability.

## PR save point — 2026-12-06

[PR #34](https://github.com/npatta01/adk-agent/pull/34) is open against main from codex/pydata-part4-slides-20261206. The clean worktree is /Users/npatta01/.codex/worktrees/pydata-part4-pr/adk-agent. All 29 packaged paths are within ownership; the main shared branch and unrelated edits are preserved. Fresh offline build/source/code/portable checks pass in the isolated worktree. Handoff: HANDOFF.md. Actual judge preparation, visual review and parent integration remain distinct follow-up work; no merge is performed.
