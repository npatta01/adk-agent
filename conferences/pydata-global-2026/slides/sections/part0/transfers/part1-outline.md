# Transferred from Part 0 to Part 1

Preserved source for former slides 6 and 7; user confirmed this destination on 2026-12-01. Stable IDs remain `part0-agent` and `part0-loop`. These frames are not rendered in the current Part 0 preview.

## 0.5 — An LLM agent runs a loop

### On-slide title

An LLM agent runs a loop

### Exact visible wording

**Agent**

**LLM**

“Choose the next step.”

**Tool request** → **Run a tool**

“Runtime executes the function.”

**Tool result** → **Conversation state**

“Keep the tool call and result.”

**Next model call**

“Use updated context.”

A return arrow connects conversation state to the LLM.

**Response** → **Answer**

“Return to the user.”

On narrow screens, the answer branch is labelled **Or, respond directly** so it is clearly an alternative to the tool path.

### Visual cue

Show only the title and an enlarged, labelled static loop inside the Agent boundary. Move both introductory sentences into presenter notes; the diagram labels carry their meaning. Put the LLM on the left, runtime tool execution at upper right, and conversation state at lower right. Connect tool request → execution → tool result → retained state → the next LLM call. Give the return path a visible arrowhead and Next model call / Use updated context label. A separate response branch exits the LLM to the user; it must not pass through the tool or state nodes. The runtime owns execution and recording; the model chooses the next step. On phones, present the tool path and return label vertically, with the direct response branch explicitly marked as an alternative. No animation, code, goal/result block or artwork. The following slide fills this mechanism with the Python catalog request.

### Presenter cue

“The model chooses the next step. The runtime carries it out. Runtime is the code that executes tools and keeps conversation state.”

“Follow the tool path around the loop: the model requests, the runtime executes, and the next model call receives the result. The model can request another tool or answer the user. With no tools, the baseline takes the direct response branch. Next, put the TV-search function into this picture.”

### Source/evidence note

The user asks whether the two introductory sentences are needed. Move them to Notes and use the space for the loop; retain the earlier request to show the loop rather than a sentence-only definition. This revision presents the mechanism rather than proposing another formal definition. It is a scoped description of this workshop's LLM/tool-loop agent. The [ADK LLM-agent documentation](https://adk.dev/agents/llm-agents/) explains selection of tools from their names, descriptions and input schemas; [Anthropic’s Building effective agents](https://www.anthropic.com/research/building-effective-agents) describes model-directed processes and tool use with feedback. The slide is our simplified explanation, not a quotation or a claim that every agent architecture has this exact implementation.

The response branch can end the user turn after the first model call; available tools are optional. A no-tool ADK baseline does not demonstrate the full tool loop. Conversation state means retained history and tool exchanges, not an automatic write to ADK's separate named `session.state` dictionary. Only the relevant context enters a subsequent model call. There is no new model run, notebook/runtime change, animation or detailed registration/runner code. Keep the same eight frames and the existing 30-second overview target, subject to rehearsal. User acceptance of this diagram remains pending.

## 0.6 — What happens between model calls?

### On-slide title

What happens between model calls?

### Exact visible function/tool explanation

**System instructions**

“You are a helpful ecommerce assistant. Use catalog tools for product information.”

**Tool description**

`search_products(query)` — “Search the catalog and return product data.”

### Exact visible exchange

**1 · Model requests a tool call**

~~~python
search_products(query="55-inch 4K TV under $400")
~~~

**2 · Python executes the function**

“Returns product names, prices and ratings.”

**3 · Program records the exchange**

**Conversation state**

“Shopper request + tool call + returned data.”

**4 · Next model call receives the updated context**

“Answer the shopper or request another tool.”


### Visual cue

Use two lanes for the model and our Python program. Follow the numbered handoffs through request → function execution → recorded result → next model call. A conversation-state strip starts with the shopper request and gains the tool call and result. Feed that strip into the next model call; branch to an answer or another tool request. Show the instructions and tool description in two separate blocks before step 1: a purple-labelled instruction block and a teal-labelled tool block, each with its own border and background, separated by a clear gutter. They are distinct inputs to the model, not one merged prompt. Keep requests, execution and recording distinct. Label the exchange “One user turn”. Keep it a static, complete diagram; remove the rejected highlight animation and its controls. Keep the single function call legible without adding registration or runner code.

### Presenter cue

“Point to the system instruction and the separately supplied tool description. The instruction guides the task; the tool description tells the model which function it can request and what inputs it accepts. The function is ordinary Python. Our program executes it and records the exchange. Conversation state carries that information into the next call. First, we will run the plain call and no-tool ADK baseline and inspect their traces. Part 1 then adds the catalog functions shown here.”

### Source/evidence note

The catalog-specific instruction extends the same ecommerce role shown earlier, for the later tool-enabled agent. This is example instructional text, not a change to the no-tool notebook or Part 1 source. A system instruction guides tool use; tool registration separately makes the function available. The local `search_products` interface accepts `query` only. The call is shown in Python notation for the requested operation, rather than as a raw model protocol message. Names, prices and ratings are fields in the saved search response in `future/product/notebooks/02_product_function_tools_phoenix.ipynb`; no catalog values or fresh result are claimed here.

“Conversation state” is a conceptual label for retained request, tool-call and result history. It does not mean these results are automatically written into ADK's separate `session.state` dictionary. Do not show invented state keys or imply that an ordinary search function saves shopper preferences. The program records the exchange and supplies the relevant context to the next model call. Saved preferences, explicit state writes, persistence and user/session boundaries belong to their later section. The current shared `workshop/runtime.py` creates a fresh runner for each `run_agent` call, so this bridge claims continuity within the tool loop, not across independent helper invocations.

Detailed function registration, runner/session code, product-ID handling and the working function-tool agent belong to Part 1. Tracing starts in the preceding foundations notebook and remains enabled for the function-tool agent. No live model or catalog call is needed for this conceptual outline.
