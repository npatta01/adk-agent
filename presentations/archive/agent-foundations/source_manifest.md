# Source manifest

The supplied image sequence contains 32 photographs from a 33-slide deck. The original slide numbered 23, “ADK: Tool types,” is not present in the supplied files; this recreation includes only the 32 photographed slides.

## IMG_0291 — AI Agents & Google ADK
Core concepts behind production LLM agents, with real code examples. Topics: stateless LLMs, chatbot vs agent, tool calling, skills and sub-agents, Google ADK primitives, callbacks and guardrails.

## IMG_0292 — Table of contents
Foundations; prompt, context and tools; agent patterns; skills and sub-agents; Google ADK; callback examples; putting it together.

## IMG_0293 — What is an LLM?
An LLM is `f(token_sequence) → tokens`: one flat input sequence, next-token output, and no built-in memory, tools, or loop.

## IMG_0294 — The stateless constraint — why it drives everything
Each API call sees only the current request. Frameworks rebuild history, append tool results, manage the context window, and load domain instructions on demand.

## IMG_0295 — What is a chatbot — and what it cannot do
A plain LLM call cannot access live data, take actions, remember between calls, or iterate. It remains useful for Q&A, summarization, generation, and explanation.

## IMG_0296 — What is an agent — LLM + Tools + Loop
Tools are real functions; the loop repeats until done; the session persists history. ADK handles tool decisions, execution, result injection, and repetition.

## IMG_0297 — Chatbot vs Agent — same request, completely different result
For product search, cart updates, and order tracking, a chatbot can only suggest; an agent calls live tools and carries state across turns.

## IMG_0298 — What goes into a prompt?
System prompt, user message, conversation history, and tool-call/result pairs are assembled into one request alongside tool schemas.

## IMG_0299 — The system prompt — your agent’s job description
Identity and persona, hard rules, behavioural guidelines, and routing logic. Production prompts are assembled from named sections and session state.

## IMG_0300 — The context window — the LLM’s only source of truth
The complete message list grows across the conversation: system prompt, user turns, tool results, and assistant replies.

## IMG_0301 — Why context size is an engineering concern
Excess context increases cost, time to first token, and attention competition. Skills load detailed instructions only when their domain is needed.

## IMG_0302 — What is a tool — and what does the LLM actually see?
A tool is a typed function. ADK generates a JSON schema from its name, description, and parameters; the LLM sees that schema, not the implementation.

## IMG_0303 — How tool calling actually works — the LLM tells, the framework acts
The LLM emits JSON, ADK executes the named function, then injects a structured tool result. Multiple calls can run in parallel in one round.

## IMG_0304 — The ReAct loop — Reason + Act + Observe
The model reasons, requests a tool call, reads the result as an observation, and chooses the next step. ReAct handles ambiguity that fixed pipelines cannot.

## IMG_0305 — A real ReAct trace — step by step
Search for organic milk under $4, observe two products, choose the cheapest, add it to the cart, and build the final response.

## IMG_0306 — What is a skill — specialized instructions, loaded on demand
A `SKILL.md` file contains domain expertise and tool rules. A tool loads it as text into the same agent context with no extra LLM invocation.

## IMG_0307 — Why the skill pattern is worth adopting
Tier 1 is a short always-present summary; Tier 2 is the full on-demand file. Benefits: token efficiency, Markdown editing, and domain-expert ownership.

## IMG_0308 — What is a sub-agent — a complete agent called as a tool
A separate `LlmAgent` uses single-turn mode and is registered in the parent's `sub_agents` list. ADK exposes it as a callable specialist with its own model, tools, context, and ReAct loop, costing at least one extra LLM call.

## IMG_0309 — Sub-agent code pattern — define + wire
Define a specialist `LlmAgent` with `mode="single_turn"`, then add it through `sub_agents`. The parent sees a callable specialist and receives its result without a manual wrapper.

## IMG_0310 — Skill vs Sub-Agent — when to use which
Skills share the session, use the same model, and add no LLM call. Sub-agents isolate context, may use a different model, and run a complete loop. Default to skills.

## IMG_0311 — Google Agent Development Kit — what it handles
ADK implements the ReAct loop, tool dispatch, streaming, sessions, and callbacks so developers define agent behavior rather than orchestration plumbing.

## IMG_0312 — ADK: LlmAgent — the orchestrator
`LlmAgent` combines model, instruction, tools, and callbacks and runs the loop automatically.

## IMG_0313 — ADK: Session — the agent’s memory across turns
Session identifies the conversation and stores chronological events, state, and full tool-call history. Production swaps in a persistent session service.

## IMG_0314 — ADK: Runner — the entry point that wires everything
Runner loads or creates a session, runs the full ReAct loop, and streams tool calls, partial text, and the final response as events.

## IMG_0315 — ADK: Callbacks — hook into the loop at any point
Use `before_agent`, `before_model`, `before_tool`, and `after_tool` for state injection, round limits, gates, logging, and result modification.

## IMG_0316 — Callback example: round limit
Count real tool rounds. `before_model` disables tools once the cap is exhausted so the next call must synthesize a final answer.

## IMG_0317 — Callback example: action gate
`before_tool` blocks `place_order` unless `order_confirmed` is true, returning a structured error before the function executes.

## IMG_0318 — Callback example: short-circuit
If a tool has already built the complete response, `before_model` returns it directly and skips one full model round.

## IMG_0319 — A complete ADK agent in ~20 lines
A typed weather tool, `LlmAgent`, in-memory session service, Runner, and a small async chat loop form a complete working agent.

## IMG_0320 — Putting it all together
Wire callbacks, a web-search sub-agent, direct tools, the main `LlmAgent`, session service, and Runner into one production-shaped structure.

## IMG_0321 — What you now know
LLMs are stateless; agents add tools and a loop; LLMs request rather than execute tools; skills and sub-agents solve different problems; callbacks enforce safety; ADK supplies the orchestration stack.

## IMG_0322 — Where to go next
The Sparky Deep Dive applies the same primitives in a production shopping agent with multiple LLM backends, domain skills, tools, guardrails, callbacks, and annotated customer journeys.
