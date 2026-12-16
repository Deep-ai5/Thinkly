/* Cognify math typesetting - KaTeX 0.16.11 vendored locally in ./vendor/katex/.
 *
 * Offline, no network, no build step. Works on the algebra strings the server
 * and the student send ("x^2 - x = 6", "x = -2, 3", "3x + 2") and returns
 * KaTeX HTML. If KaTeX is missing or fails, it falls back to escaped plain
 * text so a math line is never blank.
 */

const esc = (text) => String(text ?? "").replace(/[&<>"']/g, (c) => (
  { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
));

// Turn calculator-style algebra into LaTeX KaTeX reads the same way.
export function toTex(raw) {
  let s = String(raw ?? "").trim();
  if (!s) return "";
  s = s.replace(/\*/g, " \\cdot ");
  s = s.replace(/\^(\d+)/g, "^{$1}");
  s = s.replace(/\^(-?[a-zA-Z?])/g, "^{$1}");
  s = s.replace(/\s+or\s+/gi, " \\text{ or } ");
  return s;
}

export function mathHtml(raw) {
  const text = String(raw ?? "");
  const katex = typeof window !== "undefined" ? window.katex : null;
  if (!katex) return esc(text);
  try {
    return katex.renderToString(toTex(text), {
      throwOnError: false,
      strict: "ignore",
      trust: false,
      output: "html",
    });
  } catch {
    return esc(text);
  }
}
