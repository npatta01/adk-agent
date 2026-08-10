import {
  ArrowDown,
  ArrowRight,
  Bot,
  BookOpen,
  Box,
  Building2,
  CircleCheck,
  FileText,
  GitBranch,
  ListChecks,
  PackageSearch,
  Plug,
  Search,
  Server,
  Sparkles,
  Store,
  Wrench,
} from "lucide-react";

function Icon({ icon: Glyph }) {
  return <Glyph aria-hidden="true" strokeWidth={2.2} />;
}

function BreakableLabel({ value }) {
  return value.split("_").map((part, index, parts) => (
    <span key={`${part}-${index}`}>{part}{index < parts.length - 1 && <>_<wbr /></>}</span>
  ));
}

function NodeCard({ icon, kicker, title, detail, tone = "teal", className = "" }) {
  return (
    <article className={`node-card tone-${tone} ${className}`.trim()}>
      <span className="node-icon"><Icon icon={icon} /></span>
      <div>
        {kicker && <span className="node-kicker">{kicker}</span>}
        <strong><BreakableLabel value={title} /></strong>
        {detail && <small>{detail}</small>}
      </div>
    </article>
  );
}

function FlowArrow({ down = false }) {
  return <span className={`flow-arrow${down ? " flow-arrow--down" : ""}`} aria-hidden="true"><Icon icon={down ? ArrowDown : ArrowRight} /></span>;
}

