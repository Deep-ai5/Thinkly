"""Generative UI: the proof chooses the component.

Selection is a rule (``code -> component``). Parameters come from the verified
expression pair, never from free-form model output. The client renders only
components in its allow-list; unknown ids fall back to ``ProofTable``. A model
may one day fill text slots, but it can never emit UI code.
"""
from __future__ import annotations

CAPTIONS = {
    "SignLine": {
        "en": "A term that crosses the equals sign must flip. Watch it cross.",
        "hi": "जो पद '=' के पार जाता है, उसका चिह्न बदलता है। इसे पार होते देखिए।",
    },
    "AlgebraTiles": {
        "en": "The factor outside must reach every tile inside the bracket.",
        "hi": "ब्रैकेट के बाहर का गुणक अंदर की हर ईंट तक पहुँचना चाहिए।",
    },
    "RootLine": {
        "en": "Two roots went in. One came out. That is where the answer disappeared.",
        "hi": "दो मूल थे, एक बाहर आया। यहीं उत्तर खो गया।",
    },
    "PowerStack": {
        "en": "Multiplying powers adds exponents. Raising a power to a power multiplies them.",
        "hi": "घातों का गुणा घातें जोड़ता है। घात पर घात घातें गुणा करती है।",
    },
    "BalanceModel": {
        "en": "The structure is fine. Only one number is off, so the scale tips.",
        "hi": "ढाँचा ठीक है। केवल एक संख्या गलत है, इसलिए तराज़ू झुकता है।",
    },
    "UnitDial": {
        "en": "The same speed, two units. The dial has to turn 3.6 times.",
        "hi": "वही गति, दो इकाइयाँ। डायल 3.6 बार घूमना चाहिए।",
    },
    "ProofTable": {
        "en": "Every line, checked by substitution. Green holds, red does not.",
        "hi": "हर पंक्ति प्रतिस्थापन से जाँची गई। हरा सही, लाल गलत।",
    },
}

BY_CODE = {
    "SIGN_MOVE": "SignLine",
    "DISTRIBUTION": "AlgebraTiles",
    "ROOT_LOSS": "RootLine",
    "EXPONENT_LAW": "PowerStack",
    "ARITHMETIC": "BalanceModel",
    "UNIT_SLIP": "UnitDial",
    "UNCLASSIFIED": "ProofTable",
}

TITLES = {
    "SignLine": {"en": "Sign across the equals sign", "hi": "चिह्न '=' के पार"},
    "AlgebraTiles": {"en": "Distribution", "hi": "ब्रैकेट खोलना"},
    "RootLine": {"en": "Roots on the number line", "hi": "संख्या रेखा पर मूल"},
    "PowerStack": {"en": "The exponent rule", "hi": "घातांक नियम"},
    "BalanceModel": {"en": "The scale", "hi": "तराज़ू"},
    "UnitDial": {"en": "Unit conversion", "hi": "इकाई परिवर्तन"},
    "ProofTable": {"en": "Proof trace", "hi": "प्रमाण-पंक्तियाँ"},
    "AllClear": {"en": "Every line checks out", "hi": "हर पंक्ति सही है"},
}


def _title(component: str, lang: str) -> str:
    table = TITLES.get(component, TITLES["ProofTable"])
    return table.get(lang, table["en"])


def _side_text(eq) -> tuple[str, str]:
    return str(eq.lhs), str(eq.rhs)


