"""Normalise ui/styles.css spacing to the design-token scale (one-off, rerunnable)."""
from __future__ import annotations

import re
from pathlib import Path

SPACE = {
    2: "--space-3xs",
    4: "--space-2xs",
    8: "--space-xs",
    12: "--space-sm",
    16: "--space-md",
    20: "--space-5",
    24: "--space-lg",
    32: "--space-8",
    40: "--space-xl",
    48: "--space-12",
    56: "--space-14",
    64: "--space-2xl",
    96: "--space-3xl",
}
SNAP = {1: 2, 3: 4, 5: 4, 6: 8, 7: 8, 9: 8, 10: 12, 11: 12, 14: 16, 18: 20, 26: 24, 30: 32}

PROPS = (
    "padding", "padding-top", "padding-right", "padding-bottom", "padding-left",
    "margin", "margin-top", "margin-right", "margin-bottom", "margin-left",
    "gap", "row-gap", "column-gap",
)
DECL = re.compile(r"(?P<prop>\b(?:" + "|".join(PROPS) + r"))\s*:\s*(?P<val>[^;{}]+);")


def convert_value(value: str) -> str:
    def one(match: re.Match[str]) -> str:
        raw = int(match.group(1))
        if raw > 120:  # layout offsets such as -10000px are not spacing
            return match.group(0)
        size = raw if raw in SPACE else SNAP.get(raw)
        if size is None:
            return match.group(0)
        return f"var({SPACE[size]})"

    return re.sub(r"(?<![\w.-])(\d+)px\b", one, value)


def repl(match: re.Match[str]) -> str:
    prop, val = match.group("prop"), match.group("val")
    if "var(--space" in val:
        return match.group(0)
    return f"{prop}: {convert_value(val).strip()};"


path = Path(__file__).resolve().parent.parent / "ui" / "styles.css"
text = path.read_text(encoding="utf-8")
new = DECL.sub(repl, text)
path.write_text(new, encoding="utf-8")
print("rewrote", sum(1 for a, b in zip(text.splitlines(), new.splitlines()) if a != b), "lines")
