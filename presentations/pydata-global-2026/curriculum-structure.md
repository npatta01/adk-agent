# Tutorial structure

This is the development plan behind the submitted 90-minute tutorial. It can evolve without changing the submitted CFP copy in [README.md](./README.md).

## Teaching promise

The tutorial is a guided notebook lab for Python users who are new to agents.

Participants will not build an application from an empty file. They will inspect complete, short sections of code, predict what will happen, run them, and use traces and evaluations to explain the result.

The central learner outcome is:

> I can recognize an agent and tool-calling loop, inspect its trajectory, and use an evaluation to explain why it succeeded or failed.

MCP and subagents should create curiosity. They are not presented as complete treatments of either subject.

## One evolving shopping story

Use one scenario throughout instead of a collection of unrelated demos. A strong development candidate is:

> Help me complete a compact home-office setup under $500. I already own a laptop and need reliable video calls.

The same request becomes more interesting as capabilities are introduced:

1. A chat model invents or weakly supports products.
2. A Python function gives it access to a small catalog.
3. Hosted MCP tools add product inspection or review evidence.
4. Memory adds user preferences, ownership, or constraints.
5. A trace reveals whether the agent used the right evidence.
6. An LLM evaluator scores the recommendation and trajectory.

The final scenario is still open. A gifting variation is useful for teaching scoped memory: preferences belonging to the gift giver must not be confused with temporary recipient context. For example, Maya likes coffee and has limited desk space, while Jordan does not drink coffee. This makes cross-recipient memory leakage visible.

## Submitted timing, expanded

### 0–10 minutes: meet the agent

- Introduce the shopping request and the notebook.
- Run the initial agent.
- Ask learners what makes this an agent rather than an ordinary chat completion.
- Show that tracing is already enabled and will remain enabled throughout.

### 10–20 minutes: one ordinary Python tool

- Read a small function such as `search_catalog(query)`.
- Inspect its input, output, and tool description.
- Predict whether the model will call it.
- Run the request and identify the tool call in the trace.
- Establish the basic loop: model chooses an action, code executes it, and the result returns to the model.

### 20–30 minutes: tools from a hosted MCP server

- Connect to the preconfigured MCP service.
- Compare a local function tool with remotely discovered MCP tools.
- Inspect a deliberately small surface, such as catalog search and product inspection.
- Run the same request and observe tool discovery and calls in the trace.
- Keep protocol internals brief; the goal is a correct mental model and curiosity.

### 30–40 minutes: personalization and memory

- Add a small, prepopulated shopper profile or preference record.
- Compare the recommendation with and without that context.
- Discuss source, timestamp, expiry, and scope rather than treating all conversation text as durable memory.
- Show one stale, conflicting, or incorrectly scoped preference.
- Consume a memory service; do not teach how to build a memory platform.

### 40–50 minutes: read a trajectory

- Follow the model and tool calls from request to answer.
- Ask: what did the model see, what did it call, and what evidence supports the recommendation?
- Inspect a captured failing trace so every learner sees the same failure even if the live model behaves differently.
- Possible failures include a missing product-inspection call, an early response, an unverified product ID, ignored constraints, or an unsupported recommendation.

### 50–60 minutes: turn expectations into evaluation criteria

- Introduce a small set of shopping cases rather than a large benchmark.
- Define short, mostly binary rubric facets.
- Separate deterministic facts from semantic judgment.
- Explain that an LLM judge is a fallible evaluator that should be calibrated against human examples, not ground truth.

### 60–70 minutes: run an LLM evaluator

- Evaluate the captured trajectory and final answer.
- Score grounding, meaningful personalization, recommendation quality, and tool-use completeness.
- Inspect the evaluator explanation and compare it with the trace.
- If useful, show one human/judge disagreement.

### 70–80 minutes: interpret results and connect to production

- Discuss what the evaluation found and what it missed.
- Briefly connect offline examples to contract tests, repeated scenarios, canaries, monitoring, and rollback.
- Show an optional prewritten subagent only if the core session is on time.
- A live fix-and-evaluate-again step is optional; it is not required for the tutorial to feel complete.

### 80–90 minutes: questions

- Leave a real ten-minute question period.
- Use backup slides for subagents, A2A, commerce protocols, or deeper production examples.

## Participant interaction pattern

Each notebook module follows the same rhythm:

1. Read a small code or data section.
2. Predict the next agent action.
3. Run the cell.
4. Inspect the answer and trace.
5. Change an input, preference, or evaluation criterion.
6. Compare the result.

Complete code and representative outputs remain in the notebook because this is a virtual beginner session. Participants may run locally, while the preconfigured JupyterHub, tracing UI, MCP service, and LLM access prevent setup from consuming tutorial time.

## Failure and evaluation design

The most teachable core failure is a plausible recommendation produced from an incomplete trajectory. The agent searches the catalog, answers too early, and never inspects enough product or review evidence. It may also ignore a shopper constraint.

Use two evaluation layers:

| Layer | Suitable checks |
|---|---|
| Deterministic Python checks | Referenced product IDs exist; total is within budget; required fields are present; tool-call limits are respected; no duplicate call loop occurred. |
| LLM evaluator | The recommendation is supported by the evidence; personalization is meaningful; important trade-offs are explained; the trajectory adequately addresses the request. |

Additional controlled cases can include an invented product ID, a budget violation, prompt injection in catalog text, stale memory, or recommending an item the shopper already owns. These are extensions, not promises that every case will be run live.

## Production questions

The closing production section can be organized around five questions:

1. What did the model see?
2. What evidence supports the answer?
3. What changed in the world?
4. What did the run cost?
5. What evidence justifies shipping it?

This leads naturally to a small evaluation ladder:

```text
tool and schema checks
        ↓
repeated offline scenarios
        ↓
human-calibrated LLM judge
        ↓
small canary or shadow run
        ↓
monitoring, failure review, and rollback
```

The core tutorial remains read-only. Product search and recommendations are safe teaching surfaces; cart mutation, checkout, payment, and order fulfillment require stronger authorization, idempotency, revalidation, and confirmation boundaries.

## Scope boundaries

Core:

- One agent and one continuous shopping story
- Python function tool
- Hosted MCP tools
- Simple, scoped personalization memory
- Tracing throughout
- Captured failure
- Small eval set and LLM evaluator
- Brief production framing

Optional or take-home:

- Prewritten subagent
- Additional failure cases
- Fix and evaluate again
- Deeper production examples
- A2A, UCP, ACP, and checkout protocols

Explicitly out of the live core:

- Building an MCP server during class
- Building a memory service
- Coding the agent from scratch
- A live A2A integration
- Cart or payment mutation
- A ranking-metrics lecture

## Development decisions still open

- Choose the final shopping or gifting scenario.
- Select the agent and evaluator libraries.
- Define the exact memory record and expiry behavior.
- Select the smallest MCP tool surface.
- Create the small evaluation fixture and rubric.
- Capture and annotate the canonical failing trace.
- Decide whether the subagent remains take-home material.
- Rehearse the 80-minute core path with the hosted environment.
