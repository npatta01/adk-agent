# Approved PyData conclusion and references

This is the accepted four-slide closing section of **Build, Trace, and Evaluate a Personalized Shopping Agent**, saved independently on 2026-11-30. It follows the [approved opening and setup](../opening-setup/README.md).

Open [the offline HTML](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/closing/preview/closing-preview.html). It includes its artwork and styles, so the HTML can be copied on its own. Text and links remain editable and selectable.

## Contents

1. Conclusion transition
2. What we covered
3. Further reading
4. Thank you / Questions

The recap uses the approved warm, teal and purple icon treatment. DoorDash links are grouped as engineering overview and evaluation; Anthropic links pair the commerce architecture guide with its reference repository. The thanks frame reuses the exact approved shopper/store-associate image.

The separate generic takeaway slide is folded into the learning recap. Existing links to `#closing-takeaway` redirect to `#closing-recap`.

## Source and rebuild

Exact copy: [closing outline](content/closing-and-references-outline.md). Integration boundaries and sources: [review notes](content/closing-and-references-review.md). The stylesheet and navigation are frozen from the accepted preview.

Requires Python 3 and its standard library:

```sh
python3 build_preview.py
```

This writes `preview/closing-preview.html` and `preview-manifest.json` using relative paths. Keep this directory intact when rebuilding.

## Verify

With Playwright and a Chromium-compatible browser available:

```sh
PLAYWRIGHT_MODULE=/path/to/playwright BROWSER_PATH=/path/to/chrome node verify_preview.cjs
```

The verifier runs offline across four slides, three themes and desktop, 696px and phone widths. It checks layout, the centered transition, colored recap icons, navigation, source links, the retired-slide redirect and exact approved artwork bytes. Local screenshots and a receipt are written under ignored `review/`.

[Verification evidence](verification.json) also records the portable rebuild's byte-for-byte comparison with the approved HTML.

## Integration dependencies

The main slide workflow owns integration and final pacing. This package preserves the approved section without replacing the unfinished full deck.

- The Skills clause in the recap must match the final delivered MCP/Skills walkthrough. If Skills remains outside the lesson, reconcile this with the approved copy before delivery.
- Memory refers to the small shopper-preference mechanism. Copy approval does not verify persistent memory storage or a completed evaluator run.
- The final workshop-notebook/README destination is still unverified. Its visible label intentionally has no link or QR code.
- The attendee JupyterHub URL, exact Notebook 0 filename and observed validation result remain delivery dependencies of the overall workshop.
