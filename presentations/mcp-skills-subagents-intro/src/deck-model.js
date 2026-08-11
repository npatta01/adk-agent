export const slides = [
  ["Recap", "Agent = LLM + prompt + tools", "The LLM reasons, the prompt defines the job, and tools connect the agent to the world.", "Next: a real ADK agent", "agent-parts"],
  ["From last week", "A simple ADK order agent", "The declaration is small; the wrappers carry the service details.", "Next: duplicated wrappers", "simple-adk"],
  ["Problem 1", "Every client rebuilds the wrapper", "Another agent should not require another copy of the service wrapper.", "Next: too many tools", "duplicate-wrappers"],
  ["Problem 2", "The agent sees too many tools", "Irrelevant tool schemas consume context and make selection harder.", "Next: publish once", "tool-overload"],
  ["MCP server", "Move the shared capability to the server", "The MCP server publishes one reusable capability for many clients.", "Next: connect ADK", "mcp-transition"],
  ["ADK + MCP", "Connect, then select the relevant tools", "Connect to the server, then expose only the tools this agent needs.", "Next: follow direct-call context", "adk-filter"],
  ["Direct tool calls", "Every result returns through agent context", "With direct calls, every intermediate result returns through the agent context.", "Next: keep intermediate work bounded", "direct-call-context"],
  ["MCP Code", "Compose order work through one execution tool", "One bounded program can compose several prepared order operations.", "Next: Skills", "mcp-code-orders"],
  ["Skills", "What is a Skill?", "A Skill packages reusable guidance for the same agent.", "Next: multiple Skills", "skill-definition"],
  ["Skill architecture", "One ecommerce agent, multiple Skills", "Load only the Skill—and focused tools—the current job needs.", "Next: specialist agents", "ecommerce-skills"],
  ["Subagent architecture", "One ecommerce agent, multiple subagents", "Use subagents when each domain deserves its own prompt, tools, context, and loop.", "Next: choose a boundary", "ecommerce-subagents"],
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
  const match = /^#([1-9]|1[0-2])$/.exec(hash ?? "");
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
