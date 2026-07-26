# Orders Agent and Phoenix Workshop — Design

## Objective

Create a low-pressure, 45-minute hands-on lesson that teaches beginners how to:

1. recognize the parts of a Google ADK agent;
2. register typed Python functions as tools;
3. run single-tool and multi-tool agent requests; and
4. use Arize Phoenix traces to count model calls, tool calls, and token usage.

The lesson is delivered as an exercise notebook and a complete solution notebook. Learners have already seen agent and tool-calling concepts but have not written ADK code.

## Artifacts

- `notebooks/04_orders_agent_exercise_phoenix.ipynb`
- `notebooks/04_orders_agent_solution_phoenix.ipynb`
- a small, tested orders REST client used by both notebooks
- a deterministic notebook builder and focused regression tests
- pinned JupyterHub workshop dependencies
- three annotated Phoenix screenshots embedded portably in the solution
- README instructions for instructors and learners

The solution is available to learners from the start. The exercise and solution use the same cell sequence; only learner-editable code, checkpoint answers, saved outputs, and solution annotations differ.

## Session Shape

The notebook work occupies approximately 45 minutes within a one-hour session:

| Activity | Time |
| --- | ---: |
| Enter a Phoenix project name and run setup | 3 minutes |
| Run and inspect the complete fake-weather example | 7 minutes |
| Inspect the order tools and configure the orders agent | 10 minutes |
| Run and inspect the single-tool order request | 7 minutes |
| Run and inspect the multi-tool order request | 11 minutes |
| Recovery time and group comparison | 7 minutes |

The remaining 15 minutes are reserved for instructor framing and wrap-up. There are no stretch exercises in the core notebooks.

## Runtime and Setup

JupyterHub clones the repository for each learner, preinstalls the tested dependencies, and copies a `.env` containing `GOOGLE_API_KEY`, `PHOENIX_API_KEY`, and `PHOENIX_COLLECTOR_ENDPOINT`.

The notebook asks the learner to enter their name. That value is used directly as the Phoenix project name, with no generated prefix. An empty name is rejected. An environment override is accepted only to support unattended verification.

One setup cell contains:

- dependency and version checks;
- `.env` loading and required-key validation without printing secrets;
- repository-root discovery;
- a live `/health` request that also warms the Cloud Run service;
- idempotent Phoenix registration;
- Google GenAI and Google ADK instrumentation;
- named parent-span support for the three workshop runs; and
- telemetry flushing after each run.

The setup cell is marked with `jupyter.source_hidden: true`. It runs normally, shows a concise readiness result, and can be expanded with JupyterLab's input-collapser.

The preinstalled, rehearsed versions are:

- Python 3.13
- `google-adk==2.5.0`
- `arize-phoenix-otel==0.16.1`
- `openinference-instrumentation-google-adk==0.1.17`
- `openinference-instrumentation-google-genai==1.2.0`
- `google-genai==2.12.1`
- `httpx==0.28.1`
- `rich==14.2.0`
- `python-dotenv==1.1.0`
- `nbformat==5.10.4`

There is no package-install cell and no kernel restart during the lesson.

The setup checkpoint asks:

> Which Phoenix project are your traces entering?

## Worked Fake-Weather Example

Both notebooks begin with a complete, deterministic local function tool:

```python
def get_weather(city: str) -> dict:
    """Return simulated current weather for a supported city."""
```

The supplied fake data includes rainy Seattle weather. The complete example visibly constructs an ADK `Agent`, registers `get_weather`, creates an `InMemoryRunner`, and runs this prompt:

> Do I need an umbrella in Seattle today?

The agent instruction requires tool use for weather facts and identifies the data as simulated. The example is wrapped in a named `01-weather-demo` parent trace.

The learner answers two short checks:

1. Which parts of the function become visible in the model's tool contract?
2. In Phoenix, how many `execute_tool` spans, `call_llm` spans, and total tokens appear?

The expected trajectory is one tool execution and two model calls. Learners record their observed values rather than being graded against a fixed token total.

## Orders Tool Boundary

The notebooks call the existing public service at:

`https://walmart-demo-api-k2yx3oubha-ue.a.run.app`

The tested helper exposes exactly these agent tools:

```python
def list_orders(start_date: str, end_date: str) -> list[dict]:
    """List order summaries for an inclusive YYYY-MM-DD date range."""

def get_order(order_id: str) -> dict:
    """Retrieve full details for one demo order ID."""
```

The helper validates ISO dates, rejects a reversed range, validates the `WM-DEMO-####` ID shape, uses a bounded timeout, returns concise failures, and never exposes unexpected response bodies. It accepts the API's list-shaped summary response and object-shaped detail response.

Generic HTTP and error-handling code remains outside the notebook. The notebook imports the two functions and renders their exact source with Rich `Syntax` so learners can inspect the typed signatures, docstrings, and short public bodies without editing them.

The checkpoint asks:

> Which tool can discover order IDs, and which tool is required to answer about item details?

## Guided Orders-Agent Build

The exercise provides a commented `Agent` constructor with learner-edit markers only for:

- the order-grounding instruction; and
- the `tools` list.

