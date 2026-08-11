import { ArrowDown, BookOpen, Bot, Box, Braces, CheckCircle2, FileText, Filter, FolderOpen, Gauge, MessageSquare, Network, PackageCheck, Server, Store, Wrench } from "lucide-react";
import { AgentCard, FlowArrow, TeachingPanel, ToolPill } from "./diagram-primitives.jsx";
import { PythonCode } from "./python-code.jsx";

const t = (kind, value) => ({ kind, value });

const adkLines = [
  [t("name", "order_agent"), t("operator", " = "), t("call", "Agent"), t("punctuation", "(")],
  [t("plain", "    "), t("name", "model"), t("operator", "="), t("name", "MODEL"), t("punctuation", ",")],
  [t("plain", "    "), t("name", "name"), t("operator", "="), t("string", '"order_agent"'), t("punctuation", ",")],
  [t("plain", "    "), t("name", "instruction"), t("operator", "="), t("string", '"Help customers check orders."'), t("punctuation", ",")],
  [t("plain", "    "), t("name", "tools"), t("operator", "="), t("punctuation", "["), t("call", "list_orders"), t("punctuation", ", "), t("call", "get_order"), t("punctuation", "],")],
  [t("punctuation", ")")],
];

const orderCodeLines = [
  [t("name", "orders"), t("operator", " = "), t("keyword", "await"), t("plain", " "), t("call", "call_tool"), t("punctuation", "(")],
  [t("plain", "    "), t("string", '"list_orders"'), t("punctuation", ",")],
  [t("plain", "    "), t("punctuation", "{"), t("string", '"start_date"'), t("punctuation", ": "), t("string", '"2026-07-01"'), t("punctuation", ", "), t("string", '"end_date"'), t("punctuation", ": "), t("string", '"2026-07-31"'), t("punctuation", "},")],
  [t("punctuation", ")")],
  [t("name", "order_id"), t("operator", " = "), t("name", "orders"), t("punctuation", "[0]["), t("string", '"order_id"'), t("punctuation", "]")],
  [t("keyword", "return"), t("plain", " "), t("keyword", "await"), t("plain", " "), t("call", "call_tool"), t("punctuation", "("), t("string", '"get_order"'), t("punctuation", ", "), t("punctuation", "{"), t("string", '"order_id"'), t("punctuation", ": "), t("name", "order_id"), t("punctuation", "})")],
];

function CompactAgent({ title, detail, tone = "product", children }) {
  return <AgentCard title={title} detail={detail} tone={tone} compact>{children}</AgentCard>;
}

function SkillBadge({ title, tone, detail }) {
  return <article className={`skill-badge badge-${tone}`}><BookOpen /><strong>{title}</strong><small>{detail}</small></article>;
}

function Specialist({ title, tone, tool }) {
  return <article className={`specialist-node specialist-${tone}`}><Bot /><strong>{title}</strong><div><span>prompt</span><span>context</span><span>loop</span></div><ToolPill domain={tone}>{tool}</ToolPill></article>;
}

function AgentParts() {
  return <div className="compact-board recap-ribbon agent-parts-box" aria-label="An agent combines an LLM, a prompt, and tools">
    <span className="concept-node"><Bot /><strong>LLM</strong><small>reasons</small></span><b>+</b>
    <span className="concept-node"><MessageSquare /><strong>Prompt</strong><small>defines the job</small></span><b>+</b>
    <span className="concept-node"><Wrench /><strong>Tools</strong><small>connect to the world</small></span><b>→</b>
    <div className="agent-shell"><CompactAgent title="Agent" detail="reason · follow instructions · act" /></div>
  </div>;
}

function SimpleAdk() {
  return <div className="compact-board simple-adk-board">
    <section className="neutral-code-panel code-panel"><header><strong>Minimal ADK agent</strong><span>Python</span></header><PythonCode lines={adkLines} /></section>
    <div className="compact-flow"><span className="question-chip">“Where is WM-DEMO-1004?”</span><FlowArrow /><CompactAgent title="order_agent" detail="chooses one tool" /><FlowArrow /><ToolPill domain="order">get_order</ToolPill><FlowArrow /><span className="answer-chip"><PackageCheck />Grounded status</span></div>
  </div>;
}

