# Current PyData deck assembly

- This directory owns the combined review deck and its navigation. Independently owned section sources live in sibling opening-setup/, part0/, part1/, part2/, part3/ and closing/ directories. Preserve their approved copy, assets, code, Notes and stable slide IDs.
- assembly.json is the canonical route/order/status model. src/current_deck.py rebuilds section sources in temporary copies and checks their standalone previews for drift. The HTML, deck-config.json and TIMING.md are derived outputs; run python3 build.py after changes.
- The current checkpoint has 59 frames: 51 section-owned frames, seven clickable contents frames and one in-progress evaluation marker. The original opening-agenda is intentionally replaced only in the parent assembly. Every contents page highlights its upcoming topic. Keep the toolbar Contents menu, All slides index and keyboard links.
- Keep part0-agent and part0-loop as actual Part 1 frames. The standalone Part 0 bookmark redirects must not replace them in this deck.
- The five approved Part 3 memory frames are integrated from source PR #32 and preserve their illustrative Oatly comparison. Evaluation remains in progress with its owning chat. Do not claim notebook/model/catalog/MCP/memory/evaluator execution or rehearsed timing from HTML verification.
- Audience: basic Python and LLM-call familiarity. Attendees run supplied notebook cells and inspect outputs/traces; live coding is not expected. Tracing begins with the first LLM call and continues throughout.
- Preserve highlighted/selectable/copyable code, approved artwork, source Notes, recorded-capture dialogs, themes and responsive layouts. Two documented <=360px integration adjustments prevent inherited phone overflow.
- Keep preparation gaps in Notes or project documents. Exact Notebook 0 entry point and validation, provider/helper alignment, memory/evaluation execution, attendee access, timing and the final materials URL still need preparation.
- Deliver editable offline HTML. Keep it local/private; publication or deployment requires explicit authorization. For verification and package scope see README.md, PLAN.md and VERIFICATION.md.
