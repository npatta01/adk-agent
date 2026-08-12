# ADK Workshop Instructions

## Project purpose

This repository teaches ADK concepts to participants who may feel intimidated by agent code.

Use simple, encouraging language, helpful emoji signposts, clear checkpoints, and small celebrations. Prefer a little repetition over clever or indirect code.

The active curriculum is the numbered notebooks listed in `README.md`. Product material under `future/product/` is deferred unless the user explicitly activates it.

## Notebook source of truth

Active notebooks are generated artifacts.

- Do not hand-edit `.ipynb` JSON.
- Edit `scripts/build_simplified_workshop_notebooks.py`.
- Regenerate every affected notebook.
- If feedback is broadly applicable, inspect and update all active notebooks.
- Git history is the archive; do not create extra archive notebooks.

## Teaching structure

Prefer this progression:

1. Setup
2. Scenario
3. Mechanism
4. Run
5. Inspect the trace
6. Takeaway and checkpoint

Keep setup cells minimal: `import helper`, `helper.setup()`, imports, and one workshop setup call.

Put customer prompts and system instructions in separate cells and render them clearly.

Hide operational plumbing such as credentials, path discovery, Phoenix initialization, runner setup, and MCP connection cleanup.

Keep the mechanism being taught visible, including:

- Agent construction
- Python tool definitions
- `McpToolset` and tool filters
- Generated MCP Code
- Skill loading and wiring
- Parent and subagent definitions

Use Rich or IPython helpers for readable prompts, JSON, source code, and comparisons. Avoid raw object representations and ADK event dumps.

## Runtime and environment

- Support Python `>=3.12,<3.13`.
- Dependencies are preinstalled in hosted JupyterLab; do not add `%pip` cells.
- Notebooks must bootstrap imports through `notebooks/helper.py`.
- Environment discovery belongs in the shared environment helper and must support hosted locations such as `/etc/skel/.env`.
- Never print credentials or secret values.
- Use only synthetic teaching data in traces and screenshots.

## Traces and evidence

Phoenix is the tracing standard.

- Commit successful executed notebook outputs.
- Give every run a distinctive app, session, and trace name.
- Include a link to the exact Phoenix trace when available.
- Embed representative fallback screenshots with descriptive filenames and alt text.
- Beneath each image, explain “What to notice” and the practical takeaway.
- Report model calls, tool calls, tokens, and latency only when verified from the trace.
- Explain what entered or remained outside the model context.

For architecture comparisons, keep the customer request and base instruction identical whenever possible. Change only the architecture being compared.

Do not claim that Skills, MCP Code, or subagents are universally better; explain their context, latency, token, and ownership trade-offs.

## Verification

Before handing off notebook changes:

1. Regenerate affected notebooks.
2. Execute them top-to-bottom in fresh Python 3.12 kernels.
3. Run `tests/test_simplified_workshop_notebooks.py` and relevant workshop tests.
4. Confirm there are no saved error outputs.
5. Verify trace links, embedded assets, and useful executed outputs.
6. Check for exposed secrets and unrelated working-tree changes.

The tests are the enforceable quality contract. Specifications under `docs/superpowers/specs/` explain the rationale.

## Repository boundaries

This repository is the canonical source.

When explicitly syncing to a downstream workshop repository, copy the complete self-contained bundle—`notebooks/`, `helper.py`, `workshop/`, `skills/`, and required dependency files—not notebooks alone.

Presentation directories may contain their own `AGENTS.md`. The nearest scoped instructions take precedence for presentation-specific visual and publishing decisions.
