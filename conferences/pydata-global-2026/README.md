# PyData Global 2026: shopping agent tutorial

Status: submitted on August 23, 2026

Canonical CFP record and planning context: <https://github.com/npatta01/adhoc-brainstorm/tree/main/conferences/pydata-global-2026>

Detailed planning:

- [Tutorial structure](./curriculum-structure.md)
- [Research and reading list](./reading-list.md)

## Proposal snapshot

Title: **Build, Trace, and Evaluate a Personalized Shopping Agent**

Format: 90-minute tutorial

Track: Machine Learning & AI

### Abstract

This is a beginner tutorial about building and evaluating a shopping agent in Python.

We will start with a normal Python function tool. Then we will connect the agent to tools from a hosted MCP server and add simple user memory.

Tracing will be enabled throughout, so we can see the model calls, tool calls, and agent steps.

We will use a small set of examples and an LLM evaluator to look for problems such as missing tool calls and poor recommendations.

No previous experience with agents, MCP, tracing, or evals is required. A complete notebook and access to a hosted environment will be provided.

### Submitted outline

- **0–10 minutes:** Introduce the shopping example and run the agent
- **10–20 minutes:** Look at a Python function tool
- **20–30 minutes:** Connect tools from an MCP server
- **30–40 minutes:** Add user preferences
- **40–50 minutes:** Look through the traces
- **50–60 minutes:** Look at evaluation examples and criteria
- **60–70 minutes:** Run an LLM evaluator
- **70–80 minutes:** Discuss the results and production considerations
- **80–90 minutes:** Questions

## Teaching decisions

This is a guided virtual notebook lab for Python users who are new to agents.

Participants will mostly inspect and run complete code. They may change shopping requests, user preferences, or evaluation criteria, but they will not be expected to write an agent from scratch during the session.

The main learner outcome is to recognize the basic agent and tool-calling loop, inspect a trace, and use an LLM evaluator to understand an agent failure.

Core material:

- A small shopping agent
- A Python function tool
- Tools from a hosted MCP server
- Simple user memory and personalization
- Tracing throughout the entire run
- A small evaluation dataset and LLM evaluator
- Interpreting common failures and brief production notes

Optional material:

- A prewritten subagent example
- Extra production examples
- Additional evaluation cases
- A fix-and-evaluate-again step, if time remains

A2A is not part of the live tutorial. MCP and subagents are included to create curiosity, not to provide complete coverage.

The materials should run locally. A hosted JupyterHub, tracing UI, and LLM access will also be available so the live session does not lose time to setup.

## Failure example

The CFP stays broad: failures may include wrong or missing tool calls, an incomplete trajectory, or a poor recommendation.

A useful concrete example is an agent that searches the product catalog and responds too early. It skips product details or reviews, ignores part of the shopper profile, and produces a plausible but weakly supported recommendation.

The trace shows where the trajectory stopped. The evaluator can then score tool use, personalization, grounding, and recommendation quality.

The notebook can include a captured failing trace so everyone has the same example to inspect and evaluate, even if a live model does not reproduce the failure.

## Existing implementation assets

The current repository already provides evidence that the tutorial is feasible:

- [`notebooks/01_adk_fundamentals.ipynb`](../../notebooks/01_adk_fundamentals.ipynb) introduces a grounded agent, tool loop, and Phoenix tracing.
- [`notebooks/02_order_agent_local_tools.ipynb`](../../notebooks/02_order_agent_local_tools.ipynb) provides the ordinary Python-function baseline.
- [`notebooks/03_order_agent_optimizations.ipynb`](../../notebooks/03_order_agent_optimizations.ipynb) compares local tools, direct MCP, MCP Code, and a Skill while recording real calls, tokens, and latency.
- [`notebooks/04_agent_design_architectures.ipynb`](../../notebooks/04_agent_design_architectures.ipynb) includes Skills and specialist subagent architectures that can inform the optional extension.
- [`future/product/notebooks/02_product_function_tools_phoenix.ipynb`](../../future/product/notebooks/02_product_function_tools_phoenix.ipynb) is the closest existing shopping-agent function-tool notebook.
- [`future/product/notebooks/03_product_agent_skill_phoenix.ipynb`](../../future/product/notebooks/03_product_agent_skill_phoenix.ipynb) provides a shopping Skill example.
- [`future/product/notebooks/07_product_mcp_skill_takehome_solution_phoenix.ipynb`](../../future/product/notebooks/07_product_mcp_skill_takehome_solution_phoenix.ipynb) combines product MCP tools and a Skill.
- [`presentations/mcp-skills-subagents-intro/`](../../presentations/mcp-skills-subagents-intro/) contains beginner-facing MCP, Skills, and subagent explanations.
- [`presentations/sparky-demo/sparky_demo.ipynb`](../../presentations/sparky-demo/sparky_demo.ipynb) preserves a production-shaped shopping-assistant demonstration with Skills, specialist subagents, live product tools, and Phoenix traces.
- [`services/ecommerce-demo-api/`](../../services/ecommerce-demo-api/) supplies hosted product and order operations through REST and MCP.
- [`workshop/`](../../workshop/) contains the shared hosted-workshop environment, tracing, tool, and MCP helpers.

These are inputs, not the final tutorial sequence. The PyData notebook should be simplified around one shopping story and the build–trace–evaluate flow.

## Next development decisions

- Choose the exact agent and evaluation libraries.
- Decide how shopper memory is represented.
- Define the small evaluation dataset and LLM-judge rubric.
- Capture a reliable failing trace.
- Decide which existing product notebook becomes the starting point.
- Decide whether the subagent is shown live or remains take-home material.
- Confirm the hosted JupyterHub, tracing UI, MCP service, and LLM access.
- Test the complete core path in 80 minutes, leaving 10 minutes for questions.

The detailed [tutorial structure](./curriculum-structure.md) and [reading list](./reading-list.md) preserve the fuller curriculum discussion, production examples, and evidence boundaries that will guide implementation in this repository.