def build_visual(verdict: dict, lang: str = "en") -> dict:
    code = verdict.get("code") or "UNCLASSIFIED"
    component = BY_CODE.get(code, "ProofTable")
    lines = verdict.get("lines") or []
    idx = verdict.get("break_index")
    witness = verdict.get("witness") or {}

    if idx is None and verdict.get("all_correct"):
        return {
            "id": "AllClear",
            "lang": lang,
            "title": _title("AllClear", lang),
            "caption": {
                "en": "No break: each line holds the same solution set as the one before it.",
                "hi": "कोई गलती नहीं: हर पंक्ति का हल-समुच्चय पिछली पंक्ति जैसा ही है।",
            }.get(lang, ""),
            "duration_ms": 4200,
            "props": {
                "lines": len(lines),
                "concluded": bool(verdict.get("concluded")),
                "code": "NONE",
            },
            "fallback": "ProofTable",
        }

    prev_raw = ""
    curr_raw = ""
    if idx is not None and idx > 0 and idx - 1 < len(lines):
        prev_raw = lines[idx - 1].get("raw", "")
    if idx is not None and idx < len(lines):
        curr_raw = lines[idx].get("raw", "")

    props: dict = {
        "code": code,
        "breakIndex": idx,
        "previous": prev_raw,
        "current": curr_raw,
    }

    if component == "SignLine":
        props["term"] = _guess_term(prev_raw, curr_raw)
        props["witness"] = witness.get("at", "")
    elif component == "AlgebraTiles":
        a, inner = _split_product(prev_raw)
        props["factor"] = a
        props["inner"] = inner
        props["expectedExpr"] = _expand(a, inner)
        props["got"] = (curr_raw.split("=")[0] or "").strip()
    elif component == "RootLine":
        # Counts only: the value of a root is part of the answer, the count is the lesson.
        props["previousCount"] = witness.get("previous_count", len(witness.get("previous_solutions") or []))
        props["currentCount"] = witness.get("current_count", len(witness.get("current_solutions") or []))
        props["previousRoots"] = witness.get("previous_solutions") or []
        props["currentRoots"] = witness.get("current_solutions") or []
    elif component == "PowerStack":
        e1, e2 = _exponents(prev_raw)
        props["e1"] = e1
        props["e2"] = e2
        props["sum"] = e1 + e2
        props["product"] = e1 * e2
        props["base"] = "x"
    elif component == "BalanceModel":
        props["left"] = (witness.get("current") or {}).get("lhs", "")
        props["right"] = (witness.get("current") or {}).get("rhs", "")
        props["holds"] = (witness.get("current") or {}).get("holds")
    elif component == "UnitDial":
        props["at"] = witness.get("at", "")
    elif component == "ProofTable":
        props["rows"] = [
            {"line": r.get("raw", ""), "status": r.get("status", ""), "index": r.get("index", i)}
            for i, r in enumerate(lines)
        ]

    return {
        "id": component,
        "lang": lang,
        "title": _title(component, lang),
        "caption": CAPTIONS.get(component, CAPTIONS["ProofTable"]).get(lang, CAPTIONS[component]["en"]),
        "duration_ms": 6000,
        "props": props,
        "fallback": "ProofTable",
    }


def _guess_term(prev_raw: str, curr_raw: str) -> str:
    """Best-effort label for the term that moved. Cosmetic only, never used in maths."""
    import re

    match = re.search(r"([+-])\s*(\d*)\s*([a-zA-Z])(?!\s*\^)", prev_raw or "")
    if match:
        sign, coefficient, letter = match.groups()
        return f"{sign}{coefficient}{letter}"
    match = re.search(r"([+-])\s*(\d+)\s*(?=[=,]|$)", prev_raw or "")
    if match:
        return f"{match.group(1)}{match.group(2)}"
    return "-x"


def _split_product(raw: str) -> tuple[str, list[str]]:
    """Read ``4(y + 3)`` into the factor and the terms inside the bracket."""
    import re

    match = re.search(r"(-?\d*)\s*\(([^)]+)\)", raw or "")
    if not match:
        return "", []
    factor = match.group(1) or "1"
    inner = [t.strip().lstrip("+").strip() for t in re.split(r"(?=[+-])", match.group(2)) if t.strip()]
    return factor, inner


def _expand(factor: str, inner: list[str]) -> str:
    """Expand the bracket with SymPy so the expected line is never hand-written."""
    if not factor or not inner:
        return ""
    try:
        import re

        import sympy as sp

        expr = sp.expand(sp.sympify(f"{factor}*({' + '.join(inner)})"))
        text = str(expr)
        text = re.sub(r"(\d)\*([a-zA-Z])", r"\1\2", text)
        return text.replace("**", "^")
    except Exception:  # noqa: BLE001
        return ""


def _exponents(raw: str) -> tuple[int, int]:
    """Read the two powers out of ``x^3 * x^2``."""
    import re

    found = [int(n) for n in re.findall(r"[a-zA-Z]\s*\^\s*(\d+)", raw or "")]
    if len(found) >= 2:
        return found[0], found[1]
    if len(found) == 1:
        return found[0], 2
    return 3, 2
