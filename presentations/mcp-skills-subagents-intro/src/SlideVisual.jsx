import { BookOpen, Bot, Boxes, Braces, CheckCircle2, FileText, Filter, FolderOpen, MessageSquare, Network, PackageCheck, Server, Store, Wrench } from "lucide-react";
import { AgentCard, CodeSample, FlowArrow, TeachingPanel, ToolPill } from "./diagram-primitives.jsx";

const adkCode = [
  "order_agent = Agent(",
  "    model=MODEL,",
  "    name=\"order_agent\",",
  "    instruction=\"Help customers check orders.\",",
  "    tools=[list_orders, get_order],",
  ")",
].join("\n");

const mcpCode = [
  "results = await call_tool(",
  "    \"search_walmart_products\",",
  "    {\"query\": \"tablet\"},",
  ")",
  "product_id = results[\"products\"][0][\"product_id\"]",
  "return await call_tool(",
  "    \"get_walmart_product\",",
  "    {\"product_id\": product_id},",
  ")",
].join("\n");

function AgentParts() {
  return <div className="board board-agent-parts" aria-label="An agent combines an LLM, a prompt, and tools">
    <TeachingPanel title="LLM" meta="reasons" tone="product"><Bot /><p>Understands the request and decides what to do.</p></TeachingPanel>
    <span className="board-operator">+</span>
    <TeachingPanel title="Prompt" meta="defines the job" tone="skill"><MessageSquare /><p>Sets the role, rules, and expected behavior.</p></TeachingPanel>
    <span className="board-operator">+</span>
    <TeachingPanel title="Tools" meta="connect to the world" tone="order"><Wrench /><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></TeachingPanel>
    <span className="board-operator">=</span>
    <AgentCard title="Order agent" detail="reasons + follows instructions + acts" tone="product" large />
  </div>;
}

function SimpleAdk() {
  return <div className="board board-simple-adk">
    <TeachingPanel title="The complete agent declaration" meta="the setup stays outside this slide" tone="product" className="code-panel"><CodeSample>{adkCode}</CodeSample></TeachingPanel>
    <div className="execution-strip" aria-label="Question flows through the order agent and get_order tool to a grounded status">
      <span className="question-card">“Where is <code>WM-DEMO-1004</code>?”</span><FlowArrow />
      <AgentCard title="order_agent" detail="chooses the right action" tone="product" /><FlowArrow />
      <ToolPill domain="order">get_order</ToolPill><FlowArrow />
      <span className="answer-card"><PackageCheck />Grounded order status</span>
    </div>
  </div>;
}

function ScalingProblems() {
  return <div className="board board-scaling">
    <TeachingPanel title="Problem 1 · duplicate wrappers" meta="every client owns service plumbing" tone="subagent">
      <div className="duplicate-clients">
        <AgentCard title="Order agent" detail="client A" tone="product"><code className="wrapper-file">tools_order.py</code></AgentCard>
        <AgentCard title="Support agent" detail="client B" tone="store"><code className="wrapper-file">tools_order.py</code></AgentCard>
      </div>
      <div className="shared-service"><FlowArrow label="HTTP + validation + timeouts" /><span><Server />Hosted Orders API</span></div>
      <p className="panel-conclusion">A third agent means a third wrapper to maintain.</p>
    </TeachingPanel>
    <TeachingPanel title="Problem 2 · too much tool context" meta="the user asks one order question" tone="other">
      <div className="overwhelmed-agent"><MessageSquare /><span>“Where is my order?”</span><FlowArrow /><AgentCard title="Agent" detail="must inspect every loaded schema" tone="other" /></div>
      <div className="tool-cloud">
        <ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill>
        <ToolPill domain="product" muted>search_products</ToolPill><ToolPill domain="product" muted>get_product</ToolPill>
        <ToolPill domain="store" muted>get_store_hours</ToolPill><ToolPill domain="other" muted>animal_fact</ToolPill>
        <span className="more-tools">+ 92 more</span>
      </div>
      <p className="panel-conclusion">Irrelevant schemas consume context and complicate selection.</p>
    </TeachingPanel>
  </div>;
}

