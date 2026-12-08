# Part 1 — Agent and function tools

**Preview status, 2026-12-04:** the [standalone 20-frame HTML](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/conferences/pydata-global-2026/part1/preview/part1-preview.html) adds the requested section title first and actual framework/company logos with five alternatives, while retaining the previous clarity/continuity revisions; it passed 360 offline checks. Current source is [introduction.html](../sections/part1/content/introduction.html), [slides.html](../sections/part1/content/slides.html) and [shared numbered routes](../sections/part1/content/sequences.json). Original comment-target IDs are preserved. Earlier proposals remain discussion references; visual/copy approval and full-deck integration are separate.

**User direction, 2026-12-01:** explain through slides rather than making the slide sequence a notebook checklist. The latest requested topics are LLM versus agent, what a tool is, how tool data is passed, ecommerce functions, and agent frameworks versus using the OpenAI client. The ecommerce examples remain search, item details, and order details/status; the working TV agent uses the first two. Topic ordering and exact copy remain proposals. See [Part 1 review](part1-review.md) for the decision record.

**Updated boundary:** Part 0 now covers direct LLM calls, instructions/context, retained conversation history, input/output tokens and trace inspection. It contains no ADK agent activity. Part 1 introduces the first conceptual agent loop, concrete tool exchange and ADK agent with ordinary Python function tools. This supersedes the original assumption that Part 0 had already taught the agent loop. The parent maintains the notebook allocation contract in its shared `slides/NOTEBOOK-ALLOCATION.md` working copy; that shared record is outside this PR.

**Audience assumption:** attendees know Python and basic LLM calls. They run complete supplied cells and inspect outputs/traces; they do not live-code an agent. Tracing begins with Part 0's first LLM call and continues throughout Part 1.

**Role clarified by the user:** explain the agent loop and establish the working shopping agent using ordinary Python function tools. This is the concrete baseline for Part 2, where MCP tools and Skills change how capabilities and the shopping procedure are supplied. Keep the same shopping request and agent pattern across the boundary; leave durable preferences and evaluation to their later sections.

**Running story:** `Find two highly rated 55-inch 4K TVs under $400.` Tracing is on from the first run. All concrete product values remain blank unless a current or explicitly historical capture is available.

## Current proposed sequence

This is an explanation-focused proposal, not a fixed slide budget. The user's five topics form the conceptual foundation; add one concrete TV-agent walkthrough to connect them to code and evidence. A topic may need more than one visual step. Reuse the transferred loop/exchange frames in the flow explanation and preserve their IDs even though they retain the `part0-` prefix.

| Proposed topic order | What the audience sees and learns |
| --- | --- |
| 1. From an LLM call to an agent | Compare a model call with the program that manages model calls, requested tool execution and returned results. The LLM is a component of the agent; avoid implying that an SDK call cannot return a tool request. |
| 2. What is a tool? | Define the operation the model can request. Use the actual search function's name, docstring and `query` input to connect ordinary Python to the model-facing capability. |
| 3. Ecommerce functions | Search, item details, and order details/status paired with familiar customer questions. Use search and item details for the TV example; show their actual inputs and the fields they return. No order tool is added to that agent. |
| 4. How tool information flows | Distinguish tool definition, requested function name/arguments, function execution and returned data supplied to the next model call. Reuse `part0-agent` for the static loop and direct-answer branch, then `part0-loop` for the concrete one-turn exchange. Include who executes the function and when the turn ends; keep instructions separate from tool definitions. |
| 5. Model client or agent framework? | A direct client can support the same function-calling loop, coordinated by our code. ADK provides a runner and conversation handling around registered functions. Compare responsibilities rather than claiming a framework is required for an agent. |
| 6. Our TV-shopping agent | Show the actual small ADK configuration, then selected first-turn search and second-turn detail evidence, the comparison and the trace. Follow returned IDs, reuse the same runner/session, and separate supported fields from missing data. This is the concrete worked example rather than another general definition. |

Review the exact wording one slide at a time. Demo placement and whether adjacent evidence slides can share a frame remain open. Counts and timing follow the reviewed explanation and rehearsal.

## Current preview map

The six conceptual blocks are unfolded across these 20 frames after the user's clarity, pacing and continuity feedback. This is the revised preview sequence, not a mandatory budget for the final workshop.

