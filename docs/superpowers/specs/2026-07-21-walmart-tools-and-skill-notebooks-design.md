# Walmart Tools and Agent Skill Notebooks — Design

## Objective

Create two accessible, instructor-led Google ADK notebooks that implement the same Walmart shopping conversation in two different ways:

1. ordinary ADK function tools; and
2. a self-contained Agent Skill loaded from a directory.

Both notebooks call the existing product service, use native Gemini through `GOOGLE_API_KEY`, and export Google GenAI and Google ADK spans to the existing Arize Phoenix project configuration.

## Audience and Session

The audience is a developer study group that has already covered the deck through tool calling. The two notebooks are designed for one 40–60 minute session. They should teach by progressive disclosure, with short code cells, explanatory Markdown before each action, and explicit “what to notice” guidance after each run.

## Artifacts

- `notebooks/02_product_function_tools_phoenix.ipynb`
- `notebooks/03_product_agent_skill_phoenix.ipynb`
- `skills/product-shopping/SKILL.md`
- `skills/product-shopping/scripts/product_catalog.py`
- deterministic notebook builder code under `scripts/`
- focused structural and safety tests under `tests/`
- README links and concise descriptions for the new notebooks

The committed notebooks contain no outputs or credentials. Participant credentials continue to arrive through the replaceable internal-wiki setup cell used by the existing Phoenix companion notebook.

## Shared Runtime Configuration

Both notebooks use:

- product-service base URL: `https://ecommerce-demo-api-222609509207.us-east1.run.app`
- calls to `/v1/products/search` and `/v1/products/{product_id}`
- `GOOGLE_API_KEY` for Gemini
- `PHOENIX_API_KEY`, `PHOENIX_COLLECTOR_ENDPOINT`, and `PHOENIX_PROJECT_NAME` for Phoenix
- `gemini-3.1-flash-lite` as the default model, matching the current Phoenix companion
- `GoogleGenAIInstrumentor` and `GoogleADKInstrumentor`
- a final `force_flush()` check before participants open Phoenix

Participants use only the Gemini and Phoenix credentials supplied by the internal setup cell.

## Shared Demonstration Conversation

Both notebooks run the same two-turn conversation in the same ADK session:

1. “Find two highly rated 55-inch 4K TVs under $400. Show me the two strongest matches, prioritizing rating and number of reviews.”
2. “Compare those two using their full product details. Compare availability, seller, brand, and key specifications, then recommend one. Clearly identify any missing information.”

The expected trajectory is one product search followed by product-detail retrieval for both selected product IDs. The notebooks explain that model behavior is nondeterministic and teach participants to inspect the actual trace rather than claiming an exact tool trajectory without evidence.

## Canonical Walmart Implementation

`skills/product-shopping/scripts/product_catalog.py` is the canonical API client for both notebooks. It provides:

- `search_products(query: str) -> dict`
- `get_product_details(product_id: str) -> dict`
- a small CLI with `search` and `details` subcommands
- bounded HTTP timeouts, readable API errors, and JSON output

Notebook 1 imports only the two functions and registers them directly as ADK tools. It does not load `SKILL.md` or use `SkillToolset`. Notebook 2 loads the entire skill directory and executes the bundled CLI through `run_skill_script`.

## Notebook 1 — Ordinary Function Tools

Teaching sequence:

1. State the goal, data-flow diagram, tracing notice, and expected learning outcomes.
2. Install dependencies and reuse the participant wiki setup pattern.
3. enable Phoenix instrumentation once per kernel.
4. introduce the search and product-detail response boundaries.
5. import the two trusted API functions from the canonical skill script.
6. call each function directly so participants can see ordinary Python behavior.
8. register both functions directly on an ADK `Agent`.
9. run the shared two-turn conversation with one session ID.
10. flush Phoenix spans and explain what to inspect: model decisions, tool arguments, API results, session continuity, and final synthesis.
11. finish with review questions and bounded exercises.

The trace should expose `search_products` and `get_product_details` as direct function-tool spans.

## Notebook 2 — Self-Contained Agent Skill

Teaching sequence:

1. State the same user goal and highlight that the implementation boundary changes.
2. Reuse the same setup and Phoenix instrumentation pattern.
3. show the skill directory tree and display the important parts of `SKILL.md`.
4. explain that the skill bundles its workflow and executable API client.
5. load the directory with `load_skill_from_dir`.
6. create `SkillToolset` with `UnsafeLocalCodeExecutor`.
7. clearly state that local execution is acceptable only because the repository contains a trusted, instructor-authored script; untrusted skills require container or managed isolation.
8. build an ADK agent whose only tool entry is the skill toolset.
9. run the same two-turn conversation.
10. flush Phoenix spans and explain the different trajectory: skill discovery/loading, script execution, tool results, and final synthesis.
11. finish with a side-by-side comparison and exercises.

Notebook 2 must not also register the product functions as ordinary tools. The skill directory is the sole shopping-capability package visible to the agent.

## Skill Contents

`SKILL.md` includes:

- concise discovery metadata;
- when the skill applies;
- the exact bundled script path;
- exact `search` and `details` invocation shapes;
- a procedure that searches first, selects two candidates using returned rating/review/price data, retrieves details by product ID, and only then compares;
- grounding rules forbidding invented price, availability, seller, brand, or specifications;
- error and missing-field behavior;
- an instruction to identify missing information explicitly.

The single script reinforces that search and product details are operations within one cohesive shopping capability.

## Accessibility and Teaching Quality

- Use descriptive Markdown immediately before code cells.
- Define jargon such as function tool, skill, executor, span, and session on first use.
- Include text-based architecture diagrams and tables that remain understandable without color.
- Keep code cells focused on one action.
- Use stable headings: `Goal`, `Setup`, `Steps`, `Checks`, and `Next Steps`.
- Avoid unexplained abbreviations and hidden state.
- Bound printed product data to the fields relevant to the lesson.
- Explain expected behavior separately from observed behavior.
- Provide actionable error messages for missing setup, unavailable API, malformed product IDs, and telemetry flush failures.

## Safety and Privacy

- No secrets are committed or printed.
- A replaceable wiki setup cell is retained.
- The notebooks use only public product information and synthetic classroom prompts.
- The tracing notice explains that prompts, model activity, and tool data are sent to Phoenix.
- The skill notebook explicitly warns against local execution of unknown skills.
- HTTP failures return concise errors without exposing response bodies that might contain unexpected data.

## Verification

Tests are written before the builder and notebook artifacts. They verify:

- both files are valid notebooks;
- builders are deterministic;
- required section order and teaching fragments are present;
- notebook 1 registers the two ordinary functions and does not use `SkillToolset`;
- notebook 2 uses `load_skill_from_dir`, `SkillToolset`, and the local executor without directly registering the functions;
- the skill name matches its directory and its script exists;
- the script supports both CLI operations and validates product IDs;
- Python cells compile with top-level `await`;
- committed notebooks contain no outputs or secrets;
- Phoenix instrumentors and flush logic are present;
- the public health endpoint responds;
- the API client receives representative search and product-detail responses through focused tests;
- when local credentials permit, executed copies of both notebooks run top-to-bottom and produce Phoenix spans.

If live model execution cannot be completed, the handoff must state the exact missing credential or service condition and provide the reproduction command.

## Out of Scope

- modifying or redeploying the Cloud Run service;
- Cloud Trace/Stackdriver export;
- MCP-based tool access;
- Claude Code execution of the skill;
- order endpoints;
- deployment of the shopping agent;
- production-grade sandbox infrastructure.
