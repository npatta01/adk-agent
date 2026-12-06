# PyData workshop — current review deck

Open [the editable HTML deck](pydata-shopping-agent.html). The combined deck now has **63 frames: 56 section-owned frames and seven contents pages**. It includes the current opening, Parts 0–4 and closing. The proposed five-slide Part 4 core replaces its placeholder; its eight supporting frames stay separate.

| Slides | Section | Contents frame |
| --- | --- | --- |
| 1–9 | Welcome and setup | 5 |
| 10–17 | Part 0 — LLM calls and context | 10 |
| 18–38 | Part 1 — Agents and function tools | 18 |
| 39–46 | Part 2 — MCP and Skills | 39 |
| 47–52 | Part 3 — Memory and personalization | 47 |
| 53–58 | Part 4 — Diagnose and evaluate | 53 |
| 59–63 | Conclusion and questions | 59 |

Use Contents to jump between sections or open All slides for the full main index. Notes retains the presenter/source cues. The current shell keeps Workshop/Light/Dark/System themes, selectable highlighted code and recorded captures. **Rendering and interactions for this 63-frame artifact are unverified.** Source-chat local-file navigation was rejected by browser policy; this integration uses source checks and does not attempt an alternate browser route.

See [the logical deck map](DECK-MAP.md), [current verification](VERIFICATION.md) and [work plan](PLAN.md). The earlier 59-frame HTML and browser evidence remain in Git history at [the prior save point](https://github.com/npatta01/adk-agent/pull/33). Existing PNGs in review/current-assembly/ describe that older artifact, not this new assembly.

## Edit and build

The sibling opening-setup/, part0/, part1/, part2/, part3/, part4/ and closing/ directories remain canonical for their sections. The parent owns [assembly.json](assembly.json), [the integration renderer](src/current_deck.py), shared controls and global numbering. The builder uses temporary section copies and verifies preview drift; it does not modify owning sources. The original agenda remains an intentional parent-owned clickable contents override.

    python3 build.py
    python3 scripts/verify_assembly_sources.py

The source-only verifier checks all main frame IDs, content and source Notes, resources, seven contents pages, relative supporting links, input hashes, exclusion of supporting frames, and repeated/portable builds. It does not launch a browser. Existing browser scripts are not run for this update; their prior receipts describe older artifacts.

The current Part 4 package is saved in [PR #34](https://github.com/npatta01/adk-agent/pull/34), commit 9721f3b. Its [handoff](../part4/HANDOFF.md) governs the five main/eight supporting boundary, illustrative/historical labels and remaining preparation. The Notes link opens [the separate supporting preview](../part4/preview/supporting-walkthrough.html); its return target is the standalone five-slide section. These links require the repository alongside the self-contained main HTML.

## Delivery status

The requested small actual LLM evaluator remains notebook preparation: choose the case, capture the real input/rubric/verdict/reason and check it against the record. The supporting verdict is illustrative. Historical tool dictionaries remain abbreviated, so a coverage omission is not a verified grounding pass. Tracing begins in Part 0 and is used throughout.

Memory/backend and evaluator execution, provider/helper alignment, attendee setup, the final materials destination and the 90-minute rehearsal remain separate preparation. No live agent/catalog/model/judge/telemetry call or public deployment was made during assembly.

## PR scope

This PR targets main directly and includes the unchanged source commits from PR #34 plus the parent integration. Other section sources, notebooks, runtime/services, infrastructure, historical local archives and the shared checkout's legacy builder extensions are excluded.
