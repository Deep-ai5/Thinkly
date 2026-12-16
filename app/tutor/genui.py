"""Generative UI: the proof chooses the component.

Selection is a rule (``code -> component``). Parameters come from the verified
expression pair, never from free-form model output. The client renders only
components in its allow-list; unknown ids fall back to ``ProofTable``. A model
may one day fill text slots, but it can never emit UI code.
"""
from __future__ import annotations

import re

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
        "en": "Both sides must stay balanced: apply the exact same change to each pan.",
        "hi": "दोनों पक्ष संतुलित रहने चाहिए: दोनों पलड़ों पर समान संक्रिया करें।",
    },
    "UnitDial": {
        "en": "The same speed, two units. The dial has to turn 3.6 times.",
        "hi": "वही गति, दो इकाइयाँ। डायल 3.6 बार घूमना चाहिए।",
    },
    "KinematicsBridge": {
        "en": "Convert given measurements to SI units (m/s, kg, A) before substituting into physics laws.",
        "hi": "भौतिकी के सूत्र में मान रखने से पहले दी गई इकाइयों को SI (मी/से, किग्रा, A) में बदलें।",
    },
    "QuadraticParabola": {
        "en": "The parabola coefficients (a, b, c) determine its discriminant Δ = b² − 4ac and opening.",
        "hi": "परवलय के गुणांक (a, b, c) इसका विविक्तकर Δ = b² − 4ac और दिशा तय करते हैं।",
    },
    "FreeBodyDiagram": {
        "en": "Balance the applied force, mass in kg, and opposing forces along the axis.",
        "hi": "अक्ष के अनुदिश आरोपित बल, किग्रा में द्रव्यमान और विरोधी बलों को संतुलित करें।",
    },
    "LinearSystemPlot": {
        "en": "Two linear equations meet at a single shared point (x, y) on the plane.",
        "hi": "दो रैखिक समीकरण तल पर एक ही साझा बिंदु (x, y) पर मिलते हैं।",
    },
    "ProofTable": {
        "en": "Every line, checked by substitution. Green holds, red does not.",
        "hi": "हर पंक्ति प्रतिस्थापन से जाँची गई। हरा सही, लाल गलत।",
    },
}

BY_CODE = {
    "SIGN_MOVE": "SignLine",
    "DISTRIBUTION": "AlgebraTiles",
    "SIGN_BRACKET": "AlgebraTiles",
    "ROOT_LOSS": "RootLine",
    "EXPONENT_LAW": "PowerStack",
    "ARITHMETIC": "BalanceModel",
    "ONE_SIDED_OP": "BalanceModel",
    "LIKE_TERMS": "BalanceModel",
    "UNIT_SLIP": "KinematicsBridge",
    "FACTORIZATION": "QuadraticParabola",
    "QUAD_FORMULA_SIGN": "QuadraticParabola",
    "UNCLASSIFIED": "ProofTable",
}

ALLOWLIST = {
    "SignLine",
    "AlgebraTiles",
    "RootLine",
    "PowerStack",
    "BalanceModel",
    "UnitDial",
    "KinematicsBridge",
    "QuadraticParabola",
    "FreeBodyDiagram",
    "LinearSystemPlot",
    "ProofTable",
    "AllClear",
}

TITLES = {
    "SignLine": {"en": "Sign across the equals sign", "hi": "चिह्न '=' के पार"},
    "AlgebraTiles": {"en": "Distribution & bracket signs", "hi": "ब्रैकेट और चिह्न विस्तार"},
    "RootLine": {"en": "Roots on the number line", "hi": "संख्या रेखा पर मूल"},
    "PowerStack": {"en": "The exponent rule", "hi": "घातांक नियम"},
    "BalanceModel": {"en": "The balance scale", "hi": "संतुलन तराज़ू"},
    "UnitDial": {"en": "Unit conversion", "hi": "इकाई परिवर्तन"},
    "KinematicsBridge": {"en": "SI unit conversion bridge", "hi": "SI इकाई रूपांतरण सेतु"},
    "QuadraticParabola": {"en": "Quadratic parabola & discriminant", "hi": "द्विघात परवलय और विविक्तकर"},
    "FreeBodyDiagram": {"en": "Free-body force diagram", "hi": "मुक्त-पिंड बल आरेख"},
    "LinearSystemPlot": {"en": "Linear system intersection", "hi": "रैखिक निकाय प्रतिच्छेदन"},
    "ProofTable": {"en": "Proof trace", "hi": "प्रमाण-पंक्तियाँ"},
    "AllClear": {"en": "Every line checks out", "hi": "हर पंक्ति सही है"},
}


def _title(component: str, lang: str) -> str:
    table = TITLES.get(component, TITLES["ProofTable"])
    return table.get(lang, table["en"])