function DuplicateWrappers() {
  const clients = [["Order agent", "product"], ["Support agent", "store"], ["Returns agent", "other"]];
  return <div className="compact-board duplicate-board">
    <div className="duplicate-lanes">{clients.map(([name, tone]) => <div className="wrapper-lane" key={name}><CompactAgent title={name} tone={tone} /><FlowArrow /><article className="wrapper-node"><FileText /><strong>tools_order.py</strong><small>HTTP · validation · timeouts · error translation</small></article></div>)}</div>
    <div className="merge-line" aria-hidden="true" />
    <article className="service-node"><Server /><strong>Hosted Orders API</strong><small>one business service</small></article>
    <p className="diagram-callout">Same plumbing, copied into every client.</p>
  </div>;
}

function ToolOverload() {
  return <div className="compact-board overload-board">
    <div className="question-to-agent"><span className="question-chip">“Where is my order?”</span><FlowArrow /><CompactAgent title="Agent" detail="reads every loaded schema" tone="other" /></div>
    <article className="context-meter"><header><span>Prompt + conversation</span><strong>100 tool schemas</strong></header><div><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /></div><small>Most of this context is irrelevant to the question.</small></article>
    <section className="company-tool-catalog">
      <header><strong>Company tool catalog</strong><span>one connection, many published domains</span></header>
      <div className="company-tool-groups">
        <article className="catalog-group catalog-group-order"><header><PackageCheck /><strong>Orders:</strong></header><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div><small>The only tools this question actually needs.</small></article>
        <article className="catalog-group catalog-group-product"><header><Box /><strong>Product Search:</strong></header><div className="tool-row"><ToolPill domain="product" muted>search_products</ToolPill><ToolPill domain="product" muted>get_product</ToolPill></div><small>Useful elsewhere, irrelevant for this order lookup.</small></article>
        <article className="catalog-group catalog-group-store"><header><Store /><strong>Store:</strong></header><div className="tool-row"><ToolPill domain="store" muted>get_store_hours</ToolPill><ToolPill domain="store" muted>find_store</ToolPill></div><small>Still part of the catalog the agent has to scan.</small></article>
        <article className="catalog-group catalog-group-recipe"><header><FileText /><strong>Recipe:</strong></header><div className="tool-row"><ToolPill domain="other" muted>search_recipes</ToolPill><ToolPill domain="other" muted>get_recipe</ToolPill></div><small>Another group competing for attention in the same context.</small></article>
      </div>
      <footer><strong>+ 92 more</strong><span>Most of these schemas are noise for an order-status question.</span></footer>
    </section>
  </div>;
}

function McpTransition() {
  return <div className="compact-board transition-board">
    <section className="transition-lane before-lane"><header><strong>Before</strong><span>client-owned wrappers</span></header><div><CompactAgent title="Order agent" /><CompactAgent title="Support agent" tone="store" /></div><div className="mini-wrapper-row"><code>tools_order.py</code><code>tools_order.py</code></div></section>
    <span className="transition-arrow"><ArrowDown /><strong>move shared capability to the server</strong></span>
    <section className="transition-lane after-lane"><header><strong>After</strong><span>publish once</span></header><div className="many-clients"><CompactAgent title="Order" /><CompactAgent title="Support" tone="store" /><CompactAgent title="Returns" tone="other" /></div><FlowArrow /><article className="mcp-server-node"><Network /><strong>MCP server</strong><small>owns implementation + publishes name, description, input schema, call</small><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></article><FlowArrow /><article className="service-node"><Server /><strong>Orders API</strong></article></section>
  </div>;
}

