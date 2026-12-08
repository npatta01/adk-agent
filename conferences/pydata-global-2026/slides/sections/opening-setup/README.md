# Approved PyData opening and setup

This is the accepted ten-slide beginning of **Build, Trace, and Evaluate a Personalized Shopping Agent**, saved as an independent section on 2026-11-30. Later teaching sections are being reviewed separately.

Open [the standalone HTML](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/opening-setup/preview/opening-setup-preview.html). It works offline with embedded artwork and speaker photo. Slide text remains selectable; the canonical copy and renderer are editable. No server or package installation is needed to view it.

## Contents

1. Title
2. Speaker
3. Audience
4. Learning outcomes
5. Agenda
6. Setup divider
7. JupyterHub and Notebook 0 instructions
8. Validation checkpoint
9. Basics and prerequisites
10. Part 0 divider

The cover uses the accepted fox shopper and teal robot store associate. The speaker JPEG is unchanged from the labeled 2025 PyData bio. Source and provenance are in [assets](assets); exact copy is in [the outline](content/opening-and-setup-outline.md).

## Rebuild

Requires Python 3 only, using its standard library:

```sh
python3 build_preview.py
```

The build reads relative paths and writes `preview/opening-setup-preview.html` plus `preview-manifest.json`. Keep this directory intact when editing or rebuilding. The HTML can be copied on its own.

## Verify

With Playwright and a Chromium-compatible browser available:

```sh
PLAYWRIGHT_MODULE=/path/to/playwright BROWSER_PATH=/path/to/chrome node verify_preview.cjs
```

The verifier runs offline across ten slides, three themes and five widths. It checks layout, artwork, wording, navigation, deep links and print visibility. It writes local captures and a receipt under ignored `review/`.

[Verification receipt](verification.json) records the portable build check and byte-for-byte rendering comparison with the approved preview, excluding only embedded provenance metadata.

## Delivery details still needed

The attendee JupyterHub URL, exact Notebook 0 filename and observed validation output are pending. The visible URL placeholder is intentional. Notebook 0 is validation only; its code is not a teaching walkthrough. Approval of this beginning does not certify hosted readiness, memory storage, evaluator execution or the later teaching content.

The closing recap should follow these opening learning goals and agenda. Integration into the full presentation is owned by the main slide workflow; this saved section is not a replacement for the full deck.
