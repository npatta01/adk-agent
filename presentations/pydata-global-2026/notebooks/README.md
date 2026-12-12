---
permalink: /presentations/pydata-global-2026/notebooks/
redirect_from:
  - /conferences/pydata-global-2026/notebooks/
  - /conferences/pydata-global-2026/notebooks/README.md
---

# PyData workshop notebooks

## Choose your starting notebook

Follow the [local setup guide](../../../README.md#run-locally) from a complete copy of the course. The launcher opens JupyterLab with a local catalog and Phoenix. You supply your OpenRouter key for live model calls.

Start at **00_setup.ipynb**. Select **Run → Run All Cells** and open the Phoenix trace printed after the agent replies. For the rest of the course, run the cells from the top of each notebook. Use **Kernel → Restart Kernel** to repeat a lesson with fresh session state.

## Present from saved traces

Open [Notebook 5c](05c_shopping_agent_scenarios.ipynb) for the order, avocado, and taco demos. Follow each screenshot from the model’s choice through the tool’s records to the shopper’s reply. You can read the images in Jupyter with the kernel stopped.

| To show | Open |
| --- | --- |
| How a shortlist becomes two detail calls | [Notebook 2](02_function_tools.ipynb), **The comparison in Phoenix** |
| What an MCP request adds to a Python tool call | [Notebook 3](03_mcp_skills.ipynb), **Follow the same search through Python and MCP** |
| How a shopper’s original words reach a later catalog search | [Notebook 4](04_memory.ipynb), **Follow the preference into the catalog query** |
| Why the agent earned a memory grade and failed an order lookup from another store | [Notebook 5](05_evaluate.ipynb), **What earned the preference score?** and **Why did only one scope case pass?** |
| How the agent selects two TV cards from nine matches | [Shopping chat](05b_shopping_chat.ipynb), **How did nine TV matches become two cards?** |
| Where the second order call happens in Code Mode | [Notebook 6](06_optional_agent_designs.ipynb), **Where does Code Mode make the second call?** |
| Where a model-call budget or a ready status reply ends a turn | [Notebook 7](07_optional_adk_callbacks.ipynb), **Where did the model-call budget stop the turn?** |

## Sync or reset workshop notebooks

When you start a new server from the Hub landing page, it syncs `adk-agent`
and opens Notebook 0. If you already have JupyterLab open, save and close
your course notebooks. Use the sync link below and wait for Notebook 0 to
open, then reopen the notebook you want to use.
[Sync the workshop notebooks](https://search-workshop.np-training.dev/hub/user-redirect/git-pull?repo=file%3A%2F%2F%2Fsrv%2Fsearch-workshop%2Fcourse.git&branch=main&targetPath=adk-agent&urlpath=lab%2Ftree%2Fadk-agent%2Fpresentations%2Fpydata-global-2026%2Fnotebooks%2F00_setup.ipynb)

- **Restart Python.** Select **Kernel → Restart Kernel** to clear the
  notebook’s Python state, then run its cells from the top.
- **Restore one notebook.** Sync keeps your edits when they overlap a course
  update. To get the published copy, save and close the notebook and move it
  to a folder outside `adk-agent` in the file browser. Sync again to restore
  the published file at its original path.
- **Reset the course folder.** Save and close your course notebooks. In the
  file browser, rename `adk-agent` to an unused name such as `adk-agent-backup`.
  Sync again to create a fresh `adk-agent`. Your work stays in the renamed folder.

## Workshop notebooks

The individual downloads below are for browsing. To run the lessons, keep the notebooks and the rest of the course together.

| Notebook | What to inspect |
| --- | --- |
| <a id="notebook-0" href="00_setup.ipynb" download>Download 0 · Setup (.ipynb)</a> | One catalog search, a tiny ADK agent, and confirmation of its model trace. Keep notebook0_utils.py beside it. |
| <a id="notebook-1" href="01_llm_calls.ipynb" download>Download 1 · LLM calls and context (.ipynb)</a> | Three live LiteLLM calls. Compare the same follow-up with and without history in Phoenix. |
| <a id="notebook-2" href="02_function_tools.ipynb" download>Download 2 · Python function tools (.ipynb)</a> | Search then compare the same TVs with Python function tools in one session. |
| <a id="notebook-3" href="03_mcp_skills.ipynb" download>Download 3 · MCP and Skills (.ipynb)</a> | Compare the same TV request through Python tools and MCP. Then add the product-research Skill and show product cards. |
| <a id="notebook-4" href="04_memory.ipynb" download>Download 4 · Memory (.ipynb)</a> | Assemble the complete shopping agent and compare the catalog queries and cards in two fresh chats. |
| <a id="notebook-5" href="05_evaluate.ipynb" download>Download 5 · Evaluate an agent (.ipynb)</a> | Grade TV research, order lookup, a returning shopper, and two requests outside the store’s scope. |
| <a id="shopping-chat" href="05b_shopping_chat.ipynb" download>Download 5b · Shopping chat (.ipynb)</a> | Send a starter prompt, ask a follow-up, and inspect the agent’s tool calls. |
| <a id="shopping-scenarios" href="05c_shopping_agent_scenarios.ipynb" download>Download 5c · Shopping agent scenarios (.ipynb)</a> | Run the visible order lookup, fresh produce search, and recipe prompts in Python. Compare the replies, tool calls, and Phoenix traces. |
| <a id="notebook-6" href="06_optional_agent_designs.ipynb" download>Download 6 · Optional agent designs (.ipynb)</a> | Find an order by date, discover MCP tools, compare four ways to run the same request, and compare Skills with specialist subagents. |
| <a id="notebook-7" href="07_optional_adk_callbacks.ipynb" download>Download 7 · Optional ADK callbacks (.ipynb)</a> | Enforce order access before tool execution, limit model calls, and return a tool’s ready answer. |

The TV example teaches product search and comparison. The milk example shows
how a remembered preference can guide a search on a later visit.

Notebook 0 prints **✅ If you got this far, your setup is ready!** after its
catalog, model, and Phoenix checks finish.

Instructor notes and trace receipts are available in the
[notebook handoff](../verification/NOTEBOOKS-HANDOFF.md).

Run the notebooks in the JupyterLab window opened by the local launcher. Notebook 4 keeps the shopper’s preference in ADK’s in-memory service for the life of the kernel. Notebook 5 saves grades in Phoenix for the shopping, memory, and scope experiments.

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