function AdkFilter() {
  return <div className="compact-board adk-filter-board">
    <CompactAgent title="ADK order agent" detail="needs order capabilities" />
    <FlowArrow label="connect" />
    <article className="toolset-node"><Network /><strong>McpToolset</strong><code>url="…/mcp"</code><span><Filter />tool_filter</span><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></article>
    <FlowArrow label="discover" />
    <TeachingPanel title="MCP server catalog" meta="six direct tools" compact><div className="catalog-grid"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill><ToolPill domain="product" muted>search_products</ToolPill><ToolPill domain="product" muted>get_product</ToolPill><ToolPill domain="store" muted>get_store_hours</ToolPill><ToolPill domain="other" muted>search_recipes</ToolPill></div></TeachingPanel>
    <p className="connection-note"><strong>Connection:</strong> remote capabilities <span>·</span> <strong>Filter:</strong> which tools enter this agent</p>
  </div>;
}

function DirectCallContext() {
  return <div className="compact-board context-growth-board">
    <div className="context-growth-strip"><span className="question-chip">“Where is WM-DEMO-1004?”</span><FlowArrow /><CompactAgent title="Order agent" detail="calls tools one step at a time" /></div>
    <div className="context-stage-grid">
      <article className="context-stage">
        <header><strong>Before tools</strong><small>starting context</small></header>
        <div className="context-stack">
          <span className="context-layer layer-system">Order-support instructions</span>
          <span className="context-layer layer-user">Customer asks for one order status</span>
        </div>
      </article>
      <article className="context-stage">
        <header><ToolPill domain="order">list_orders</ToolPill><small>tool result added</small></header>
        <div className="context-stack">
          <span className="context-layer layer-system">Order-support instructions</span>
          <span className="context-layer layer-user">Customer asks for one order status</span>
          <span className="context-layer layer-tool">Matching order summaries return to the agent</span>
        </div>
      </article>
      <article className="context-stage">
        <header><ToolPill domain="order">get_order</ToolPill><small>another result added</small></header>
        <div className="context-stack">
          <span className="context-layer layer-system">Order-support instructions</span>
          <span className="context-layer layer-user">Customer asks for one order status</span>
          <span className="context-layer layer-tool">Matching order summaries return to the agent</span>
          <span className="context-layer layer-tool">Detailed shipment fields return to the agent</span>
        </div>
      </article>
    </div>
    <p className="diagram-callout">Intermediate results enter agent context before the next direct tool call.</p>
  </div>;
}

function McpCodeOrders() {
  return <div className="compact-board code-orders-board">
    <p className="transition-note"><strong>One call?</strong> Use a direct tool. <strong>Several prepared operations?</strong> Compose them through MCP Code.</p>
    <section className="neutral-code-panel code-panel"><header><strong>One bounded order program</strong><span>Python</span></header><PythonCode lines={orderCodeLines} className="mcp-code-sample" /></section>
    <div className="code-execution"><CompactAgent title="Order agent" detail="sees one MCP tool" /><FlowArrow /><ToolPill domain="other">execute(code)</ToolPill><FlowArrow /><article className="sandbox-node"><Braces /><strong>Bounded sandbox</strong><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div><div className="execution-callouts"><div className="execution-note execution-note-contained"><strong>Intermediate payloads stay inside execution</strong><small>The `list_orders` output flows directly to `get_order` without re-entering the agent context.</small></div><div className="execution-note execution-note-return"><strong>One final result returns</strong><small>The bounded program hands back one grounded answer after the internal steps finish.</small></div></div><small>No arbitrary network, filesystem, environment, or subprocess.</small></article></div>
  </div>;
}

function SkillDefinition() {
  return <div className="compact-board skill-definition-board">
    <article className="skill-package"><FolderOpen /><strong>order-support Skill</strong><div><span><FileText />SKILL.md instructions</span><span><BookOpen />optional references/resources</span></div></article><FlowArrow label="guides the same agent" />
    <CompactAgent title="Order agent" detail="same prompt · context · loop"><ol className="mini-workflow"><li>list matching orders</li><li>inspect one order</li><li>answer from returned fields</li></ol><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></CompactAgent>
    <p className="connection-note">A Skill explains <strong>how to do the job</strong>; tools still perform the actions.</p>
  </div>;
}

