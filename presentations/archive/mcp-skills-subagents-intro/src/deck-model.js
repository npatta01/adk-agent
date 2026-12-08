export const slides = [
  ["Recap", "What lives inside an agent?", "An agent combines an LLM, prompt, tools, loop, session, and hooks inside one runtime boundary.", "Next: a real ADK agent", "agent-parts"],
  ["From last week", "A simple ADK order agent", "The declaration is small; the wrappers carry the service details.", "Next: duplicated wrappers", "simple-adk"],
  ["The design problem", "Our first design has two scaling problems", "We duplicate service plumbing, and we can overload an agent with irrelevant tool schemas.", "Next: duplicated wrappers", "two-problems"],
  ["Problem 1", "Every client rebuilds the wrapper", "Another agent should not require another copy of the service wrapper.", "Next: too many tools", "duplicate-wrappers"],
  ["Problem 2", "The agent sees too many tools", "Irrelevant tool schemas consume context and make selection harder.", "Next: publish once", "tool-overload"],
  ["MCP", "Publish capabilities once; connect from any agent", "An MCP server gives tools a shared contract: agents can discover what exists, understand each input schema, and call the capability without rebuilding its service wrapper.", "Next: move the capability", "mcp-section"],
  ["MCP server", "Move the shared capability to the server", "The MCP server publishes one reusable capability for many clients.", "Next: connect ADK", "mcp-transition"],
  ["ADK + MCP", "Connect, then select the relevant tools", "Connect to the server, then expose only the tools this agent needs.", "Next: follow direct-call context", "adk-filter"],
  ["Direct tool calls", "Every result returns through agent context", "With direct calls, every intermediate result returns through the agent context.", "Next: keep intermediate work bounded", "direct-call-context"],
  ["MCP Code", "Compose order work through one execution tool", "One bounded program can compose several prepared order operations.", "Next: Skills", "mcp-code-orders"],
  ["Skills", "What is a Skill?", "A Skill packages reusable guidance for the same agent.", "Next: multiple Skills", "skill-definition"],
  ["Why Skills", "Load the full procedure only when it is needed", "Lightweight discovery saves context; Markdown procedures are reusable and easy to maintain.", "Next: watch one Skill activate", "skill-benefits"],
  ["Skill architecture", "An order question activates only the Order Skill", "Product and Store procedures stay out of context when the user never asks for them.", "Next: choose a boundary", "ecommerce-skills"],
  ["Subagents", "When one agent boundary is no longer enough", "Skills focus the current agent. A subagent creates a separate prompt, tools, context, and loop for a bounded job.", "Next: why subagents", "skill-subagent-transition"],
  ["Why subagents", "Give a domain its own working context", "A subagent adds a focused prompt, tools, context, and loop—at the cost of another model boundary.", "Next: define the parent", "subagent-benefits"],
  ["Subagent architecture", "One ecommerce parent, multiple specialists", "The parent delegates bounded jobs and combines grounded specialist results.", "Next: choose a boundary", "ecommerce-subagents"],
  ["Your turn", "How would you build the ecommerce agent?", "Choose the boundary that keeps the work understandable and focused.", "Next: live order demo", "architecture-choice"],
].map(([section, title, takeaway, next, visual], index) => ({
  id: `slide-${String(index + 1).padStart(2, "0")}`,
  section,
  title,
  takeaway,
  next,
  visual,
}));

export function getSlideIndexFromHash(hash) {
  const match = /^#([1-9]|1[0-7])$/.exec(hash ?? "");
  return match ? Number(match[1]) - 1 : 0;
}

export function getSlideHash(index) {
  return `#${Math.min(Math.max(index, 0), slides.length - 1) + 1}`;
}

export function getCanonicalSlideHash(hash) {
  return getSlideHash(getSlideIndexFromHash(hash));
}

export function createDeckState(initialHash) {
  return { currentIndex: getSlideIndexFromHash(initialHash), overviewOpen: false };
}

export function reduceDeckState(state, action) {
  switch (action.type) {
    case "NEXT":
      return { ...state, currentIndex: Math.min(state.currentIndex + 1, slides.length - 1) };
    case "PREVIOUS":
      return { ...state, currentIndex: Math.max(state.currentIndex - 1, 0) };
    case "HOME":
      return { ...state, currentIndex: 0 };
    case "END":
      return { ...state, currentIndex: slides.length - 1 };
    case "SET_INDEX":
      return Number.isInteger(action.index) && action.index >= 0 && action.index < slides.length ? { ...state, currentIndex: action.index } : state;
    case "OPEN_OVERVIEW":
      return { ...state, overviewOpen: true };
    case "CLOSE_OVERVIEW":
      return { ...state, overviewOpen: false };
    case "TOGGLE_OVERVIEW":
      return { ...state, overviewOpen: !state.overviewOpen };
    case "SELECT_OVERVIEW":
      return Number.isInteger(action.index) && action.index >= 0 && action.index < slides.length ? { currentIndex: action.index, overviewOpen: false } : state;
    default:
      return state;
  }
}
