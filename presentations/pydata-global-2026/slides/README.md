# PyData workshop slides

[Open the 64-slide workshop deck](pydata-shopping-agent.html#opening-title). The self-contained HTML stays under 5 MB by reusing embedded images and compressing large illustrations. To follow the hands-on activities, open the [workshop materials](WORKSHOP-MATERIALS.md).

[Deck outline](DECK-MAP.md) · [Optional evaluation walkthrough](sections/part4/preview/supporting-walkthrough.html#part4-invocation)

## Edit and rebuild

The editable chapters live in [sections/](sections/), with shared art, icons, and base styles in [sections/shared/](sections/shared/). The [shared artwork](sections/shared/assets/) keeps the full-quality originals, including the [earlier fox and robot illustration](sections/shared/assets/shopping-crew-associate-v4.png). [assembly.json](assembly.json) records their order, preview checksums, and stable routes. Each chapter can still generate a standalone preview with its own build_preview.py.

From this directory, run the following with Python 3.12 and Pillow:

    python build.py --compact
    python scripts/verify_assembly_sources.py
    python scripts/verify_two_story.py

The build writes the published compact deck at `pydata-shopping-agent.html` and a local full-quality copy at `pydata-shopping-agent-full.html`. Section previews and the full-quality copy are rebuildable. The [review snapshot](https://github.com/npatta01/adk-agent/tree/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026) preserves prior previews and their original routes for reference. Existing evaluation walkthrough bookmarks keep their slide anchors.

GitHub Pages builds the earlier slide URLs from `legacy-slide-links.html`. Links to individual slides carry their saved anchors to the compact deck or evaluation walkthrough.
