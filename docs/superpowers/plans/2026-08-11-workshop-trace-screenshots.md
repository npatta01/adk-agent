# Workshop Trace Screenshots Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Embed eight supplied Phoenix trace screenshots and concise teaching notes in the two completed instructor notebooks.

**Architecture:** Stable PNG assets live under `notebooks/assets/mcp-workshop/`. The notebook builder owns a reusable Markdown-attachment helper and inserts trace-review cells next to the corresponding Phoenix flush cells; generated notebooks carry base64 attachments and remain portable. Contract tests verify exact mapping, captions, and absence of external/private paths before clean Python 3.12 execution and sanitized private rendering.

**Tech Stack:** Python 3.12, `nbformat`, `nbclient`, Jupyter `nbconvert`, Markdown attachments, pytest, Phoenix trace screenshots.

## Global Constraints

- Update `scripts/build_mcp_skill_workshop_notebooks.py`; do not hand-edit generated notebook JSON.
- Embed screenshots as Markdown attachments; generated notebooks must not depend on repository-relative paths, external URLs, Phoenix access, or Codex attachment paths.
- Notebook 05 receives six images in Order MCP, MCP Code, and Order Skill pairs.
- Notebook 06 receives Ecommerce Skills first and ecommerce subagents second, matching execution order.
- The MCP Code note must identify the `product_name` field mismatch as a correctness lesson.
- Never copy credentials into notebooks or rendered artifacts.
- Preserve unrelated worktree changes and stage only task-owned files.

---

### Task 1: Establish assets and failing notebook contracts

**Files:**
- Create: `notebooks/assets/mcp-workshop/05-order-mcp-tools.png`
- Create: `notebooks/assets/mcp-workshop/05-order-mcp-context.png`
- Create: `notebooks/assets/mcp-workshop/05-order-code-tool.png`
- Create: `notebooks/assets/mcp-workshop/05-order-code-result.png`
- Create: `notebooks/assets/mcp-workshop/05-order-skill-tools.png`
- Create: `notebooks/assets/mcp-workshop/05-order-skill-sequence.png`
- Create: `notebooks/assets/mcp-workshop/06-ecommerce-subagents.png`
- Create: `notebooks/assets/mcp-workshop/06-ecommerce-skills.png`
- Modify: `tests/test_mcp_skill_workshop_notebooks.py`

**Interfaces:**
- Consumes: eight supplied PNG files in the order listed by the user.
- Produces: stable asset names and a failing contract for generated notebook attachments.

- [ ] **Step 1: Copy the supplied images to stable asset names**

```bash
install -m 0644 /home/npatta01/.codex/attachments/96646ba0-99aa-4100-9961-9373c4d395f5/codex-clipboard-597b54b6-9590-4a34-83c0-c89d6d54180f.png notebooks/assets/mcp-workshop/05-order-mcp-tools.png
install -m 0644 /home/npatta01/.codex/attachments/28b9a4f8-2ec6-4935-a4ca-a2cafc60e6a7/codex-clipboard-03bd414f-5c0e-4ace-9a52-4527634d9a2a.png notebooks/assets/mcp-workshop/05-order-mcp-context.png
install -m 0644 /home/npatta01/.codex/attachments/57b63ce4-2cf4-44af-894d-22e89f5e819d/codex-clipboard-4d9e2b1c-177d-4a9c-96ea-a3168bf1124c.png notebooks/assets/mcp-workshop/05-order-code-tool.png
install -m 0644 /home/npatta01/.codex/attachments/7f29bd8a-ce9d-45cf-8b5c-f3639c0b79e6/codex-clipboard-8e4884b9-db03-437c-aa1f-ec9e21e4a3ae.png notebooks/assets/mcp-workshop/05-order-code-result.png
install -m 0644 /home/npatta01/.codex/attachments/1a096784-d592-4508-8b4a-9974b7e22140/codex-clipboard-551a7dca-3092-4e3b-8b41-1be61a1cc910.png notebooks/assets/mcp-workshop/05-order-skill-tools.png
install -m 0644 /home/npatta01/.codex/attachments/82bea436-9b76-4119-8998-683b62ec11b8/codex-clipboard-9bbf1e66-17ea-4e13-9125-621793cf62e5.png notebooks/assets/mcp-workshop/05-order-skill-sequence.png
install -m 0644 /home/npatta01/.codex/attachments/62032fbf-f972-4caa-842b-c1e7a3b33eec/codex-clipboard-6844d31b-5f89-4350-b2df-a719c1af1934.png notebooks/assets/mcp-workshop/06-ecommerce-subagents.png
install -m 0644 /home/npatta01/.codex/attachments/4716d3e6-759d-4900-a68b-dfffc2a59104/codex-clipboard-12b3eee3-3bc1-4ee8-aaa1-e6ebfa90dd48.png notebooks/assets/mcp-workshop/06-ecommerce-skills.png
```

