# Optimization and Architecture Trace Walkthrough Design

## Goal

Make Notebooks 03 and 04 explain their Phoenix traces as clearly as Notebooks 01 and 02, using the supplied screenshots as durable teaching evidence.

## Notebook 03

- Keep one identical Order request across Local tools, Direct MCP, MCP Code, and MCP + Skill.
- Add the two Local-tool screenshots immediately after the local run: one for the complete three-model-call flow and one for the compact two-tool definitions.
- Add the Direct MCP schema screenshot after its run. Explain that the workflow and answer are the same, while richer remote schemas enlarge the prompt context and token counts.
- Diagnose the observed MCP Code retry from the actual trace. Add only the smallest instruction needed to produce one `execute` call that lists orders, selects a returned ID, gets details, and returns the final JSON-serializable result.
- Keep the existing MCP Code fallback image unless a replacement was supplied.
- Add both Skill screenshots: first the generic Skill bootstrap tools, then the exact Order tools added after the Skill is loaded. Explain that discovery/loading adds initial model turns and tokens before the domain workflow begins.
- Keep the comparison table grounded in live run metrics.

## Notebook 04

- Put the mixed customer request in a standalone Scenario cell with a short explanation. Keep architecture instructions in their own cell.
- Preserve the existing readable three-cell Skills construction.
- Split subagent construction into three focused cells: Order specialist, Store specialist, then parent coordinator.
- Embed all ten supplied subagent screenshots in trace order.
- Explain that the parent receives both subagents as callable tools, emits two tool calls in one model response, and ADK can execute those independent specialist calls concurrently.
- Show that each specialist has its own instruction, tools, context, and model loop, then returns a bounded result to the parent for one final response.

## Implementation and Verification

- Edit the canonical generator rather than hand-editing notebook JSON.
- Add structural tests for attachment counts, teaching copy, cell separation, and the MCP Code instruction.
- Regenerate and execute Notebooks 03 and 04 with Python 3.12 and the project `.env`.
- Require zero error outputs, non-null execution counts, exact Phoenix trace links, passing tests, HTTP 200 private previews, and tailnet-only serving.
