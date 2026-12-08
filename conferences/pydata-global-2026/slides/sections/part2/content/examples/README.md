# Part 2 teaching sources

These examples support the slides; no model, catalog or MCP call was run while
creating the preview. The Product notebooks and runtime remain unchanged.

- `mcp_client.py`: an async function using the pinned MCP 2.3.0 client API.
  Pass the workshop's configured MCP endpoint. Both contexts close on exit.
- `product-research/SKILL.md`: a complete teaching package adapted from the
  existing Product procedures, with ADK metadata following `order-support`.
  It references direct MCP tools; it has no local script or Code Mode backing.
- `adk_product_agent.py`: the existing Order constructor/composition pattern
  adapted to those two Product tools. Pass the workshop model, MCP URL and
  this directory's `product-research` path. Keep the model/session setup and
  original user turns when preparing the eventual notebook comparison.
  After using the returned agent, the caller must `await mcp_tools.close()`.

The build syntax-checks Python and derives displayed excerpts from these files.
`../snippets.json` is generated. Runtime imports, Skill activation and a Product
run still need rehearsal in the notebook environment; syntax checks certify none
of those. The separate Product exercise/helper gaps and Code Mode solution are
recorded in the owned slide review notes.
