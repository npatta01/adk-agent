# Workshop Phoenix integration PR

## Authorized outcome

Wire the verified separate Phoenix service into workshop setup and notebook
configuration, verify the change and create a PR. Send the DeepEval/Phoenix lessons
to the calling Part 4 thread. User authorization supersedes the earlier test-only
file/branch/PR and cross-thread messaging limits for this requested work.

## Scope and decisions

- Isolated managed worktree, based on origin/main; branch
  `codex/phoenix-workshop-20261206`. Preserve all concurrent edits in the source
  checkout and other chats' worktrees. No slide edits or merge.
- Default Phoenix UI/base: `https://phoenix.np-training.dev`; HTTP OTLP collector:
  `https://phoenix.np-training.dev/v1/traces`. Preserve explicit endpoint overrides.
- Shared hosted environment receives only the dedicated MEMBER writer credential,
  through SOPS/IAP stdin, never the shared viewer password or admin credentials.
- Fresh Hub bootstrap includes Phoenix settings; an operator helper safely merges
  Phoenix settings into an existing shared env and supports a read-only dry run.
- Active notebooks use the common runtime. Their setup prose links the new viewer.
  Update direct Phoenix setup in the two future product notebooks as well; keep
  historical saved outputs/attachments intact and clearly label their provenance.
- Pin the tested Phoenix Client/Evals alongside the existing runner; do not install
  the Phoenix server or DeepEval in the shared ADK environment.
- Validate runtime/auth/URL behavior, preserve existing tracing tests, check notebook
  format/source changes, resolve compatible requirements, and make a small live
  setup/trace export check without replaying the full agent notebooks.
- No public access-policy expansion, new VM, VM resize, or production Hub restart
  is needed for the PR. Live Hub configuration rollout remains an explicit operator
  action after review; dry-run inspection is allowed.

## Progress

- [x] Existing runtime/templates/notebook setup and concurrent checkout inspected.
- [x] Managed worktree created from current main; feature branch created.
- [x] Full sanitized learnings sent to calling Part 4 thread, with live evidence/code.
- [x] Regression checks fail on retired default / missing writer key.
- [x] Runtime, templates, bootstrap, operator helper and notebook setup updated.
- [x] Focused tests, compatible installation and bounded live trace check pass.
- [x] Read-only review and one fix pass; credential/diff checks complete.
- [x] Commit, push and PR created/attached.
- [x] Send final PR pointer and integration findings to calling thread.

## Result

Open review-ready [PR #36](https://github.com/npatta01/adk-agent/pull/36).
Implementation commit: `b6618d4`. GitHub confirms the PR is open, unmerged and
mergeable against current main (`bb4fcfd`); its newer changes are confined to the
separate slide work. The PR and full lessons handoff were sent to the calling
Part 4 thread. No live Hub rollout or public-mirror publication was performed.

## Handoff evidence

The prior deployment and two-user test remain in the original checkout at
`infra/tljh-gcp/adk-web-smoke/experiments/REPORT.md`. The complete lessons handoff is
`LEARNINGS-FOR-PART4.md` beside it. Do not include private test credentials, raw
session logs, operational host/user identifiers, or bulk smoke-test artifacts in
the PR. A compact sanitized implementation/verification note is sufficient.

Verification details and the live synthetic setup trace are in
[`VERIFICATION.md`](VERIFICATION.md). The workshop suite passed 72 tests; the
separate service suite needs its own FastMCP environment. The live helper dry run
authenticated the MEMBER key and inspected TLJH without mutation.
The expanded future-product check passed 24 tests with two pre-existing failures
reproduced from HEAD (missing screenshot asset and old README link assertion).
Both notebook generators now retain the new setup when rebuilding.

Final review: one Important finding, the future notebooks' uninstalled standalone
Google GenAI instrumentor. Reproduced the failure in an executable setup test,
then removed the redundant instrumentation from both notebooks and the generator.
The installed ADK instrumentor handles model spans. Final combined checks: 96 pass,
with only the two reproduced baseline future failures.

Ruling: preserve the current public nbgitpuller mirror target. This private PR
does not authorize publishing its files into that mirror. Keep mirror publication
and the Hub package/credential rollout as separate operator steps.
