# MCP Workshop Deck: 16-Slide Responsive Revision

**Date:** 2026-08-11

## Objective

Improve the deck's teaching flow and make its diagrams readable in both the in-app browser and an external browser, including wide, short viewports.

## Story and slide count

The deck expands from 15 to 16 slides. A new horizontal transition slide sits between the Skill architecture and the detailed subagent explanation.

The transition makes the boundary choice explicit:

- A **Skill** focuses work inside the same agent, context, and reasoning loop.
- A **subagent** creates a separate agent boundary with its own prompt, tools, context, and loop.

The following slide then explains the concrete benefits and tradeoffs of that separate boundary.

## Visual revisions

### Tool-overload slide

Place the user question, agent, downward connector, and context meter in one connected visual region. The relationship must read top-to-bottom: the agent receives the request, then its active context contains the prompt, conversation, and all loaded tool schemas.

### MCP-server transition slide

Prevent the horizontal header rule from crossing a wrapped title. The slide header must size itself from the rendered title rather than depend on a fixed height. This must remain correct at wide, short viewport dimensions.

### Direct-tool context slide

Show context growth as cumulative rather than as three equal containers:

1. Starting context contains system instructions and the user request.
2. The next state contains both prior layers plus the `list_orders` result.
3. The final, largest state contains every prior layer plus the `get_order` result.

Use visible arrows between stages and progressively larger boxes so the audience can understand compounding context without reading every label.

### Subagent transition and benefit slides

Add a low-density, horizontal topic transition that carries the story from Skills to subagents. The next slide uses a large horizontal delegation arrow from `ecommerce_agent` to the Product specialist. The delegation label must remain horizontal and readable at all supported widths.

## Responsive behavior

- Desktop and wide-short layouts must keep titles clear of the divider rule.
- At stacked widths, diagrams may become vertical, but labels must not rotate into unreadable text.
- Navigation controls must not cover the teaching content or takeaway strip.
- Existing keyboard navigation, overview, reduced-motion behavior, and offline standalone delivery remain unchanged.

## Verification

- Update slide-count and content contract tests from 15 to 16.
- Add a browser viewport matching the reported external-browser shape (approximately 2048×835).
- Add browser assertions for title/rule separation, connected overload flow, cumulative context-stage growth, and readable delegation labels.
- Run the production build, deck tests, hosting tests, and browser verification.
- Refresh the tailnet-only rendered artifact and verify its HTTPS URL.

## Scope

Only the MCP workshop presentation, its tests, generated standalone artifact, rendered portal copy, and this design record are in scope. Notebook and MCP-service behavior do not change.
