# Current assembly verification — 2026-12-05

Artifact: [pydata-shopping-agent.html](pydata-shopping-agent.html). 55 frames: 46 unchanged section-owned frames, seven contents frames and two in-progress slots. HTML SHA-256: `650db16087324990a912d19f32e9500fc494105f2763453cd11400f8a75b516e`. Source digest: `9b633d1b01030f63feee9562be919334073e049937acc81067824044858f0559`.

The user requested a clickable contents page before Setup and repeated contents with the current topic highlighted. The original opening-agenda frame is the intentional parent-owned navigation override. Six further contents frames precede the other section starts. All links use the real section IDs. Independently owned section sources, diagrams, code, art and notes remain intact.

Slide content and rendering match the reviewed HTML. The only HTML differences are source-fingerprint metadata and a Notes-title fallback that shows the slide heading when a frame has no timing label. The package uses the merged Part 0 provenance note instead of the shared checkout's local note revision, without editing that section. A source-only rebuild outside the repository reproduces the packaged HTML and manifest byte-for-byte. The Notes-title fallback is checked on six frame types.

## Browser evidence

- 990 layout checks: 55 frames × three themes × widths 1440, 1366, 813, 696, 390 and 320.
- 414 reference comparisons: 46 unchanged section frames × three themes × widths 1440, 390 and 320. Text/images match; the two previously documented <=360px adaptations account for six intentional phone geometry/type comparisons.
- All 49 on-slide section links checked. Each of the seven contents pages has exactly one correct active topic.
- Toolbar current-section highlighting, section jump/close, All slides focus, keyboard links, overview, Notes, code copying/selection, real transferred IDs, recorded captures, phone code scrolling and all 55 printed frames checked.
- Nine additional section-menu cases passed at 813×889, 390×889 and 320×889 across three themes, without horizontal dialog overflow or runtime errors.
- No layout issues, source-fidelity regressions or external requests observed.
- Contents/current-topic views inspected at the annotated viewport; the dark phone menu was also visually inspected.

Receipts: [full verification](review/current-assembly/verification.json), [contents verification](review/current-assembly/contents-verification.json). The package receipt records the clean-checkout rebuild and reviewed-render comparison; historical drafts remain local and are excluded from this package.

## Scope

This verifies local HTML navigation and rendering. Memory/evaluation remain in-progress slots. No notebook/model/catalog/MCP/memory/evaluator call or hosting change was made. The session target is 90 minutes including questions; timing is not reconciled or rehearsed. The final workshop-materials destination remains a delivery dependency.
