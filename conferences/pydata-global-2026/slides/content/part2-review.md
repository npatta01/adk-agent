# Part 2 review and source record

## Current status — 2026-12-04

- Requested workflow: compact proposed story, then exact text and a visual cue for one slide at a time. No HTML or artwork before text review and an explicit production request.
- Current preview: [part2-outline.md](part2-outline.md). The user approved the seven-slide standalone section on 2026-12-04 (“perfect”) and requested a PR and handoff to the main chat. Main-deck integration and Product notebook rehearsal remain separate. The approved section keeps the simplified initialized-session example, concrete Skill, separate diagram and large ADK code.
- Write ownership: this file, `part2-outline.md` and the user-authorized standalone `part2/` preview. Earlier `mcp-outline.md` and `review/parallel-content/mcp-tools.md` remain read-only references. Shared records, other sections, notebooks, runtime, services and main-deck integration belong to their existing owners.
- Governing boundary: Part 0 is LLM-only; Part 1 introduces the first agent loop and ordinary function-tool agent; Part 2 adds MCP and Skills to that baseline. The handoff to this chat supersedes older notes assigning the Part 2 discussion to the parent.

## Approval and PR packaging — 2026-12-04

The user approved this section and explicitly authorized creating its PR and messaging the main slides chat (`01a22866-0498-70a1-9943-d2f25dcf2bb0`). This supersedes the earlier local-only/no-PR/no-message boundary for this scoped delivery. No merge or publication is requested.

