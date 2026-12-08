const titles = [
  "AI Agents & Google ADK",
  "Table of contents",
  "What is an LLM?",
  "The stateless constraint — why it drives everything",
  "What is a chatbot — and what it cannot do",
  "What is an agent — LLM + Tools + Loop",
  "Chatbot vs Agent — same request, completely different result",
  "What goes into a prompt?",
  "The system prompt — your agent’s job description",
  "The context window — the LLM’s only source of truth",
  "Why context size is an engineering concern",
  "What is a tool — and what does the LLM actually see?",
  "How tool calling actually works — the LLM tells, the framework acts",
  "The ReAct loop — Reason + Act + Observe",
  "A real ReAct trace — step by step",
  "What is a skill — specialized instructions, loaded on demand",
  "Why the skill pattern is worth adopting",
  "What is a sub-agent — a complete agent called as a tool",
  "Sub-agent code pattern — define + wire",
  "Skill vs Sub-Agent — when to use which",
  "Google Agent Development Kit — what it handles",
  "ADK: LlmAgent — the orchestrator",
  "ADK: Session — the agent’s memory across turns",
  "ADK: Runner — the entry point that wires everything",
  "ADK: Callbacks — hook into the loop at any point",
  "Callback example: round limit",
  "Callback example: action gate",
  "Callback example: short-circuit",
  "A complete ADK agent in ~20 lines",
  "Putting it all together",
  "What you now know",
  "Where to go next",
];

export const chapters = [
  {
    id: "foundations",
    number: "01",
    title: "Foundations",
    tone: "cyan",
    startSource: "IMG_0293",
    objective: "Understand the building blocks behind LLM agents.",
    concepts: [
      "What an LLM is",
      "Why models are stateless",
      "Chatbot limitations",
      "Agent = LLM + tools + loop",
      "Chatbot vs agent",
    ],
  },
  {
    id: "prompt-context-tools",
    number: "02",
    title: "Prompt & Context",
    tone: "lime",
    startSource: "IMG_0298",
    objective: "See how messages and conversation history shape each model request.",
    concepts: [
      "Prompt anatomy",
      "System instructions",
      "Context windows",
      "Context engineering",
    ],
  },
  {
    id: "tools",
    number: "03",
    title: "Tools & Tool Calling",
    tone: "amber",
    startSource: "IMG_0302",
    objective: "Understand how models request actions and frameworks execute them.",
    concepts: [
      "Registered functions",
      "Model-visible schemas",
      "Tool requests",
      "Framework execution",
      "Result injection",
    ],
  },
  {
    id: "agent-patterns",
    number: "04",
    title: "Agent Patterns",
    tone: "violet",
    startSource: "IMG_0304",
    objective: "Learn the patterns that turn tool use into reliable agent behavior.",
    concepts: [
      "The ReAct loop",
      "A live reasoning trace",
      "Skills loaded on demand",
      "Sub-agents used as tools",
      "Choosing the right pattern",
    ],
  },
  {
    id: "google-adk",
    number: "05",
    title: "Google ADK",
    tone: "coral",
    startSource: "IMG_0311",
    objective: "Connect agent concepts to ADK’s production runtime.",
    concepts: [
      "What ADK handles",
      "LlmAgent orchestration",
      "Session memory",
      "Runner lifecycle",
      "Callbacks and guardrails",
    ],
  },
  {
    id: "build-finish",
    number: "06",
    title: "Build & Finish",
    tone: "neutral",
    startSource: "IMG_0319",
    objective: "Assemble the pieces into a complete production agent.",
    concepts: [
      "A complete agent in ~20 lines",
      "Wiring the full loop",
      "Key takeaways",
      "Where to go next",
    ],
  },
];

const chapterByStartSource = new Map(chapters.map((chapter) => [chapter.startSource, chapter]));

export const bridgeSlides = [
  {
    afterSource: "IMG_0293",
    title: "One call at a time",
    source: "bridge-stateless",
    kind: "bridge",
    contentIndex: 32,
    label: "Bridge",
    tone: "cyan",
  },
  {
    afterSource: "IMG_0300",
    title: "Context grows with every turn",
    source: "bridge-context-growth",
    kind: "bridge",
    contentIndex: 33,
    label: "Bridge",
    tone: "amber",
  },
  {
    afterSource: "IMG_0302",
    title: "The model sees a tool description",
    source: "bridge-tool-schema",
    kind: "bridge",
    contentIndex: 34,
    label: "Bridge",
    tone: "lime",
  },
  {
    afterSource: "IMG_0307",
    title: "When research overwhelms the main conversation",
    source: "bridge-subagent-problem",
    kind: "bridge",
    contentIndex: 36,
    label: "Problem",
    tone: "violet",
  },
  {
    afterSource: "IMG_0308",
    title: "When a specialist earns its own loop",
    source: "bridge-subagent-comparison",
    kind: "bridge",
    contentIndex: 35,
    label: "Comparison",
    tone: "violet",
  },
];

const bridgeByAfterSource = new Map(bridgeSlides.map((bridge) => [bridge.afterSource, bridge]));

const suppliedSlides = titles.map((title, contentIndex) => {
  const source = `IMG_${String(contentIndex + 291).padStart(4, "0")}`;
  return {
    title,
    source,
    contentIndex,
    kind: contentIndex === 1 ? "contents" : "content",
    showChapterRail: contentIndex === 1,
  };
});

export const slideMeta = suppliedSlides.flatMap((slide) => {
  const chapter = chapterByStartSource.get(slide.source);
  const bridge = bridgeByAfterSource.get(slide.source);
  const entries = [];
  if (chapter) {
    entries.push({
      title: `${chapter.number} — ${chapter.title}`,
      source: `chapter-${chapter.id}`,
      kind: "divider",
      showChapterRail: true,
      chapter,
    });
  }
  entries.push(slide);
  if (bridge) entries.push(bridge);
  return entries;
});
