export const slides = [
  ["Recap", "Agent = LLM + prompt + tools", "The LLM reasons, the prompt defines the job, and tools connect the agent to the world.", "Next: a real ADK agent", "agent-parts"],
  ["From last week", "A simple ADK order agent", "The agent declaration is small; the tool wrappers carry the service details.", "Next: why it stops scaling", "simple-adk"],
  ["Why change?", "Our first agent does not scale", "We need reusable capabilities—and a way to keep each agent focused.", "Next: publish once", "scaling-problems"],
  ["MCP", "Publish the capability once", "MCP publishes one reusable contract that many clients can call.", "Next: connect ADK", "mcp-reuse"],
  ["ADK + MCP", "ADK connects to the MCP server", "McpToolset adapts remote tools into the agent's familiar tool interface.", "Next: focus the tools", "adk-mcp"],
  ["Focus", "Keep the agent focused", "The server may offer many tools; each agent should receive only the relevant subset.", "Next: MCP Code", "tool-focus"],
  ["MCP Code", "One execution tool, a small program", "The agent composes prepared calls inside one bounded sandbox program.", "Next: Skills", "mcp-code"],
  ["Skills", "What is a Skill?", "A Skill packages how to do the job; tools still perform the actions.", "Next: same-agent focus", "skill-definition"],
  ["Skill path", "Focus the same agent", "Use a Skill when the same agent needs a reusable procedure and supporting context.", "Next: compare boundaries", "skill-path"],
  ["Choose a boundary", "Two ways to focus", "Choose same-agent guidance or a separate-agent boundary.", "Next: subagents", "focus-choices"],
  ["Subagents", "What is a subagent?", "A subagent is another agent—not another tool.", "Next: delegation", "subagent-definition"],
  ["Delegation", "One coordinator, two specialists", "The coordinator owns the conversation; specialists own focused jobs.", "Next: your design", "coordinator-delegation"],
  ["Your turn", "How would you build our agent?", "Connect capabilities, focus the context, and choose the right boundary.", "Next: live order demo", "invitation"],
].map(([section, title, takeaway, next, visual], index) => ({
  id: `slide-${String(index + 1).padStart(2, "0")}`,
  section,
  title,
  takeaway,
  next,
  visual,
}));

export function getSlideIndexFromHash(hash) {
  const match = /^#([1-9]|1[0-3])$/.exec(hash ?? "");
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
