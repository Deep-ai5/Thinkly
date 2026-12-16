"""Misconception classification by replaying likely corruptions.

The idea is simple and honest: take the last *valid* line, apply a known wrong
transformation to it, and see whether the result reproduces what the student
actually wrote. If it does, we have a named misconception and a mechanical
proof of it. If nothing matches, we say ``UNCLASSIFIED`` and show the raw
witness. We never invent a category to look clever.
"""
from __future__ import annotations

import re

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
    "SIGN_BRACKET": {
        "en": "Negative sign not distributed through bracket",
        "hi": "कोष्ठक के बाहर का ऋण चिह्न अंदर नहीं गया",
        "concept_en": "a minus sign outside a bracket flips the sign of every term inside",
        "concept_hi": "ब्रैकेट के बाहर का ऋण चिह्न अंदर के हर पद का चिह्न बदलता है",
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
    "LIKE_TERMS": {
        "en": "Unlike terms merged together",
        "hi": "असमान पदों को जोड़ दिया गया",
        "concept_en": "only terms with the exact same variable and power can be added or subtracted",
        "concept_hi": "केवल एक जैसे चर और समान घात वाले पद ही आपस में जुड़ या घट सकते हैं",
    },
    "FACTORIZATION": {
        "en": "Incorrect quadratic factorization",
        "hi": "द्विघात बहुपद के गलत गुणनखंड",
        "concept_en": "the product of the factors must expand back to the original quadratic",
        "concept_hi": "गुणनखंडों को गुणा करने पर मूल द्विघात समीकरण वापस बनना चाहिए",
    },
    "QUAD_FORMULA_SIGN": {
        "en": "Sign slip in the quadratic formula",
        "hi": "द्विघात सूत्र में चिह्न की गलती",
        "concept_en": "verify both -b and -4ac inside (-b +/- sqrt(b^2 - 4ac)) / (2a)",
        "concept_hi": "(-b ± sqrt(b^2 - 4ac)) / (2a) में -b और -4ac दोनों के चिह्न जाँचें",
    },
    "ONE_SIDED_OP": {
        "en": "Operation applied to only one side",
        "hi": "संक्रिया केवल एक पक्ष पर की गई",
        "concept_en": "whatever you do to one side of an equation must be done to the other side too",
        "concept_hi": "समीकरण के एक पक्ष में जो संक्रिया करें, वही दूसरे पक्ष में भी करनी ज़रूरी है",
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


def _fmt_expr(expr: sp.Basic, preserve_order: bool = False) -> str:
    txt = sp.sstr(expr, order="none") if preserve_order else str(expr)
    txt = txt.replace("**", "^")
    return re.sub(r"(\d)\*([a-zA-Z])", r"\1\2", txt)


def _fmt_eq(eq: sp.Eq) -> str:
    return f"{_fmt_expr(eq.lhs)} = {_fmt_expr(eq.rhs)}"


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


def _flatten_mul(node: sp.Mul) -> list[sp.Expr]:
    factors: list[sp.Expr] = []
    for arg in node.args:
        if isinstance(arg, sp.Mul):
            factors.extend(_flatten_mul(arg))
        else:
            factors.append(arg)
    return factors


def _replace_with_context(expr: sp.Expr, builder) -> list[tuple[str, sp.Expr]]:
    """Apply ``builder(node)`` across subexpressions and rebuild enclosing Add/Mul."""
    out: list[tuple[str, sp.Expr]] = list(builder(expr))
    if isinstance(expr, sp.Add):
        args = list(expr.args)
        for idx, arg in enumerate(args):
            for code, rep in _replace_with_context(arg, builder):
                others = [a for j, a in enumerate(args) if j != idx]
                out.append((code, sp.Add(rep, *others)))
    elif isinstance(expr, sp.Mul):
        args = list(expr.args)
        for idx, arg in enumerate(args):
            for code, rep in _replace_with_context(arg, builder):
                others = [a for j, a in enumerate(args) if j != idx]
                out.append((code, sp.Mul(rep, *others)))
    return out


def _sign_bracket_at_node(node: sp.Expr):
    if not isinstance(node, sp.Mul):
        return
    factors = _flatten_mul(node)
    adds = [f for f in factors if isinstance(f, sp.Add)]
    if len(adds) != 1:
        return
    add = adds[0]
    rest = [f for f in factors if f is not add]
    if not rest:
        return
    outside = sp.Mul(*rest)
    num_val = None
    if outside.is_number:
        try:
            num_val = float(sp.N(outside))
        except Exception:  # noqa: BLE001
            num_val = None
    elif isinstance(outside, sp.Mul):
        nums = [a for a in outside.args if a.is_number]
        if nums:
            try:
                num_val = float(sp.N(sp.Mul(*nums)))
            except Exception:  # noqa: BLE001
                num_val = None
    if num_val is None or num_val >= 0:
        return
    terms = list(add.args)
    if len(terms) < 2:
        return
    pos_outside = -outside
    # -(a - b) -> -a - b, or -k*(a - b) -> -k*a - k*b (minus not distributed past first term)
    yield "SIGN_BRACKET", outside * terms[0] + pos_outside * sp.Add(*terms[1:])


def _sign_bracket_variants(expr: sp.Expr):
    return _replace_with_context(expr, _sign_bracket_at_node)


def _distribution_at_node(node: sp.Expr):
    if isinstance(node, sp.Mul) and len(node.args) >= 2:
        adds = [a for a in node.args if isinstance(a, sp.Add)]
        if not adds:
            return
        add = adds[0]
        rest = [a for a in node.args if a is not add]
        outside = sp.Mul(*rest)
        terms = list(add.args)
        if len(terms) < 2:
            return
        # only the first term of the bracket received the factor
        yield "DISTRIBUTION", outside * terms[0] + sp.Add(*terms[1:])
        # only the last term received the factor
        yield "DISTRIBUTION", sp.Add(*terms[:-1]) + outside * terms[-1]


def _distribution_variants(expr: sp.Expr):
    return _replace_with_context(expr, _distribution_at_node)


def _exponent_variants(expr: sp.Expr):
    for node in sp.preorder_traversal(expr):
        if isinstance(node, sp.Pow) and isinstance(node.base, sp.Pow):
            inner, outer = node.base, node.exp
            yield "EXPONENT_LAW", sp.Pow(inner.base, inner.exp + outer)
        if isinstance(node, sp.Mul):
            pows = [a for a in node.args if isinstance(a, sp.Pow)]
            if len(pows) == 2 and pows[0].base == pows[1].base:
                yield "EXPONENT_LAW", sp.Pow(pows[0].base, pows[0].exp * pows[1].exp)


def _like_terms_variants(expr: sp.Expr, sym: sp.Symbol):
    try:
        expanded = sp.expand(expr)
        if not expanded.is_polynomial(sym):
            return
        poly = sp.Poly(expanded, sym)
        terms = [(deg[0], coeff) for deg, coeff in poly.terms() if coeff != 0]
        if len(terms) < 2:
            return
        for i in range(len(terms)):
            d1, c1 = terms[i]
            for j in range(i + 1, len(terms)):
                d2, c2 = terms[j]
                rest = sp.Add(*[c * sym**d for k, (d, c) in enumerate(terms) if k not in (i, j)])
                # terms are sorted descending by degree, so d1 > d2
                yield "LIKE_TERMS", rest + (c1 + c2) * (sym ** d1)
                if d2 > 0:
                    yield "LIKE_TERMS", rest + (c1 + c2) * (sym ** d2)
    except Exception:  # noqa: BLE001
        return


def _divide_variants(expr: sp.Expr, sym: sp.Symbol):
    yield "ROOT_LOSS", sp.simplify(expr / sym)


def _one_sided_op_match(prev_raw_side: sp.Expr, curr_side: sp.Expr) -> bool:
    """True when a variable-bearing side lost a term or was scaled while the other side stayed fixed."""
    if not prev_raw_side.free_symbols:
        return False
    if isinstance(prev_raw_side, sp.Add):
        for term in prev_raw_side.args:
            if _close(sp.expand(prev_raw_side - term), curr_side):
                return True
    if curr_side != 0:
        try:
            ratio = sp.simplify(prev_raw_side / curr_side)
            if ratio.is_number and not ratio.free_symbols and ratio not in (0, 1, -1):
                return True
        except Exception:  # noqa: BLE001
            pass
    return False


def _is_factored_quadratic(raw_expr: sp.Expr | None, sym: sp.Symbol) -> bool:
    if raw_expr is None or not isinstance(raw_expr, sp.Mul):
        return False
    factors = _flatten_mul(raw_expr)
    sym_factors = [f for f in factors if f.has(sym)]
    if len(sym_factors) < 2:
        return False
    try:
        expanded = sp.expand(raw_expr)
        return expanded.is_polynomial(sym) and sp.Poly(expanded, sym).degree() == 2
    except Exception:  # noqa: BLE001
        return False


def _nonzero_side_of_zero_eq(eq: sp.Eq) -> sp.Expr | None:
    if eq.rhs == 0:
        return eq.lhs
    if eq.lhs == 0:
        return eq.rhs
    return None


def _matches_factorization(prev_eq: sp.Eq, prev_raw: sp.Eq | None,
                           curr_eq: sp.Eq, curr_raw: sp.Eq | None, sym: sp.Symbol) -> bool:
    try:
        diff_prev = sp.expand(prev_eq.lhs - prev_eq.rhs)
        if not diff_prev.is_polynomial(sym) or sp.Poly(diff_prev, sym).degree() != 2:
            return False
        curr_side = _nonzero_side_of_zero_eq(curr_raw if curr_raw is not None else curr_eq)
        if curr_side is None or not _is_factored_quadratic(curr_side, sym):
            return False
        prev_side = _nonzero_side_of_zero_eq(prev_raw) if prev_raw is not None else None
        if prev_side is not None and _is_factored_quadratic(prev_side, sym):
            return False
        return not _close(sp.expand(curr_eq.lhs - curr_eq.rhs), diff_prev)
    except Exception:  # noqa: BLE001
        return False


def _extract_candidate_rhs_list(curr_eq: sp.Basic, sym: sp.Symbol) -> list[sp.Expr]:
    items = list(curr_eq.args) if isinstance(curr_eq, sp.Or) else [curr_eq]
    out: list[sp.Expr] = []
    for item in items:
        if not isinstance(item, sp.Eq):
            return []
        if item.lhs == sym and not item.rhs.free_symbols:
            out.append(item.rhs)
        elif item.rhs == sym and not item.lhs.free_symbols:
            out.append(item.lhs)
        else:
            return []
    return out


def _matches_quad_formula_sign(prev_eq: sp.Eq, curr_eq: sp.Basic,
                               prev_raw: sp.Basic | None, curr_raw: sp.Basic | None,
                               sym: sp.Symbol) -> bool:
    try:
        diff_prev = sp.expand(prev_eq.lhs - prev_eq.rhs)
        if not diff_prev.is_polynomial(sym):
            return False
        poly = sp.Poly(diff_prev, sym)
        if poly.degree() != 2:
            return False
        a, b, c = poly.all_coeffs()
        if a == 0:
            return False
        true_roots = [
            (-b + sp.sqrt(b**2 - 4 * a * c)) / (2 * a),
            (-b - sp.sqrt(b**2 - 4 * a * c)) / (2 * a),
        ]
        corrupted = [
            (b + sp.sqrt(b**2 - 4 * a * c)) / (2 * a),
            (b - sp.sqrt(b**2 - 4 * a * c)) / (2 * a),
            (-b + sp.sqrt(b**2 + 4 * a * c)) / (2 * a),
            (-b - sp.sqrt(b**2 + 4 * a * c)) / (2 * a),
        ]
        rhs_list = _extract_candidate_rhs_list(curr_eq, sym)
        if not rhs_list:
            return False
        has_sqrt = bool(curr_raw is not None and any(
            isinstance(n, sp.Pow) and n.exp == sp.Rational(1, 2)
            for n in sp.preorder_traversal(curr_raw)
        ))
        prev_side = _nonzero_side_of_zero_eq(prev_raw) if isinstance(prev_raw, sp.Eq) else None
        prev_factored = _is_factored_quadratic(prev_side, sym)
        if not has_sqrt and prev_factored:
            return False

        matched_corrupted = False
        for val in rhs_list:
            if any(_close(val, tr) for tr in true_roots):
                continue
            if any(_close(val, cr) for cr in corrupted):
                matched_corrupted = True
            else:
                return False
        return matched_corrupted
    except Exception:  # noqa: BLE001
        return False


def _structural_match(prev_eq: sp.Eq, curr_eq: sp.Eq, sym: sp.Symbol) -> tuple[str, float] | None:
    """Try to rebuild the student's equation from the previous one by a known wrong move."""
    for side_name in ("lhs", "rhs"):
        prev_side = getattr(prev_eq, side_name)
        curr_side = getattr(curr_eq, side_name)
        other_prev = getattr(prev_eq, "rhs" if side_name == "lhs" else "lhs")
        other_curr = getattr(curr_eq, "rhs" if side_name == "lhs" else "lhs")
        if not _close(other_prev, other_curr):
            continue
        generators = (
            _sign_bracket_variants(prev_side),
            _sign_variants(prev_side),
            _distribution_variants(prev_side),
            _exponent_variants(prev_side),
            _like_terms_variants(prev_side, sym),
            _divide_variants(prev_side, sym),
        )
        for gen in generators:
            for code, variant in gen:
                if _close(variant, curr_side):
                    return code, 0.9
        if _one_sided_op_match(prev_side, curr_side):
            return "ONE_SIDED_OP", 0.9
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


def classify_expression(prev_expr: sp.Expr, curr_expr: sp.Expr,
                        prev_raw: sp.Expr | None, curr_raw: sp.Expr | None,
                        sym: sp.Symbol) -> dict:
    """Classify a break between two bare expressions."""
    p_ref = prev_raw if prev_raw is not None else prev_expr
    for gen in (
        _sign_bracket_variants(p_ref),
        _distribution_variants(p_ref),
        _exponent_variants(p_ref),
        _like_terms_variants(p_ref, sym),
    ):
        for code, variant in gen:
            if _close(variant, curr_expr):
                return {
                    "code": code,
                    "confidence": 0.9,
                    "evidence": "replayed the transformation",
                    "evidence_hi": "वही रूपांतरण दोहराया गया",
                }
    try:
        ep = sp.expand(prev_expr)
        if ep.is_polynomial(sym) and sp.Poly(ep, sym).degree() == 2 and _is_factored_quadratic(curr_raw, sym):
            if not _is_factored_quadratic(prev_raw, sym):
                return {
                    "code": "FACTORIZATION",
                    "confidence": 0.9,
                    "evidence": "proposed factors do not expand to the quadratic",
                    "evidence_hi": "गुणनखंड मूल द्विघात से मेल नहीं खाते",
                }
    except Exception:  # noqa: BLE001
        pass
    return {
        "code": "UNCLASSIFIED",
        "confidence": 0.0,
        "evidence": "the polynomial expressions are not algebraically equivalent",
        "evidence_hi": "दोनों बहुपद व्यंजक बीजीय रूप से समतुल्य नहीं हैं",
    }


def classify(prev_eq: sp.Basic | None, curr_eq: sp.Basic | None, prev_set: dict, curr_set: dict,
             anchor_set: dict, sym: sp.Symbol,
             prev_raw: sp.Basic | None = None, curr_raw: sp.Basic | None = None) -> dict:
    """Return {'code', 'confidence', 'evidence', 'evidence_hi'}.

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

    if isinstance(prev_eq, sp.Eq) and _matches_quad_formula_sign(prev_eq, curr_eq, prev_raw, curr_raw, sym):
        return {
            "code": "QUAD_FORMULA_SIGN",
            "confidence": 0.9,
            "evidence": "sign slip in quadratic formula (-b or -4ac)",
            "evidence_hi": "द्विघात सूत्र में चिह्न की गलती (-b या -4ac)",
        }

    if isinstance(prev_raw, sp.Eq) and isinstance(curr_raw, sp.Eq):
        # Or-of-equations answer sets have no single lhs/rhs to transform.
        # Structure first: brackets and powers are still visible in the raw form
        match = _structural_match(prev_raw, curr_raw, sym)
        if match:
            return {"code": match[0], "confidence": match[1], "evidence": "replayed the transformation",
                    "evidence_hi": "वही रूपांतरण दोहराया गया"}

    if isinstance(prev_eq, sp.Eq) and isinstance(curr_eq, sp.Eq):
        if _matches_factorization(prev_eq, prev_raw if isinstance(prev_raw, sp.Eq) else None,
                                  curr_eq, curr_raw if isinstance(curr_raw, sp.Eq) else None, sym):
            return {
                "code": "FACTORIZATION",
                "confidence": 0.9,
                "evidence": "the proposed factors do not expand to the quadratic",
                "evidence_hi": "लिखे गए गुणनखंड मूल द्विघात समीकरण नहीं बनाते",
            }
        if _transpose_match(prev_eq, curr_eq):
            return {"code": "SIGN_MOVE", "confidence": 0.9,
                    "evidence": "a term crossed the equals sign without flipping",
                    "evidence_hi": "पद '=' के पार गया पर चिह्न नहीं बदला"}
        if _only_constant_differs(prev_eq, curr_eq, sym):
            return {"code": "ARITHMETIC", "confidence": 0.55, "evidence": "only a constant changed",
                    "evidence_hi": "केवल एक अचर बदला"}

    return {"code": "UNCLASSIFIED", "confidence": 0.0, "evidence": "no known pattern matched",
            "evidence_hi": "कोई ज्ञात पैटर्न नहीं मिला"}


def build_counterfactual(
    code: str,
    student_line: str,
    prev_eq: sp.Basic | None,
    curr_eq: sp.Basic | None,
    prev_raw: sp.Basic | None,
    sym: sp.Symbol | None,
) -> dict:
    """Build an Answer-Lock-safe counterfactual twin for a broken line.

    ``valid_line`` is strictly a local algebraic rewrite of the immediately
    preceding line (or a rule-level repair) and NEVER substitutes or reveals the
    solved root of the whole problem.
    """
    prev_label = _fmt_eq(prev_eq) if isinstance(prev_eq, sp.Eq) else (
        _fmt_eq(prev_raw) if isinstance(prev_raw, sp.Eq) else (
            _fmt_expr(prev_raw) if isinstance(prev_raw, sp.Expr) else ""
        )
    )

    if code == "SIGN_MOVE" and isinstance(prev_eq, sp.Eq) and isinstance(curr_eq, sp.Eq):
        # Never leak solved root if curr_eq is a root assignment after a multi-term/factored eq
        try:
            delta_l = sp.expand(prev_eq.lhs - curr_eq.lhs)
            if delta_l != 0 and _close(curr_eq.rhs - delta_l, prev_eq.rhs):
                new_lhs = sp.simplify(prev_eq.lhs - delta_l)
                # Keep prev_eq.rhs un-evaluated with -delta_l so e.g. 17 + (-5) prints as 17 - 5, not 12
                new_rhs = sp.Add(prev_eq.rhs, -delta_l, evaluate=False)
                return {
                    "student_line": student_line,
                    "valid_line": f"{_fmt_expr(new_lhs)} = {_fmt_expr(new_rhs, preserve_order=True)}",
                    "delta_en": "Flip the sign of the term moved across '='.",
                    "delta_hi": "'=' के पार ले जाने वाले पद का चिह्न बदलें।",
                }
            delta_r = sp.expand(prev_eq.rhs - curr_eq.rhs)
            if delta_r != 0 and _close(curr_eq.lhs - delta_r, prev_eq.lhs):
                new_rhs = sp.simplify(prev_eq.rhs - delta_r)
                new_lhs = sp.Add(prev_eq.lhs, -delta_r, evaluate=False)
                return {
                    "student_line": student_line,
                    "valid_line": f"{_fmt_expr(new_lhs, preserve_order=True)} = {_fmt_expr(new_rhs)}",
                    "delta_en": "Flip the sign of the term moved across '='.",
                    "delta_hi": "'=' के पार ले जाने वाले पद का चिह्न बदलें।",
                }
        except Exception:  # noqa: BLE001
            pass
        return {
            "student_line": student_line,
            "valid_line": "Set each factor = 0 and flip the sign across '='",
            "delta_en": "When moving a term across '=', its sign must flip.",
            "delta_hi": "'=' के पार जाते समय पद का चिह्न बदलना ज़रूरी है।",
        }

    if code in {"DISTRIBUTION", "SIGN_BRACKET"}:
        if isinstance(prev_raw, sp.Eq) and isinstance(curr_eq, sp.Eq):
            lhs_changed = not _close(prev_raw.lhs, curr_eq.lhs)
            if lhs_changed:
                valid = f"{_fmt_expr(sp.expand(prev_raw.lhs))} = {_fmt_expr(prev_raw.rhs)}"
            else:
                valid = f"{_fmt_expr(prev_raw.lhs)} = {_fmt_expr(sp.expand(prev_raw.rhs))}"
            if code == "SIGN_BRACKET":
                return {
                    "student_line": student_line,
                    "valid_line": valid,
                    "delta_en": "Distribute the negative sign to every term inside the bracket.",
                    "delta_hi": "कोष्ठक के बाहर का ऋण चिह्न अंदर के हर पद पर लागू करें।",
                }
            return {
                "student_line": student_line,
                "valid_line": valid,
                "delta_en": "Multiply every term inside the bracket by the outside factor.",
                "delta_hi": "ब्रैकेट के अंदर के हर पद को बाहर के गुणक से गुणा करें।",
            }
        if isinstance(prev_raw, sp.Expr):
            valid = _fmt_expr(sp.expand(prev_raw))
            return {
                "student_line": student_line,
                "valid_line": valid,
                "delta_en": "Distribute the outside factor/sign to every term inside the bracket.",
                "delta_hi": "बाहर का गुणक/चिह्न अंदर के हर पद पर लागू करें।",
            }

    if code == "EXPONENT_LAW" and isinstance(prev_raw, sp.Eq) and isinstance(curr_eq, sp.Eq):
        lhs_changed = not _close(prev_raw.lhs, curr_eq.lhs)
        if lhs_changed:
            valid = f"{_fmt_expr(sp.powsimp(prev_raw.lhs))} = {_fmt_expr(prev_raw.rhs)}"
        else:
            valid = f"{_fmt_expr(prev_raw.lhs)} = {_fmt_expr(sp.powsimp(prev_raw.rhs))}"
        return {
            "student_line": student_line,
            "valid_line": valid,
            "delta_en": "Add exponents when multiplying same bases; multiply exponents for power of a power.",
            "delta_hi": "समान आधार के गुणा में घातें जोड़ें; घात पर घात में घातें गुणा करें।",
        }

    if code == "ROOT_LOSS":
        return {
            "student_line": student_line,
            "valid_line": f"Factor {prev_label} and set each factor equal to 0",
            "delta_en": "Do not divide both sides by the variable; keep all factor equations.",
            "delta_hi": "दोनों पक्षों को चर से भाग न दें; हर गुणनखंड को 0 के बराबर रखें।",
        }

    if code == "LIKE_TERMS":
        v_name = sym.name if sym is not None else "x"
        return {
            "student_line": student_line,
            "valid_line": f"{prev_label} (keep different powers of {v_name} separate)",
            "delta_en": f"Terms with different powers of {v_name} cannot be merged into one term.",
            "delta_hi": f"{v_name} की अलग-अलग घात वाले पदों को आपस में नहीं जोड़ा जा सकता।",
        }

    if code == "FACTORIZATION":
        return {
            "student_line": student_line,
            "valid_line": f"Find factors that expand back to {prev_label}",
            "delta_en": f"Expanding your proposed factors does not reproduce {prev_label}.",
            "delta_hi": f"आपके गुणनखंडों का विस्तार {prev_label} के बराबर नहीं है।",
        }

    if code == "QUAD_FORMULA_SIGN":
        v_name = sym.name if sym is not None else "x"
        return {
            "student_line": student_line,
            "valid_line": f"{v_name} = (-b +/- sqrt(b^2 - 4ac)) / (2a)",
            "delta_en": "Check the signs of -b and -4ac in the quadratic formula.",
            "delta_hi": "द्विघात सूत्र में -b और -4ac के चिह्नों की जाँच करें।",
        }

    if code == "ONE_SIDED_OP" and isinstance(prev_raw, sp.Eq) and isinstance(curr_eq, sp.Eq):
        for side_name, other_name in (("lhs", "rhs"), ("rhs", "lhs")):
            prev_s = getattr(prev_raw, side_name)
            curr_s = getattr(curr_eq, side_name)
            prev_other = getattr(prev_raw, other_name)
            curr_other = getattr(curr_eq, other_name)
            if _close(prev_other, curr_other) and not _close(prev_s, curr_s):
                if isinstance(prev_s, sp.Add):
                    for term in prev_s.args:
                        if _close(sp.expand(prev_s - term), curr_s):
                            bal = sp.Add(prev_other, -term, evaluate=False)
                            lhs_str = _fmt_expr(curr_s) if side_name == "lhs" else _fmt_expr(bal)
                            rhs_str = _fmt_expr(bal) if side_name == "lhs" else _fmt_expr(curr_s)
                            return {
                                "student_line": student_line,
                                "valid_line": f"{lhs_str} = {rhs_str}",
                                "delta_en": "Apply the same subtraction/addition to both sides of '='.",
                                "delta_hi": "'=' के दोनों पक्षों पर समान जोड़/घटाव करें।",
                            }
                if curr_s != 0:
                    try:
                        ratio = sp.simplify(prev_s / curr_s)
                        if ratio.is_number and not ratio.free_symbols and ratio not in (0, 1, -1):
                            bal_str = f"({_fmt_expr(prev_other)}) / {_fmt_expr(ratio)}"
                            lhs_str = _fmt_expr(curr_s) if side_name == "lhs" else bal_str
                            rhs_str = bal_str if side_name == "lhs" else _fmt_expr(curr_s)
                            return {
                                "student_line": student_line,
                                "valid_line": f"{lhs_str} = {rhs_str}",
                                "delta_en": "Divide or multiply both sides of '=' by the same factor.",
                                "delta_hi": "'=' के दोनों पक्षों को एक ही संख्या से भाग या गुणा करें।",
                            }
                    except Exception:  # noqa: BLE001
                        pass

    if code == "ARITHMETIC":
        return {
            "student_line": student_line,
            "valid_line": f"Recompute the constant arithmetic in: {prev_label}",
            "delta_en": "The algebraic structure is right; recompute the constant arithmetic.",
            "delta_hi": "बीजीय ढाँचा सही है; केवल अचर संख्या की गणना दोबारा करें।",
        }

    return {
        "student_line": student_line,
        "valid_line": f"Write an equivalent transformation of: {prev_label}" if prev_label else "Check equivalence with the previous line",
        "delta_en": "This step is not equivalent to the previous verified line.",
        "delta_hi": "यह चरण पिछली सत्यापित पंक्ति के समतुल्य नहीं है।",
    }
