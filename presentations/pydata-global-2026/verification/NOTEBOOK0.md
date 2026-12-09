# Notebook 0 — a quick setup check

Notebook 0 has four short code cells, with 17 visible code lines:

1. Load the existing OpenRouter model and Phoenix settings through `notebook0_utils.py`.
2. Get a typed `CatalogService`, make one API search, and receive `list[Product]`.
3. Define a tiny Google ADK agent using the OpenRouter model and call it once.
4. Confirm the catalog/model result and the exact recorded Phoenix model span, then print `✅ If you got this far, your setup is ready!`.

Repository paths, HTTP requests, safe error messages and trace confirmation live in the task-scoped utility. Its service factories, methods and results have Python type annotations. The agent definition stays visible. There is no package inventory or eight-check framework.

## Wording and navigation

The latest edit adds a linked contents list, shorter paragraphs and more conversational descriptions. All code cells and their saved outputs are unchanged. Notebook format validation and all four contents targets passed; no additional live calls were needed.

## Current validation

All four cells ran in a fresh kernel on the existing Hub shared Python environment in **13.15 seconds**, using a private temporary source snapshot. The typed catalog call returned nine products, the single configured OpenRouter call replied `Hello, workshop!`, and the final cell confirmed the exact Phoenix trace before printing the green check. Author readback also confirmed four spans, including the LLM span.

This PR snapshot is based on current `main` (`59f29e9`, Phoenix configuration PR #36). All 72 tracked repository tests passed, with three Pydantic warnings.

Executed output is saved in `00_setup.ipynb`; details and source hashes are in `../notebooks/notebook0-verification.json`. Credentials were not printed or transferred. The temporary snapshot was removed. No deployment or browser action was performed.

## Scope and handoff

Include `notebook0_utils.py` alongside `00_setup.ipynb`. Open the notebook normally in JupyterLab so its kernel starts in this notebook folder. Shared runtime, other notebooks, slides and infrastructure remain with their owners. After integration, Run All in the actual attendee kernel.

## Historical package evidence

The following parent note describes an earlier version, before the simplification and typed-utility changes. Its scores do not describe this source. The parent-owned `rehearsal-verification.json` is outside this focused PR:

## Parent integration follow-up — December 6, 2026

After notebooks 01–05 were added, the parent ran all six notebooks in a fresh, disposable Hub source snapshot using the existing shared Python 3.12.6 environment. Notebook 0 then reported **READY — 8/8 checks passed**, including exact setup-trace retrieval. The earlier 7/8 receipt above is retained as the original source-chat result. Current package evidence is in `rehearsal-verification.json`. The hosted checkout was not deployed, and actual attendee sign-in/server launch remains a separate operational check.
