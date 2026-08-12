# Optimization and Architecture Trace Walkthrough Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add evidence-backed Phoenix trace walkthroughs to Notebooks 03 and 04 and make MCP Code reliably use one bounded execution call.

**Architecture:** Keep `scripts/build_simplified_workshop_notebooks.py` canonical. Store sanitized screenshots under `notebooks/assets/`, embed them through existing `attached_trace` cells, regenerate notebooks, then execute and render only the affected notebooks.

**Tech Stack:** Python 3.12, Google ADK 2.6.3, nbformat/nbclient/nbconvert, Phoenix, pytest.

**Status:** Complete on 2026-08-12. All four workshop notebooks were regenerated and executed with Python 3.12.13; root/workshop tests pass (52), service tests pass (26), and all four private HTML previews return HTTP 200.

## Global Constraints

- Preserve unrelated working-tree changes.
- Do not expose credentials or raw event dumps.
- Keep reader-facing language simple, encouraging, and explicit about token/context trade-offs.

---

### Task 1: Add Trace Assets and Structural Expectations

**Files:**
- Create: `notebooks/assets/optimizations/*.png`
- Create: `notebooks/assets/architectures/*.png`
- Modify: `tests/test_simplified_workshop_notebooks.py`

- [x] Copy the five Notebook 03 and ten Notebook 04 screenshots with descriptive filenames.
- [x] Add failing assertions for attachment counts, cell separation, parallel subagent teaching copy, Skill bootstrap/domain-tool copy, verbose MCP schema copy, and the one-execution MCP Code instruction.
- [x] Run the focused structural tests and require the new assertions to fail before generator changes.

### Task 2: Revise the Canonical Notebook Builder

**Files:**
- Modify: `scripts/build_simplified_workshop_notebooks.py`

- [x] Wire the new asset paths into `optimized_orders()` and `architectures()`.
- [x] Add the Local, Direct MCP, Skill, and subagent trace walkthrough cells in narrative order.
- [x] Separate Notebook 04's mixed prompt and construction steps into focused cells.
- [x] Add a dedicated MCP Code instruction that requires exactly one `execute` call and a final returned value.
- [x] Regenerate the notebooks and run the structural tests until they pass.

### Task 3: Execute, Render, and Publish the Existing Draft PR

**Files:**
- Modify through execution: `notebooks/03_order_agent_optimizations.ipynb`
- Modify through execution: `notebooks/04_agent_design_architectures.ipynb`
- Derived: `/home/npatta01/codex-rendered/plans/adk-workshop/*.html`

- [x] Execute all four notebooks top-to-bottom with the prepared Python 3.12 environment and project `.env`.
- [x] Require zero error outputs, non-null execution counts, and exact Phoenix links.
- [x] Run the root/workshop and service test suites in their proper Python 3.12 environments.
- [x] Render all four HTML previews, verify HTTP 200, and confirm Tailscale Serve remains tailnet-only.
- [x] Commit only task-owned files, push the existing branch, and refresh PR #14.
