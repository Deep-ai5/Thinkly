"""Route every Web Animation in ui/components.js through a reduced-motion guard."""
from __future__ import annotations

import re
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "ui" / "components.js"
text = path.read_text(encoding="utf-8")
count = len(re.findall(r"\.animate\(", text))
text = re.sub(r"([A-Za-z0-9_.\[\]]+)\.animate\(", r"anim(\1, ", text)
helper = """function anim(node, frames, options) {
  if (!node || reduced() || typeof node.animate !== "function") return null;
  return node.animate(frames, options);
}

function timeline(frames, total = 6000) {
  if (reduced()) {
    frames.forEach(([, fn]) => fn());
    return () => {};
  }
  const timers = [];
  frames.forEach(([at, fn]) => timers.push(setTimeout(fn, at)));
  timers.push(setTimeout(() => {}, total));
  return () => timers.forEach(clearTimeout);
}
"""
old = """function timeline(frames, total = 6000) {
  const timers = [];
  if (reduced()) return () => {};
  frames.forEach(([at, fn]) => timers.push(setTimeout(fn, at)));
  timers.push(setTimeout(() => {}, total));
  return () => timers.forEach(clearTimeout);
}
"""
assert old in text
text = text.replace(old, helper)
path.write_text(text, encoding="utf-8")
print("rewrote", count, "animations")
