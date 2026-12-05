# PyData workshop — current review deck

Open **[the editable HTML deck](pydata-shopping-agent.html)**. This is the 2026-12-05 assembly of the current opening, Parts 0–2 and closing, with one explicitly in-progress marker each for memory and evaluation.

**55 frames: 46 section-owned frames, seven contents frames and two in-progress markers.** This is a review checkpoint for iteration; it is not a rehearsed or live-classroom-certified version.

## Current sequence

| Slides | Section | Contents frame |
| --- | --- | --- |
| 1–9 | Welcome and setup | 5 |
| 10–17 | Part 0 — LLM calls and context | 10 |
| 18–38 | Part 1 — Agents and function tools | 18 |
| 39–46 | Part 2 — MCP and Skills | 39 |
| 47–48 | Part 3 — Memory and personalization | 47 |
| 49–50 | Part 4 — Diagnose and evaluate | 49 |
| 51–55 | Finish — Conclusion and questions | 51 |

Use **Contents** (O) to jump between sections; its menu highlights the current section. Choose **All slides** within that menu for individual frames. **Notes** (N) opens presenter/source cues; arrow keys navigate. The theme chooser offers Workshop, Light, Dark and System. Code remains selectable and copyable; on phones, focus a code region to scroll it with the keyboard. The recorded Phoenix capture buttons open their original images.

See the [slide-by-slide outline](DECK-MAP.md), [contact sheet](review/current-assembly/contact-sheet.png), [work plan](PLAN.md) and [verification record](VERIFICATION.md).

## Edit and build

The section-owned sources remain canonical in the sibling `opening-setup/`, `part0/`, `part1/`, `part2/` and `closing/` directories. They are rebuilt in isolated temporary copies during assembly; this does not edit the owning sources or their previews. Current content is not extracted from the older full deck.

The opening agenda is now a clickable contents page before Setup. Six matching pages appear before the later dividers, each with the upcoming topic highlighted. This parent-owned navigation override leaves the independently owned section sources intact.

Assembly order/status: [assembly.json](assembly.json). Integration renderer: [src/current_deck.py](src/current_deck.py). Shared controls: [src/current-deck.js](src/current-deck.js). Integration styles: [src/current-deck.css](src/current-deck.css). Only the two unfinished slots are authored in [content/in-progress.html](content/in-progress.html); the independent memory/evaluation discussions are preserved.

From this directory:

    python3 build.py

After changing a section, rebuild its standalone preview before assembling so the source/preview drift check remains meaningful. Global numbering is added during assembly. Each section's CSS is isolated to preserve its layouts and prevent style collisions. Two integration-only adjustments prevent inherited overflows at widths at or below 360px.

The generated HTML is self-contained and works offline. Its local source/notebook links require the repository. To show it in a local browser panel:

    python3 scripts/serve_current.py

The preview binds only to 127.0.0.1 and prints its URL. It serves the deck, contact sheets and only explicitly linked repository files; it does not list directories.

## Verification

    PLAYWRIGHT_MODULE=/path/to/playwright BROWSER_PATH=/path/to/chrome node scripts/verify_current.cjs

The reviewed render passed 990 layout checks and 414 section-reference comparisons across three themes and desktop/phone widths, including the six documented narrow-phone comparisons. All 49 on-slide section links and nine focused viewport/theme menu checks passed, including the 813×889 feedback viewport. Navigation, overview, Notes, code copying/selection, recorded captures, keyboard scrolling and print were checked offline. No runtime errors or external requests were observed.

This package contains the current assembly only. Older full-deck drafts and historical review archives remain in the original local checkout. The standalone section sources already on main remain canonical. Presenter cues are read as data from `src/opening_setup.py`; its legacy rendering functions are not invoked.

The additional menu checks can be rerun with the same environment variables:

    node scripts/verify_contents.cjs

See [the package receipt](review/current-assembly/package-verification.json) for the clean-checkout rebuild comparison.

## Delivery status

The session target remains 90 minutes including questions. The new full-session timings are not reconciled or rehearsed. Notebook 0's final entry point/observed validation, Product provider/helper alignment, memory, evaluator runs, hosted attendee access and the final workshop-materials link still require preparation. Historical outputs and recorded captures remain labelled. Assembly made no live model, catalog, MCP, memory or evaluator calls and changed no notebook/runtime/service.