The runner, model name, agent name, and trace helper are supplied. A friendly validation cell identifies the exact unfinished field before any Gemini request is made.

The solution instruction requires the agent to:

- use tools for every factual order claim;
- call `list_orders` with explicit inclusive dates when the order ID is unknown;
- call `get_order` before answering about items;
- use only order IDs returned by the service; and
- identify missing information instead of inventing it.

The solution registers exactly `tools=[list_orders, get_order]`.

The checkpoint asks:

> Which agent field explains when to use a capability, and which field makes that capability available?

## Order Run 1 — Single Tool

The first order request uses a fresh session and the named trace `02-orders-list`:

> List my orders from July 1 through July 31, 2026. Show each order's ID, date, status, and total.

The expected trajectory is one `list_orders` execution and two model calls. The learner records:

- the actual `execute_tool` count;
- the actual `call_llm` count;
- the inclusive dates generated by the model; and
- the total tokens used across the `call_llm` spans.

## Order Run 2 — Multiple Tools

The second request uses a different fresh session and the named trace `03-orders-latest-details`:

> Find my most recent order from July 1 through July 31, 2026. Tell me its status, total, and every item's name and quantity.

The expected trajectory is `list_orders` followed by `get_order`, then a grounded response. It normally produces two tool executions and three model calls. The learner records:

- the actual `execute_tool` count;
- the actual `call_llm` count;
- the order ID transferred from the list result into `get_order`; and
- the total tokens used across the `call_llm` spans.

With the current fixtures, the expected transferred ID is `WM-DEMO-1004`. The explicit July 2026 range prevents the lesson from aging with the API's moving 30-day default.

## Phoenix Trace Scorecard

After each run, the notebook displays one compact scorecard:

| Trace | Predicted tool calls | Actual tool calls | Model calls | Total tokens |
| --- | ---: | ---: | ---: | ---: |
| Weather example | 1 | learner records | learner records | learner records |
| Order list | 1 | learner records | learner records | learner records |
| Latest order details | 2 | learner records | learner records | learner records |

The notebook defines the counting rules explicitly:

- count yellow `execute_tool` spans as tool executions;
- count orange `call_llm` spans as model calls;
- add `llm.token_count.total` from the `call_llm` spans for the trace total; and
- do not add nested `AsyncGenerateContent` token values again.

Token totals are run-specific because model outputs are nondeterministic. The solution provides sample numbers from its captured run and explains that different valid values are expected.

The final comparison question is:

> Which run used more tokens, and what additional model round or tool result explains the difference?

## Solution Evidence

The solution contains completed code, concise explanations, saved synthetic outputs, checkpoint answers, and three actual Phoenix screenshots:

1. weather trace with the model calls, tool execution, and token fields annotated;
2. single-tool order trace with date arguments and countable spans annotated; and
3. multi-tool order trace with the `WM-DEMO-1004` handoff, additional model round, and token fields annotated.

Annotations use numbered, color-independent callouts, descriptive alt text, and captions. Screenshots may contain the synthetic order fixtures, but they must not contain credentials or unrelated project data.

## Bridge to the Next Session

The notebook closes with a short comparison rather than another exercise:

| Pressure in today's design | Next pattern |
| --- | --- |
| Hand-registering many tools and keeping all procedures in context | Skills package procedures and load context when relevant |
| Every client hand-writing REST wrappers | MCP provides a standard, discoverable remote-tool boundary |
| One agent accumulating every responsibility | Subagents isolate specialist context and work |

The instructor connects the higher token count in the multi-tool run to the motivation for keeping future agent context focused.

## Safety and Failure Behavior

- Prompts, responses, tool arguments, and tool results are sent to Phoenix; the notebook permits only synthetic classroom data.
- Secrets are read from `.env`, never displayed, written, or saved into outputs.
- Missing packages, missing keys, an empty project name, an unavailable API, and a telemetry flush failure produce concise recovery instructions.
- Setup and instrumentation are safe to rerun in one kernel.
- Expected tool-call counts are presented as hypotheses. Learners inspect the actual trace if the model takes a different valid path.

## Verification

Automated verification covers:

- REST helper success, validation, timeout, HTTP-error, and malformed-JSON cases;
- valid and deterministic notebook generation;
- identical exercise/solution teaching structure;
- learner-edit markers only in the exercise;
- completed instruction and exact tool registration in the solution;
- top-level-await compilation;
- hidden setup metadata;
- explicit dates, fresh session IDs, and named traces;
- Phoenix instrumentors and successful `force_flush()` handling;
- Rich tool rendering;
- portable screenshot attachments and accessible descriptions;
- no committed credentials, JWT-shaped values, or unexpected `.env` content; and
- README links and JupyterHub prerequisites.

Before handoff, execute a clean solution copy with process-only verification values, confirm the live API responses, confirm all three traces arrive in the chosen Phoenix project, compare the observed trajectories with the expected paths, capture and annotate the screenshots, and repeat the secret scan.

## Out of Scope

- changing or redeploying the orders API;
- implementing MCP, Agent Skills, or subagents in this lesson;
- production deployment of the orders agent;
- public publishing or changes to Phoenix sharing; and
- real customer or order data.
