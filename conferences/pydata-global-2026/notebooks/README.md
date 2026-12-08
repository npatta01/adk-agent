# PyData workshop notebooks

Open [JupyterHub](https://search-workshop.np-training.dev/) and find this folder in the PyData workshop checkout. Choose a unique username such as `alex-pydata-4827`: any name plus a suffix, reused on later visits. Access activation/deployment stays with workshop operations.

Run complete supplied cells in order; no live coding is expected.

| Notebook | What to inspect |
| --- | --- |
| [0 · Setup](00_setup.ipynb) | One catalog search, a tiny ADK agent, and confirmation of its model trace. Keep notebook0_utils.py beside it. |
| [1 · LLM calls and context](01_llm_calls.ipynb) | Three live LiteLLM calls. Compare the same follow-up with and without history in Phoenix. |
| [2 · TV agent](02_tv_agent.ipynb) | Search then compare the same TVs with Python function tools in one session. |
| [3 · MCP and Skills](03_tv_mcp_skills.ipynb) | Compare the same TV request through Python tools and MCP. Then add the product-research Skill and show product cards. |
| [4 · Memory](04_milk_memory.ipynb) | Assemble the complete shopping agent and compare the catalog queries and cards in two fresh chats. |
| [5 · Evaluate an agent](05_evaluate.ipynb) | Grade TV research, order lookup, a returning shopper, and two requests outside the store’s scope. |
| [6 · Optional agent designs](06_optional_agent_designs.ipynb) | Find an order by date, compare direct MCP and MCP Code Mode, and compare Skills with specialist subagents. |

Learning goals are generic product-search and grocery-preference capabilities. TV carries the shopping journey; milk carries a preference useful on later visits. An original trip quantity is not silently saved as a durable preference.

Current approved Notebook 0 is the four-cell [PR #37](https://github.com/npatta01/adk-agent/pull/37) bundle. Its final cell prints **✅ If you got this far, your setup is ready!** after exact trace confirmation. Owner verification ran this main-based snapshot in 13.15 seconds; see [its receipt](notebook0-verification.json). Earlier eight-check scores are historical.

The [current Notebook 1 rehearsal](CONTENT-REVIEW.md#live-hub-run-with-trace-metadata) ran all three calls on the Hub and verified their messages, results, and model-call metadata in Phoenix. The notebook includes the saved results and a screenshot of **Messages**. See [the notebook handoff](NOTEBOOKS-HANDOFF.md) for the earlier package rehearsal.

Run every notebook live in the prepared workshop Hub. Notebook 4 keeps the shopper’s preference in ADK’s in-memory service for the life of the kernel. Notebook 5 saves grades in Phoenix for the shopping, memory, and scope experiments.

[Workshop slides and past editions](../README.md)

[Original diagrams, illustrations, and trace screenshots from earlier editions](https://github.com/npatta01/adk-agent/tree/1e389f7b9ceafeb1391e365169f5a9e41dae930f/notebooks/assets)
