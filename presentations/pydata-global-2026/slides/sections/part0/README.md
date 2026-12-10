# Part 0 — LLM calls and context

Open [Part 0 in the workshop deck](../../pydata-shopping-agent.html#part0-history), or build the standalone preview below. Both are self-contained HTML with selectable text, diagrams and highlighted code. No server, account or network connection is needed to view it.

## Current sequence

1. Turn 1 — One LLM call
2. Turn 1 in Python
3. Turn 2: send the history again
4. Turn 2 in Python
5. Notebook 1: 01_llm_calls.ipynb

The user moved former slides 6 and 7 to Part 1. Their stable IDs, exact outline, rendered sections, rendering fragment and styles are preserved in [transfers/](transfers/README.md). They are absent from the active Part 0 deck and chooser. Earlier media is retained locally as superseded work; it is not embedded, linked or required by this build.

The notebook handoff is LLM-only: make a direct call, send a follow-up with retained history, then inspect each call's input, response and input/output token counts in its trace. The Next line introduces the agent with function tools in Part 1. No separate no-tool ADK exercise remains in this activity.

Use arrow keys or the toolbar, **O** for the chooser and **N** for Notes. Workshop, light, dark and system appearance are available. Phone layouts stack, long code scrolls within its frame, and all five frames print. The former `part0-call` and `part0-request` bookmarks open the merged first turn. Old bookmarks to `part0-agent` or `part0-loop` redirect to this deck's notebook handoff; the IDs themselves remain reserved for the transferred Part 1 frames in the main deck.

## Rebuild and verification

Python 3's standard library is sufficient:

```sh
python3 build_preview.py
```

The renderer reads `content/part0-outline.md`, `src/`, the icon snapshot, approved artwork and teaching example. It writes the standalone HTML and `preview-manifest.json`. Keep the local outline snapshot aligned with [the canonical discussion outline](../../content/part0-outline.md). Rendered HTML is a viewing copy, not the source of truth.

The existing offline browser verifier uses Playwright and a fresh Chrome profile:

```sh
PLAYWRIGHT_MODULE=/path/to/playwright BROWSER_PATH=/path/to/chrome node verify_preview.cjs
```

It checks five frames across three themes and seven widths, including 866 × 889 and phone width. It also verifies the exact five-frame sequence, absence of transferred sections, LLM-only handoff, retained follow-up, tokens/traces, code/art fidelity, Notes, keyboard navigation, old bookmarks, system appearance and print. The latest run writes its results and screenshots to ignored `review/`. The [December 1 receipt](verification.json) records the earlier six-slide preview.

## Preparation and ownership

This is a slide update, not notebook implementation or execution. The notebook owner still needs to provide the final entry point, complete two-call cells, direct-call tracing and separate usage capture. The 20/30 and 60-token values are labelled teaching examples, not measured notebook output. Tracing must be verified before the first LLM run and continue through later activities.

The retained slide targets total 2:15; the activity keeps a provisional 4:00 target. The resulting 6:15 section estimate is unrehearsed and subject to the parent's overall timing reconciliation. Preparation details are in Notes, not audience copy.

The parent owns shared records, notebook allocation and main-deck integration; Part 1 retains its independent review. No notebook, runtime, service, infrastructure, shared plan or other section source is changed here. Everything remains private/local; no live model/catalog call, credentials, paid generation or publication is involved.
