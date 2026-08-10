export const slides = [
  ["🛠️ You already built an agent", "Model + instructions + tools — you already know the foundation.", "The agent chooses; tools do the work.", ["model", "instructions", "tools"], "recap"],
  ["🧭 Where we are going today", "We will add one idea at a time to the agent you already built.", "MCP → Skill → subagents", ["MCP", "Skill", "subagents"], "roadmap"],
  ["🔌 MCP is a standard doorway to tools", "MCP tells clients what tools exist and how to call them.", "One connection can expose many remote capabilities.", ["list_orders", "get_order"], "mcp-doorway"],
  ["👀 See what the MCP server offers", "The Inspector shows each tool's name, description, and input shape.", "Instructor view — participants do not install this.", [], "inspector"],
  ["🤖 ADK connects the agent to MCP", "McpToolset makes remote MCP tools feel familiar to an ADK agent.", "Filter the connection to only the tools this agent needs.", ["McpToolset", "list_orders", "get_order"], "adk-bridge"],
  ["📘 A Skill is the agent's playbook", "Tools provide actions. A Skill provides the operating procedure.", "List first. Inspect details second. Never invent missing facts.", ["SKILL.md"], "skill-playbook"],
  ["✨ MCP + Skill = capability + procedure", "MCP supplies what the agent can call; the Skill explains how it should work.", "Connection plus procedure produces a grounded workflow.", ["can call", "how to work"], "capability-procedure"],
  ["🧑‍🤝‍🧑 A subagent is a specialist teammate", "A subagent has focused instructions, focused tools, and its own short loop.", "Use separation when the work deserves its own context.", ["focused", "isolated", "single turn"], "specialist"],
  ["🏪📦 One coordinator, two specialists", "The coordinator routes store and order questions, then combines the answers.", "The coordinator owns no direct tools.", ["store_information_specialist", "order_specialist"], "coordinator"],
  ["🚀 Now watch the pieces come together", "Connect with MCP. Guide with a Skill. Delegate with subagents.", "Next: the completed order demo — then your product-search take-home.", ["connect", "guide", "delegate"], "handoff"],
].map(([title, message, takeaway, chips, visual], index) => ({
  id: `slide-${String(index + 1).padStart(2, "0")}`,
  title,
  message,
  takeaway,
  chips,
  visual,
}));

export function getSlideIndexFromHash(hash) {
  const match = /^#(10|[1-9])$/.exec(hash ?? "");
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
      return Number.isInteger(action.index) && action.index >= 0 && action.index < slides.length
        ? { ...state, currentIndex: action.index }
        : state;
    case "OPEN_OVERVIEW":
      return { ...state, overviewOpen: true };
    case "CLOSE_OVERVIEW":
      return { ...state, overviewOpen: false };
    case "TOGGLE_OVERVIEW":
      return { ...state, overviewOpen: !state.overviewOpen };
    case "SELECT_OVERVIEW":
      return Number.isInteger(action.index) && action.index >= 0 && action.index < slides.length
        ? { currentIndex: action.index, overviewOpen: false }
        : state;
    default:
      return state;
  }
}
