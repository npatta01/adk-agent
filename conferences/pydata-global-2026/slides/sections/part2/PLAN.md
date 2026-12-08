# Part 2 delivery plan

**Objective:** Save the user-approved seven-slide MCP and Skills section in a focused PR and hand it to the main slides chat.

**Approval:** User said “perfect. create pr and send to main thread” on 2026-12-04. This authorizes the scoped branch/push/PR and main-chat message. It does not request a merge or public deployment.

**Scope:** part2/ plus slides/content/part2-outline.md and part2-review.md. Preserve the shared dirty checkout. Main-deck integration, other sections, notebooks, services and dependencies remain with their owners.

**Accepted sequence:** Divider → two problems → MCP definition → initialized Python MCP discovery/call → concrete Skill → Skill/MCP diagram → dedicated large ADK code.

**Packaging:** Managed PR checkout based on origin/main. Keep reviewed HTML bytes unchanged. Ship active assets, canonical code, build/verification scripts, compact approved-source hashes and review-context receipts; retain old generated previews and superseded rasters locally.

- [x] Record section approval, scoped authority and integration handoff.
- [x] Create approved source-hash baseline independent of local historical previews.
- [x] Verify the isolated package: exact approved HTML, 126 browser checks, source-only rebuild, syntax, scope and secrets.
- [x] Commit/push the focused branch, create PR and send its verified link to the main chat.

**Verification:** Fresh isolated-package verification passed 126 offline checks with no issues, page errors or network requests. Reviewed HTML is byte-identical to the approved artifact. The package builds without historical previews; source-only HTML and manifest rebuild identically. Both Python teaching functions compile. Approved section/code hashes, syntax-highlighted selectable excerpts, themes, controls, phone keyboard scrolling, Notes and print pass. No Product model/catalog/MCP/evaluator run is certified.

**Delivery:** [PR #29](https://github.com/npatta01/adk-agent/pull/29), branch `codex/pydata-part2-slides-20261204`. Approved-content commit: `fd0473707624e70dedf5ee259aff411a046267e8`. The handoff was sent to the main slides chat `01a22866-0498-70a1-9943-d2f25dcf2bb0` on 2026-12-04. PR is open and unmerged.

**Next action:** Main-chat review and full-deck integration. This managed PR checkout is retained for feedback; original shared review files and concurrent work remain intact.