| Stable ID | Preview title |
| --- | --- |
| `part1-title` | Agents and function tools |
| `part1-llm-agent` | From an LLM call to an agent |
| `part1-tool` | What is a tool? |
| `part0-agent` | An LLM agent runs a loop |
| `part1-ecommerce` | Tools for an ecommerce assistant |
| `part1-python-tool` | Our search tool is a Python function |
| `part1-definitions` | What does the model receive? |
| `part1-tool-request` | The model requests a tool call |
| `part1-tool-execution` | Our program runs the function |
| `part0-loop` | Return the result to the model |
| `part1-framework-transition` | Who manages this loop? |
| `part1-frameworks` | Do we need an agent framework? |
| `part1-walkthrough` | Define, run and trace the shopping agent |
| `part1-agent` | Define the shopping agent |
| `part1-search` | Search returns candidate products |
| `part1-shortlist` | The next model call writes a shortlist |
| `part1-details` | Product IDs connect search to details |
| `part1-answer` | The model builds a comparison |
| `part1-trace` | Read the exchange in the trace |
| `part1-notebook` | Your turn: follow the shopping agent |

The independent [source/verification bundle](../sections/part1/README.md) records original-art/code fidelity, 360 successful offline checks, exact-user-size/phone/desktop visual inspection, a byte-identical portable rebuild and evidence limitations. The tool exchange uses a shared four-step header; the working example uses a shared six-step header. Their labels/order are canonical in `content/sequences.json` and rendered by the builder. Exact copy remains in the two HTML source files; pre-preview proposals below are retained for context.

## Current first slide — section title

**Exact visible text:** `Part 1` followed by `Agents and function tools`.

**Visual cue:** centered, horizontal landscape title treatment using the accepted Workshop theme. No code or output. The comparison below follows as slide 2, with its original ID.

**Presenter/source note:** requested by the user on 2026-12-04. Introduce the section, then move to the LLM/agent relationship.

## Earlier comparison proposal — before preview

**Exact audience-facing title:** `From an LLM call to an agent`

**Exact visible text:**

```text
LLM
Receives context and produces a response.

LLM agent
A program that uses the LLM to choose its next step,
runs requested tools, and continues with their results.

The LLM is one part of the agent.
```

**Visible code/output:** none. This is a relationship explanation, not a claim about a captured run.

**Visual cue:** connect the familiar model-call picture from Part 0 to the larger agent/program boundary. Keep the model inside that boundary; the complete loop is unpacked after the tool and ecommerce examples. Preserve the transferred static loop frame separately for that explanation rather than changing its title or IDs.

**Presenter/source note:** this is a scoped introduction to the workshop's LLM/tool-loop agent. A model response may contain an answer or a tool request. The distinction is between the model and the program coordinating its calls, not between two competing kinds of API. Do not equate a chatbot, more than one model call or tool availability alone with demonstrated agent behavior.

## Framework landscape — current preview

The client/framework comparison retains its existing explanation. ADK is defined as **Agent Development Kit**, identified as Google's framework used in this workshop, and shown with its actual logo. The right-hand framework column contains the shared-loop takeaway and **Other agent frameworks**, naming five linked alternatives with actual official framework/company marks: **LangGraph**, **OpenAI Agents SDK**, **Microsoft Agent Framework**, **CrewAI**, **Pydantic AI**. Company marks identify OpenAI and Microsoft; no feature or performance comparison is implied. Exact sources/hashes are in `part1/assets/framework-logos.json`; logos are embedded for offline use.

## Ecommerce examples — proposed exact copy

**Exact audience-facing title:** `Tools for an ecommerce assistant`

**Exact visible text:**

```text
Search
“What products match what I want?”

Get item details
“Tell me more about this product.”

Get order details / status
“What’s happening with my order?”

TV-shopping example: search + item details
```

**Visible code/output:** none. These are capability labels, not claims about registered functions or captured results.

**Visual cue:** three customer-question/tool pairs, then emphasize search and item details as the TV example's focus. Present order lookup as a separate customer need rather than a step in the product-search workflow.

**Presenter cue:** “These are familiar ecommerce questions. For our TV example, we'll use the first two. The next explanation follows the search function's definition, request, execution and returned data.”

**Source/preparation note:** the user supplied these three ecommerce capabilities in this chat. Order status can be included in an order-details capability; no separate order interface is being invented or added to the selected agent. The actual TV notebook registers only `search_products` and `get_product_details`.

## Tool definition and passing — proposed exact copy

The user asked whether to define a tool and explain how it is passed. These proposals support topics 2 and 4; the passing explanation becomes concrete after the ecommerce examples. The question is not approval of this exact copy or a fixed number of frames.

### What is a tool?

**Exact audience-facing title:** `What is a tool?`

**Exact visible text:**