[PR #29](https://github.com/npatta01/adk-agent/pull/29) is open and unmerged on `codex/pydata-part2-slides-20261204`. The verified PR/handoff was sent to the main slides chat on 2026-12-04.

The PR packages only the current part2/ bundle and the two owned content records. The shared dirty checkout and concurrent work remain intact. A managed checkout based on origin/main is used for the PR. [HANDOFF.md](../sections/part2/HANDOFF.md) records accepted IDs, integration requirements and notebook boundaries. Approved HTML bytes are frozen in content/review-baseline.json; clean-checkout verification uses that compact source-hash receipt rather than historical HTML/screenshots. Historical review-context receipts remain packaged; full local previews and superseded rasters are excluded.

## Earlier simpler Python client with visible discovery — 2026-12-04

The user questioned whether the nested async setup was intimidating, then pointed out that the discovered `tools` value was unused. They accepted the proposed simplification and printing the discovered names.

- Slide 4 is explicitly labeled **Inside an initialized MCP session**. Its selected source begins with `available = await session.list_tools()` and `print([tool.name for tool in available.tools])`, followed by the existing query-only Product call.
- Moved transport/session setup and initialization into Notes beside the imports; the complete async teaching function still includes those contexts and returns the discovered definitions and result. The right-hand explanation now focuses on Discover and Call.
- Discovery is visible, while the manual call still selects a published tool by name. No model chooses a tool here, and no fabricated output is shown. `.tools`/`.name` access is grounded in current service test source, including lines 201, 606 and 723.
- Verification: **126 offline layout/theme checks passed**, plus controls, notes, exact source text, phone keyboard scrolling, system appearance and print. Main code uses the discovery value, setup is in Notes, the other six sections are source-identical, Python sources compile and a source-only rebuild is byte-identical. No issues, page errors or network requests; no live Product run. Inspected desktop/comments and phone views.
- Preserved the other six slide sections and code-source boundaries. The preceding version is archived in [before-mcp-client-simplification](../sections/part2/review/before-mcp-client-simplification/review-context.json).

## Earlier dedicated ADK code slide — 2026-12-04

The user requested more space for the code and then suggested giving it its own slide.

- Retained `part2-skill-mcp` as slide 6 with the liked combined diagram; restored the illustrative search → returned IDs → details strip.
- Added `part2-adk` as slide 7. Its code fills the main content area at 24px instead of 18px. The same canonical teaching function is formatted into shorter lines and clear groups; the displayed excerpt is generated from that source.
- Kept the first five sections unchanged. Imports, connection configuration, model/directory setup and cleanup remain in Notes. No notebook/runtime or live execution change.
- Verification: **126 offline layout/theme checks passed**, plus controls, notes, exact highlighted excerpts, phone keyboard scrolling, system appearance and print. Dedicated desktop code is 24px; first five sections and combined-diagram markup are preserved. No issues, page errors or network requests. Python syntax and source-only HTML/manifest rebuilds pass. Inspected the diagram/code at the comments viewport and the new code slide on phone.
- Preserved the preceding six-slide preview in [before-adk-separate-slide](../sections/part2/review/before-adk-separate-slide/review-context.json).

## Earlier six-slide code walkthrough — 2026-12-04

The user proposed MCP/Python client, Skill and ADK snippets, then accepted the recommended four teaching slides plus the existing divider and problem slide with “k do.” This authorizes the local six-slide revision.

- Preserved the first three sections and approved-style divider robot. Added `part2-mcp-python`: a selected eight-line direct MCP client using initialize, list_tools and call_tool. No agent loop is reintroduced and no returned catalog data is invented.
- Reworked `part2-skills` around a concrete new slide teaching package, `part2/content/examples/product-research/SKILL.md`. It adapts existing Product guidance and Order ADK metadata. Its four Procedure lines and selected frontmatter fields are displayed exactly. Optional references/scripts are package possibilities; the example contains only SKILL.md.
- Reworked `part2-skill-mcp` to retain the exact combined-diagram markup and show the six-line ADK composition beneath it. This is a Product adaptation of the actual Order wiring and workshop McpToolset constructor, with no invented loader helper. Imports, endpoint/model/directory configuration, cleanup and readiness boundaries remain in Notes and the examples README.
- Added complete, non-invoked Python teaching functions for client and agent construction. The build syntax-checks them and derives the visible excerpts. These are new slide sources, not a claim that the existing Product notebook helper gaps are fixed. Direct tools, local script-backed Skills and Code Mode remain distinct.
- Source API versions are the current repository pins: MCP 2.3.0 and google-adk[mcp] 2.15.1. The MCP transport's two-value context-manager shape is taken from the current service test source. No live connection, model, catalog, evaluator or notebook run was made.
- Verification: **108 offline layout/theme checks passed**, plus controls, notes, exact highlighted excerpts, phone keyboard scrolling, system appearance and print. No issues, page errors or network requests. The first three sections and combined-diagram markup are preserved. Both Python sources compile, actual server argument contracts and Skill/tool filters agree, and a source-only rebuild produces byte-identical HTML and manifest. Inspected desktop, phone and dark views. These checks do not verify runtime imports or Product execution.
- The five-slide baseline is preserved in [before-code-sequence-revision](../sections/part2/review/before-code-sequence-revision/review-context.json). The earlier whole-slide pixel-preservation claim is historical: the final slide now intentionally has code and a new number. Its combined diagram markup is preserved.

## Earlier match of the approved robot — 2026-12-04

The user requested the same robot used elsewhere and noted that origin was updated.

- Refreshed origin refs. `origin/main` is `e5f539d813dfe282808451348b8289362b509dd7`, including the saved Part 1 section. The approved `opening-setup/assets/shopping-crew-associate-v4.png` matches local bytes exactly, SHA-256 `8957c72e7a5ca541c5ffbf60a3d07aef4f3ff85309c8e190957e6104ba956bdf`. No shared working files were pulled, reset or merged.
- Replaced the earlier bare-metal robot with a new isolated rendering derived directly from that approved associate: blue STAFF vest, pale collared polo, khaki trousers and the same teal/gold identity. [Prompt and provenance](../sections/part2/assets/divider-agent-associate-v2-prompt.md). This new asset remains subject to review; the approved original is unchanged.
- Verification: **90 offline layout/theme checks passed**, plus controls, notes, system appearance and print. No issues, page errors or network requests. Divider CSS and four later slide sections are unchanged, liked composition pixels match, transparency is preserved and a source-only rebuild is byte-identical. Inspected the revised character at the comments viewport and on phone.
- Retained all divider labels, connections, styles and the four later slide sections. The preceding version is archived in [before-associate-match-revision](../sections/part2/review/before-associate-match-revision/review-context.json).

## Earlier explicit Skill and MCP roles on the divider — 2026-12-04

The user found the playbook/cable metaphor insufficiently clear and suggested multiple Skills or a clearer tie to the section.

- Replaced the standalone metaphor with an illustrated overview: three Skill folders (**Find products**, **Compare options**, **Check orders**) guide one agent; a separate **MCP** connection reaches an **MCP server** with Search, Details and Orders tools.
- Folder names, `SKILL.md` filenames, role labels and connections are selectable HTML. Dashed purple guidance differs from solid teal tool access. The isolated painted robot preserves the Workshop Trail warmth without carrying the mechanism by itself.
- Skill names illustrate possible task packages; they are not an implemented notebook inventory or a one-Skill-per-tool rule. The agent represents the application/runtime, which handles MCP through its client. This divider gives orientation; later slides explain the mechanics.
- [New character asset prompt and provenance](../sections/part2/assets/divider-agent-v1-prompt.md) record built-in image generation. Earlier images remain unchanged. The preceding version is archived in [before-labeled-divider-revision](../sections/part2/review/before-labeled-divider-revision/review-context.json).
- Scope: divider only; all four later slide sections and the liked combined diagram are unchanged.
- Verification: **90 offline layout/theme checks passed**, plus controls, notes, system appearance and print. No issues, page errors or network requests. Verified three editable Skill folders and explicit MCP labels, transparent character art, unchanged later sections, liked composition pixels and a byte-identical source-only rebuild. Inspected the divider at the comments viewport, on phone and in dark mode.

## Earlier capability story and section artwork — 2026-12-04

The latest comments ask for a more relevant divider image and broaden the second problem beyond gluing tool calls together: “search” can involve broad requests, facets and breaking the request down.

- Replaced the TV-shopping divider image with a proposed Workshop Trail scene: the robot consults a purple playbook beside a connected tool cabinet. Created with the built-in image generator, using the earlier `remote-tools.png` as its rendering/character reference. [Artwork prompt and provenance](../sections/part2/assets/capability-playbook-tools-v1-prompt.md). Earlier approved assets are preserved unchanged.
- Slide 2 retains **Client maintenance** and now uses **Building a capability**. The actual `search_products(query)` interface sits above three decisions: explore a broad request; identify facets such as budget and features; break into smaller queries. A reusable Skill can package this know-how and supporting context.
- These are possible strategies, not a claim that the current Product Skill already implements query decomposition or that the search API accepts facet/filter parameters. Notes retain the query-only contract, actual baseline guidance and implementation boundaries. No notebook or runtime was changed.
- Verification: **90 offline layout/theme checks passed**, plus controls, notes, system appearance and print. No issues, page errors or network requests. The copied artwork retains transparency; the liked diagram's exact content pixels are preserved; a source-only temporary rebuild is byte-identical. Inspected the revised frames at the comments viewport, on phone and in dark mode.
- Preserved the MCP definition, Skill introduction and combined diagram sections. The preceding version is archived in [before-capability-revision](../sections/part2/review/before-capability-revision/review-context.json).

## Earlier divider image and two design problems — 2026-12-04

The follow-up browser comments request an image on the divider and an explicit motivation for both MCP and Skills before their definitions.

- Reused the exact approved shopping illustration on `part2-section` only. The technical MCP slide retains its model/client/server diagram.
- Replaced the single maintenance issue on `part2-implementation` with **Two problems to solve**: **Client maintenance** and **Guidance across tools**. The first shows app-owned API paths, input checks and error handling. The second asks how the tools work together: choose inputs, connect steps and provide context.
- Presenter notes acknowledge that tool descriptions, system instructions and the user prompt already supply some guidance. The design motivation is a reusable procedure for the wider task. No observed failure or measured improvement is claimed.
- MCP follows the integration problem; Skills follow the guidance problem; the existing combined slide shows both together. The other three slide sections are unchanged.
- Verification: **90 offline layout/theme checks passed** plus controls, notes, system appearance and print. No layout issues, page errors or network requests. Approved artwork hash, the three later slide sections and the liked diagram's content pixels are preserved; a source-only temporary rebuild is byte-identical. Inspected the changed frames at the comments viewport, on phone and in dark mode.
- Preserved the preceding five-slide version in [before-two-problem-revision](../sections/part2/review/before-two-problem-revision/review-context.json). Latest verification is recorded in [verification.json](../sections/part2/verification.json).

## Earlier browser comments and revised preview — 2026-12-04

User feedback: the MCP opening did not define MCP; the fox/robot illustration did not help. The user likes the combined Skill/MCP slide. They requested a section divider first and an implementation problem second. This authorizes the scoped revision; the positive reaction is not blanket approval of the deck.

- Added title-only **MCP and Skills**, stable ID `part2-section`.
- Added **Our app maintains the API wrappers**, stable ID `part2-implementation`. Its illustrative diagram shows API paths, input checks and error handling inside the application's wrappers, grounded in the real local product client. It motivates the integration boundary without repeating the function-tool lesson or claiming all client integration disappears with MCP.
- Revised `part2-mcp` to explicitly define Model Context Protocol and show the model and MCP client inside the application, connected to a server publishing names, descriptions and inputs. Rechecked the official architecture reference. Removed the fox/robot image from every rendered slide.
- Preserved `part2-skills` and `part2-skill-mcp`. The combined slide's exact section source and rendered content pixels above its renumbered footer match the preserved baseline at 1268 × 889. Its ID remains stable for comments/bookmarks.
- Baseline: [review context and preservation hash](../sections/part2/review/before-2026-12-04/review-context.json). The original preview, source/style, manifest and verification are retained beside it.
- Verification: **90 offline checks** across five slides, six viewports and three concrete themes, plus controls, notes, visible definition/order, image removal, stable tool interfaces and print. No layout issues, page errors or network requests. A portable temporary-directory source rebuild is byte-identical.
- Inspected the three new/revised frames at the user's viewport and on phone; the combined slide is pixel-identical above its new page number. Full receipt: [verification.json](../sections/part2/verification.json).

No shared source/build, notebook/runtime/service, branch, sharing or publication change. Next: reopen this local preview and review the user's next slide-specific feedback.

## User-requested slide preview — 2026-12-02

The user's request to create slides authorizes this standalone preview. Built only in the assigned `conferences/pydata-global-2026/part2/` directory, with updates to the two owned content records. No new branch/worktree, shared renderer edit, notebook/runtime/service change or publication was performed.

- Three frames: **Let the server provide the tools**, **Give the agent a reusable procedure**, and **Use the Skill with MCP tools**.
- [Editable standalone HTML](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part2/preview/part2-preview.html); current copy/layout is [part2/content/slides.html](../sections/part2/content/slides.html). The compact outline remains the discussion map.
- Reused the exact approved opening artwork once, original diagram icons, accepted Workshop styling and existing presentation controls. No image generation or extra function-tool recap.
- Notes contain source references, the real Order SkillToolset composition pattern and Product preparation gaps. The displayed Product tool interfaces are exact; the flow remains explicitly illustrative.
- Verified **45 offline layout/theme checks** across three frames, five viewport sizes and three concrete themes, plus keyboard/chooser navigation, notes, selectable highlighted interfaces, original-art bytes, system appearance and print. No layout issues, page errors or network requests.
- Inspected every desktop/phone frame and the dark combined diagram. Corrected phone word wrapping and changed phone MCP arrows to point between the vertically stacked agent and server. The system-theme check now waits for the actual asynchronous appearance event.
- A source-only temporary-directory rebuild produced byte-identical HTML. Full receipts and rebuild details are in [part2/verification.json](../sections/part2/verification.json) and [part2/README.md](../sections/part2/README.md).

The user requested a preview, not final visual approval or main-deck integration. Next: review slide-specific feedback in this chat.

## User direction — 2026-12-02

### Latest correction and authorized work

Latest feedback: after requesting less text, the user pointed out that Skills and Skill use of MCP were missing from the visible outline. The concise outline now includes three explicit frames: MCP tools, reusable Skill instructions, and the same agent following Skill guidance while calling MCP tools. The short search → returned IDs → product_details flow is illustrative, not a captured execution. The user wants less prose, not less coverage of either concept. Exact copy remains proposed.

The user clarified that Part 1 already shows the agent and ecommerce tools. They explicitly objected to another function-tool piece or tool-definition replay. Part 2 should make a quick transition: the server supplies tools and their definitions through MCP; Skills provide detailed instructions about using tools and following flows. Shopping should remain a light familiar example rather than dominate the explanation.

They asked to work on this and show the result as they disconnected from voice. This authorizes revising and presenting the content draft. It does not settle exact slide wording or request a new HTML/artwork preview. The revised outline therefore contains the exact first MCP slide, a visual cue and a short presenter bridge into Skills, leaving later slide wording for sequential review.

The model/client distinction is retained: the application's MCP client discovers and invokes server tools; selected tool definitions enter the model's context. A Skill guides the same agent using its tools. The familiar product search, product details and order-lookup labels are capability examples; the selected TV notebook still has only its existing product operations.

This correction supersedes the earlier suggestion to replay the baseline and the panel's TV-heavy opening. The general evolution and same-agent composition remain accepted; the latest user correction determines how they are taught.

### Earlier discussion

The user asks to assume the preceding section ends with functions as tools, then tell a connected story in which MCP supplies server-side tools and the instructions live in a Skill. The earlier proposed response centered the same agent and two responsibilities: catalog operations supplied by the server, and a shopping procedure packaged in a Skill.

The user rejected that static "two reusable pieces" framing and clarified that MCP and Skills are the evolution, providing more structure/guidance. They then explicitly accepted: “Our agent can already call Python functions. Now let’s give it a more structured way to access tools through MCP, and reusable guidance for using those tools through Skills.” They requested discussion with the advisor. This accepted direction supersedes both prior opening proposals.

Preserve the exact two-turn TV request for worked comparisons. Show the same agent changing over time: replace its directly registered function-tool surface with MCP tools, then add Skill guidance while retaining MCP. A short general role instruction may remain in the agent; the Skill holds task-specific guidance. The user has accepted the story, not exact slide wording, visual production or notebook changes.

## Advisor review — 2026-12-02

Used the `project-advisor` skill's standard panel with one frozen, private, task-scoped packet (25,737 bytes). Every selected reviewer received the identical evidence and focus: refine the accepted function-tool → MCP → MCP plus Skill evolution into an accurate, gentle sequence for the same two-turn TV shopping agent, including a concrete opening and minimum real mechanics. The packet contained selected current source/JSON cells and task requirements, excluding credentials, raw session history, raw logs and unrelated material. Reviewers were read-only and prohibited from tool use or implementation.

Requested and effective profile: **standard**. The first sandboxed attempt could not run the reviewers successfully. The authorized retry outside that sandbox completed three reviews; it did not substitute an unavailable provider/model or change the 1,200-second configured timeout.

| Lane | Model / effort | Authentication | Final status and meaningful advice |
| --- | --- | --- | --- |
| Sol | `gpt-6-sol`, xhigh | ChatGPT subscription | OK. Preserve the two turns and trace evidence while changing the connection and adding guidance. |
| Astra | `gpt-6-astra`, xhigh | ChatGPT subscription | OK. Make each need visible before its wiring; the opening should preview the cumulative progression. |
| Claude | `opus` alias, max | First-party claude.ai subscription | OK. Distinguish changing the tool supplier from adding a Skill, and retain the MCP toolset explicitly in the composition. |
| Gemini | `gemini-3.8-flash-high`, high | Required model unavailable through Antigravity | Unavailable. No inference/review; not included in agreement. |

Data class: **private**. No public/provider-reuse authorization was required or used. The runner declares provider data use `none` and training use not permitted for every selected lane; no training-enabled endpoint was used. No OpenCode lanes were selected, so OpenCode runtime cleanup was not applicable. After synthesis, verified all four final lane statuses and removed the private result, frozen packet, launcher/arguments files and their temporary directory. Raw reviews were not copied into the repository.

### Synthesis checked against source

- All three successful reviews support the accepted evolution. The strongest shared advice is **function tools → MCP tools → MCP tools + Skill**, preserving the same agent, task and loop. Avoid a path ending simply in “Skill,” which could imply replacement of MCP.
- Ordinary function tools already have names, descriptions and schemas. MCP adds a standard interface for server-published tools. The local HTTP client and demo server confirm that the change is not offline data becoming remote data.
- The baseline system instruction is broad. Add a reusable task procedure without claiming that an existing detailed inline procedure was moved verbatim. Tool docstrings already offer per-tool hints; Skill guidance covers the multi-step task. Claude highlighted this nuance most explicitly.
- The current Order `additional_tools` composition is evidence for the same-agent mechanism, not a completed Product run. A suggestion to adapt that code is still a proposal. Skill metadata alone does not establish access; the host must supply tools/execution.
- Preserve the original two user turns. The unchanged prompts also contain guidance, so comparisons should explain the source of guidance and inspect actual calls, without attributing any improvement to the Skill or requiring detail calls in a particular turn.
- There is no consequential disagreement about the direction. Recommendations differ in how much baseline to replay and how much text to put on the opening. Keep recall brief because Part 1 already teaches function tools, and use one visual progression with short labels.
- Keep Code Mode and local script execution in supporting notes. Product helper, provider, cleanup and fresh trace gaps remain preparation dependencies.

The P2-01 copy produced at this stage was the primary agent's synthesis, not panel approval of slide text. The latest user correction above subsequently replaced that baseline-replay opening with a direct MCP opening. No HTML, artwork, notebook or runtime changes were made for the advisory review or the revised text draft.

## Source inspection

Inspected `slides/AGENTS.md`, `NOTEBOOK-ALLOCATION.md`, `DECK-MAP.md`, `SLIDE-OUTLINE.md`, both earlier MCP drafts, `slides/sources.json`, the earlier MCP/Skills deck model and relevant diagram source, the Product notebooks and Skills below, the current Order optimization notebook, `workshop/mcp.py` and the demo MCP server. Applied the technical-writing presentation and tutorial profiles. The earlier drafts' optional-Skills framing is superseded by this chat's instruction to teach both.

Notebook cell references are zero-based. Inspection read JSON source cells and bounded selected saved text; it did not execute notebooks or display images, protocol payloads or thought-signature fields.

| Existing source | What is present | Teaching implication |
| --- | --- | --- |
| Product notebook 02, cells 9, 15, 17, 20 | Directly registered `search_products` and `get_product_details`, one retained runner and two TV-shopping turns | Baseline task and prompt boundaries to preserve |
| Product notebook 03, cells 9, 13, 15, 17, 20 | `product-shopping/`, `load_skill_from_dir`, `SkillToolset` with an explicit local executor, and the same two prompts | Real local script-backed Skill example; it does not use MCP |
| `product-shopping/SKILL.md` and `scripts/product_catalog.py` | Complete instructions and a bundled CLI with `search --query` and `details --product-id` | Demonstrate instructions plus supporting code using actual files |
| Product notebook 07 exercise, cells 2, 4, 6, 10, 12, 14 | Direct MCP and a Skill intended to activate the same Product tools; blank instructions/names and a separate take-home Skill path | Useful intended comparison; currently requires learner edits and unresolved helper source |
| `product-shopping-code/SKILL.md` | ADK metadata names `search_products` and `product_details`; five procedure lines remain `YOUR TURN` | Direct-tool Skill scaffold, despite the directory's ambiguous name |
| Product notebook 07 solution, cells 2, 7, 9, 13, 17, 20 | Complete reveal text, populated prompt/Agent cells and a Code Mode Skill using `execute` | A real solution exists, but it follows a different architecture from the direct-tool exercise |
| `product-shopping-mcp/SKILL.md` | Complete Code Mode procedure: `execute`, internal `call_tool`, search and two detail records, compact returned object | Do not present it as a direct product-tool Skill or the local bundled-script implementation |
| Current Order notebook 03, cells 28–30 | `SkillToolset(skills=[order_skill], additional_tools=[skill_order_tools])` | Existing same-agent MCP/Skill composition mechanism; Order code is not a Product execution receipt |
| `workshop/mcp.py`, lines 30–43 and 65–71 | Filtered Order `McpToolset` and cleanup | Connection/lifecycle pattern, without inventing a Product helper implementation |

The solution notebook's reveal cells display text; they do not overwrite the Skill or execute the revealed code. Its active `product-shopping-mcp` file is already complete in this checkout, while some notebook prose still refers to completing placeholders. Its imported helper and cleanup names also differ from the exercise.

## Contracts and evidence boundaries

- Local search is `search_products(query)`; local details is `get_product_details(product_id)`. The MCP server publishes `search_products(query)` and `product_details(product_id)`. Use returned IDs; do not add unsupported search arguments.
- Both local functions already call the hosted catalog service over HTTP. MCP changes the exposed agent-tool interface, discovery and invocation boundary, not whether the catalog is remote.
- Skill content guides the agent. The host must provide the referenced tools or execution facility. `adk_additional_tools` is implementation-specific metadata, not a connection established by Markdown alone.
- Historical notebook 02 text records a search in Turn 1 and two detail lookups in Turn 2. Historical notebook 03 text records Skill discovery/loading, search and detail operations already in Turn 1. Preserve prompts when comparing, but inspect actual timing/order rather than prescribing identical trajectories.
- MCP/Skill adoption alone establishes no measured improvement in quality, call count, tokens or latency. A Skill's guidance is not a deterministic guarantee that the model follows the procedure.
- No current model, catalog, MCP, evaluator or classroom execution was performed. Saved values are historical. Any constructed flow must be labeled illustrative; Order screenshots are not Product-run evidence.

## Proposed choice, still subject to review

Begin directly with server-provided tools through MCP, from Part 1's completed agent. Introduce Skill guidance for detailed tool usage and multi-step flows while retaining those MCP tools. Keep the ecommerce labels familiar and the broader mechanism prominent. Use the complete local Product Skill as a source for procedure/package anatomy; identify its different script backing explicitly. Keep that backing and Code Mode in supporting material. Final selection of Product wiring and excerpts remains open until its teaching slide is reviewed and its source is available.

This follows the exercise's intended direct-MCP/Skill comparison and the current Order composition mechanism. It does not claim the complete Product lesson has already been implemented.

## Preparation gaps — outside audience-facing copy

1. **Complete supplied cells.** The exercise still has blank direct/Skill instructions and agent names. The direct-tool Product Skill still has five placeholders. The Code Mode solution does not fill these separate direct-tool gaps. Notebook owners must prepare the chosen no-live-coding path.
2. **Confirm Product helper source and paths.** No definitions of `load_product_mcp_tools`, `load_product_skill_tools`, `make_product_runner` or `close_product_skill_tools` were located in Python source searched in this checkout, excluding Git/virtual-environment directories. This is a source-location gap, not proof that no installed package exists. The exercise points under `notebooks/product_takehome/`; the solution points under `skills/product-shopping-mcp`. Verify the selected loader, tool filter, Skill activation and lifecycle before calling a snippet executable.
3. **Preserve the comparison's turns.** The combined take-home prompt differs from the established two-turn task. Prepare MCP/Skill runs with the actual prompts selected in Part 1 and the correct runner/session lifetime. Explain other changed instructions/execution boundaries when interpreting differences.
4. **Capture relevant Product evidence.** Neither inspected notebook 07 has saved outputs. Obtain one sanitized run/trace for the selected MCP path and Skill composition, then choose actual model inputs, tool calls, returned IDs and answer excerpts. Label historical or illustrative material until replaced.
5. **Align provider and setup.** Older Product notebooks use `GOOGLE_MODEL` and direct Gemini setup; the current Order workshop uses the configured workshop model/OpenRouter. Keep alignment, helper and cleanup work with the notebook/runtime owners; this text review changes none of it.
6. **Check final data and claims.** Product results may be cached and fields may be absent. Display data provenance and missing information honestly. Do not infer current availability, correct recommendations or successful evaluation from a diagram or preview.

## Presenter and source notes

Moved out of the audience-copy outline after the user requested less text. These are reference notes, not additional slide copy.

### Conversation to preserve

Verbatim from Product notebooks 02 and 03, code cells 17 and 20; cell indices here and in the review record are zero-based.

Turn 1:

> Find two highly rated 55-inch 4K TVs under $400. Show me the two strongest matches, prioritizing rating and number of reviews.

Turn 2:

> Compare those two using their full product details. Compare availability, seller, brand, and key specifications, then recommend one. Clearly identify any missing information.

Part 1's exact sequence remains under review. Reconcile any subsequently selected prompts before producing comparative examples. Notebook 07's combined take-home prompt is a separate source scenario; it does not silently replace these turns.

### Presenter cues

- Handoff from Part 1: “So far, our application supplied the tools. With MCP, it can connect to a server that publishes them.” This is one spoken transition, not another function-tool lesson or code recap.
- Point to where the definitions now come from, then to the application's discovery/call boundary.
- The Python client already calls a remote service; avoid equating function tools with offline data or MCP with the first network call.
- A Skill guides the agent and can carry supporting files/code. The host still supplies tool access and execution; moving instructions into Markdown does not enforce the procedure or establish a connection.

### Bridge into Skills — presenter wording for review

> Now we can package the instructions for using those tools—when to call them, how to choose inputs, and how to combine calls into a flow—in a Skill.

Upcoming explanation: a Skill contains reusable instructions in `SKILL.md`, with optional supporting files/code. Keep the existing MCP server and connection in place as the Skill's guidance is added to the same agent. This is the follow-through for the story, not approval of a second slide's exact copy.

Conceptual end state:

```text
Skill instructions → guide the same agent
Agent application ↔ MCP server ↔ tools
```

Skills can also guide local tools. The proposed composition uses MCP-backed tools without making MCP a prerequisite for a Skill.

### Sources

- `future/product/notebooks/02_product_function_tools_phoenix.ipynb`, cells 9, 15, 17 and 20: imported client functions, registered agent and exact two-turn task.
- `future/product/skills/product-shopping/scripts/product_catalog.py`, lines 46–66: real query-only search and returned-ID detail interface; the shared HTTP client is above them.
- `services/ecommerce-demo-api/mcp_server.py`, lines 85–110: product operations published by the demo MCP server. Its detail operation is `product_details`, which will be introduced separately.
- The same file, lines 112–134: `list_orders` and `get_order` support the familiar order-lookup capability label. It also publishes an animal-fact tool; the three visible capability groups are a teaching selection, not an exhaustive server list.
- `future/product/skills/product-shopping/SKILL.md`, Procedure and Grounding sections: budget, rating/review count, returned IDs, detail records and missing fields. `product-shopping-code/SKILL.md` declares the direct MCP product tools but remains a scaffold; do not label it a complete runnable lesson.
- Earlier diagrams for sharing tools across clients and loading guidance into the same agent. [Tool sharing](../../../../presentations/archive/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html#7) · [Skill guidance](../../../../presentations/archive/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html#11)
- Concept checks on 2026-12-01: [MCP architecture](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture), [Agent Skills format](https://agentskills.io/specification) and [ADK Skills](https://adk.dev/skills/).
- Earlier advisor review on 2026-12-02: Sol, Astra and Claude supported the evolution with the MCP connection preserved; Gemini's required model was unavailable. [Review receipt](part2-review.md#advisor-review--2026-12-02). The user's later correction supersedes its suggested baseline replay and TV-heavy opening; this new copy has not been re-reviewed by that panel.

## Next action

Reopen and share the five-slide revised HTML, then review the next slide-specific feedback. Keep changes within the Part 2 bundle and owned records; leave shared main-deck integration to the parent.
