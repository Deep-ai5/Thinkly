"""Misconception classification by replaying likely corruptions.

The idea is simple and honest: take the last *valid* line, apply a known wrong
transformation to it, and see whether the result reproduces what the student
actually wrote. If it does, we have a named misconception and a mechanical
proof of it. If nothing matches, we say ``UNCLASSIFIED`` and show the raw
witness. We never invent a category to look clever.
"""
from __future__ import annotations

import sympy as sp

CODE_INFO: dict[str, dict[str, str]] = {
    "SIGN_MOVE": {
        "en": "Sign error while moving a term",
        "hi": "पद बदलते समय चिह्न की गलती",
        "concept_en": "when a term crosses the equals sign, its sign must flip",
        "concept_hi": "जब कोई पद '=' के दूसरी ओर जाता है, उसका चिह्न बदलना ज़रूरी है",
    },
    "DISTRIBUTION": {
        "en": "Bracket not multiplied through",
        "hi": "ब्रैकेट का गुणा पूरा नहीं किया",
        "concept_en": "a factor outside a bracket multiplies every term inside it",
        "concept_hi": "ब्रैकेट के बाहर का गुणक अंदर के हर पद से गुणा होता है",
    },
    "EXPONENT_LAW": {
        "en": "Power rule misapplied",
        "hi": "घातांक नियम की गलती",
        "concept_en": "a power of a power multiplies exponents; a product of powers adds them",
        "concept_hi": "घात पर घात हो तो घातें गुणा होती हैं; घातों का गुणनफल हो तो घातें जुड़ती हैं",
    },
    "ROOT_LOSS": {
        "en": "A root was lost",
        "hi": "एक मूल खो गया",
        "concept_en": "dividing both sides by a variable removes one of its solutions",
        "concept_hi": "दोनों पक्षों को चर से भाग देने पर उसका एक हल खो जाता है",
    },
    "ARITHMETIC": {
        "en": "Constant arithmetic slip",
        "hi": "जोड़-घटाव की गलती",
        "concept_en": "the structure is right; only a number was evaluated wrongly",
        "concept_hi": "ढाँचा सही है; केवल एक संख्या की गणना गलत हुई",
    },
    "UNIT_SLIP": {
        "en": "Unit conversion missing",
        "hi": "इकाई बदलनी भूल गए",
        "concept_en": "km/h and m/s differ by a factor of 3.6",
        "concept_hi": "किमी/घंटा और मी/से में 3.6 का अंतर होता है",
    },
    "UNCLASSIFIED": {
        "en": "Unclassified change",
        "hi": "अज्ञात प्रकार की गलती",
        "concept_en": "the two lines are not equivalent, but no known pattern explains it",
        "concept_hi": "दोनों पंक्तियाँ समतुल्य नहीं हैं, पर कोई ज्ञात पैटर्न नहीं मिला",
    },
}

UNIT_FACTORS = (3.6, 1 / 3.6, 1000.0, 1 / 1000.0, 60.0, 1 / 60.0)


def _close(a: sp.Expr, b: sp.Expr) -> bool:
    try:
        if sp.simplify(a - b) == 0:
            return True
    except Exception:  # noqa: BLE001
        pass
    try:
        return sp.expand(a - b) == 0
    except Exception:  # noqa: BLE001
        return False


def _sign_variants(expr: sp.Expr):
    if isinstance(expr, sp.Add):
        for term in expr.args:
            # Only a term carrying the variable is a transpose error; flipping a
            # bare constant is an arithmetic slip, handled separately.
            if not term.free_symbols:
                continue
            yield "SIGN_MOVE", expr - 2 * term


def _distribution_variants(expr: sp.Expr):
    for node in sp.preorder_traversal(expr):
        if isinstance(node, sp.Mul) and len(node.args) >= 2:
            adds = [a for a in node.args if isinstance(a, sp.Add)]
            if not adds:
                continue
            add = adds[0]
            rest = [a for a in node.args if a is not add]
            outside = sp.Mul(*rest)
            terms = list(add.args)
            # only the first term of the bracket received the factor
            yield "DISTRIBUTION", outside * terms[0] + sp.Add(*terms[1:])
            # only the last term received the factor
            yield "DISTRIBUTION", sp.Add(*terms[:-1]) + outside * terms[-1]


def _exponent_variants(expr: sp.Expr):
    for node in sp.preorder_traversal(expr):
        if isinstance(node, sp.Pow) and isinstance(node.base, sp.Pow):
            inner, outer = node.base, node.exp
            yield "EXPONENT_LAW", sp.Pow(inner.base, inner.exp + outer)
        if isinstance(node, sp.Mul):
            pows = [a for a in node.args if isinstance(a, sp.Pow)]
            if len(pows) == 2 and pows[0].base == pows[1].base:
                yield "EXPONENT_LAW", sp.Pow(pows[0].base, pows[0].exp * pows[1].exp)


def _divide_variants(expr: sp.Expr, sym: sp.Symbol):
    yield "ROOT_LOSS", sp.simplify(expr / sym)


