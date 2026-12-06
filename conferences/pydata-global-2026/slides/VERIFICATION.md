# 63-slide PR package verification — 2026-12-06

Artifact: [editable HTML](pydata-shopping-agent.html). **63 frames:** 56 section-owned frames and seven contents pages. The Part 4 five-slide review draft is included; eight supporting frames remain [separate](../part4/preview/supporting-walkthrough.html). No placeholders remain. This is a source-only review save point, not workshop-readiness or visual sign-off.

HTML SHA-256: `379d9559b0d81966bfe730547d2bf1acd4c209753f7114499bc8f170447c2532`. The clean package matches the reviewed shared HTML except for source-fingerprint metadata. Local-only provenance notes and retired assets are not packaged. This PR targets main directly and includes the unchanged PR #34 source commits through 9721f3b.

## Passed source checks

- 63 main frame IDs/order, seven current-topic contents pages and 49 section links.
- 56 source-content comparisons and 47 source-Notes comparisons; generated opening cues remain sourced from the literal Notes map.
- Five Part 4 main frames; eight supporting IDs excluded. The optional Notes link targets the separate supporting file/fragment and preserves its standalone return link.
- All 101 clean-package input fingerprints match. Repeated and source-only portable builds reproduce HTML and manifest byte-for-byte.
- All 33 Part 4 source/label/hash/offline-resource checks pass in an isolated copy. Three invalid Python controls fail and reordered independent calls pass. The judge verdict remains illustrative.
- Self-contained runtime resources, image alternative attributes, unique IDs, resolved placeholders, local links, Python/JavaScript syntax, whitespace and scoped credential/host-path checks.

Receipts: [assembly/source/portability](review/current-assembly/part4-integration.json), [Part 4 source checks](review/current-assembly/part4-source-verification.json). Run `python3 build.py` then `python3 scripts/verify_assembly_sources.py` from slides/.

## Unverified rendering and remaining preparation

Source-chat local-file browser navigation was rejected by policy. No alternate browser route is attempted. Browser rendering, clipping, contrast, keyboard/focus, dialogs, print layout and interactions remain unverified for this artifact. Prepared browser-verifier expectations are not execution evidence. Existing PNGs in review/current-assembly/ show the older 59-frame save point from PR #33.

The submitted small actual LLM evaluator remains notebook preparation: choose its case and capture real input/rubric/verdict/reason, then compare the finding with the record. The supporting verdict is illustrative. Historical tool payloads are abbreviated, so the saved answer supports the stated coverage omission rather than a verified grounding pass. No live agent/catalog/model/judge/telemetry call was made. Memory/backend, attendee/provider readiness, final links and the 90-minute rehearsal remain separate work.