```text
A tool is an operation the model can request our program to perform.

Name: search_products
Purpose: Search products matching a concise natural-language query.
Input: query (text)
Output: catalog search results

The model requests the call.
Our Python program executes the function.
```

**Visible code/output:** the name and input are interface labels; no executable body or captured output is shown.

**Visual cue:** show the actual function name, docstring's first sentence and typed input mapped to the four explanation labels. Keep the call-request and function-execution roles visible.

**Presenter/source note:** scoped definition for this function-tool lesson. The actual interface is `search_products(query: str) -> dict[str, Any]`; the purpose sentence is its docstring's first sentence. Explain the function as a capability offered to the model, rather than teaching Python function syntax. The returned dictionary contains the catalog search response; specific values require a labelled capture.

### How do we give the model tools?

**Exact audience-facing title:** `How do we give the model tools?`

**Exact visible text:**

```text
Register Python functions with ADK.
ADK creates a tool definition for the model:
name · description · accepted inputs

The model receives tool definitions alongside the conversation.
Our program keeps and executes the Python functions.
```

**Exact visible code — excerpt inside `Agent(...)`:**

```python
tools=[search_products, get_product_details],
```

**Visual cue:** Python functions → ADK → tool definitions → model, with a separate conversation input entering the model. Expand only the search definition into name, purpose and `query: string`; this is an explanatory view, not a raw provider request.

