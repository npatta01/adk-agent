# Part 1 — text review

**Status, 2026-12-04:** the [20-frame local HTML](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part1/preview/part1-preview.html) now starts with the requested Part 1 title slide and uses actual framework/company logos with five alternatives. It retains the earlier clarity/continuity revisions and passed 360 offline checks. Current copy/layouts are in [introduction.html](../sections/part1/content/introduction.html) and [slides.html](../sections/part1/content/slides.html); [sequences.json](../sections/part1/content/sequences.json) supplies the numbered route headers. Original comment-target IDs remain real frames. Visual/copy feedback and final count remain open.

**User correction:** the proposed run/inspect/follow-up sequence read like content for the notebook; the requested deliverable is content for slides. Organize the slides around the explanation and the concrete visuals/code/results that carry it. Keep notebook navigation and execution steps in the demo handoff and presenter notes.

**Ecommerce framing:** the user named search, item details, and order status/order details as needed ecommerce capabilities. Preserve those familiar examples and narrow the working TV-shopping agent to search and item details. The latest conceptual outline may place the examples after the LLM/agent relationship and tool definition rather than first. The suggested customer-question wording is still a proposal. No order tool is being added to the selected notebook.

**Earlier teaching question:** the user asked where the previous discussion ended and whether to define a tool and explain how it is passed. That produced an ecommerce-first bridge proposal. The latest topic proposal below updates the ordering while preserving the definition and passing explanation: actual Python functions are registered with ADK, while descriptions/input schemas are supplied to the model.

**Latest topic proposal:** the user then listed agent versus LLM, what a tool is, tool flow/data passing, ecommerce functions, and agent frameworks versus calling the OpenAI client, and asked what was missing. The revised proposal keeps those five topics, places concrete ecommerce examples before the detailed flow, and adds one worked TV-agent example tying code, returned evidence and the trace together. Make execution ownership and the loop's direct-answer/continuation behavior explicit within the flow rather than creating another broad lesson.

## Updated Part 0 / Part 1 boundary

- Part 0 now has six LLM-only frames: direct call, instructions/context, retained history, input/output tokens and trace inspection. There is no ADK or separate no-tool agent activity there.
- Part 1 owns the first conceptual agent-loop explanation, concrete tool exchange and ADK agent with ordinary function tools. The old audience assumption that Part 0 had already taught the agent loop is superseded.
- Tracing starts with Part 0's first LLM call and remains on throughout. Part 1 extends trace reading to the model/tool exchange; it does not introduce instrumentation as a new lesson.
- Part 2 evolves the function-tool baseline with MCP and Skills. Durable shopper preferences and evaluation remain in later sections.
- The parent owns shared `slides/NOTEBOOK-ALLOCATION.md` working copy, shared status, actual notebook allocation and full-deck integration. Counts and timing are provisional; the Part 0 timing receipt is not a rehearsed full-session budget.

## Proposed section sequence