- [ ] **Step 2: Add a failing contract for exact attachment mapping**

Add this test to `tests/test_mcp_skill_workshop_notebooks.py`:

```python
def test_instructor_notebooks_embed_trace_review_screenshots() -> None:
    expected = {
        "orders_demo": [
            "05-order-mcp-tools.png",
            "05-order-mcp-context.png",
            "05-order-code-tool.png",
            "05-order-code-result.png",
            "05-order-skill-tools.png",
            "05-order-skill-sequence.png",
        ],
        "architecture_demo": [
            "06-ecommerce-skills.png",
            "06-ecommerce-subagents.png",
        ],
    }
    for notebook_name, filenames in expected.items():
        notebook = _read(notebook_name)
        attachment_cells = [cell for cell in notebook.cells if cell.get("attachments")]
        embedded = [
            filename
            for cell in attachment_cells
            for filename in cell.attachments
            if filename != "mcp-inspector-orders.png"
        ]
        assert embedded == filenames
        assert all(
            (ASSET_DIR / filename).read_bytes()
            == base64.b64decode(
                next(cell for cell in attachment_cells if filename in cell.attachments)
                .attachments[filename]["image/png"]
            )
            for filename in filenames
        )
```

Use the test module's existing `ROOT` constant to define `ASSET_DIR = ROOT / "notebooks" / "assets" / "mcp-workshop"` near its other path constants.

- [ ] **Step 3: Add a failing contract for teaching copy and portability**

```python
def test_trace_review_copy_teaches_architecture_tradeoffs() -> None:
    orders = _source("orders_demo")
    architecture = _source("architecture_demo")
    for phrase in (
        "intermediate results return through agent context",
        "fewer calls do not guarantee correctness",
        "`product_name`",
        "loads on demand",
    ):
        assert phrase in orders
    for phrase in (
        "shared running context",
        "separate agent boundaries",
        "additional model boundaries",
    ):
        assert phrase in architecture
    combined = orders + architecture
    assert "/home/npatta01/.codex/attachments" not in combined
    assert "https://" not in "\n".join(
        line for line in combined.splitlines() if "attachment:" in line
    )
```

- [ ] **Step 4: Run the focused tests and verify red state**

Run:

```bash
pytest -q tests/test_mcp_skill_workshop_notebooks.py -k 'trace_review or embed_trace'
```

Expected: the new tests fail because the generated notebooks do not yet contain the eight trace-review attachments or captions.

---

### Task 2: Add the reusable trace-review attachment builder

**Files:**
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Test: `tests/test_mcp_skill_workshop_notebooks.py`

**Interfaces:**
- Consumes: `ASSET_DIR`, a title, explanatory Markdown, and an ordered tuple of `(filename, alt_text)` pairs.
- Produces: `_trace_review_cell(title: str, notes: str, images: tuple[tuple[str, str], ...]) -> nbformat.NotebookNode`.

- [ ] **Step 1: Add the attachment helper next to `_inspector_screenshot_cell`**

```python
def _trace_review_cell(
    title: str,
    notes: str,
    images: tuple[tuple[str, str], ...],
) -> nbformat.NotebookNode:
    image_markdown = "\n\n".join(
        f"![{alt_text}](attachment:{filename})"
        for filename, alt_text in images
    )
    cell = markdown(
        f"""
        #### 🔎 Trace review — {title}

        **What to notice**

        {notes}

        {image_markdown}
        """
    )
    cell.attachments = {
        filename: {
            "image/png": base64.b64encode(
                (ASSET_DIR / filename).read_bytes()
            ).decode()
        }
        for filename, _ in images
    }
    return cell
```

- [ ] **Step 2: Add a focused unit contract for helper output**

```python
def test_trace_review_builder_embeds_ordered_png_attachments() -> None:
    cell = builder._trace_review_cell(
        "Example",
        "One concise note.",
        (("05-order-mcp-tools.png", "Direct Order MCP trace"),),
    )
    assert "#### 🔎 Trace review — Example" in cell.source
    assert "**What to notice**" in cell.source
    assert "attachment:05-order-mcp-tools.png" in cell.source
    assert set(cell.attachments) == {"05-order-mcp-tools.png"}
```

