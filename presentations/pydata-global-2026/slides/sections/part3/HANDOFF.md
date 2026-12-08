# Parent two-story integration — 2026-12-06

Current source includes the user-requested TV/milk cohesion and relevant action art. Canonical attendee notebooks are in ../notebooks/. The parent rehearsal executed all six notebooks in a disposable Hub snapshot and retrieved exact task traces; see ../notebooks/rehearsal-verification.json. The milk catalog/profile are explicit teaching fixtures, and supporting judge output remains illustrative. Original section-approval records below are historical; browser layout, actual deployment/access and overall pacing are not certified by this integration.

# Part 3 handoff

The five-slide memory section was approved on December 5, 2026. Open the
[standalone review deck](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part3/preview/part3-preview.html). The approved HTML has
SHA-256 `c167e499284ec2c7a423c3a12908d7a0fbf939fe0a22afa44e183a1b95611c8a`.

## Slide order

| Order | Slide ID | Title |
| --- | --- | --- |
| 1 | `part3-section` | Memory and personalization |
| 2 | `part3-context` | Each chat has its own history |
| 3 | `part3-persistence` | What should carry across visits? |
| 4 | `part3-save-recall` | A preference follows the shopper |
| 5 | `part3-compare` | Use the saved brand to pick a product |

## Main deck integration

Use `content/slides.html`, `src/memory.css`, and the referenced files under
`assets/` to replace the `part3-in-progress` marker in the parent assembly.
Keep `contents-part3` and the five section slide IDs. The standalone builder
expands icon and image placeholders, embeds the assets, and adds the local
theme and slide controls. Preserve the speaker notes and the old DoorDash
bookmark, which points to `part3-persistence` in this preview.

The sequence distinguishes ADK-managed session history from user-scoped memory.
It follows one shopper through a temporary brunch quantity, a persistent brand
preference, and an illustrative comparison with the retrieved fact visible in
the model input. Keep the comparison labeled illustrative.

## Rehearsal check

Use two fresh chats for the same shopper. Hold the request, catalog,
instruction, and model fixed while toggling memory retrieval. Capture the
preference sent to the model and the item selected in each trace. Both runs can
choose Oatly. The panel recommended keeping the slides and checking this paired
example before presenting a live result.

## Verification

Run `python3 build_preview.py` from this folder to rebuild the offline HTML and
manifest. A source-only rebuild reproduced both files byte for byte. The package
passed 75 offline browser layout checks across five widths and three themes,
plus image decoding, keyboard navigation, Notes, the slide index, and the old
DoorDash bookmark.