function McpReuse() {
  return <div className="board board-mcp-reuse">
    <div className="client-stack"><AgentCard title="Order agent" detail="ADK" tone="product" /><AgentCard title="Support agent" detail="ADK" tone="store" /><AgentCard title="Product agent" detail="another client" tone="other" /></div>
    <FlowArrow label="discover + call" />
    <TeachingPanel title="One MCP contract" meta="publish once" tone="order" className="contract-panel"><Network /><div className="contract-rows"><span>name</span><span>description</span><span>input schema</span><span>call</span></div></TeachingPanel>
    <FlowArrow label="service logic lives here" />
    <TeachingPanel title="Hosted service" meta="one implementation" tone="neutral"><Server /><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></TeachingPanel>
  </div>;
}

function AdkMcp() {
  const connection = ["url=\"…/mcp\"", "tool_filter=[", "  \"list_orders\",", "  \"get_order\",", "]"].join("\n");
  return <div className="board board-adk-mcp" aria-label="ADK order agent connects through McpToolset to the MCP server">
    <AgentCard title="ADK order agent" detail="familiar agent interface" tone="product" large /><FlowArrow />
    <TeachingPanel title="McpToolset" meta="thin adapter" tone="skill"><CodeSample>{connection}</CodeSample></TeachingPanel><FlowArrow />
    <TeachingPanel title="MCP server" meta="remote capability" tone="order"><Server /><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></TeachingPanel>
  </div>;
}

function ToolFocus() {
  return <div className="board board-tool-focus">
    <TeachingPanel title="MCP server catalog" meta="five direct tools" tone="neutral" className="catalog-panel"><div className="catalog-grid">
      <ToolPill domain="product">search_walmart_products</ToolPill><ToolPill domain="product">get_walmart_product</ToolPill>
      <ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill><ToolPill domain="other">get_random_animal_fact</ToolPill>
    </div></TeachingPanel>
    <div className="filter-stage"><Filter /><strong>tool_filter</strong><span>which tools enter this agent</span></div>
    <AgentCard title="Order agent" detail="small, relevant working set" tone="order" large><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></AgentCard>
  </div>;
}

function McpCode() {
  return <div className="board board-mcp-code">
    <TeachingPanel title="The agent writes one bounded program" meta="large enough to inspect live" tone="product" className="code-panel mcp-code-panel"><CodeSample className="mcp-code-sample">{mcpCode}</CodeSample></TeachingPanel>
    <div className="mcp-code-path"><AgentCard title="Product agent" detail="sees one MCP tool" tone="product" /><FlowArrow /><ToolPill domain="other">execute(code)</ToolPill><FlowArrow />
      <TeachingPanel title="Bounded sandbox" meta="prepared calls only" tone="skill"><Braces /><div className="tool-row"><ToolPill domain="product">search</ToolPill><ToolPill domain="product">details</ToolPill></div><small>No arbitrary network, filesystem, environment, or subprocess.</small></TeachingPanel>
    </div>
  </div>;
}

function SkillDefinition() {
  return <div className="board board-skill-definition">
    <TeachingPanel title="order-support/" meta="a reusable package of guidance" tone="skill" className="skill-folder"><FolderOpen /><div className="folder-layers">
      <span><FileText /><strong>SKILL.md</strong><small>instructions: how to do the job</small></span>
      <span><BookOpen /><strong>references/</strong><small>optional supporting context</small></span>
      <span><Boxes /><strong>resources/</strong><small>optional reusable material</small></span>
    </div></TeachingPanel>
    <FlowArrow label="guides the same agent" />
    <AgentCard title="Order agent" detail="tools still perform the actions" tone="product" large><ol className="workflow-list"><li>List matching orders</li><li>Inspect one order</li><li>Answer from returned fields</li></ol><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></AgentCard>
  </div>;
}

function SkillPath() {
  return <div className="board board-skill-path">
    <div className="boundary-banner boundary-same">SAME AGENT BOUNDARY</div>
    <AgentCard title="Order agent" detail="broad instructions" tone="product" large><span className="context-meter is-wide">large working context</span></AgentCard>
    <FlowArrow label="loads order-support Skill" />
    <AgentCard title="Order agent" detail="same identity, focused procedure" tone="product" large><div className="loaded-skill"><BookOpen />order-support Skill</div><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></AgentCard>
  </div>;
}