- [ ] **Step 3: Run the helper test**

Run:

```bash
pytest -q tests/test_mcp_skill_workshop_notebooks.py::test_trace_review_builder_embeds_ordered_png_attachments
```

Expected: PASS.

---

### Task 3: Insert Notebook 05 trace-review blocks

**Files:**
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Regenerate: `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`
- Test: `tests/test_mcp_skill_workshop_notebooks.py`

**Interfaces:**
- Consumes: `_trace_review_cell(...)` from Task 2 and the six `05-*` assets.
- Produces: three adjacent review blocks after the direct MCP, MCP Code, and Skill flush cells.

- [ ] **Step 1: Insert the direct Order MCP review after `_flush_cells("direct Order MCP")`**

Use the two direct-MCP images and this teaching copy:

```markdown
- The agent sees `list_orders` and `get_order`, calls them in sequence, and makes another model decision after each tool result.
- The intermediate results return through agent context before the final answer. In this captured run, the final call shows 2,920 tokens, about 3 seconds, and less than $0.01; treat these as one trace, not a benchmark.
```

- [ ] **Step 2: Insert the MCP Code review after `_flush_cells("Order MCP Code")`**

Use the two Code images and this teaching copy:

```markdown
- The agent sees one `execute` schema, writes one bounded program, and receives one final execution result instead of routing every internal payload through its own loop.
- Fewer calls do not guarantee correctness. This generated program reads `product_name`, while the returned item field is `name`, so the answer misses item names. Clear schemas, instructions, traces, and evaluations still matter.
```

- [ ] **Step 3: Insert the Order Skill review after `_flush_cells("Order Skill")`**

Use the two Skill images and this teaching copy:

```markdown
- The trace shows lightweight discovery with `list_skills`, on-demand activation with `load_skill`, and then the focused Order tools.
- The procedure loads on demand, but first-time activation adds model and tool work. In this captured run, the final call reaches 4,322 tokens; compare behavior and context, not only the token total.
```

- [ ] **Step 4: Regenerate and run the Notebook 05 contracts**

Run:

```bash
python scripts/build_mcp_skill_workshop_notebooks.py
pytest -q tests/test_mcp_skill_workshop_notebooks.py -k 'orders_demo or trace_review or embed_trace'
```

Expected: Notebook 05 contains the six attachments in exact order; relevant tests pass while Notebook 06 mapping may still fail until Task 4.

---

### Task 4: Insert Notebook 06 architecture trace reviews

**Files:**
- Modify: `scripts/build_mcp_skill_workshop_notebooks.py`
- Regenerate: `notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb`
- Test: `tests/test_mcp_skill_workshop_notebooks.py`

**Interfaces:**
- Consumes: `_trace_review_cell(...)` from Task 2 and the two `06-*` assets.
- Produces: Skills-first and subagents-second review blocks matching Notebook 06 execution order.

- [ ] **Step 1: Insert the Ecommerce Skills review after `_flush_cells("ecommerce Skills")`**

```markdown
- One ecommerce agent loads the Store and Order Skills, uses their tools, and keeps both domains in one shared running context.
- The captured final call shows 4,873 tokens. The trace makes accumulated shared context visible; use it to discuss whether one agent still owns a coherent job.
```

- [ ] **Step 2: Insert the ecommerce subagents review after `_flush_cells("ecommerce subagents")`**

```markdown
- The parent delegates two bounded jobs, and Phoenix shows separate `agent_run` spans for the Store and Order specialists before the parent combines their results.
- Separate agent boundaries improve isolation and ownership, with the tradeoff of additional model boundaries, latency, and handoff.
```

- [ ] **Step 3: Regenerate and run the complete notebook contract suite**

Run:

```bash
python scripts/build_mcp_skill_workshop_notebooks.py
pytest -q tests/test_mcp_skill_workshop_notebooks.py
```

Expected: all notebook contract tests pass.

- [ ] **Step 4: Verify deterministic generation**

Run:

```bash
git diff -- notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb > /tmp/trace-notebook-first.diff
python scripts/build_mcp_skill_workshop_notebooks.py
git diff -- notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb > /tmp/trace-notebook-second.diff
cmp /tmp/trace-notebook-first.diff /tmp/trace-notebook-second.diff
```

Expected: `cmp` exits 0.

---

### Task 5: Execute, render, safety-scan, and publish private previews

**Files:**
- Validate: `notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb`
- Validate: `notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb`
- Update derived private artifact: `/home/npatta01/codex-rendered/plans/05-orders-mcp-code-skill-instructor-executed.html`
- Update derived private artifact: `/home/npatta01/codex-rendered/plans/06-ecommerce-skills-vs-subagents-instructor-executed.html`