**Presenter/source note:** introduce ADK briefly as the agent framework used in this workshop. ADK inspects function names, docstrings, signatures, type hints and defaults to build the model-facing schema. Define schema here as the structured description of accepted inputs. Keep system instructions distinct from tool definitions. The single code line is an exact configuration excerpt from notebook cell 15; the full actual agent definition comes later. Do not imply Python source is shipped to the model for execution. Source: [official ADK function-tool documentation](https://adk.dev/tools-custom/function-tools/#how-it-works), checked during this review. This is source verification, not a live agent run or provider-alignment change.

## Model client or agent framework — proposed comparison

**Proposed audience-facing title:** `Do we need an agent framework?`

**Proposed visible comparison:**

| Model client | Agent framework: ADK |
| --- | --- |
| Our code calls the model, executes requested functions and supplies their results to later calls. | A runner coordinates model calls, registered function execution and conversation handling. |
| We implement the loop around the API calls. | We configure the model, instructions and tools, then use the framework's runner. |

**Proposed visible takeaway:** `Both approaches can implement an LLM agent.`

**Visual cue:** put the same model → function → result → next-call path above the two responsibility columns. The tool functions remain the same in both pictures.

**Presenter/source note:** keep this a short explanation of the responsibility boundary, not a survey or competing implementation exercise. OpenAI's [function-calling guide](https://developers.openai.com/api/docs/guides/function-calling#the-tool-calling-flow) documents the application-managed loop and SDK examples. The selected notebook supplies functions to ADK and uses a retained `InMemoryRunner`. Do not imply that tools, tracing or history are exclusive to frameworks. Do not add a second runnable OpenAI-client agent or change the selected notebook/provider for this comparison.

## Transferred explanation sources — for the flow topic

Read the [transfer guide](../sections/part0/transfers/README.md) and [exact transferred outline](../sections/part0/transfers/part1-outline.md) when reviewing these slides. The HTML, renderer fragment and frozen styles in that directory are reference sources; this text review does not generate a preview or import them into the main deck.

- **`part0-agent`:** preserve the title and enlarged static loop, return arrow and direct-answer branch. The removed introductory sentences remain presenter notes; no animation or extra code is required on that frame.
- **`part0-loop`:** user density feedback supersedes direct reuse of the crowded full frame. Preserve its ID on the active result-to-model step, and spread the separate instruction/tool-definition inputs, query-only requested operation and program/result/context handoffs across the new smaller frames. The original source remains archived for reference.
- **Current presenter handoff:** “Part 0 showed the calls and history supplied to the model. Here, the model can request a tool. Our program executes it and records the exchange, so the next model call receives the result. Next, connect these catalog operations to two Python functions and the ADK agent.” This replaces the transferred notes' outdated reference to running a no-tool ADK baseline; no such main-path exercise is allocated.
- **Instruction evidence:** the transferred ecommerce instruction and shortened tool description are teaching examples. The selected notebook uses `SYSTEM_INSTRUCTION` beginning “You are a helpful shopping assistant.” Distinguish the conceptual explanation from the exact notebook configuration; settle any visible instruction alignment when reviewing that frame.
- **Conversation history:** the diagram's “Conversation state” means retained messages/tool exchanges. It is not an automatic write to ADK's named `session.state` dictionary or durable shopper preferences.
- **Flow completeness:** identify tool definitions, call name/arguments, returned data and the next model input separately. The direct-answer branch ends the user turn; another tool request continues the loop. Discuss application limits briefly in notes without inventing a configured SDK/runtime limit or adding a new implementation exercise.
- **Later integration:** preserve both IDs and use the current introduction source/map, including the revised result-to-model frame, instead of importing the original dense `part0-loop` fragment. Renumber footers and omit standalone Part 0 bookmark redirects. The parent owns main-deck integration.

## Earlier slide draft — source reference

The eight-slide draft below predates the user's slide-content correction and updated section boundary. Retain it only for source snippets and evidence notes. Its proposed run-first order, counts and titles are not the current sequence.

### 1. Run the whole TV conversation

**Exact audience-facing title:** `Run the whole TV conversation`

**Exact on-slide text and labels:**

```text
Run the provided cells in order.

Shopper
“Find two highly rated 55-inch 4K TVs under $400.
 Show me the two strongest matches, prioritizing rating and number of reviews.”

Follow-up
“Compare those two using their full product details.
 Compare availability, seller, brand, and key specifications,
 then recommend one. Clearly identify any missing information.”

Tracing: ON
Inspect: answer · tool calls · returned evidence
```

**Provided code / source:** notebook `02_product_function_tools_phoenix.ipynb`, cells 15, 17, and 20: use the existing `shopping_agent`, `function_tools_runner`, `FIRST_PROMPT`, and `SECOND_PROMPT` cells unchanged. The two calls use the same `session_id='product-function-tools-session'`.

**Output treatment:** show the two actual answers and the trace link only when captured; otherwise show the labels above and leave product names, prices, ratings, and IDs out.

**Visual cue:** one two-row conversation ribbon with a single session thread and a small `Trace: ON` badge carried across both rows.

### 2. What did the first turn call?

**Exact audience-facing title:** `What did the first turn call?`

**Exact on-slide text and labels:**

```text
Turn 1
Model request → search_products(query)

query: “55-inch 4K TV under $400”

Runtime executes Python.
Catalog result returns to the next model call.
```

**Provided output / source:** inspect the Turn 1 trace from notebook 02. The notebook’s expected path is a hypothesis; verify the actual span. Do not show hidden reasoning or thought signatures. The local public contract is `search_products(query: str)` from `future/product/skills/product-shopping/scripts/product_catalog.py`.

**Visual cue:** a trace magnifier enlarging only the named tool and `query` argument, with the runtime between model and catalog.

### 3. Search is a Python function

**Exact audience-facing title:** `Search is a Python function`

**Exact on-slide text and labels:**

```python
def search_products(query: str) -> dict[str, Any]:
    """Search products matching a concise natural-language query."""
```

```text
Public input: query
Returned evidence: products[]
Candidate fields: product_id · name · price · rating · review_count
```

**Provided code / source:** exact function signature/docstring from `future/product/skills/product-shopping/scripts/product_catalog.py`; direct preview cell 11 in notebook 02:

```python
preview_search = search_products("55-inch 4K TV under $400")
preview_products = preview_search["products"]
```

**Output treatment:** if showing a response, label it `Response shape · illustrative; values omitted` unless a run is captured. Saved notebook preview values are `historical`, not current catalog facts.

**Visual cue:** syntax-highlighted signature pointing to a bounded `products[]` result shape; keep the private HTTP helper outside the frame.

### 4. Keep the ID the catalog returned

**Exact audience-facing title:** `Keep the ID the catalog returned`

**Exact on-slide text and labels:**

```python
preview_product_id = str(preview_products[0]["product_id"])
preview_details = get_product_details(preview_product_id)
```

```text
Search result  →  returned product_id  →  detail lookup
                 (dynamic)               (one record)
```

**Provided code / source:** exact bridge from notebook 02 cells 11 and 13. The local detail contract is `get_product_details(product_id: str)` and accepts a numeric ID returned by search. A defensive empty-result guard may be shown as an adapted teaching cell, labelled `adapted; same source contract`.

**Output treatment:** show field labels only unless captured: `product_id · name · brand · seller · availability · specifications`. Do not hard-code a saved ID.

**Visual cue:** one dynamic ID token travels from `products[0]` into `get_product_details`; use an arrow, not two unrelated product cards.

### 5. Details support the comparison

**Exact audience-facing title:** `Details support the comparison`

**Exact on-slide text and labels:**

```text
Turn 2
Compare the two full records.

Check: availability · seller · brand · key specifications
Report: what is present · what is missing
```

**Provided code / source:** exact `SECOND_PROMPT` and same-session `run_debug` call from notebook 02, cell 20. The expected trace contains detail lookups for returned IDs, but the notebook warns that model behavior is nondeterministic; verify the actual trace.

**Output treatment:** use a table with the headings above and a visible `missing` state. Insert values only from a current or explicitly historical capture; no invented recommendation or current price.

**Visual cue:** two returned candidate tokens fan out to detail records and converge into an evidence-labelled comparison, with a receipt stamp for missing fields.

### 6. ADK registers the functions

**Exact audience-facing title:** `ADK registers the functions`

**Exact on-slide text and labels:**

```python
shopping_agent = Agent(
    name="product_function_tools_agent",
    model=GOOGLE_MODEL,
    instruction=SYSTEM_INSTRUCTION,
    tools=[search_products, get_product_details],
)
```

```text
Tool contract
search_products(query: str)          → candidates
get_product_details(product_id: str) → one full record
```

**Provided code / source:** exact registration from notebook 02, cell 15; contracts from `product_catalog.py`. Avoid a fabricated provider wire envelope or implying the model executes Python directly.

**Visual cue:** source code bridges to two labelled capability names; a runtime arrow—not the model—crosses to the catalog client.

### 7. The exchange, in one trace

**Exact audience-facing title:** `The exchange, in one trace`

**Exact on-slide text and labels:**

```text
1  Model requests search_products(query)
2  Runtime executes the Python function
3  Search returns candidates and product IDs
4  Model requests details for returned IDs
5  Runtime returns detail records
6  Model compares supported fields or names a gap
```

**Provided output / source:** reuse captured Turn 1/Turn 2 spans if available. Otherwise label the diagram `Illustrative trace structure` and keep it free of product values. Tracing remains enabled throughout the notebook.

**Visual cue:** one circular trace ribbon with six numbered stops, keeping the same request, IDs, and evidence labels from slides 1–5.

### 8. Can you narrate the exchange?

**Exact audience-facing title:** `Can you narrate the exchange?`

**Exact on-slide text and labels:**

```text
Checkpoint

Where did the product ID come from?
Who executed search_products?
Which claims require full details?
What should the agent say when a field is missing?
```

```text
Takeaway: follow the data and the tool boundary.
Next: keep the loop, change the catalog connection with MCP.
```

**Provided output / source:** no new model or catalog call; answer from the observed trace where available. Presenter answer: IDs come from search results; the runtime executes the function; detail fields support comparison claims; missing fields stay missing.

**Visual cue:** four callout arrows over the completed loop, ending at a labelled `missing evidence` marker before the transition to MCP.

## Preparation note — separate from slide copy

- **Fresh capture needed:** current search result, detail records, both model answers, and Turn 1/Turn 2 trace spans. The existing notebook saves outputs, but they are historical and were not revalidated for this outline.
- **Historical trace images are embedded:** notebook cells 18 and 21 contain all five referenced PNGs as attachments. Inspect those images before selecting excerpts; label reused captures as historical. A new capture is needed to present a current run.
- **Provider alignment:** this notebook constructs the agent with `GOOGLE_MODEL` and instruments Google GenAI directly. The current shared workshop notebooks use OpenRouter. Resolve that preparation gap before delivery; keep outline code consistent with the selected notebook and do not silently substitute a different runner or provider.
- **Search results need inspection:** the first saved candidate in the direct preview is a 43-inch TV despite the 55-inch query. The direct preview demonstrates the response shape and ID lookup; it does not establish that the first result qualifies for the shopper's request.
- **No invented values:** do not copy saved IDs or prices into the main slides as if they were current; keep the ID dynamic in code.
- **Contract check:** local search is query-only; local details are `get_product_details(product_id)`. The later MCP section uses its own published detail name, `product_details`.
- **Timing/open review:** rehearse the explanation and activity before settling counts or timing. The current conceptual proposal starts with the LLM/agent relationship and connects tools, ecommerce examples, data flow, the framework comparison and a concrete TV-agent walkthrough. Notebook navigation and setup stay in the demo handoff/presenter notes.
- **Current review:** the sequence and first-slide proposal near the top of this file are canonical for the current discussion. See [Part 1 review](part1-review.md) for user feedback, transferred-source caveats and verification notes. The eight-slide draft above is only a source reference.

## PR save request — 2026-12-04

The user requested a Part 1 PR and main-chat handoff after the current revisions. The independently rebuildable bundle and integration contract are in [part1/HANDOFF.md](../sections/part1/HANDOFF.md). Full-deck integration remains with the parent; counts/timing and final notebook alignment remain its reconciliation work.