function FocusChoices() {
  return <div className="board board-focus-choices">
    <TeachingPanel title="Skill path" meta="same agent" tone="skill" className="choice-lane"><div className="boundary-banner boundary-same">SAME AGENT</div><AgentCard title="Order agent" detail="loads instructions + resources" tone="product" /><FlowArrow /><div className="tool-row"><ToolPill domain="order">focused MCP tools</ToolPill></div><p>Organizes work inside the current agent.</p></TeachingPanel>
    <TeachingPanel title="Subagent path" meta="separate agent" tone="subagent" className="choice-lane"><div className="boundary-banner boundary-separate">SEPARATE AGENT</div><div className="mini-delegation"><AgentCard title="Coordinator" tone="product" /><FlowArrow label="bounded job" /><AgentCard title="Specialist" detail="own prompt + tools + context" tone="subagent" /></div><p>Isolates the work in another agent.</p></TeachingPanel>
  </div>;
}

function SubagentDefinition() {
  return <div className="board board-subagent-definition">
    <AgentCard title="Coordinator" detail="owns the user conversation" tone="product" large><MessageSquare /><span>“Check my order and tell me what to do next.”</span></AgentCard>
    <FlowArrow label="delegates one bounded order job" />
    <TeachingPanel title="Order specialist" meta="another agent" tone="subagent" className="specialist-panel"><Bot /><div className="specialist-regions"><span><strong>focused prompt</strong>order support only</span><span><strong>focused tools</strong>list + get order</span><span><strong>own context</strong>reason → act → return</span></div></TeachingPanel>
    <FlowArrow label="returns a result" /><span className="answer-card"><CheckCircle2 />Coordinator continues the conversation</span>
  </div>;
}

function CoordinatorDelegation() {
  return <div className="board board-coordinator">
    <span className="question-card mixed-request">“Is the downtown store open, and where is order WM-DEMO-1004?”</span><FlowArrow />
    <AgentCard title="Support coordinator" detail="routes, waits, combines" tone="product" large />
    <div className="delegation-branches">
      <TeachingPanel title="Store specialist" meta="smaller subagent" tone="store"><Store /><ToolPill domain="store">get_store_hours</ToolPill></TeachingPanel>
      <TeachingPanel title="Order specialist" meta="smaller subagent" tone="subagent"><PackageCheck /><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></TeachingPanel>
    </div><FlowArrow label="combines both returned results" /><span className="answer-card combined-answer"><CheckCircle2 />One clear answer to the customer</span>
  </div>;
}

function Invitation() {
  return <div className="board board-invitation">
    <TeachingPanel title="Path A · Skill" meta="same agent" tone="skill" className="invitation-path"><AgentCard title="Product agent" detail="load product-shopping Skill" tone="product" /><FlowArrow /><ToolPill domain="product">focused product MCP tools</ToolPill></TeachingPanel>
    <div className="invitation-question"><Network /><strong>How would you build our agent?</strong><span>Which capability? Which context? Which boundary?</span></div>
    <TeachingPanel title="Path B · subagent" meta="separate specialist" tone="subagent" className="invitation-path"><AgentCard title="Coordinator" tone="product" /><FlowArrow /><AgentCard title="Product specialist" detail="own prompt + tools + context" tone="subagent" /></TeachingPanel>
  </div>;
}

const visualRenderers = {
  "agent-parts": AgentParts,
  "simple-adk": SimpleAdk,
  "scaling-problems": ScalingProblems,
  "mcp-reuse": McpReuse,
  "adk-mcp": AdkMcp,
  "tool-focus": ToolFocus,
  "mcp-code": McpCode,
  "skill-definition": SkillDefinition,
  "skill-path": SkillPath,
  "focus-choices": FocusChoices,
  "subagent-definition": SubagentDefinition,
  "coordinator-delegation": CoordinatorDelegation,
  "invitation": Invitation,
};

export function SlideVisual({ visual }) {
  const Visual = visualRenderers[visual];
  return Visual ? <Visual /> : null;
}