def _structural_match(prev_eq: sp.Eq, curr_eq: sp.Eq, sym: sp.Symbol) -> tuple[str, float] | None:
    """Try to rebuild the student's equation from the previous one by a known wrong move."""
    for side_name in ("lhs", "rhs"):
        prev_side = getattr(prev_eq, side_name)
        curr_side = getattr(curr_eq, side_name)
        other_prev = getattr(prev_eq, "rhs" if side_name == "lhs" else "lhs")
        other_curr = getattr(curr_eq, "rhs" if side_name == "lhs" else "lhs")
        if not _close(other_prev, other_curr):
            continue
        generators = (_sign_variants(prev_side), _distribution_variants(prev_side),
                      _exponent_variants(prev_side), _divide_variants(prev_side, sym))
        for gen in generators:
            for code, variant in gen:
                if _close(variant, curr_side):
                    return code, 0.9
    return None


def _only_constant_differs(prev_eq: sp.Eq, curr_eq: sp.Eq, sym: sp.Symbol) -> bool:
    try:
        p = sp.Poly(sp.expand(prev_eq.lhs - prev_eq.rhs), sym)
        q = sp.Poly(sp.expand(curr_eq.lhs - curr_eq.rhs), sym)
    except Exception:  # noqa: BLE001
        return False
    if p.degree() != q.degree():
        return False
    pc, qc = p.all_coeffs(), q.all_coeffs()
    if len(pc) != len(qc):
        return False
    differing = [i for i, (a, b) in enumerate(zip(pc, qc)) if sp.simplify(a - b) != 0]
    return len(differing) == 1 and differing[0] == len(pc) - 1


def _unit_slip(curr_set: dict, anchor_set: dict) -> bool:
    if curr_set["kind"] != "finite" or anchor_set["kind"] != "finite":
        return False
    if len(curr_set["values"]) != 1 or len(anchor_set["values"]) != 1:
        return False
    got, want = curr_set["values"][0], anchor_set["values"][0]
    if abs(want) < 1e-9:
        return False
    ratio = got / want
    return any(abs(ratio - f) < 1e-3 * f for f in UNIT_FACTORS)


def _transpose_match(prev_eq: sp.Eq, curr_eq: sp.Eq) -> bool:
    """A term left one side and arrived on the other *without* changing sign."""
    try:
        delta_l = sp.expand(prev_eq.lhs - curr_eq.lhs)
        if delta_l != 0 and _close(curr_eq.rhs - delta_l, prev_eq.rhs):
            return True
        delta_r = sp.expand(prev_eq.rhs - curr_eq.rhs)
        if delta_r != 0 and _close(curr_eq.lhs - delta_r, prev_eq.lhs):
            return True
    except Exception:  # noqa: BLE001
        return False
    return False


def classify(prev_eq: sp.Basic | None, curr_eq: sp.Basic | None, prev_set: dict, curr_set: dict,
             anchor_set: dict, sym: sp.Symbol,
             prev_raw: sp.Basic | None = None, curr_raw: sp.Basic | None = None) -> dict:
    """Return {'code', 'confidence', 'evidence'}.

    ``prev_eq``/``curr_eq`` are the evaluated forms (used for solving and for the
    transpose check); ``prev_raw``/``curr_raw`` keep brackets and powers intact so
    that distribution and exponent errors survive to be recognised.
    """
    from .solve import is_subset

    if prev_set["kind"] == "finite" and curr_set["kind"] == "finite" and is_subset(curr_set, prev_set):
        lost = [v for v in prev_set["values"] if v not in curr_set["values"]]
        return {
            "code": "ROOT_LOSS",
            "confidence": 0.85,
            "evidence": f"a solution disappeared ({len(lost)} of {len(prev_set['values'])})",
            "evidence_hi": f"एक हल खो गया ({len(lost)} / {len(prev_set['values'])})",
        }

    if _unit_slip(curr_set, anchor_set):
        return {"code": "UNIT_SLIP", "confidence": 0.8, "evidence": "answer off by a unit factor",
                "evidence_hi": "उत्तर इकाई के गुणक से बाहर है"}

    if isinstance(prev_raw, sp.Eq) and isinstance(curr_raw, sp.Eq):
        # Or-of-equations answer sets have no single lhs/rhs to transform.
        # Structure first: brackets and powers are still visible in the raw form
        match = _structural_match(prev_raw, curr_raw, sym)
        if match:
            return {"code": match[0], "confidence": match[1], "evidence": "replayed the transformation",
                    "evidence_hi": "वही रूपांतरण दोहराया गया"}

    if isinstance(prev_eq, sp.Eq) and isinstance(curr_eq, sp.Eq):
        if _transpose_match(prev_eq, curr_eq):
            return {"code": "SIGN_MOVE", "confidence": 0.9,
                    "evidence": "a term crossed the equals sign without flipping",
                    "evidence_hi": "पद '=' के पार गया पर चिह्न नहीं बदला"}
        if _only_constant_differs(prev_eq, curr_eq, sym):
            return {"code": "ARITHMETIC", "confidence": 0.55, "evidence": "only a constant changed",
                    "evidence_hi": "केवल एक अचर बदला"}

    return {"code": "UNCLASSIFIED", "confidence": 0.0, "evidence": "no known pattern matched",
            "evidence_hi": "कोई ज्ञात पैटर्न नहीं मिला"}
