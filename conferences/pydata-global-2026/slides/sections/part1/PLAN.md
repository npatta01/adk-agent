# Part 1 standalone preview

## Objective and authority

Build and share the local editable HTML for the Part 1 concepts discussed in its dedicated chat. On 2026-12-02 the user said “i think can be ok. can u share slides”, authorizing a preview of the reviewed direction. This is not blanket visual approval or authorization to publish or integrate the main deck.

## Scope and sources

- Own this `part1/` bundle and the two Part 1 outline/review files under `slides/content/`.
- Use the accepted opening/closing Workshop theme, original approved crew artwork, selectable highlighted code and the two transferred static explanations.
- Explain LLM/agent relationship, tools, ecommerce functions, data flow and client/framework responsibilities, then the two-turn TV example and traces.
- Preserve `part0-agent` and `part0-loop` as actual frames, without the standalone Part 0 redirects.
- Use notebook sources and bounded saved evidence only. No live model/catalog/telemetry calls, credentials or notebook/runtime changes.

## Evidence boundaries

The saved notebook's printed search response gives its query/count but truncates candidate dictionaries. Its model answer provides a historical shortlist and comparison, not newly verified catalog facts. Distinguish those outputs. Show the actual saved tool calls and embedded Phoenix captures; never serialize raw event/signature data into the preview.

The selected source uses direct Gemini. OpenRouter preparation remains with the notebook owner. The same runner/session is retained across both turns. This preview does not certify the final workshop notebook or service.

## Current status

The latest requests, supplied on 2026-12-04, are implemented in a 20-frame preview: a section title first and actual framework/company logos with five alternatives on the framework slide. The preceding five browser comments remain addressed. The standalone HTML remains at the same path and all comment-target IDs remain actual frames. User visual/copy review is still open.

### December 4 right-column layout revision

Moved the shared-loop takeaway and all five logo options inside the right-hand framework column, as requested. Aligned each column's icon and heading and arranged the options in a compact three-column grid (two columns on phones). Copy, official logo bytes/links and slide IDs are preserved. Passed all 360 offline checks, visually inspected the exact-user-size, phone and dark views, and confirmed a byte-identical portable rebuild. Prior source/receipt are archived under `review/revisions/2026-12-04-v5-logos/`.

### December 4 section title and logo revision

- Added centered `part1-title`, **Part 1 — Agents and function tools**, first. The original comparison keeps `part1-llm-agent` and now follows on slide 2; all other IDs are preserved.
- Replaced the framework slide's generic ADK symbol with the official ADK logo. Added five alternatives with actual framework/company marks and official links: LangGraph, OpenAI Agents SDK, Microsoft Agent Framework, CrewAI and Pydantic AI. This orients attendees to the ecosystem without adding another implementation lesson.
- Saved the unmodified public logo assets locally with source URLs and hashes in `assets/framework-logos.json`; the builder embeds them and verifies their bytes. No runtime network dependency was added.
- Passed 360 offline layout/theme checks across 20 frames, six viewports and three themes, with no issues, errors or network requests. Logo bytes/links and first-slide order also passed. Inspected the title, framework slide at the user viewport, phone and dark views. The complete source bundle rebuilt byte-for-byte identically in a temporary directory.
- Archived the prior 19-frame source/receipt under `review/revisions/2026-12-04-v3/` and the 20-frame title-only save point under `review/revisions/2026-12-04-v4-title/`.

### Earlier December 4 revision

1. Added a model icon to the one-call picture and matching model/tool/result icons to its agent loop.
2. Expanded ADK to Agent Development Kit and identified it as Google's framework used here. Added generic icons and official links for LangGraph and OpenAI Agents SDK as other options.
3. Kept the readable tool-flow slides separate and connected them with a shared four-step route. Each header identifies the current step and shows the same complete route.
4. Added a “Define, run and trace the shopping agent” overview immediately before the actual definition, with a shared six-step route on the definition/execution/trace slides.
5. Shortened the visible comparison follow-up to its exact first sentence to leave space for the new header; the full original prompt remains in Notes and the evidence snapshot.

The revision passed 342 offline checks across six viewports and three themes, with no issues, errors or network requests. Source/art fidelity, numbered routes, controls, captures, print and system appearance also passed. The full bundle rebuilt byte-for-byte identically outside the repository. Icons, framework row, numbered headers, overview and affected phone views were visually inspected. All historical evidence and notebook/provider preparation boundaries remain unchanged.

The current canonical copy is in `content/introduction.html` and `content/slides.html`; shared route labels/order are in `content/sequences.json`. The builder renders those routes into headers. The parent must preserve that source/helper when integrating the section.

### Earlier December 2 revision

1. `part1-llm-agent`: align the two sides, add a visible divider and replace the return glyph with a drawn return arrow into the next model call.
2. `part1-tool`: introduce tools without code, using Python function, API request and Bash command examples. Move the actual search interface to a later concrete slide.
3. `part0-agent`: move the full static loop immediately after the simple tool introduction, before the ecommerce/data-flow detail.
4. `part0-loop`: replace the dense combined frame with separate input, request, execution and returned-context steps; retain this ID for the final result-to-model step. The frozen original remains a reference.
5. `part1-framework-transition`: add “Who manages this loop?” directly before the framework comparison.

That revision unfolded the lesson across 18 frames and passed 324 checks; its source/receipt are retained in `review/revisions/2026-12-02-v2/`.

The initial 14-frame run had fixed a long function docstring with source-preserving soft wrapping and passed 210 checks. In the revised phone view, rotating stretched arrow elements created oversized bounding boxes; fixed-size centered arrow boxes resolved that issue before the passing 324-check run.

The accepted opening/closing theme and original artwork remain unchanged. Current source/preview hashes and verification details are in `preview-manifest.json` and `verification.json`.

**Next action:** parent review of [PR #28](https://github.com/npatta01/adk-agent/pull/28) and eventual full-deck integration. The user-requested PR and main-chat handoff are complete; the PR is open and has not been merged. Do not infer full visual approval, a live workshop rehearsal or permission to publish from this delivery.

## Rebuild and verify

Commands and the verification receipt are recorded in `README.md` and `verification.json`. Keep the two audience-copy files, `content/sequences.json` and the bounded code/evidence snapshot canonical; `preview/part1-preview.html` is derived. Refresh source snapshots only explicitly through `prepare_sources.py` and reverify the resulting preview.

## PR save request — 2026-12-04

The user explicitly requested a PR and a handoff to the main chat. Package only this standalone bundle and the two owned Part 1 outline/review files. Base the isolated branch `codex/pydata-part1-slides-20261204` on current `main` (`e4465dfa57b8318617405ced57dcf8a78cd770d4`). Include representative current visual evidence, keep old review archives local, preserve the shared checkout, and do not merge or deploy. See `HANDOFF.md` for the parent integration contract.

## PR receipt — 2026-12-04

Created [PR #28](https://github.com/npatta01/adk-agent/pull/28), branch `codex/pydata-part1-slides-20261204`, content commit `9e4faf50bb3e6896ac76398caae494d97695267d`, based on current main `e4465dfa57b8318617405ced57dcf8a78cd770d4`. GitHub verified open, non-draft, mergeable/clean and exactly 40 scoped changed files. The exact isolated bundle passed 360 offline checks and matched the reviewed HTML and portable rebuild byte-for-byte. Sent the user-authorized PR/verification/integration handoff to main chat `01a22866-0498-70a1-9943-d2f25dcf2bb0`. No merge or deployment was performed. The isolated PR worktree is retained for feedback; shared changes are preserved.
