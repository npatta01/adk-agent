# PyData attendee notebook handoff

The canonical sequence after Notebook 0 is:

1. **01_llm_calls.ipynb** — three live LiteLLM calls. Ask the Part 0 4K question, send its follow-up on its own, then send the same follow-up with the first question and actual model reply. Compare request inputs and tokens in Phoenix.
2. **02_function_tools.ipynb** — TV search then comparison, using the actual query-only Python search and returned-ID detail interface, with one ADK runner/session.
3. **03_mcp_skills.ipynb** compares Python tools and direct MCP using the same TV prompt, model, and instructions in two fresh sessions. The product-research Skill activity then follows the detail lookups and product cards in Phoenix.
4. **04_memory.ipynb** assembles the complete shopping agent and saves the shopper’s Oatly preference in ADK’s in-memory service. Compare the queries and cards for the same request in two fresh chats, one with empty memory and one with the saved preference. The production note introduces Mem0, Google Cloud Memory Bank, and a structured shopper profile.
5. **05_evaluate.ipynb** loads the same agent definition. It grades TV research, two order lookups, a returning shopper, and two scope cases. The returning-shopper check requires the agent to retrieve the preference before using Oatly in a search.
6. **06_optional_agent_designs.ipynb** discovers MCP tools and compares Python tools, direct MCP, Code Mode, and an MCP-backed Order Skill on the same request. It also compares a single agent with Skills and a parent with specialists.
7. **07_optional_adk_callbacks.ipynb** demonstrates a trusted order-access rule, a per-turn model budget, and a direct reply from a successful tool result.

Participants run complete supplied cells in the prepared workshop Hub. Every notebook uses the live workshop services for its model calls. Notebook 4 uses the live catalog and an in-memory preference that lasts for the notebook kernel. Notebook 5 runs the live agent for its evaluation cases.

Notebooks 2–5 share the ADK turn helper in `pydata_course/live.py`. Notebooks 3 and 4 share the product cards in `pydata_course/ui_tools.py` and `pydata_course/notebook_views.py`. Notebook 2’s Python catalog tools use the same `ORDER_API_BASE_URL` setting as Notebook 0. An HTTP 404 from its product details becomes a `not_found` tool result.

The [shared agent definition](../notebooks/pydata_course/shopping_agent.py) combines Notebook 3’s MCP catalog, product-research Skill, and cards with ADK memory lookup and the existing Orders API tool. Notebook 4 displays this source. Notebook 5 shows the session loop, output fields, and graders. It uses `workshop/evaluation.py` to load cases, capture the actual ADK tool schemas, and select the tool evidence sent to Phoenix.

## Evidence labels

- Part 1’s historical TV answers are preserved **verbatim** in the evidence fixtures. The earlier notebook drafts used them for answer-coverage and selected-ID checks.
- Part 0 slide outputs are constructed teaching examples. Notebook 1 displays the results returned by its live calls.
- Inspect the live MCP trace for the tools the model actually called and for any Skill load. The historical TV examples are in the slide deck’s teaching evidence.
- In Notebook 4, compare the memory responses and catalog queries before comparing the cards. The December 7 rehearsal contains six Phoenix screenshots from its two comparison chats.
- In Notebook 5, the tool invocation and answer graders inspect the live agent’s outputs. The ordered tool-path check compares the sequence of tool names. Notebook 5 provides the links for the shopping, memory, and scope experiments.
- Live model and ADK helpers provide a specific trace URL and flush result; a URL/flush alone does not certify that Phoenix recorded the trace. Usage summaries distinguish per-call records and whole-turn totals.

## Verification

### Notebook 5c on the workshop Hub

On December 10, 2026, a fresh ordinary-attendee kernel executed all four code cells in [Notebook 5c](../notebooks/05c_shopping_agent_scenarios.ipynb). The three prompts were expanded, and Phoenix recorded each tool call.