def _select_component(verdict: dict, prev_raw: str, curr_raw: str, problem: str = "") -> str:
    code = verdict.get("code") or "UNCLASSIFIED"
    domain = (verdict.get("domain") or "").lower()
    syllabus = (verdict.get("syllabus_tag") or "").lower()
    method = (verdict.get("method") or "").lower()
    lines_text = " ".join(
        [
            str(problem or verdict.get("problem") or ""),
            method,
            prev_raw,
            curr_raw,
            *(str(r.get("raw") or "") for r in (verdict.get("lines") or [])),
        ]
    ).lower()

    if domain == "physics" and code != "UNIT_SLIP" and (
        "f =" in lines_text or "f=" in lines_text or "force" in lines_text
    ):
        return "FreeBodyDiagram"

    if code in BY_CODE and code != "UNCLASSIFIED":
        return BY_CODE[code]

    if domain == "physics":
        return "KinematicsBridge"
    if domain == "system" or "linear system" in syllabus or "linsolve" in method:
        return "LinearSystemPlot"
    return BY_CODE.get(code, "ProofTable")


def build_visual(verdict: dict, lang: str = "en", problem: str = "") -> dict:
    code = verdict.get("code") or "UNCLASSIFIED"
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
    elif lines:
        prev_raw = lines[0].get("raw", "")
    if idx is not None and idx < len(lines):
        curr_raw = lines[idx].get("raw", "")

    component = _select_component(verdict, prev_raw, curr_raw, problem=problem)
    if component not in ALLOWLIST:
        component = "ProofTable"

    locked = bool(verdict.get("answer_withheld", True))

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
        props["isSignBracket"] = code == "SIGN_BRACKET"
    elif component == "RootLine":
        # Counts only: the value of a root is part of the answer, the count is the lesson.
        props["previousCount"] = witness.get("previous_count", len(witness.get("previous_solutions") or []))
        props["currentCount"] = witness.get("current_count", len(witness.get("current_solutions") or []))
        props["previousRoots"] = [] if locked else (witness.get("previous_solutions") or [])
        props["currentRoots"] = [] if locked else (witness.get("current_solutions") or [])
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
        props["mode"] = code
    elif component == "KinematicsBridge":
        unit_info = _extract_unit_props(verdict, prev_raw, curr_raw, problem=problem)
        props.update(unit_info)
        props["at"] = witness.get("at", "")
        props["isPhysics"] = True
        props["highlightError"] = True
    elif component == "QuadraticParabola":
        a_coef, b_coef, c_coef, disc = _extract_quadratic_coeffs(
            str(problem or verdict.get("problem") or "") or prev_raw or curr_raw
        )
        # Never include roots in props while Answer Lock is active!
        props.update({
            "a": a_coef,
            "b": b_coef,
            "c": c_coef,
            "discriminant": disc,
            "revealRoots": not locked,
        })
    elif component == "FreeBodyDiagram":
        props.update(_extract_fbd_props(verdict, prev_raw, curr_raw, problem=problem))
        props["isPhysics"] = True
    elif component == "LinearSystemPlot":
        eqs = [s.strip() for s in str(problem or verdict.get("problem") or prev_raw).split(";") if s.strip()]
        props["eq1"] = eqs[0] if len(eqs) > 0 else prev_raw
        props["eq2"] = eqs[1] if len(eqs) > 1 else curr_raw
        props["revealIntersection"] = not locked
    elif component == "ProofTable":
        props["rows"] = [
            {"line": r.get("raw", ""), "status": r.get("status", ""), "index": r.get("index", i)}
            for i, r in enumerate(lines)
        ]

    return {
        "id": component,
        "lang": lang,
        "title": _title(component, lang),
        "caption": CAPTIONS.get(component, CAPTIONS["ProofTable"]).get(lang, CAPTIONS["ProofTable"]["en"]),
        "duration_ms": 6000,
        "props": props,
        "fallback": "ProofTable",
    }


def _guess_term(prev_raw: str, curr_raw: str) -> str:
    """Best-effort label for the term that moved. Cosmetic only, never used in maths."""
    match = re.search(r"([+-])\s*(\d*)\s*([a-zA-Z])(?!\s*\^)", prev_raw or "")
    if match:
        sign, coefficient, letter = match.groups()
        return f"{sign}{coefficient}{letter}"
    match = re.search(r"([+-])\s*(\d+)\s*(?=[=,]|$)", prev_raw or "")
    if match:
        return f"{match.group(1)}{match.group(2)}"
    return "-x"


