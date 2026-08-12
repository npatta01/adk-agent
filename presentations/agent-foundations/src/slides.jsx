import React from "react";
import {
  ArrowRight,
  Bot,
  BrainCircuit,
  Braces,
  CheckCircle2,
  CircleDollarSign,
  Code2,
  Database,
  Eye,
  FileText,
  Focus,
  Gauge,
  Globe2,
  Laptop,
  MessagesSquare,
  Package,
  RefreshCw,
  Search,
  ShieldCheck,
  ShoppingCart,
  Sparkles,
  User,
  Utensils,
  Wrench,
} from "lucide-react";
import { chapters } from "./slides-meta.mjs";
import { highlightCode } from "./highlight.mjs";

export function Panel({ title, children, tone = "neutral", className = "" }) {
  return (
    <article className={`panel ${className}`} data-tone={tone}>
      {title ? <h3>{title}</h3> : null}
      <div className="panel-body">{children}</div>
    </article>
  );
}

export function Code({ title, children, className = "", language = "plain" }) {
  const highlighted = highlightCode(children, language);

  return (
    <div className={`code-frame ${className}`}>
      {title ? <div className="code-title">{title}</div> : null}
      <pre><code
        className={`language-${language}`}
        dangerouslySetInnerHTML={{ __html: highlighted }}
      /></pre>
    </div>
  );
}

const Inline = ({ children }) => <code className="inline-code">{children}</code>;

function IconTile({ icon: Icon, title, children, tone = "neutral", className = "" }) {
  return (
    <article className={`icon-tile ${className}`} data-tone={tone}>
      <div className="icon-frame"><Icon aria-hidden="true" /></div>
      <div><h3>{title}</h3>{children ? <p>{children}</p> : null}</div>
    </article>
  );
}

function FlowArrow({ label, className = "" }) {
  return (
    <div className={`flow-arrow ${className}`} aria-hidden="true">
      {label ? <span>{label}</span> : null}<ArrowRight />
    </div>
  );
}

function MessageRow({ icon: Icon, role, children, tone = "neutral", badge = null, className = "" }) {
  return (
    <div className={`message-row ${className}`} data-tone={tone}>
      <Icon aria-hidden="true" />
      <b>{role}</b>
      <span>{children}</span>
      {badge ? <em>{badge}</em> : null}
    </div>
  );
}

export function ChapterRail({ activeId = null }) {
  return (
    <ol className="chapter-rail" aria-label="Six presentation chapters">
      {chapters.map((chapter) => (
        <li
          key={chapter.id}
          className={chapter.id === activeId ? "active" : ""}
          data-tone={chapter.tone}
          aria-current={chapter.id === activeId ? "step" : undefined}
        >
          <span>{chapter.number}</span>
          <b>{chapter.title}</b>
        </li>
      ))}
    </ol>
  );
}

export function ChapterDivider({ chapter }) {
  return (
    <div className="chapter-divider-layout">
      <ChapterRail activeId={chapter.id} />
      <div className="chapter-divider-copy">
        <div className="chapter-display-number">{chapter.number}</div>
        <h1>{chapter.title}</h1>
        <p className="chapter-objective">{chapter.objective}</p>
        <div className="chapter-concepts-wrap">
          <h2>Concepts covered</h2>
          <ol className="chapter-concepts">
            {chapter.concepts.map((concept, index) => (
              <li key={concept}><span>{String(index + 1).padStart(2, "0")}</span>{concept}</li>
            ))}
          </ol>
        </div>
      </div>
      <div className="chapter-begin" aria-hidden="true">Begin {chapter.title}</div>
    </div>
  );
}