- The demo order lookup returned processing status. [Order trace](https://phoenix.np-training.dev/redirects/traces/288f97f9a27f192f4d08e9fac2ae0b42)
- The fresh Hass avocado search returned three catalog matches. [Produce trace](https://phoenix.np-training.dev/redirects/traces/89bb7a472c757b672d082e1a4d300139)
- The recipe search returned two matches each for corn tortillas and canned black beans. [Recipe trace](https://phoenix.np-training.dev/redirects/traces/619fc8e28bf45f045510d8d64cd0a7a3)

The Hub course advanced to snapshot `7b669e0994fc9f12e89cab61467b4e51322499f6` from source `4db517ea8193164cf97989accb921dcfe43b6421`. An ordinary returning-attendee checkout pulled the release with `gitpuller` and received the verified notebook.

### Guided notebooks and optional labs

The optional labs ran end to end locally with a scripted model, the pinned ADK and MCP SDKs, and an in-process teaching service. Notebook 6 ran each of the four order paths through its real tool implementation, including the FastMCP sandbox, and completed both mixed-request designs. Notebook 7 blocked the unauthorized order before the API call, cut off the run after one model call at the lower budget, and returned the ready status from the tool in one model call.

The matched TV run on the workshop Hub verified two fresh sessions and identical prompts and instructions in Phoenix. Python made two searches and two detail calls. MCP made one search and two detail calls, including a recorded MCP transport span. Both paths offered two tools. The MCP results appeared as both text and structured JSON in the recorded model inputs, which contributed the largest token difference at the final model call. Notebook 3 shows the measured tokens, elapsed times, and trace links.

The MCP lesson and the shared shopping agent use an ADK after-tool callback to remove only plain text blocks that repeat their structured JSON. Applying it to the same three reference responses reduced the serialized tool payload from 45,967 to 21,650 bytes. A live Hub rerun verified a single structured copy for all three catalog results in the model input. [Updated MCP trace](https://phoenix.np-training.dev/redirects/traces/e55d5491aa8a6f711a43f2c96bd37fc1)

The December 10 local rerun of Notebook 3 completed all seven code cells with the workshop model and fixture catalog. The Skill trace `ae120638e44d6bb88360d3b6d69e460d` confirms that both displayed cards came from the latest search, both had detail lookups, and the MCP results retained a single structured copy. The comparison traces were `6de63fe3729e2023edca1525718e453f` for Python and `54144c8cf3d17b4c0d439020f5904c5c` for MCP.

The live memory case first retrieved the Oatly preference and still searched for generic plant-based milk. The preference grader scored 0. After the instructions specified how to use the memory and the case requested a text reply, Phoenix recorded a new session with the query `Oatly plant-based milk`. Both the preference and correctness grades scored 1. The trace records distinct session IDs for the saved visit and the fresh chat. All six notebooks passed source validation, 16 course contracts, and 84 workshop and catalog tests. A local run verified all six evaluation cases with the pinned SDKs and simulated model and service responses. [Live memory experiment](https://phoenix.np-training.dev/datasets/RGF0YXNldDo1/compare?experimentId=RXhwZXJpbWVudDo4)

The complete-agent revision passed source validation for all six notebooks, 15 course contracts, and 84 workshop and catalog tests. A local run with the pinned SDKs and simulated model and service responses verified both memory conditions, the live-path TV tool sequence, the actual ADK schemas and MCP tool facts in the grader inputs, and all five Phoenix dry-run cases. The hosted Hub was unverified for this revision.

The December 8 one-agent revision passed source validation and multiline argument checks for all six notebooks, 14 course contracts, and 84 workshop and catalog tests. A local run used the checkout’s Orders service and demo records with simulated HTTP and model responses. Notebook 5 returned 12 shopping grades and four scope grades, with a correctness grade for each case. The hosted endpoint was unavailable from this session.

The December 7 cleanup passed source validation for all six notebooks, 13 course contracts, and 83 workshop and catalog tests. Local runs exercised the code cells in Notebooks 2–5 with the pinned ADK, MCP, and Phoenix libraries and simulated service responses. They verified the TV follow-up, the MCP and milk cards, and Phoenix’s three shopping cases and two scope cases. The hosted rehearsals below record earlier revisions.

The source verifier checks notebook format and Python syntax for 00–07. The
contract checks exercise the live call paths with test doubles and check
Notebook 1’s three request payloads, product-card state, and the memory evaluator.

    python3 build_notebooks.py --notebook 01_llm_calls.ipynb
    python3 verify_contracts.py
    python3 verify_notebooks.py

The notebook generator is the source of truth for the attendee files. Use the prepared Hub to take fresh readings. [Notebook 0 setup receipt](../notebooks/notebook0-verification.json) · [Notebook 1 trace rehearsal](CONTENT-REVIEW.md#live-hub-run-with-trace-metadata)


## Source and local checks

Use the Python 3.12 environment from [the workshop requirements](../../../workshop/requirements-dev.txt). Run the checked-in builders and validators from `presentations/pydata-global-2026/notebooks`.

    python build_notebooks.py --notebook 06_optional_agent_designs.ipynb
    python build_notebooks.py --notebook 07_optional_adk_callbacks.ipynb
    python verify_notebooks.py
    python verify_contracts.py

The optional lab uses the same settings as the core course. Its MCP Code Mode activity uses the teaching service's /mcp-code endpoint, or MCP_CODE_ENDPOINT if configured. The [earlier editions](../README.md) preserve the original standalone notebooks and recorded comparisons.

[Notebook 4 rehearsal and trace links](notebook-4.md)