See the [current outline sequence](part1-outline.md#current-proposed-sequence). The story is LLM call/agent relationship → tool definition → ecommerce functions → tool definitions/calls/results and the agent loop → client/framework responsibilities → the actual TV agent and trace. These are conceptual blocks, not a requirement for exactly six physical slides.

The former six-slide explanatory proposal is superseded by this boundary-aware proposal. Its learning aims remain relevant; its slide count and the earlier seven-step activity sequence are not binding.

## First slide — section title

The user requested a horizontal section title first on 2026-12-04. The preview now opens with **Part 1 — Agents and function tools** (`part1-title`). See [current first-slide copy](part1-outline.md#current-first-slide--section-title). The next slide is **From an LLM call to an agent** (`part1-llm-agent`). It makes the model a component of the coordinating program. The [ecommerce example copy](part1-outline.md#ecommerce-examples--proposed-exact-copy) remains available for the later concrete examples. This supersedes the prior ecommerce-first ordering; no exact wording has been approved.

## Standalone preview delivery — 2026-12-02

- Preview authority comes from the user's direct request above. Earlier instructions to hold rendering are satisfied by this explicit request to see the slides; no additional confirmation was required.
- The 14 frames unfold the six discussion blocks; they are not a new mandatory slide budget. Reused frames `part0-agent` and `part0-loop` keep their actual IDs, static diagrams and separate answer/input boundaries.
- Reused the exact approved artwork once, the accepted opening/closing styles and original local icons. The main HTML is a self-contained offline file with selectable highlighted code, themes, notes and original recorded capture dialogs.
- Clearly separated recorded function-call evidence and selected tool-result fields from historical model shortlist/comparison output. Saved candidate dictionaries and detail responses are truncated, so no verified-current catalog or fully grounded-answer claim is made.
- Verified all 14 slides across five viewport sizes and three offered concrete themes: 210 checks passed, with no issues, page errors or network requests. Functional checks cover controls, original-art hash, code source/copy, transferred deep links, captures, print and system appearance.
- Visually reviewed every desktop slide through a contact sheet, inspected complex phone frames individually, and rendered the accepted references for comparison. A clipped docstring was fixed by soft wrapping without changing source text. A separate temporary-directory rebuild produced byte-identical HTML.
- Full receipts and rebuild commands: [part1/README.md](../sections/part1/README.md), [PLAN.md](../sections/part1/PLAN.md), [verification.json](../sections/part1/verification.json). No shared build, notebook, service, infrastructure, publication, PR or external sharing change is included.

## Transferred explanation reuse

### Browser comment — right-side grouping, December 4

Moved **Both approaches can implement the same agent loop** and the five official logo options into the right-hand framework column beneath the ADK explanation. A compact three-column logo grid preserves all names and links; the phone layout uses two columns. Icons and headings now align within each comparison column. The revised 20-frame preview passed 360 offline checks with no issues, errors or network requests, and a portable rebuild was byte-identical. Exact-user-size, phone and dark views were inspected.

### Section title and actual logo request — December 4

The first frame is now a centered section title; the original LLM/agent comparison follows, retaining its ID. The latest browser comment requested actual company/framework logos and roughly five options to show the wider ecosystem. `part1-frameworks` now shows the actual ADK logo and five alternatives: LangGraph, OpenAI Agents SDK, Microsoft Agent Framework, CrewAI and Pydantic AI. Official framework/company marks replace generic symbols in this part of the slide; the implementation and comparison lesson remain unchanged.

Source URLs, original-byte hashes and local assets are in `part1/assets/framework-logos.json` and `assets/framework-logos/`. Each alternative links to its official documentation. Logos are embedded into the HTML for offline viewing. Verified 360 layout/theme checks, original logo bytes and official links, first-slide order, existing controls and evidence fidelity; no issues, errors or network requests. The portable rebuild was byte-identical. Title and framework desktop/phone/dark views were inspected. The previous 19-frame source and title-only 20-frame receipt are archived in the owned bundle. User visual approval remains open.

### Earlier browser comments 1–5 — December 4 revision

| Comment / original target | Change |
| --- | --- |
| 1 — first-slide LLM block | Added a model icon beside the label, reused on the loop's model call. |
| 2 — first-slide tool block | Added a wrench icon; result/history also has a consistent message symbol. |
| 3 — `part1-frameworks` | Defined ADK before its use in code. Added names, generic icons and official links for LangGraph and OpenAI Agents SDK below the comparison. |
| 4 — `part1-definitions` and following exchange | Kept the smaller readable frames and added the same four-step route to each header, with explicit current-step labels. This preserves the earlier density correction while making continuity visible. |
| 5 — `part1-agent` and execution example | Added a preceding overview plus a shared six-step route: Define → Search → Shortlist → Details → Compare → Trace. |

Verified 342 offline layout/theme checks across 19 frames, including the exact user viewport, with no issues/errors/network requests. Numbered route/current-step consistency, source/art fidelity and controls also passed. A temporary-directory rebuild was byte-identical. The first slide's icons, framework definition/alternatives, shared headers, overview and affected phone layouts were inspected. Full source and receipt for the prior 18-frame revision are archived under `part1/review/revisions/2026-12-02-v2/`.

The ADK, LangGraph and OpenAI Agents SDK references were verified against official documentation on 2026-12-04. The comparison does not change the selected implementation or imply that OpenAI's agent SDK is its ordinary model client. No new model/catalog/telemetry run or order tool was added.

### Earlier browser comments 1–5 — December 2 revision

| Comment / original target | Change and teaching purpose |
| --- | --- |
| 1 — `part1-llm-agent` | Aligned comparison headings, a visible central divider and a real return arrow make the single model call versus coordinated loop distinct. |
| 2 — `part1-tool` | Code-free action definition with Python function, API request and Bash command examples. The exact search interface appears later, after ecommerce examples. |
| 3 — `part0-agent` | Full static loop moved to slide 3, immediately after the plain-language tool definition. It gives an early overview before the concrete exchange. |
| 4 — `part0-loop` | Dense exchange split into model inputs, tool request, Python execution and returned context. This original ID now belongs to the final result-to-model frame; original source remains frozen for reference. |
| 5 — `part1-frameworks` | Added `part1-framework-transition`, “Who manages this loop?”, directly before the comparison. It motivates the implementation choice after the mechanism is understood. |

The revised six-size/theme run passed 324 checks, including 1268×889; no issues, page errors or network requests. A fresh temporary-directory build was byte-identical. The current contact sheet, exact-user-size views, affected phone frames and a dark comparison were visually inspected. The preview path, controls, historical evidence, artwork and existing target IDs are preserved. The initial source/receipt are under `part1/review/initial-preview/`.

- Read the [transfer README](../sections/part0/transfers/README.md) and [exact outline](../sections/part0/transfers/part1-outline.md), and inspected the HTML/renderer fragments as source text. Placement in Part 1 is confirmed; the proposed order and remaining visuals/copy are independently reviewed here.
- Preserve `part0-agent` (**An LLM agent runs a loop**) as a static enlarged loop with its separate direct-answer branch. Introductory sentences stay in notes.
- The original `part0-loop` (**What happens between model calls?**) is preserved as an archived source reference. Its active ID now marks **Return the result to the model**, after the user's density feedback. Separate instruction/tool-definition inputs and the query-only search contract are retained across the new smaller steps.
- The transferred presenter notes still mention a no-tool ADK exercise and Part 1 as a future section. Use the updated Part 1 handoff in the owned outline; those old activity references are superseded. The transfer files themselves were left unchanged.
- The transferred instruction/tool description is explanatory text, whereas the selected notebook has its own actual `SYSTEM_INSTRUCTION`. Preserve that distinction and review any visible alignment before presenting it as notebook code.
- Generic retained conversation history is not ADK's separate named `session.state` dictionary or a durable shopper preference store.
- The full `part0-agent` source is reused earlier with its real ID and corrected notes. Active `part0-loop` now comes from the revised introduction source, not the crowded archived fragment. Footers are renumbered; standalone Part 0 redirect aliases remain omitted. The parent still owns main-deck integration.

## Verified preparation findings

- Local `search_products(query: str)` accepts only `query`. Local `get_product_details(product_id: str)` accepts a numeric ID obtained from search; the notebook dynamically extracts an ID for its direct preview.
- Notebook cell 15 creates one `function_tools_runner`. Cells 17 and 20 reuse that runner and `session_id='product-function-tools-session'`. Keep both for the follow-up; `workshop.run_agent()` is not a replacement for this retained conversation.
- The selected notebook uses direct Gemini (`GOOGLE_MODEL`) and Google GenAI tracing. Align it with the current shared OpenRouter workshop preparation before delivery; no provider change has been made here.
- Re-read the actual registration in notebook cell 15 and both catalog function interfaces for the user's tool-definition question. The official [ADK function-tool documentation](https://adk.dev/tools-custom/function-tools/#how-it-works) confirms that registered functions are wrapped as tools and their signatures/docstrings/type hints inform the model-facing schema. No raw provider envelope or new SDK argument has been invented.
- Checked local workshop sources for an existing OpenAI-client loop, then consulted the official [OpenAI function-calling guide](https://developers.openai.com/api/docs/guides/function-calling#the-tool-calling-flow) for the newly requested comparison. It supports the application-managed function-calling loop; do not imply that an agent requires a framework. This is documentation review, not a new client implementation or model run.
- Saved stdout records a search in Turn 1 and two detail calls in Turn 2. These are historical notebook outputs, not a new run or a guarantee about the next run's trajectory.
- All five trace PNGs referenced in notebook markdown are embedded attachments in cells 18 and 21. The earlier outline's claim that they were missing has been corrected. The two reused captures, turn-1-tool-call.png and turn-2-detail-calls.png, were extracted and visually inspected before use in the preview.
- The direct preview's first saved search candidate is a 43-inch TV. Demonstrate the dynamic ID contract without describing the first candidate as a qualifying 55-inch match.
- Describe the two turns separately when presenting their traces; do not promise that both turns appear as one trace without inspecting the selected capture.
- This review read notebook JSON source and selected saved evidence only. No live model, catalog or telemetry requests were made, and no credentials were accessed.

**Next action:** share the standalone HTML and review the user's slide-specific feedback, preserving stable IDs and evidence labels. Keep changes within the owned Part 1 source and review files; leave full-deck integration to the parent.

## PR and main-chat handoff request — 2026-12-04

The user explicitly requested the Part 1 PR and a message to the main chat. Scope is the standalone `part1/` bundle and these two owned review/outline files. The private repository PR saves the current 20-frame revision; it does not merge, deploy, alter notebooks or integrate the main deck. See [HANDOFF.md](../sections/part1/HANDOFF.md) for stable IDs, source/sequence helpers, provider/session/evidence boundaries and rebuild verification.

**Completed save point:** [PR #28](https://github.com/npatta01/adk-agent/pull/28), content commit `9e4faf50bb3e6896ac76398caae494d97695267d`, is open and mergeable with 40 scoped files. The isolated bundle passed all 360 offline checks and reproduced the reviewed HTML byte-for-byte. The user-authorized handoff was sent to the main chat with stable-ID, route-helper, provider, session and historical-evidence notes. The PR remains unmerged.
