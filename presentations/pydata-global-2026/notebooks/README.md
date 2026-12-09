---
permalink: /presentations/pydata-global-2026/notebooks/
redirect_from:
  - /conferences/pydata-global-2026/notebooks/
  - /conferences/pydata-global-2026/notebooks/README.md
---

# PyData workshop notebooks

Open [JupyterHub](https://search-workshop.np-training.dev/) and run `presentations/pydata-global-2026/notebooks/00_setup.ipynb` from the workshop checkout. Get the shared [Phoenix viewer](https://phoenix.np-training.dev/login) sign-in from the instructor. For self-study, [start JupyterLab with the local catalog](../../../README.md#run-locally).

## Choose your starting notebook

- **Start with Notebook 0** on the workshop Hub or when you’ve configured
  Phoenix for a local run. It checks the catalog, OpenRouter, and a recorded
  Phoenix trace. Continue to Notebook 1 after it passes.
- **Start with Notebook 1** for local self-study without Phoenix after
  setting `OPENROUTER_API_KEY` and launching JupyterLab. You’ll get live model
  answers without trace links. [Local setup](../../../README.md#run-locally)

Run the supplied cells in order from the workshop checkout. The links below download individual notebook files.

| Notebook | What to inspect |
| --- | --- |
| <a id="notebook-0" href="00_setup.ipynb" download>Download 0 · Setup (.ipynb)</a> | One catalog search, a tiny ADK agent, and confirmation of its model trace. Keep notebook0_utils.py beside it. |
| <a id="notebook-1" href="01_llm_calls.ipynb" download>Download 1 · LLM calls and context (.ipynb)</a> | Three live LiteLLM calls. Compare the same follow-up with and without history in Phoenix. |
| <a id="notebook-2" href="02_function_tools.ipynb" download>Download 2 · Python function tools (.ipynb)</a> | Search then compare the same TVs with Python function tools in one session. |
| <a id="notebook-3" href="03_mcp_skills.ipynb" download>Download 3 · MCP and Skills (.ipynb)</a> | Compare the same TV request through Python tools and MCP. Then add the product-research Skill and show product cards. |
| <a id="notebook-4" href="04_memory.ipynb" download>Download 4 · Memory (.ipynb)</a> | Assemble the complete shopping agent and compare the catalog queries and cards in two fresh chats. |
| <a id="notebook-5" href="05_evaluate.ipynb" download>Download 5 · Evaluate an agent (.ipynb)</a> | Grade TV research, order lookup, a returning shopper, and two requests outside the store’s scope. |
| <a id="notebook-6" href="06_optional_agent_designs.ipynb" download>Download 6 · Optional agent designs (.ipynb)</a> | Find an order by date, discover MCP tools, compare four ways to run the same request, and compare Skills with specialist subagents. |
| <a id="notebook-7" href="07_optional_adk_callbacks.ipynb" download>Download 7 · Optional ADK callbacks (.ipynb)</a> | Enforce order access before tool execution, limit model calls, and return a tool’s ready answer. |

Learning goals are generic product-search and grocery-preference capabilities. TV carries the shopping journey; milk carries a preference useful on later visits. An original trip quantity is not silently saved as a durable preference.

Current approved Notebook 0 is the four-cell [PR #37](https://github.com/npatta01/adk-agent/pull/37) bundle. Its final cell prints **✅ If you got this far, your setup is ready!** after exact trace confirmation. A fresh private attendee rehearsal completed all four cells and verified its own trace. See [the setup receipt](notebook0-verification.json). Earlier eight-check scores are historical.

The [current Notebook 1 rehearsal](CONTENT-REVIEW.md#live-hub-run-with-trace-metadata) ran all three calls on the Hub and verified their messages, results, and model-call metadata in Phoenix. The notebook includes the saved results and a screenshot of **Messages**. See [the notebook handoff](NOTEBOOKS-HANDOFF.md) for the earlier package rehearsal.

Run every notebook live in the prepared workshop Hub. Notebook 4 keeps the shopper’s preference in ADK’s in-memory service for the life of the kernel. Notebook 5 saves grades in Phoenix for the shopping, memory, and scope experiments.

## Earlier lessons and exercises

| Earlier notebook | Where to go in this workshop |
| --- | --- |
| [ADK fundamentals](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/notebooks/01_adk_fundamentals.ipynb) | [Notebook 1](#notebook-1) covers context and [Notebook 2](#notebook-2) follows the model → tool → model loop. The original uses a store-hours question. |
| [Orders with local tools](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/notebooks/02_order_agent_local_tools.ipynb) | [Notebook 6](#notebook-6) finds an order by date and follows the ID from the summaries into the full record. The original has a separate screenshot for each step. |
| [Order optimizations](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/notebooks/03_order_agent_optimizations.ipynb) | [Notebook 6](#notebook-6) compares all four paths on the same order request and traces which tools and instructions the model sees. |
| [Agent design architectures](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/notebooks/04_agent_design_architectures.ipynb) | [Notebook 6](#notebook-6) compares a single agent with Skills and a parent with specialists. The original compares the same designs using orders and store hours. |
| [Product Python tools](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/future/product/notebooks/02_product_function_tools_phoenix.ipynb) | [Notebook 0](#notebook-0) checks the catalog directly, and [Notebook 2](#notebook-2) runs search and details with one agent. The original calls both catalog functions directly before adding the agent. |
| [A Skill with a bundled script](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/future/product/notebooks/03_product_agent_skill_phoenix.ipynb) | [Notebook 3](#notebook-3) loads a Skill that uses MCP tools. [Notebook 6](#notebook-6) includes a reference trace of the script-backed version. The original lesson runs the bundled script. |
| [Build a Product Skill](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/future/product/notebooks/07_product_mcp_skill_takehome_exercise_phoenix.ipynb) and [reveal solution](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/future/product/notebooks/07_product_mcp_skill_takehome_solution_phoenix.ipynb) | [Notebook 3](#notebook-3) supplies the completed Skill and agent. The original exercise has the learner fill in the procedure and wire up both agents. |
| [Build two ecommerce designs](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/future/product/notebooks/08_ecommerce_composition_takehome_exercise_phoenix.ipynb) | [Notebook 6](#notebook-6) supplies both designs and guides the trace comparison. The original exercise has the learner assemble both designs and write their own instructions. |

[Workshop slides and past editions](../README.md)

[Original diagrams, illustrations, and trace screenshots from earlier editions](https://github.com/npatta01/adk-agent/tree/1e389f7b9ceafeb1391e365169f5a9e41dae930f/notebooks/assets)
