# Workshop Trace Screenshots — Design

## Objective

Embed the eight supplied Phoenix trace screenshots in the instructor notebooks so the trace comparison remains visible when the notebooks are shared or rendered offline. Add concise teaching notes that explain what each trace demonstrates without turning the notebooks into Phoenix documentation.

## Placement

### Notebook 05 — Orders: MCP, MCP Code, and Skill

Insert one trace-review block immediately after each completed run and Phoenix flush:

1. **Order MCP agent** — screenshots 1 and 2.
   - Show the direct `list_orders` → `get_order` sequence.
   - Call out that intermediate results return through agent context.
   - Note the visible latency, cost, and 2,920-token final call without claiming those values are universal benchmarks.
2. **Order MCP Code agent** — screenshots 3 and 4.
   - Show that the agent sees one `execute` tool and writes one bounded program that composes Order operations.
   - Contrast the smaller visible agent loop with direct calls.
   - Explicitly identify the generated-code field mismatch: the program reads `product_name`, so item names are missing even though the order tools returned item data. Frame this as the lesson that fewer calls do not guarantee correctness; generated code still needs clear schemas, instructions, tracing, and evaluation.
3. **Order Skill agent** — screenshots 5 and 6.
   - Show discovery (`list_skills`), activation (`load_skill`), and then the focused Order tools.
   - Explain that the procedure loads on demand, while the first activation adds model/tool work and therefore may use more tokens than a direct path.

### Notebook 06 — Ecommerce Skills vs Subagents

Insert one trace-review block after each architecture run and Phoenix flush:

1. **Ecommerce Skills** — screenshot 8.
   - Show one agent loading Store and Order Skills into a shared running context.
   - Point out the accumulated shared context and visible 4,873-token final call.
2. **Ecommerce subagents** — screenshot 7.
   - Show the parent delegating two bounded jobs to separate specialist `agent_run` spans and then combining results.
   - Emphasize separate agent boundaries and the tradeoff of additional model boundaries, latency, and handoff.

The source attachment order is preserved for Notebook 05. Notebook 06 reorders its two images to match the notebook's execution order: Skills first, subagents second.

## Embedding

- Copy the supplied PNGs into `notebooks/assets/mcp-workshop/` with descriptive, stable names.
- The notebook builder reads those files and embeds each image as a Markdown cell attachment (`attachment:` URL with base64 notebook attachment data).
- Generated notebooks contain the image bytes and do not depend on repository-relative paths, external URLs, Phoenix access, or the original Codex attachment paths.
- Use one image per Markdown cell at full available width. Keep each image adjacent to its short “What to notice” note for comfortable JupyterLab and HTML viewing.
- Do not expose credentials, environment files, or private filesystem paths.

## Source of Truth

Update `scripts/build_mcp_skill_workshop_notebooks.py`; do not hand-edit generated notebook JSON. Add a small builder helper that creates an image-review Markdown cell with an attachment. Regenerate Notebooks 05 and 06 from the builder.

## Validation

- Extend notebook contract tests to verify:
  - all eight stable image assets exist;
  - Notebook 05 contains six embedded attachments in the intended sections;
  - Notebook 06 contains two embedded attachments in execution order;
  - captions contain the direct-context, bounded-code, generated-code correctness, Skill activation, shared-context, and separate-boundary lessons;
  - generated notebook Markdown does not reference Codex attachment paths or external screenshot URLs.
- Regenerate twice and require no diff on the second build.
- Execute Notebooks 05 and 06 top-to-bottom on Python 3.12 using the project-level `.env` without copying credentials into the notebooks.
- Render sanitized private HTML previews, scan them for credentials, private paths, raw ADK event dumps, and old Walmart-specific Product names, then refresh the existing tailnet-only links.
- Run the focused workshop notebook test suite before updating the existing draft PR.