const visualRenderers = {
  "recap": () => (
    <div className="scene-card recap-scene">
      <img src="/images/animal-tools.png" alt="An ADK engineer gives an order agent new tool cards while the animal customers watch." />
      <div className="floating-equation" aria-label="Model plus instructions plus tools creates an agent">
        <span>model</span><b>+</b><span>instructions</span><b>+</b><span>tools</span>
      </div>
    </div>
  ),
  "roadmap": () => (
    <div className="roadmap" aria-label="Today's path from MCP to Skill to subagents">
      <NodeCard icon={Plug} kicker="Step 1" title="MCP" detail="Connect capabilities" tone="teal" />
      <FlowArrow />
      <NodeCard icon={BookOpen} kicker="Step 2" title="Skill" detail="Guide the work" tone="mustard" />
      <FlowArrow />
      <NodeCard icon={GitBranch} kicker="Step 3" title="Subagents" detail="Delegate clearly" tone="coral" />
    </div>
  ),
  "mcp-doorway": () => (
    <div className="doorway-flow" aria-label="Agent connects through MCP to remote order tools">
      <NodeCard icon={Bot} kicker="Client" title="Agent" detail="Needs order help" tone="cream" />
      <FlowArrow />
      <div className="mcp-door">
        <Icon icon={Plug} />
        <strong>MCP</strong>
        <small>standard connection</small>
      </div>
      <FlowArrow />
      <div className="tool-stack">
        <NodeCard icon={ListChecks} kicker="Remote tool" title="list_orders" tone="teal" />
        <NodeCard icon={PackageSearch} kicker="Remote tool" title="get_order" tone="teal" />
      </div>
    </div>
  ),
  "inspector": () => (
    <figure className="inspector-frame">
      <div className="browser-chrome" aria-hidden="true"><i /><i /><i /><span>MCP Inspector</span></div>
      <img src="/images/mcp-inspector-orders.png" alt="MCP Inspector showing the live order tools and their descriptions." />
      <figcaption><Search aria-hidden="true" /> Instructor view: inspect names, descriptions, and inputs.</figcaption>
      <div className="inspector-callouts" aria-label="Inspector reveals tool name, description, and input shape">
        <span>tool name</span><span>description</span><span>input shape</span>
      </div>
    </figure>
  ),
  "adk-bridge": () => (
    <div className="bridge-flow" aria-label="ADK agent connects through a filtered McpToolset to remote order tools">
      <NodeCard icon={Bot} kicker="Google ADK" title="Order agent" tone="cream" />
      <FlowArrow />
      <NodeCard icon={Plug} kicker="Adapter" title="McpToolset" detail="Only approved tools" tone="mustard" className="bridge-card" />
      <FlowArrow />
      <div className="server-card">
        <span><Icon icon={Server} /></span>
        <strong>Remote MCP server</strong>
        <div className="tool-pills"><b>list_orders</b><b>get_order</b></div>
      </div>
    </div>
  ),
  "skill-playbook": () => (
    <div className="playbook-grid" aria-label="Tools provide actions while a Skill provides the operating procedure">
      <section className="playbook-side actions-side">
        <span className="side-icon"><Icon icon={Wrench} /></span>
        <p>Tools provide</p>
        <strong>Actions</strong>
        <div className="tool-pills"><b>list_orders</b><b>get_order</b></div>
      </section>
      <span className="gentle-plus" aria-hidden="true">+</span>
      <section className="playbook-side procedure-side">
        <span className="side-icon"><Icon icon={FileText} /></span>
        <p>SKILL.md provides</p>
        <strong>Procedure</strong>
        <ol><li>List first</li><li>Inspect details</li><li>Stay grounded</li></ol>
      </section>
    </div>
  ),
  "capability-procedure": () => (
    <div className="equation-flow" aria-label="MCP capability plus Skill procedure creates a grounded workflow">
      <NodeCard icon={Plug} kicker="MCP" title="Can call" detail="Remote capabilities" tone="teal" />
      <span className="gentle-plus" aria-hidden="true">+</span>
      <NodeCard icon={BookOpen} kicker="Skill" title="How to work" detail="Reusable procedure" tone="mustard" />
      <span className="gentle-plus" aria-hidden="true">=</span>
      <div className="grounded-result">
        <span><Icon icon={CircleCheck} /></span>
        <strong>Grounded workflow</strong>
        <small>list → inspect → answer</small>
      </div>
    </div>
  ),
  "specialist": () => (
    <div className="specialist-flow" aria-label="A main agent delegates a focused task to an isolated specialist loop">
      <NodeCard icon={Bot} kicker="Main conversation" title="Coordinator" detail="Routes a bounded job" tone="cream" />
      <FlowArrow />
      <section className="specialist-loop">
        <span className="loop-label">own short loop</span>
        <NodeCard icon={Building2} kicker="Subagent" title="Order specialist" detail="Focused instructions + focused tools" tone="coral" />
        <div className="loop-steps"><span>reason</span><ArrowRight aria-hidden="true" /><span>act</span><ArrowRight aria-hidden="true" /><span>return</span></div>
      </section>
    </div>
  ),
  "coordinator": () => (
    <div className="coordinator-map" aria-label="Support coordinator routes to store information and order specialists">
      <NodeCard icon={GitBranch} kicker="No direct tools" title="support_coordinator" detail="Routes and combines" tone="cream" className="coordinator-root" />
      <div className="branch-line" aria-hidden="true" />
      <div className="specialist-branches">
        <section className="branch-card branch-store">
          <NodeCard icon={Store} kicker="Subagent" title="store_information_specialist" tone="mustard" />
          <FlowArrow />
          <span className="branch-tool">get_store_hours</span>
        </section>
        <section className="branch-card branch-order">
          <NodeCard icon={Box} kicker="Subagent" title="order_specialist" tone="coral" />
          <FlowArrow />
          <span className="branch-tool">Skill → MCP order tools</span>
        </section>
      </div>
    </div>
  ),
  "handoff": () => (
    <div className="scene-card handoff-scene">
      <img src="/images/animal-success.png" alt="The upgraded order agent returns the correct parcels to the celebrating animal customers." />
      <div className="handoff-badges" aria-label="Connect, guide, and delegate">
        <span><Plug aria-hidden="true" />connect</span>
        <span><BookOpen aria-hidden="true" />guide</span>
        <span><Sparkles aria-hidden="true" />delegate</span>
      </div>
    </div>
  ),
};

export function SlideVisual({ visual }) {
  const render = visualRenderers[visual];
  if (!render) return null;
  return <div className={`slide-visual slide-visual--${visual}`} data-slide-visual={visual}>{render()}</div>;
}