function EcommerceSkills() {
  return <div className="compact-board ecommerce-skills-board">
    <section className="skill-catalog-panel"><header><strong>Available Skills</strong><span>discovery stays lightweight until one Skill is chosen</span></header><div className="skill-catalog-list"><article className="skill-state-card skill-state-loaded"><div className="skill-state-top"><BookOpen /><strong>order-support Skill</strong><span className="skill-state-pill is-loaded">Loaded for this order question</span></div><small>Order lookup procedure, expected fields, and the matching order tools.</small></article><article className="skill-state-card"><div className="skill-state-top"><BookOpen /><strong>product-shopping Skill</strong><span className="skill-state-pill is-idle">Not loaded</span></div><small>Search + detail workflow for product comparisons.</small></article><article className="skill-state-card"><div className="skill-state-top"><BookOpen /><strong>store-information Skill</strong><span className="skill-state-pill is-idle">Not loaded</span></div><small>Store hours, pickup, and location guidance.</small></article></div></section>
    <section className="skill-focus-panel"><header><strong>Selected agent context</strong><span>one prompt · one context · one loop</span></header><CompactAgent title="ecommerce_agent" detail="loads only the chosen procedure for this turn"><div className="tool-row"><ToolPill domain="order">list_orders</ToolPill><ToolPill domain="order">get_order</ToolPill></div></CompactAgent><div className="loaded-skill-copy"><strong>Loaded for this order question</strong><ol className="mini-workflow"><li>find the relevant order</li><li>inspect that order in detail</li><li>answer only from returned fields</li></ol></div></section>
    <p className="diagram-callout">Discovery only reads names and summaries. The selected Skill brings full instructions and focused tools into the active agent context.</p>
  </div>;
}

function EcommerceSubagents() {
  return <div className="compact-board ecommerce-subagents-board">
    <CompactAgent title="ecommerce_agent" detail="parent coordinator · owns the conversation" />
    <div className="delegation-line"><span>delegate bounded jobs</span></div>
    <div className="specialist-grid"><Specialist title="Order specialist" tone="order" tool="order tools" /><Specialist title="Product-search specialist" tone="product" tool="product tools" /><Specialist title="Store specialist" tone="store" tool="store tools" /></div>
    <div className="return-line"><CheckCircle2 /><span>reason → act → return</span><strong>parent combines results</strong></div>
  </div>;
}

function ArchitectureChoice() {
  return <div className="compact-board choice-board">
    <section className="architecture-lane skill-lane choice-path"><header><strong>One agent + multiple Skills</strong><span>shared context</span></header><span className="question-chip">Same customer question</span><CompactAgent title="ecommerce_agent" detail="keeps one running context" /><div className="choice-cluster"><SkillBadge title="Order Skill" tone="order" detail="shared instructions" /><SkillBadge title="Product Skill" tone="product" detail="loaded when needed" /><SkillBadge title="Store Skill" tone="store" detail="same agent boundary" /></div></section>
    <div className="choice-divider" aria-hidden="true"><span>same question</span></div>
    <section className="architecture-lane subagent-lane choice-path"><header><strong>One parent + multiple subagents</strong><span>separate agent contexts</span></header><span className="question-chip">Same customer question</span><CompactAgent title="ecommerce_agent" detail="delegates bounded jobs" /><div className="choice-cluster"><Specialist title="Order" tone="order" tool="tools" /><Specialist title="Product" tone="product" tool="tools" /><Specialist title="Store" tone="store" tool="tools" /></div></section>
    <p className="decision-question"><Gauge />Should this work share one agent context, or deserve a separate specialist boundary?</p>
  </div>;
}

const visualRenderers = {
  "agent-parts": AgentParts,
  "simple-adk": SimpleAdk,
  "duplicate-wrappers": DuplicateWrappers,
  "tool-overload": ToolOverload,
  "mcp-transition": McpTransition,
  "adk-filter": AdkFilter,
  "direct-call-context": DirectCallContext,
  "mcp-code-orders": McpCodeOrders,
  "skill-definition": SkillDefinition,
  "ecommerce-skills": EcommerceSkills,
  "ecommerce-subagents": EcommerceSubagents,
  "architecture-choice": ArchitectureChoice,
};

export function SlideVisual({ visual }) {
  const Visual = visualRenderers[visual];
  return Visual ? <Visual /> : null;
}