def _split_product(raw: str) -> tuple[str, list[str]]:
    """Read ``4(y + 3)`` or ``-(x - 2)`` into the factor and the terms inside the bracket."""
    match = re.search(r"(-?\d*)\s*\(([^)]+)\)", raw or "")
    if not match:
        return "", []
    factor = match.group(1) or "1"
    if factor == "-":
        factor = "-1"
    inner = [t.strip().lstrip("+").strip() for t in re.split(r"(?=[+-])", match.group(2)) if t.strip()]
    return factor, inner


def _expand(factor: str, inner: list[str]) -> str:
    """Expand the bracket with SymPy so the expected line is never hand-written."""
    if not factor or not inner:
        return ""
    try:
        import sympy as sp

        expr = sp.expand(sp.sympify(f"{factor}*({' + '.join(inner)})"))
        text = str(expr)
        text = re.sub(r"(\d)\*([a-zA-Z])", r"\1\2", text)
        return text.replace("**", "^")
    except Exception:  # noqa: BLE001
        return ""


def _exponents(raw: str) -> tuple[int, int]:
    """Read the two powers out of ``x^3 * x^2``."""
    found = [int(n) for n in re.findall(r"[a-zA-Z]\s*\^\s*(\d+)", raw or "")]
    if len(found) >= 2:
        return found[0], found[1]
    if len(found) == 1:
        return found[0], 2
    return 3, 2


def _extract_quadratic_coeffs(eq_text: str) -> tuple[float, float, float, float]:
    """Safely extract (a, b, c, discriminant) without computing or exposing roots."""
    try:
        import sympy as sp
        from ..mathcore.parse import parse_equation
        from ..mathcore.solve import symbol_of

        eq = parse_equation(eq_text)
        sym = symbol_of(eq.lhs, eq.rhs)
        poly = sp.Poly(sp.expand(eq.lhs - eq.rhs), sym)
        coeffs = [float(c) for c in poly.all_coeffs()]
        if len(coeffs) == 3:
            a_v, b_v, c_v = coeffs
            return a_v, b_v, c_v, round(b_v**2 - 4 * a_v * c_v, 6)
    except Exception:  # noqa: BLE001
        pass
    return 1.0, -1.0, -6.0, 25.0


def _extract_unit_props(verdict: dict, prev_raw: str, curr_raw: str, problem: str = "") -> dict:
    """Extract unit ratio and measurement labels for KinematicsBridge / UnitDial."""
    text = f"{problem or verdict.get('problem', '')} {prev_raw} {curr_raw}"
    m_kmh = re.search(r"(\d+(?:\.\d+)?)\s*km/h", text, re.I)
    m_g = re.search(r"(\d+(?:\.\d+)?)\s*g\b", text, re.I)
    m_ma = re.search(r"(\d+(?:\.\d+)?)\s*mA\b", text)
    if m_kmh:
        val = float(m_kmh.group(1))
        return {
            "rawValue": val,
            "rawSpeed": val,
            "rawUnit": "km/h",
            "siValue": round(val / 3.6, 4),
            "siSpeed": round(val / 3.6, 4),
            "siUnit": "m/s",
            "unitRatio": 3.6,
        }
    if m_g:
        val = float(m_g.group(1))
        return {
            "rawValue": val,
            "rawUnit": "g",
            "siValue": round(val / 1000.0, 4),
            "siUnit": "kg",
            "unitRatio": 1000.0,
        }
    if m_ma:
        val = float(m_ma.group(1))
        return {
            "rawValue": val,
            "rawUnit": "mA",
            "siValue": round(val / 1000.0, 4),
            "siUnit": "A",
            "unitRatio": 1000.0,
        }
    return {
        "rawValue": 72.0,
        "rawSpeed": 72.0,
        "rawUnit": "km/h",
        "siValue": 20.0,
        "siSpeed": 20.0,
        "siUnit": "m/s",
        "unitRatio": 3.6,
    }


def _extract_fbd_props(verdict: dict, prev_raw: str, curr_raw: str, problem: str = "") -> dict:
    text = f"{problem or verdict.get('problem', '')} {prev_raw} {curr_raw}"
    mass_kg = 5.0
    m_kg = re.search(r"m\s*=\s*(\d+(?:\.\d+)?)\s*kg", text, re.I)
    m_g = re.search(r"m\s*=\s*(\d+(?:\.\d+)?)\s*g\b", text, re.I)
    if m_kg:
        mass_kg = float(m_kg.group(1))
    elif m_g:
        mass_kg = float(m_g.group(1)) / 1000.0
    force_n = 20.0
    m_f = re.search(r"F\s*=\s*(\d+(?:\.\d+)?)\s*N", text, re.I)
    if m_f:
        force_n = float(m_f.group(1))
    return {"massKg": mass_kg, "appliedForceN": force_n, "frictionN": 0.0}
