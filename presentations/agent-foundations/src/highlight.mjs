import Prism from "prismjs";
import "prismjs/components/prism-python.js";
import "prismjs/components/prism-json.js";

function escapeHtml(source) {
  return String(source)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

export function highlightCode(source, language = "plain") {
  if (language === "plain") return escapeHtml(source);

  const grammar = Prism.languages[language];
  return grammar
    ? Prism.highlight(String(source), grammar, language)
    : escapeHtml(source);
}
