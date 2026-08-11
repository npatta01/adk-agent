import { ArrowRight } from "lucide-react";

export function ToolPill({ domain = "other", children, muted = false }) {
  return <code className={`tool-pill tool-${domain}${muted ? " is-muted" : ""}`}>{children}</code>;
}

export function AgentCard({ title, detail, tone = "product", children, large = false, compact = false }) {
  return (
    <article className={`agent-card tone-${tone}${large ? " is-large" : ""}${compact ? " is-compact" : ""}`}>
      <span className="agent-card-label">agent</span>
      <strong>{title}</strong>
      {detail && <small>{detail}</small>}
      {children}
    </article>
  );
}

export function FlowArrow({ label }) {
  return (
    <span className="flow-arrow" aria-hidden="true">
      {label && <small>{label}</small>}
      <ArrowRight />
    </span>
  );
}

export function TeachingPanel({ title, meta, tone = "neutral", children, className = "", compact = false }) {
  return (
    <section className={`teaching-panel panel-${tone}${compact ? " is-compact" : ""} ${className}`.trim()}>
      <header><strong>{title}</strong>{meta && <span>{meta}</span>}</header>
      <div className="teaching-panel-body">{children}</div>
    </section>
  );
}

export function CodeSample({ children, className = "" }) {
  return <pre className={`code-sample ${className}`.trim()}><code>{children}</code></pre>;
}