export const slideContent = [
  <div className="hero-layout" key="s1">
    <div>
      <p className="hero-kicker">Production agents, from first principles</p>
      <p className="hero-lead">Core concepts behind production LLM agents — with real code examples throughout.</p>
    </div>
    <div className="hero-topics" aria-label="Topics covered">
      <span>LLM & statelessness</span><span>Chatbot vs Agent</span><span>Tool calling</span>
      <span>Skills & Sub-Agents</span><span>Google ADK</span><span>Callbacks & guardrails</span>
    </div>
  </div>,

  <div className="contents-layout" key="s2">
    <ChapterRail />
    <ol className="contents-list">
      {chapters.map((chapter) => (
        <li key={chapter.id} data-tone={chapter.tone}>
          <span>{chapter.number}</span>
          <i aria-hidden="true" />
          <strong>{chapter.title}</strong>
        </li>
      ))}
    </ol>
  </div>,

  <div className="statement-layout" key="s3">
    <div className="equation">f(token_sequence) → tokens</div>
    <p className="centered-copy">A transformer takes in a flat sequence of tokens and generates the next ones. Nothing more. No memory. No tools. No loop.</p>
    <div className="grid three">
      <Panel title="Input: one token sequence" tone="cyan">System prompt, history, tool results, and the user message are flattened into one request.</Panel>
      <Panel title="Output: tokens or a tool call" tone="amber">Autoregressive generation can emit text or structured tool-call JSON.</Panel>
      <Panel title="No built-in agent machinery" tone="coral">Memory, tools, and iteration are wrapper code around the model.</Panel>
    </div>
  </div>,

  <div className="stack stateless-visual" key="s4">
    <div className="callout strong"><b>If it is not sent, the model cannot know it.</b> Every API call receives only the messages included in that request.</div>
    <div className="carried-context-flow">
      <MessageRow icon={User} role="User" tone="cyan">“Add the cheapest one.”</MessageRow>
      <FlowArrow label="send context" />
      <IconTile icon={BrainCircuit} title="LLM call" tone="cyan">Reads only this request.</IconTile>
      <FlowArrow label="respond" />
      <MessageRow icon={MessagesSquare} role="Assistant" tone="neutral">Uses the resent history to understand “cheapest.”</MessageRow>
    </div>
    <div className="stateless-consequences">
      <IconTile icon={MessagesSquare} title="Resend conversation history" tone="cyan" className="stateless-consequence">Earlier messages must be included again.</IconTile>
      <IconTile icon={Wrench} title="Append tool results" tone="lime" className="stateless-consequence">A result becomes a message before the next call.</IconTile>
    </div>
  </div>,

  <div className="grid split" key="s5">
    <div className="stack compact">
      <Panel title="No access to real-time data" tone="coral">Training cutoff only. It cannot look up current prices, inventory, or live information.</Panel>
      <Panel title="Cannot take actions" tone="coral">Text in, text out. It cannot actually call an API or add to a cart.</Panel>
      <Panel title="No memory between calls" tone="coral">Follow-up messages require the caller to resend history.</Panel>
      <Panel title="Cannot iterate or self-correct" tone="coral">One call, one answer; no search → read → decide loop.</Panel>
    </div>
    <div className="stack">
      <Code title="plain LLM call" language="python">{`response = client.messages.create(
  model="claude-sonnet-4-6",
  messages=[{
    "role": "user",
    "content": "Find me organic milk under $4"
  }]
)
# "I'd suggest checking your local grocery aisle..."
# Cannot actually search. Cannot add to cart.`}</Code>
      <div className="callout amber"><b>When chatbots are enough:</b> Q&A, summarization, text generation, and code explanation.</div>
    </div>
  </div>,

  <div className="stack agent-visual" key="s6">
    <div className="equation lime">Agent = LLM + Tools + Loop</div>
    <div className="agent-architecture">
      <IconTile icon={BrainCircuit} title="LLM decides" tone="cyan" className="agent-part">Chooses the next useful step.</IconTile>
      <FlowArrow />
      <IconTile icon={Wrench} title="Tools act" tone="amber" className="agent-part">Search, update, calculate, or retrieve.</IconTile>
      <FlowArrow />
      <IconTile icon={RefreshCw} title="Loop repeats" tone="lime" className="agent-part">Read the result and decide again.</IconTile>
      <FlowArrow />
      <IconTile icon={Database} title="Session carries context" tone="cyan" className="agent-part">Keeps the useful history between calls.</IconTile>
    </div>
    <div className="agent-example"><ShoppingCart aria-hidden="true" /><b>Example:</b> search live products → compare prices → add the selected item.</div>
  </div>,

  <div className="single-scenario-comparison" key="s7">
    <div className="scenario-row">
      <div className="scenario-prompt"><User aria-hidden="true" /><b>One scenario</b><span>“Find organic milk under $4, then add the cheapest.”</span></div>
      <div className="scenario-branches">
        <article className="scenario-path chatbot-path">
          <Bot aria-hidden="true" /><h3>Chatbot</h3>
          <p>Suggests where to look, but cannot verify a live price or change the cart.</p>
          <blockquote className="chatbot-sample-answer">“I cannot verify live inventory or add an item to your cart. Try checking Walmart or your local grocery store for organic milk under $4.”</blockquote>
        </article>
        <article className="scenario-path agent-path">
          <BrainCircuit aria-hidden="true" /><h3>Agent</h3>
          <ol><li><Search aria-hidden="true" />Searches live products</li><li><CircleDollarSign aria-hidden="true" />Compares prices</li><li><ShoppingCart aria-hidden="true" />Calls <Inline>add_to_cart()</Inline></li></ol>
        </article>
      </div>
    </div>
    <div className="callout cyan"><b>Architectural difference:</b> the agent can observe real systems and take action through tools.</div>
  </div>,

  <div className="stack prompt-visual" key="s8">
    <div className="request-bundle-label"><Braces aria-hidden="true" /><div><b>Framework assembles one model request</b><span>These are message types inside the request—not four sequential turns.</span></div></div>
    <div className="message-stack-wrap">
      <div className="message-stack">
        <MessageRow icon={ShieldCheck} role="System" tone="amber">You are a shopping assistant. Follow the ordering rules.</MessageRow>
        <MessageRow icon={User} role="User" tone="cyan">“Find me organic milk.”</MessageRow>
        <MessageRow icon={MessagesSquare} role="History" tone="neutral">Earlier user and assistant messages.</MessageRow>
        <MessageRow icon={Wrench} role="Tool result" tone="lime">Three live products with names and prices.</MessageRow>
      </div>
      <div className="request-bracket"><Braces aria-hidden="true" /><b>One model request</b><span>The LLM reads the whole stack together.</span></div>
    </div>
  </div>,

  <div className="grid split" key="s9">
    <div className="stack compact">
      <Panel title="Identity & persona" tone="amber">Who the agent is and the voice it should use.</Panel>
      <Panel title="Hard rules" tone="coral">Never invent products. Never order without confirmation. Never reveal internal tool names.</Panel>
      <Panel title="Behavioral guidelines" tone="amber">Be concise. Avoid filler. Use the required output format.</Panel>
      <Panel title="Routing logic" tone="lime">When to call a tool or load a skill.</Panel>
    </div>
    <div className="stack">
      <Code title="system prompt">{`You are a helpful ecommerce shopping assistant.
Help users find products, manage their cart,
and track orders.

## Rules
- Never invent products or prices.
- Never place an order without explicit confirmation.
- Never reveal internal tool names.

## When to search
Use search_products() for every product lookup.`}</Code>
      <div className="callout amber"><b>Assembled, not static:</b> production prompts are composed from model tier, tool set, and session state.</div>
    </div>
  </div>,

  <div className="stack context-turns" key="s10">
    <div className="callout strong">The <b>context window</b> is the message list sent in one API call. It is rebuilt on every turn.</div>
    <div className="turn-columns">
      <section className="turn-column">
        <h3><span>01</span> Turn 1</h3>
        <MessageRow icon={ShieldCheck} role="System" tone="amber">Shopping-assistant rules</MessageRow>
        <MessageRow icon={User} role="User" tone="cyan">“Find me organic milk under $4.”</MessageRow>
        <MessageRow icon={Wrench} role="Tool result" tone="lime">Great Value $3.48 · Horizon $3.98</MessageRow>
      </section>
      <FlowArrow label="carried forward" />
      <section className="turn-column">
        <h3><span>02</span> Turn 2</h3>
        <MessageRow icon={ShieldCheck} role="System" tone="amber">Shopping-assistant rules</MessageRow>
        <MessageRow icon={User} role="Previous query" tone="neutral" className="previous-query">“Find me organic milk under $4.”</MessageRow>
        <MessageRow icon={Wrench} role="Previous result" tone="lime" className="previous-tool-result">Great Value $3.48 · Horizon $3.98</MessageRow>
        <MessageRow icon={User} role="User" tone="cyan" badge="New">“Add the cheapest one.”</MessageRow>
      </section>
    </div>
    <div className="context-memory-note"><Database aria-hidden="true" />The model “remembers” only because the application sends the earlier messages again.</div>
  </div>,

  <div className="stack context-concerns" key="s11">
    <p className="section-intro">A larger context can be useful—but every extra message has an engineering cost.</p>
    <div className="context-concern-grid">
      <IconTile icon={CircleDollarSign} title="Cost" tone="amber" className="context-concern">More input tokens increase model spend. <b>Keep only what helps this turn.</b></IconTile>
      <IconTile icon={Gauge} title="Speed" tone="coral" className="context-concern">A longer prompt takes longer to process. <b>Lean context responds sooner.</b></IconTile>
      <IconTile icon={Focus} title="Attention" tone="lime" className="context-concern">Irrelevant detail competes with useful instructions. <b>Focused context is easier to follow.</b></IconTile>
    </div>
    <div className="preview-strip"><Sparkles aria-hidden="true" /><b>Later:</b> compaction summarizes old history; on-demand skills load detail only when needed.</div>
  </div>,

  <div className="stack tool-definition" key="s12">
    <div className="callout strong">A tool is a <b>real function the framework can execute</b> on the agent’s behalf.</div>
    <div className="tool-definition-layout">
      <Code title="real Python function" language="python">{`async def search_products(
  query: str,
  max_price: float = None,
) -> dict:
  """Search the product catalog by keyword.

  Returns products with name, price, and id.
  Use max_price to filter by budget.
  """
  return await catalog_api.search(query, max_price)`}</Code>
      <IconTile icon={Wrench} title="Registered capability" tone="amber" className="tool-capability">The framework can call this function against the live product catalog.</IconTile>
    </div>
    <div className="callout amber"><b>The docstring is the interface.</b> ADK generates the schema; vague descriptions create misused tools.</div>
  </div>,

  <div className="stack tool-protocol-visual" key="s13">
    <div className="model-does-not-execute"><Bot aria-hidden="true" /><div><b>The LLM never runs the tool code.</b><span>It only requests a registered function; the framework performs the action.</span></div></div>
    <div className="tool-actor-flow">
      <article className="tool-actor model-actor">
        <div className="tool-actor-heading"><BrainCircuit aria-hidden="true" /><span>01</span><div><b>LLM</b><small>Produces a request</small></div></div>
        <Code language="json">{`{"name":"search_products",
 "input":{"query":"organic milk",
          "max_price":4.00}}`}</Code>
      </article>
      <FlowArrow label="request" />
      <article className="tool-actor framework-actor">
        <div className="tool-actor-heading"><Wrench aria-hidden="true" /><span>02</span><div><b>Framework</b><small>Executes real application code</small></div></div>
        <Code language="python">{`result = await search_products(
  query="organic milk",
  max_price=4.00,
)`}</Code>
      </article>
      <FlowArrow label="tool result" />
      <article className="tool-actor result-actor">
        <div className="tool-actor-heading"><MessagesSquare aria-hidden="true" /><span>03</span><div><b>Next model request</b><small>Reads the appended result</small></div></div>
        <Code language="json">{`{"type":"tool_result",
 "content":{"name":"Great Value",
            "price":3.48}}`}</Code>
      </article>
    </div>
    <div className="protocol-sequence-note"><span>Model output</span><ArrowRight aria-hidden="true" /><span>Framework action</span><ArrowRight aria-hidden="true" /><span>New input for the model</span></div>
  </div>,

  <div className="stack react-visual" key="s14">
    <p className="section-intro">An agent alternates between deciding, using a tool, and reading what happened.</p>
    <div className="react-cycle">
      <IconTile icon={BrainCircuit} title="Reason" tone="cyan" className="react-node">What information or action is needed?</IconTile>
      <FlowArrow className="react-connector" />
      <IconTile icon={Wrench} title="Act" tone="amber" className="react-node">Request a real tool call.</IconTile>
      <FlowArrow className="react-connector" />
      <IconTile icon={Eye} title="Observe" tone="lime" className="react-node">Read the result and update the plan.</IconTile>
      <div className="react-return react-connector"><RefreshCw aria-hidden="true" /><span>repeat</span></div>
    </div>
    <div className="react-conclusion"><RefreshCw aria-hidden="true" />Repeat until the agent can answer or complete the action.</div>
  </div>,

  <div className="stack react-trace-visual" key="s15">
    <div className="callout strong"><b>User:</b> “Find me organic milk under $4 and add the cheapest.”</div>
    <div className="react-trace-path" aria-label="Six-step ReAct trace">
      <article className="trace-node" data-kind="reason"><div className="trace-marker"><span>01</span><BrainCircuit aria-hidden="true" /></div><b>Reason</b><p>Need live products under $4.</p></article>
      <FlowArrow className="trace-arrow" />
      <article className="trace-node" data-kind="action"><div className="trace-marker"><span>02</span><Search aria-hidden="true" /></div><b>Search</b><p><Inline>search_products(...)</Inline><small>organic milk · max $4</small></p></article>
      <FlowArrow className="trace-arrow" />
      <article className="trace-node trace-observation" data-kind="observe"><div className="trace-marker"><span>03</span><Eye aria-hidden="true" /></div><b>Observe</b><p><strong>$3.48</strong> Great Value<br /><strong>$3.98</strong> Horizon</p></article>
      <FlowArrow className="trace-arrow" />
      <article className="trace-node" data-kind="reason"><div className="trace-marker"><span>04</span><BrainCircuit aria-hidden="true" /></div><b>Decide</b><p>$3.48 is cheapest.</p></article>
      <FlowArrow className="trace-arrow" />
      <article className="trace-node" data-kind="action"><div className="trace-marker"><span>05</span><ShoppingCart aria-hidden="true" /></div><b>Act</b><p><Inline>add_to_cart(...)</Inline><small>item A1 · quantity 1</small></p></article>
      <FlowArrow className="trace-arrow" />
      <article className="trace-node" data-kind="complete"><div className="trace-marker"><span>06</span><CheckCircle2 aria-hidden="true" /></div><b>Complete</b><p>“Added it for $3.48.”</p></article>
    </div>
    <div className="trace-takeaway"><RefreshCw aria-hidden="true" /><b>The result changes what the agent does next.</b><span>Observation turns a generic plan into a grounded action.</span></div>
  </div>,

  <div className="stack skill-activation" key="s16">
    <div className="skill-request"><User aria-hidden="true" /><b>Current request</b><span>“Make me a pasta recipe for four.”</span></div>
    <div className="skill-activation-layout">
      <section className="capability-shelf">
        <h3>Available capabilities</h3>
        <div className="skill-documents">
          <article className="skill-document active"><Utensils aria-hidden="true" /><b>Recipe</b><span>Loaded now</span></article>
          <article className="skill-document"><Package aria-hidden="true" /><b>Order care</b><span>Available</span></article>
          <article className="skill-document"><RefreshCw aria-hidden="true" /><b>Returns</b><span>Available</span></article>
          <article className="skill-document"><Search aria-hidden="true" /><b>Product search</b><span>Available</span></article>
        </div>
      </section>
      <FlowArrow label="load relevant instructions" />
      <section className="active-agent-context">
        <Bot aria-hidden="true" /><h3>Same agent</h3>
        <div className="active-skill"><FileText aria-hidden="true" /><b>Recipe SKILL.md</b><span>Rules and edge cases enter this turn’s context.</span></div>
        <p>No new model. No separate conversation.</p>
      </section>
    </div>
  </div>,

  <div className="stack" key="s17">
    <p className="section-intro">The two-tier pattern makes skills efficient.</p>
    <div className="grid split">
      <Panel title="Tier 1 — always in context (~50 tokens)" tone="amber"><Code>{`recipe: Handles recipe requests.
  Load for: cooking, ingredients.

order-care: Post-purchase support.
  Load for: tracking, returns.`}</Code></Panel>
      <Panel title="Tier 2 — on demand (~600 tokens)" tone="cyan"><Code>{`# recipe/SKILL.md
## Tool usage
- Use search_recipes() for lookups
- Never invent recipes
## Edge cases
- Add dietary filter for vegan/GF
- If no results: suggest category`}</Code></Panel>
    </div>
    <div className="grid three">
      <Panel title="Token efficiency" tone="amber">A customer asking about orders does not need recipe instructions.</Panel>
      <Panel title="Markdown = no deployment" tone="cyan">Change behavior by editing one file; no Python change required.</Panel>
      <Panel title="Non-engineer ownership" tone="lime">Domain experts can read and maintain skills directly.</Panel>
    </div>
  </div>,

  <div className="stack subagent-visual" key="s18">
    <div className="subagent-example-request"><Laptop aria-hidden="true" /><div><span>Bounded research job</span><b>Compare current independent laptop benchmarks and reviews for video editing.</b></div></div>
    <div className="subagent-example-flow">
      <section className="example-parent">
        <Bot aria-hidden="true" /><span>Parent</span><h3>Shopping assistant</h3>
        <p>Knows the products, prices, customer preferences, and cart.</p>
      </section>
      <FlowArrow label="delegate one question" />
      <section className="example-specialist">
        <div className="boundary-label">Separate LLM loop</div>
        <Globe2 aria-hidden="true" /><span>Specialist</span><h3>Web researcher</h3>
        <p>Searches benchmarks and reviews, reconciles findings, and preserves source links.</p>
      </section>
      <FlowArrow label="return comparison" />
      <section className="returned-comparison">
        <FileText aria-hidden="true" /><span>Result</span><h3>Cited comparison</h3>
        <p>Performance pattern, important caveats, and source links—not the research trace.</p>
      </section>
    </div>
    <div className="subagent-facts"><span>Own research instructions</span><span>One additional model loop</span><span>Isolated working context</span></div>
  </div>,

  <div className="grid split" key="s19">
    <Code title="define + wire" language="python">{`from google.adk.agents import LlmAgent

web_agent = LlmAgent(
  model="gemini-3.1-flash-lite",
  name="web_search_agent",
  mode="single_turn",
  instruction="You are a web-search specialist.",
  tools=[google_search],
)

main_agent = LlmAgent(
  model="gemini-3.1-flash-lite",
  instruction="You are a helpful assistant.",
  tools=[search_products],
  sub_agents=[web_agent],
)`}</Code>
    <div className="stack">
      <Panel title="Parent LLM perspective" tone="violet"><Code language="json">{`{"name":"web_search_agent",
 "input":{"request":"latest AI news"}}`}</Code>The parent receives a result string, not the specialist’s internal trace.</Panel>
      <Panel title="ADK exposes it as a tool" tone="amber">Single-turn mode lets the parent invoke one isolated specialist loop through its sub_agents list.</Panel>
    </div>
  </div>,

  <div className="stack" key="s20">
    <p className="section-intro">Both add specialized behavior. The choice comes down to cost, context sharing, and isolation.</p>
    <div className="grid split">
      <Panel title="Skill" tone="cyan"><dl><dt>What it is</dt><dd>Markdown → context</dd><dt>Extra LLM call?</dt><dd>No</dd><dt>Shared session?</dt><dd>Yes</dd><dt>Best for</dt><dd>Domain expertise and better instructions</dd></dl><p><b>Use when:</b> history must remain in scope and latency matters.</p></Panel>
      <Panel title="Sub-Agent" tone="violet"><dl><dt>What it is</dt><dd>Separate LlmAgent</dd><dt>Extra LLM call?</dt><dd>Yes — at least one</dd><dt>Shared session?</dt><dd>No — isolated</dd><dt>Best for</dt><dd>Specialist model or isolated workflow</dd></dl><p><b>Use when:</b> the task needs a different model or its own full loop.</p></Panel>
    </div>
    <div className="callout lime"><b>Default to skills:</b> upgrade to sub-agents only when you truly need isolation or a different model.</div>
  </div>,

  <div className="grid split" key="s21">
    <Code title="without a framework" language="python">{`while not done:
  response = llm.chat(messages)
  if response.tool_calls:
    results = run_tools(response.tool_calls)
    messages.extend(results)
  else:
    stream_to_client(response)
    done = True

# plus error handling, parallel dispatch,
# sessions, streaming, callbacks...`}</Code>
    <div className="stack">
      <Code title="with ADK" language="python">{`from google.adk.agents import LlmAgent

agent = LlmAgent(
  model="claude-sonnet-4-6",
  tools=[search_products, add_to_cart],
  instruction=SYSTEM_PROMPT,
)

# ADK owns the loop, dispatch,
# parallel execution, sessions,
# streaming, and callbacks.`}</Code>
      <div className="callout cyan"><b>Model-agnostic version:</b> swap the backend without rewriting the agent structure.</div>
    </div>
  </div>,

  <div className="stack" key="s22">
    <p className="section-intro">The orchestrator combines the model, the agent’s instructions, and the tools it may request.</p>
    <Code title="LlmAgent definition" language="python">{`from google.adk.agents import LlmAgent

agent = LlmAgent(
  model="claude-sonnet-4-6",      # which LLM
  name="shopping-agent",
  instruction=SYSTEM_PROMPT,      # identity + rules
  tools=[                         # what it can do
    search_products,
    add_to_cart,
    get_order,
  ],
)`}</Code>
    <div className="grid three compact-panels llmagent-facts"><Panel title="model" tone="lime">Which LLM reasons about the request.</Panel><Panel title="instruction" tone="amber">The job, rules, and routing guidance.</Panel><Panel title="tools" tone="cyan">Registered capabilities the model may request.</Panel></div>
    <div className="callout violet"><b>Lifecycle hooks come later:</b> callbacks are introduced after Session and Runner establish the execution loop.</div>
  </div>,

  <div className="grid split" key="s23">
    <div className="stack compact">
      <Panel title="Conversation identity" tone="amber">A session maps app, user, and session IDs to one thread.</Panel>
      <Panel title="Events — not just text" tone="amber">User messages, model responses, tool calls, tool results, and state changes.</Panel>
      <Panel title="State — durable working data" tone="amber">Cart ID, confirmation flags, selected products, and workflow state.</Panel>
      <Panel title="Storage is swappable" tone="lime">Use in-memory locally and a persistent service in production.</Panel>
    </div>
    <Code title="session grows across turns" language="python">{`session = Session(
  id="sess-123",
  state={
    "selected_product": None,
    "order_confirmed": False,
    "tool_rounds": 0,
  }
)

# Every turn appends chronological events.
# The next LLM call is rebuilt from the session.`}</Code>
  </div>,

  <div className="grid split" key="s24">
    <div className="stack compact">
      <Panel title="Loads or creates the session" tone="lime">Fetches the correct thread and assembles its context window.</Panel>
      <Panel title="Runs the full ReAct loop" tone="lime">Invokes the model, dispatches tools, runs callbacks, and repeats.</Panel>
      <Panel title="Streams events back" tone="lime">Returns an async sequence of calls, partial text, and final output.</Panel>
    </div>
    <Code title="Runner setup + usage" language="python">{`from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

session_svc = InMemorySessionService()
runner = Runner(agent=agent, session_service=session_svc,
                app_name="my-app")

session = await session_svc.create_session(
  app_name="my-app", user_id="user-1")

async for event in runner.run_async(
  user_id="user-1", session_id=session.id,
  new_message="Find me organic milk"):
  if event.is_final_response(): print(event.content.parts[0].text)`}</Code>
  </div>,

  <div className="stack" key="s25">
    <p className="section-intro">Callbacks add safety rules, logging, state injection, and short-circuits without changing the agent definition.</p>
    <div className="grid two">
      <Panel title="before_agent" tone="lime">Once per user turn. Inject signals and reset per-turn state.</Panel>
      <Panel title="before_model" tone="cyan">Before each LLM call. Enforce round limits or return a finished response.</Panel>
      <Panel title="before_tool" tone="amber">Before each tool. Block unsafe actions with a structured error.</Panel>
      <Panel title="after_tool" tone="violet">After a tool. Count rounds, log usage, or modify results.</Panel>
    </div>
    <Code title="registration" language="python">{`LlmAgent(
  ...,
  before_agent_callback=inject_signals,
  before_model_callback=[enforce_round_limit, short_circuit_if_done],
  before_tool_callback=gate_dangerous_actions,
  after_tool_callback=count_rounds,
)`}</Code>
  </div>,

  <div className="grid split" key="s26">
    <Code title="round limit callback" language="python">{`class RoundLimitCallback:
  def __init__(self, max_rounds: int):
    self.max = max_rounds
    self.count = 0

  def before_model(self, ctx, llm_request):
    if self.count >= self.max:
      llm_request.config.tools = None
    self.count += 1

  def after_tool(self, tool, args, ctx, result):
    self.count += 1`}</Code>
    <div className="stack">
      <Panel title="Hook: before_model" tone="cyan">When rounds are exhausted, remove tools so the model must synthesize.</Panel>
      <Panel title="Hook: after_tool" tone="violet">Increment after a real tool run.</Panel>
      <div className="callout amber"><b>Why this matters:</b> the cap prevents runaway loops, token burn, and uncontrolled latency.</div>
    </div>
  </div>,

  <div className="grid split" key="s27">
    <Code title="action gate callback" language="python">{`class ActionGateCallback:
  def before_tool(self, tool, args, ctx):
    if tool.name != "place_order":
      return None

    confirmed = ctx.state.get("order_confirmed")
    if not confirmed:
      return {
        "error": True,
        "code": "ORDER_NOT_CONFIRMED",
        "message": "Show summary first."
      }
    return None`}</Code>
    <div className="stack">
      <Panel title="Hook: before_tool" tone="amber">Returning a dictionary short-circuits the call; the tool function never runs.</Panel>
      <Panel title="Prompt rules are not enough" tone="coral">A code-level gate cannot be ignored or misinterpreted by the model.</Panel>
      <div className="callout amber"><b>For real-world consequences:</b> pair instructions with enforced code.</div>
    </div>
  </div>,

  <div className="grid split" key="s28">
    <Code title="short-circuit callback" language="python">{`class ShortCircuitCallback:
  def before_model(self, ctx, llm_request):
    if ctx.state.get("response_built"):
      return LlmResponse(
        turn_complete=True,
        content=ctx.state["built_response"],
      )
    return None`}</Code>
    <div className="stack">
      <Panel title="Hook: before_model" tone="cyan">Return an <Inline>LlmResponse</Inline> to skip the call entirely.</Panel>
      <Panel title="Where the flag gets set" tone="lime">A presentation or response-building tool stores the finished answer in session state.</Panel>
      <div className="callout cyan"><b>Real latency impact:</b> tool → final output, with no redundant model round.</div>
    </div>
  </div>,

  <div className="grid split" key="s29">
    <Code title="complete working agent — weather_agent.py" language="python">{`from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

async def get_weather(city: str) -> dict:
  """Get current weather for a city."""
  return {"city": city, "temp_f": 72, "sky": "sunny"}

agent = LlmAgent(
  model="gemini-3.1-flash-lite",
  instruction="You are a weather assistant.",
  tools=[get_weather],
)

svc = InMemorySessionService()
runner = Runner(agent=agent, session_service=svc)`}</Code>
    <div className="stack compact">
      <Panel title="get_weather: the tool" tone="amber">A typed async function; ADK builds its schema from type hints and docstring.</Panel>
      <Panel title="LlmAgent: the agent" tone="amber">Model + instruction + tools is the complete definition.</Panel>
      <Panel title="Runner + Session: execution" tone="lime">Create a session, run the turn, and stream events.</Panel>
      <div className="callout cyan"><b>Every production agent is a larger version of this.</b></div>
    </div>
  </div>,

  <div className="stack" key="s30">
    <p className="section-intro">Real agents add callbacks, sub-agents, and more tools — but the structure is the same.</p>
    <Code title="complete agent wiring" language="python">{`from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

round_limit = RoundLimitCallback(max_rounds=5)
action_gate = ActionGateCallback()

web_agent = LlmAgent(
  model="gemini-3.1-flash-lite",
  mode="single_turn",
  tools=[google_search],
  ...
)

agent = LlmAgent(
  model="gemini-3.1-flash-lite",
  instruction=SYSTEM_PROMPT,
  tools=[search_products, add_to_cart],
  sub_agents=[web_agent],
  before_model_callback=round_limit.before_model,
  before_tool_callback=action_gate.before_tool,
  after_tool_callback=round_limit.after_tool,
)

svc = InMemorySessionService()
runner = Runner(agent=agent, session_service=svc)`}</Code>
  </div>,

  <div className="takeaway-grid" key="s31">
    <Panel title="LLM = stateless function" tone="cyan"><Inline>f(token_sequence) → tokens</Inline>. No memory, tools, or loop by default.</Panel>
    <Panel title="Chatbot ≠ Agent" tone="amber">Same model; tools, session, and a ReAct loop create agency.</Panel>
    <Panel title="LLMs do not call tools" tone="amber">They request calls as JSON; the framework executes and injects results.</Panel>
    <Panel title="Skill ≠ Sub-agent" tone="lime">A skill adds context. A sub-agent runs a separate LLM loop.</Panel>
    <Panel title="Callbacks = safety layer" tone="violet">Code-enforced hooks can gate actions and bound loops.</Panel>
    <Panel title="ADK = orchestration stack" tone="cyan">LlmAgent + tools + session + runner + callbacks.</Panel>
  </div>,

  <div className="closing-layout" key="s32">
    <p className="hero-lead">Every concept in this deck is applied directly in a real production agent.</p>
    <Panel title="Production Agent Deep Dive" tone="amber" className="closing-card">
      See the complete shopping-agent architecture: multiple LLM backends, system-prompt anatomy, domain skills, tools, guardrails, callbacks, and annotated customer journeys.
    </Panel>
    <p className="closing-note">Start with the loop. Add capabilities deliberately. Enforce real-world boundaries in code.</p>
  </div>,

  <div className="stack bridge-call-layout" key="bridge-stateless">
    <p className="section-intro">An LLM does not carry hidden memory from one API call to the next. Each call is a separate event.</p>
    <div className="call-comparison">
      <article className="call-card">
        <div className="call-label"><span>01</span><b>First call</b></div>
        <MessageRow icon={User} role="User" tone="cyan">“Find me milk.”</MessageRow>
        <FlowArrow label="model reads" />
        <MessageRow icon={BrainCircuit} role="LLM" tone="neutral">“Here are three options.”</MessageRow>
      </article>
      <article className="call-card empty-call">
        <div className="call-label"><span>02</span><b>Next call starts fresh</b></div>
        <div className="empty-context"><BrainCircuit aria-hidden="true" /><b>No prior messages</b><span>Until the application sends them again.</span></div>
        <MessageRow icon={User} role="User" tone="cyan">“Add the cheapest one.”</MessageRow>
      </article>
    </div>
    <div className="bridge-takeaway"><MessagesSquare aria-hidden="true" /><b>The application creates continuity</b><span>by resending the useful conversation history with the next request.</span></div>
  </div>,

  <div className="stack context-growth" key="bridge-context-growth">
    <p className="section-intro">Each turn adds messages. Without management, the context becomes taller and more expensive to process.</p>
    <div className="growth-stacks">
      <article className="growth-stack" data-size="small"><h3>Early</h3><div><span /><span /></div><b>2 messages</b></article>
      <FlowArrow />
      <article className="growth-stack" data-size="medium"><h3>Growing</h3><div><span /><span /><span /><span /></div><b>4 messages</b></article>
      <FlowArrow />
      <article className="growth-stack" data-size="large"><h3>Long-running</h3><div><span /><span /><span /><span /><span /><span /></div><b>Many messages</b></article>
    </div>
    <div className="growth-equation"><MessagesSquare aria-hidden="true" /><b>More messages</b><ArrowRight aria-hidden="true" /><Braces aria-hidden="true" /><b>More input tokens</b></div>
  </div>,

  <div className="stack tool-schema-bridge" key="bridge-tool-schema">
    <p className="section-intro">The framework turns a real function into a concise description the model can reason about.</p>
    <div className="tool-schema-layout">
      <div className="function-signature-card"><Code2 aria-hidden="true" /><span>Real application code</span><Inline>search_products(query, max_price)</Inline><small>The framework executes this.</small></div>
      <FlowArrow label="generate schema" />
      <Code title="description shown to the model" language="json">{`{
  "name": "search_products",
  "description": "Search the product catalog.",
  "parameters": {
    "query": {"type": "string"},
    "max_price": {"type": "number"}
  }
}`}</Code>
    </div>
    <div className="callout lime"><b>The model sees the description—not the function body.</b> It uses that contract to decide whether to request the tool.</div>
  </div>,

  <div className="stack subagent-comparison" key="bridge-subagent-comparison">
    <p className="section-intro">The benefit is not “more agents.” It is keeping temporary research work out of the shopping conversation.</p>
    <div className="context-separation">
      <section className="specialist-context-area">
        <div className="context-area-heading"><Globe2 aria-hidden="true" /><div><span>Isolated workspace</span><h3>Research specialist handles</h3></div></div>
        <ul><li><Search aria-hidden="true" />Search queries across several sources</li><li><Gauge aria-hidden="true" />Benchmark tables and review details</li><li><RefreshCw aria-hidden="true" />Conflicting findings and comparisons</li><li><FileText aria-hidden="true" />Working notes and source links</li></ul>
      </section>
      <div className="summary-return"><FileText aria-hidden="true" /><b>Only the useful summary comes back.</b><ArrowRight aria-hidden="true" /></div>
      <section className="parent-context-area">
        <div className="context-area-heading"><Bot aria-hidden="true" /><div><span>Focused conversation</span><h3>Parent keeps</h3></div></div>
        <ul><li><Laptop aria-hidden="true" />The two products and prices</li><li><User aria-hidden="true" />Customer preferences</li><li><MessagesSquare aria-hidden="true" />A concise cited comparison</li></ul>
      </section>
    </div>
    <div className="context-benefits"><span>Cleaner parent context</span><span>Reusable research workflow</span><span>Independent tools or model</span></div>
  </div>,

  <div className="stack research-problem" key="bridge-subagent-problem">
    <div className="research-request"><User aria-hidden="true" /><div><span>Customer asks</span><b>“Compare these two laptops using current independent benchmarks and recent reviews. Which is better for video editing?”</b></div></div>
    <div className="research-tension">
      <section className="parent-job">
        <Bot aria-hidden="true" />
        <div><span>Main job</span><h3>Shopping assistant</h3></div>
        <ul><li>Two products and prices</li><li>Customer preferences</li><li>Cart and conversation history</li></ul>
      </section>
      <FlowArrow label="also needs" />
      <section className="research-burden">
        <Globe2 aria-hidden="true" />
        <div><span>Different workload</span><h3>Deep web research</h3></div>
        <ul><li><Search aria-hidden="true" />Several independent sources</li><li><Gauge aria-hidden="true" />Benchmarks and detailed reviews</li><li><RefreshCw aria-hidden="true" />Conflicting findings to reconcile</li><li><FileText aria-hidden="true" />Source links and temporary notes</li></ul>
      </section>
    </div>
    <div className="research-problem-takeaway"><Focus aria-hidden="true" /><b>A bounded research task can clutter the parent’s context</b><span>and distract it from the shopping conversation.</span></div>
  </div>,
];
