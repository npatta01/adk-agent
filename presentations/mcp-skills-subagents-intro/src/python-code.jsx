export function PythonCode({ lines, className = "" }) {
  return (
    <pre className={`code-sample python-code ${className}`.trim()}><code>
      {lines.map((line, lineIndex) => (
        <span className="python-line" key={lineIndex}>
          {line.map(({ kind = "plain", value }, tokenIndex) => (
            <span className={`token-${kind}`} key={`${lineIndex}-${tokenIndex}`}>{value}</span>
          ))}
          {lineIndex < lines.length - 1 ? "\n" : ""}
        </span>
      ))}
    </code></pre>
  );
}