**Interfaces:**
- Consumes: generated notebooks, Python `>=3.12,<3.13`, and environment variables loaded from `/home/npatta01/data/presentation/adk_agent/.env` without copying that file.
- Produces: zero-error executed notebooks in a temporary directory and sanitized tailnet-only HTML previews.

- [ ] **Step 1: Create a disposable Python 3.12 execution environment**

```bash
run_env=$(mktemp -d /tmp/adk-workshop-py312-XXXXXX)
uv venv --python 3.12 "$run_env"
uv pip install --python "$run_env/bin/python" -r notebooks/requirements.txt jupyter nbclient ipykernel
"$run_env/bin/python" -m ipykernel install --prefix "$run_env" --name adk-workshop-py312 --display-name "ADK Workshop Python 3.12"
```

- [ ] **Step 2: Execute both notebooks into a temporary directory**

Use `nbclient.NotebookClient` with `kernel_name="adk-workshop-py312"`, timeout `900`, and `resources={"metadata": {"path": str(repo / "notebooks")}}`. Load values with `dotenv_values("/home/npatta01/data/presentation/adk_agent/.env")` into the parent process environment before launching the kernel. Write executed copies under a fresh `/tmp/adk-workshop-notebooks-*` directory; do not overwrite source notebooks.

Expected for each notebook: zero `output_type == "error"` outputs, expected trace flush text, and MCP cleanup text.

- [ ] **Step 3: Verify trace-specific outputs**

For Notebook 05, require `WM-DEMO-1004`, `291.00`, `processing`, all three Phoenix flush messages, and `Workshop MCP connections closed`; reject `No orders found`, `Traceback`, `Exception`, and `Event(model_version=`.

For Notebook 06, require `WM-DEMO-1004`, `291.00`, `processing`, `Seattle Downtown`, `Saturday`, both Phoenix flush messages, and `Ecommerce instructor connections closed`; reject the same failure strings.

- [ ] **Step 4: Render and safety-scan HTML**

Render both executed copies with `python -m jupyter nbconvert --to html`. Reject HTML containing `/home/npatta01`, `Event(model_version=`, `search_walmart_products`, `get_walmart_product`, or any non-empty `.env` value of length at least eight characters.

- [ ] **Step 5: Refresh and verify private tailnet delivery**

Copy the two safe HTML files to their existing paths under `/home/npatta01/codex-rendered/plans/`. Verify both HTTPS URLs return `200`, and run `tailscale serve status` to confirm the existing portal remains `tailnet only`.

---

### Task 6: Final verification and PR update

**Files:**
- Commit only the eight PNG assets, builder, generated Notebooks 05 and 06, and notebook tests.
- Do not stage unrelated dirty worktree files.

**Interfaces:**
- Consumes: Tasks 1–5.
- Produces: verified commit pushed to existing draft PR #12.

- [ ] **Step 1: Run final focused verification**

```bash
pytest -q tests/test_mcp_skill_workshop_notebooks.py
git diff --check -- scripts/build_mcp_skill_workshop_notebooks.py tests/test_mcp_skill_workshop_notebooks.py notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb notebooks/assets/mcp-workshop
```

Expected: all tests pass and `git diff --check` exits 0.

- [ ] **Step 2: Scan task-owned files for secrets and private attachment paths**

```bash
! rg -n 'AIza[A-Za-z0-9_-]{20,}|AQ\.[A-Za-z0-9_-]{20,}|/home/npatta01/.codex/attachments' scripts/build_mcp_skill_workshop_notebooks.py tests/test_mcp_skill_workshop_notebooks.py notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb
```

Expected: no matches.

- [ ] **Step 3: Commit and push**

```bash
git add scripts/build_mcp_skill_workshop_notebooks.py tests/test_mcp_skill_workshop_notebooks.py notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb notebooks/assets/mcp-workshop/05-order-*.png notebooks/assets/mcp-workshop/06-ecommerce-*.png
git commit -m "Add Phoenix trace walkthroughs to workshop notebooks"
git push origin codex/mcp-workshop-intro-deck
```

- [ ] **Step 4: Confirm PR head**

```bash
gh pr view 12 --json url,state,isDraft,headRefName,commits --jq '{url,state,isDraft,headRefName,lastCommit:(.commits[-1].oid)}'
```

Expected: PR #12 is open, draft, on `codex/mcp-workshop-intro-deck`, and its last commit matches local `HEAD`.

