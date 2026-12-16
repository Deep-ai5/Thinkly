"""The deterministic Class 9-12 & JEE algebra/physics verifier.

No model, network, memory package, or heuristic scoring is used.  Consecutive
equations are equivalent only when their *entire* real solution sets agree.
Bare expressions are supported in a separate polynomial-simplification mode,
where algebraic equality (rather than equality of zero sets) is checked.

An unparseable statement, an unknown solution set, or a change of variable
closes the trusted chain.  Later lines may be shown, but are never used to
manufacture a diagnosis across that gap.
"""
from __future__ import annotations

import math
import re

import sympy as sp

from .classify import (
    CODE_INFO,
    _is_factored_quadratic,
    _nonzero_side_of_zero_eq,
    build_counterfactual,
    classify,
    classify_expression,
)
from .parse import ParseFailure, parse_equation, parse_expr_safe, parse_student_line
from .physics import detect_physics_problem, verify_physics
from .solve import evaluate_line, fmt_number, same_set, solve_set, symbol_of
from .systems import detect_linear_system, verify_linear_system

# Only an explicit assignment can close an equation session.  Rewriting the
# original equation is progress, not an answer.
_ANSWER_FORM = re.compile(r"^\s*[a-zA-Z]\s*=")


def _unsupported(reason: str, parsed: list, anchor_solutions: list[str] | None = None,
                 domain: str = "math", syllabus_tag: str = "Class 10 \u00b7 Algebra") -> dict:
    return {
        "supported": False,
        "reason": f"outside the supported domain ({reason})",
        "break_index": None,
        "code": "UNCLASSIFIED",
        "code_label": CODE_INFO["UNCLASSIFIED"]["en"],
        "confidence": 0.0,
        "witness": None,
        "counterfactual": None,
        "lines": [
            {
                "index": i,
                "raw": p.raw,
                "status": "unverified",
                "note": p.note or "not judged because the problem is unsupported",
                "solutions": [],
            }
            for i, p in enumerate(parsed)
        ],
        "anchor_solutions": anchor_solutions or [],
        "method": "refused: unsupported input",
        "concluded": False,
        "domain": domain,
        "syllabus_tag": syllabus_tag,
    }


def _no_working(anchor_solutions: list[str], domain: str = "math",
                syllabus_tag: str = "Class 10 \u00b7 Algebra") -> dict:
    return {
        "supported": False,
        "reason": "no working was submitted",
        "break_index": None,
        "code": "UNCLASSIFIED",
        "code_label": CODE_INFO["UNCLASSIFIED"]["en"],
        "confidence": 0.0,
        "witness": None,
        "counterfactual": None,
        "lines": [],
        "anchor_solutions": anchor_solutions,
        "method": "nothing to verify",
        "concluded": False,
        "domain": domain,
        "syllabus_tag": syllabus_tag,
    }


def _unverified_result(index: int, parsed_line, note: str) -> dict:
    return {
        "index": index,
        "raw": parsed_line.raw,
        "status": "unverified",
        "note": note,
        "solutions": [],
    }


def _equation_witness(ref_eq, cur_eq, ref_set: dict, cur_set: dict,
                      sym: sp.Symbol, evidence: str) -> dict:
    """Choose a point where the truth values differ, not merely any old root."""
    candidates = [*ref_set["values"], *cur_set["values"], 0.0, 1.0, -1.0, 2.0, -2.0, 3.0, -3.0, 10.0, -10.0, 0.5]
    fallback = candidates[0] if candidates else 0.0
    seen: set[float] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        previous = evaluate_line(ref_eq, sym, candidate)
        current = evaluate_line(cur_eq, sym, candidate)
        if previous["holds"] is not None and current["holds"] is not None \
                and previous["holds"] != current["holds"]:
            return {
                "at": fmt_number(candidate),
                "previous": previous,
                "current": current,
                "previous_solutions": ref_set["symbolic"],
                "current_solutions": cur_set["symbolic"],
                "evidence": evidence,
            }

    # This is a fallback for numerical/domain edge cases.  The verdict still
    # comes from the sets, while holds=None honestly marks an unevaluable point.
    previous = evaluate_line(ref_eq, sym, fallback)
    current = evaluate_line(cur_eq, sym, fallback)
    return {
        "at": fmt_number(fallback),
        "previous": previous,
        "current": current,
        "previous_solutions": ref_set["symbolic"],
        "current_solutions": cur_set["symbolic"],
        "evidence": evidence,
    }


def _has_variable_domain_restriction(statement: sp.Basic) -> bool:
    """Detect variable denominators/radicals that evaluation may have erased."""
    try:
        for node in sp.preorder_traversal(statement):
            if not isinstance(node, sp.Pow) or not node.base.free_symbols:
                continue
            exponent = node.exp
            if exponent.is_negative is True or (exponent.is_Rational and exponent.q != 1):
                return True
    except Exception:  # noqa: BLE001
        return True
    return False


def _raw_real_domain_allows(statement: sp.Basic, sym: sp.Symbol, value: float) -> bool:
    """Check intermediate real denominators/radicals at a numeric candidate."""
    try:
        substitutions = {sym: sp.Float(value)}
        for node in sp.preorder_traversal(statement):
            if not isinstance(node, sp.Pow):
                continue
            base = sp.N(node.base.subs(substitutions), 15)
            if base.is_real is False:
                return False
            numeric_base = float(base)
            exponent = node.exp
            if exponent.is_negative is True and abs(numeric_base) <= 1e-12:
                return False
            if exponent.is_Rational and exponent.q % 2 == 0 and numeric_base < 0:
                return False
        return True
    except Exception:  # noqa: BLE001
        return False


def _domain_checked_set(statement: sp.Basic, raw_statement: sp.Basic | None,
                        sym: sp.Symbol) -> dict:
    """Refuse a solution set that the pre-simplification statement refutes.

    SymPy quite reasonably performs algebraic simplification, but x/x -> 1 and
    sqrt(x)^2 -> x can discard a real-domain restriction before solveset sees
    it.  Finite roots must also satisfy the raw statement.  A real-line result
    with a variable denominator/radical cannot be represented by this verifier's
    finite-set format, so it is conservatively unknown.
    """
    result = solve_set(statement, sym)
    if raw_statement is None or result["kind"] in {"unknown", "empty"}:
        return result
    if result["kind"] == "reals":
        if _has_variable_domain_restriction(raw_statement):
            return {"kind": "unknown", "values": [], "symbolic": []}
        return result
    if result["kind"] != "finite":
        return {"kind": "unknown", "values": [], "symbolic": []}
    for value in result["values"]:
        raw_check = evaluate_line(raw_statement, sym, value)
        if not _raw_real_domain_allows(raw_statement, sym, value) or raw_check["holds"] is not True:
            return {"kind": "unknown", "values": [], "symbolic": []}
    return result


def _polynomial_expression(raw: sp.Expr | None, evaluated: sp.Expr | None) -> bool:
    """Bare-expression mode deliberately excludes domain-changing expressions."""
    if raw is None or evaluated is None:
        return False
    try:
        symbols = sorted(raw.free_symbols | evaluated.free_symbols, key=lambda s: s.name)
        if not symbols:
            return bool(evaluated.is_number and evaluated.is_real is not False)
        if not raw.is_polynomial(*symbols) or not evaluated.is_polynomial(*symbols):
            return False
        # Very large expanded polynomials are outside the intended school
        # domain and can make both expansion and witness generation expensive.
        return sp.Poly(evaluated, *symbols).total_degree() <= 40
    except Exception:  # noqa: BLE001
        return False


def _same_expression(left: sp.Expr, right: sp.Expr) -> bool:
    try:
        return sp.expand(left - right) == 0
    except Exception:  # noqa: BLE001
        return False


def _restated_side(expr: sp.Expr, ref_eq: sp.Eq) -> str | None:
    """Return "lhs" or "rhs" if the bare expression restates a side of ref_eq.

    Restating a side does not change the solution set, so the chain stays
    trusted and the reference equation is unchanged.
    """
    try:
        if sp.expand(expr - ref_eq.lhs) == 0:
            return "lhs"
        if sp.expand(expr - ref_eq.rhs) == 0:
            return "rhs"
    except Exception:  # noqa: BLE001
        return None
    return None


def _expression_values(left: sp.Expr, right: sp.Expr, substitutions: dict) -> dict:
    try:
        lhs = float(sp.N(left.subs(substitutions), 15))
        rhs = float(sp.N(right.subs(substitutions), 15))
        if not math.isfinite(lhs) or not math.isfinite(rhs):
            raise ValueError("non-finite witness")
        holds = abs(lhs - rhs) <= 1e-8 * max(1.0, abs(lhs), abs(rhs))
        return {"holds": holds, "lhs": fmt_number(lhs), "rhs": fmt_number(rhs)}
    except Exception:  # noqa: BLE001
        return {"holds": None, "lhs": "?", "rhs": "?"}


def _expression_witness(ref_expr: sp.Expr, cur_expr: sp.Expr, evidence: str) -> dict:
    symbols = sorted(ref_expr.free_symbols | cur_expr.free_symbols, key=lambda s: s.name)
    candidates = [0, 1, -1, 2, -2, *range(3, 45)]
    fallback = {symbol: sp.Float(0) for symbol in symbols}
    for candidate in candidates:
        substitutions = {
            symbol: sp.Float(candidate + offset)
            for offset, symbol in enumerate(symbols)
        }
        current = _expression_values(ref_expr, cur_expr, substitutions)
        if current["holds"] is False:
            previous = _expression_values(ref_expr, ref_expr, substitutions)
            at = candidate if len(symbols) < 2 else ", ".join(
                f"{symbol}={fmt_number(candidate + offset)}" for offset, symbol in enumerate(symbols)
            )
            return {
                "at": str(at),
                "previous": previous,
                "current": current,
                "previous_solutions": [],
                "current_solutions": [],
                "evidence": evidence,
            }
    return {
        "at": "0",
        "previous": _expression_values(ref_expr, ref_expr, fallback),
        "current": _expression_values(ref_expr, cur_expr, fallback),
        "previous_solutions": [],
        "current_solutions": [],
        "evidence": evidence,
    }


def _math_syllabus_tag(anchor_eq: sp.Basic | None, anchor_raw: sp.Basic | None,
                       anchor_expr: sp.Expr | None, sym: sp.Symbol | None,
                       anchored: bool = False) -> str:
    if anchored:
        return "Class 9-10 \u00b7 Word Problems"
    target = anchor_expr if anchor_expr is not None else (
        anchor_eq.lhs - anchor_eq.rhs if isinstance(anchor_eq, sp.Eq) else None
    )
    raw_target = anchor_raw if anchor_raw is not None else anchor_eq
    if raw_target is not None and raw_target.has(sp.Abs):
        return "Class 11 \u00b7 Absolute Value Equations"
    if raw_target is not None and _has_variable_domain_restriction(raw_target):
        return "Class 11 \u00b7 Radical & Rational Equations"
    if target is not None:
        try:
            s = sym or symbol_of(target)
            expanded = sp.expand(target)
            if expanded.is_polynomial(s):
                deg = sp.Poly(expanded, s).total_degree()
                if anchor_expr is not None:
                    if deg <= 1:
                        return "Class 9 \u00b7 Algebraic Expressions"
                    if deg == 2:
                        return "Class 10 \u00b7 Polynomials"
                    return "Class 11 \u00b7 Polynomials"
                if deg <= 1:
                    return "Class 9 \u00b7 Linear Equations"
                if deg == 2:
                    return "Class 10 \u00b7 Quadratic Equations"
                return "Class 11 \u00b7 Higher-Degree Equations"
        except Exception:  # noqa: BLE001
            pass
    return "Class 10 \u00b7 Algebra"


def _final_response(reason: str, break_index: int | None, code: str, confidence: float,
                    witness: dict | None, results: list[dict], anchor_solutions: list[str],
                    method: str, anchored: bool = False,
                    counterfactual: dict | None = None,
                    domain: str = "math",
                    syllabus_tag: str = "Class 10 \u00b7 Algebra") -> dict:
    all_correct = break_index is None and bool(results) and all(
        result["status"] in ("verified", "answer") for result in results
    )
    concluded = False
    if all_correct and results:
        concluded = bool(_ANSWER_FORM.match(results[-1]["raw"]))
    return {
        "supported": True,
        "reason": reason,
        "break_index": break_index,
        "code": code,
        "code_label": CODE_INFO[code]["en"],
        "confidence": confidence,
        "witness": witness,
        "counterfactual": counterfactual,
        "lines": results,
        "anchor_solutions": anchor_solutions,
        "method": method,
        "all_correct": all_correct,
        "concluded": concluded,
        # True when the *problem* was not an equation and the student's first
        # line was used as the reference. The lines can still be compared with
        # each other, but there is no independently verified answer, so this
        # session is never "solved" and the answer route refuses to reveal.
        "anchored": anchored,
        "domain": domain,
        "syllabus_tag": syllabus_tag,
    }


def _analyze_expressions(anchor_expr: sp.Expr, anchor_raw: sp.Expr, parsed: list,
                         reason: str) -> dict:
    sym = symbol_of(anchor_expr, anchor_raw)
    tag = _math_syllabus_tag(None, None, anchor_expr, sym)
    if not _polynomial_expression(anchor_raw, anchor_expr):
        return _unsupported("bare expressions must be real polynomials of degree at most 40", parsed,
                            syllabus_tag=tag)
    if not parsed:
        return _no_working([], syllabus_tag=tag)

    results: list[dict] = []
    break_index: int | None = None
    code = "UNCLASSIFIED"
    confidence = 0.0
    witness = None
    counterfactual = None
    ref_expr = anchor_expr
    ref_raw_expr = anchor_raw
    trusted = True

    for i, p in enumerate(parsed):
        if break_index is not None:
            if p.kind == "expr" and p.expr is not None and p.set_kind != "unparsed":
                results.append({
                    "index": i, "raw": p.raw, "status": "skipped",
                    "note": "after the first break, not judged", "solutions": [],
                })
            else:
                results.append(_unverified_result(i, p, p.note or "could not parse this line"))
            continue
        if not trusted:
            note = p.note or "after an unverified expression, the chain cannot be checked"
            results.append(_unverified_result(i, p, note))
            continue
        if p.kind != "expr" or p.expr is None or p.set_kind == "unparsed":
            results.append(_unverified_result(i, p, p.note or "expected a bare expression"))
            trusted = False
            continue
        if not _polynomial_expression(p.raw_expr, p.expr):
            results.append(_unverified_result(i, p, "only real polynomial expressions can be compared safely"))
            trusted = False
            continue
        if _same_expression(ref_expr, p.expr):
            results.append({
                "index": i, "raw": p.raw, "status": "verified",
                "note": "algebraically equivalent expression", "solutions": [],
            })
            ref_expr = p.expr
            ref_raw_expr = p.raw_expr
            continue

        break_index = i
        info = classify_expression(ref_expr, p.expr, ref_raw_expr, p.raw_expr, sym)
        code = info["code"]
        confidence = info["confidence"]
        evidence = info["evidence"]
        witness = _expression_witness(ref_expr, p.expr, evidence)
        counterfactual = build_counterfactual(code, p.raw, ref_expr, p.expr, ref_raw_expr, sym)
        results.append({
            "index": i, "raw": p.raw, "status": "incorrect",
            "note": "not algebraically equivalent to the previous expression", "solutions": [],
        })

    # An expression chain has no explicit x=... conclusion, even when every
    # transformation is equivalent.
    response = _final_response(
        reason, break_index, code, confidence, witness, results, [],
        "exact polynomial expression equivalence",
        counterfactual=counterfactual,
        domain="math",
        syllabus_tag=tag,
    )
    response["concluded"] = False
    return response


def analyze(problem: str, lines: list[str]) -> dict:
    """Return the full verdict for a problem and a list of student working lines."""
    lines = [ln for ln in (line.strip() for line in lines) if ln]

    # 1. Physics (1D Kinematics, Dynamics, Momentum/KE, Ohm's Law & Circuits)
    phys_prob = detect_physics_problem(problem)
    if phys_prob is not None:
        return verify_physics(phys_prob, lines)

    # 2. 2-Variable Linear Systems (Class 10 / JEE Foundation)
    sys_prob = detect_linear_system(problem)
    if sys_prob is not None:
        return verify_linear_system(sys_prob, lines)

    # 3. Single-variable Equations, Polynomial Expressions, and Word Problems
    parsed = [parse_student_line(line) for line in lines]

    anchor_eq = None
    anchor_raw = None
    anchor_expr = None
    anchor_raw_expr = None
    anchor_note = ""
    anchored = False
    try:
        anchor_eq = parse_equation(problem)
        try:
            anchor_raw = parse_equation(problem, evaluate=False)
        except Exception:  # noqa: BLE001
            anchor_raw = anchor_eq
    except ParseFailure as exc:
        anchor_note = str(exc)
        # Bare polynomial simplification is unambiguous only when the problem
        # itself is an expression.  Equation-mode bare lines are not guessed to
        # mean either lhs=0 or lhs=rhs.
        try:
            anchor_expr = parse_expr_safe(problem)
            anchor_raw_expr = parse_expr_safe(problem, evaluate=False)
            anchor_note = ""
        except ParseFailure:
            anchor_expr = None
            anchor_raw_expr = None

    if anchor_expr is not None and anchor_raw_expr is not None:
        return _analyze_expressions(anchor_expr, anchor_raw_expr, parsed, anchor_note)

    if anchor_eq is None:
        # Only text that is simply not an equation (a word problem) may fall
        # back to the student's first line. A problem that failed for a
        # mathematical reason - an unknown function, a non-polynomial exponent -
        # is outside the domain and is refused. Anchoring there would let the
        # student's own line become a "verified" answer to an unsupported
        # problem, which defeats both the proof and the gate.
        is_word_problem = (
            anchor_note == "expected exactly one '='"
            and isinstance(problem, str)
            and bool(re.search(r"\s", problem.strip()))
            and not re.search(r"[+\-*/^()<>\[\]!?]", problem)
        )
        if is_word_problem:
            parseable = [p for p in parsed if p.kind == "eq" and p.eq is not None]
            if parseable:
                anchor_eq = parseable[0].eq
                anchor_raw = parseable[0].raw_eq
                anchored = True
                anchor_note = "anchored on the student's first line (problem text was not an equation)"
        if anchor_eq is None:
            return _unsupported(anchor_note or "no equation found", parsed)

    if not parsed:
        return _no_working([])

    symbols = set(anchor_eq.free_symbols)
    if anchor_raw is not None:
        symbols |= set(anchor_raw.free_symbols)
    if len(symbols) > 1:
        return _unsupported("equations must contain exactly one variable", parsed)
    sym = symbol_of(anchor_eq, anchor_raw)
    tag = _math_syllabus_tag(anchor_eq, anchor_raw, None, sym, anchored=anchored)
    anchor_set = _domain_checked_set(anchor_eq, anchor_raw, sym)
    if anchor_set["kind"] == "unknown":
        results = [
            _unverified_result(i, p, "the anchor solution set is unknown; no working was judged")
            for i, p in enumerate(parsed)
        ]
        return _final_response(
            "the anchor solution set could not be determined", None, "UNCLASSIFIED",
            0.0, None, results, [], "solution-set equivalence over the reals",
            domain="math", syllabus_tag=tag,
        )

    results: list[dict] = []
    break_index: int | None = None
    code = "UNCLASSIFIED"
    confidence = 0.0
    witness = None
    counterfactual = None
    ref_eq = anchor_eq
    ref_set = anchor_set
    ref_raw = anchor_raw
    trusted = True

    for i, p in enumerate(parsed):
        if break_index is not None:
            if p.kind == "eq" and p.eq is not None and p.set_kind != "unparsed":
                results.append({
                    "index": i, "raw": p.raw, "status": "skipped",
                    "note": "after the first break, not judged", "solutions": [],
                })
            else:
                results.append(_unverified_result(i, p, p.note or "could not parse this line"))
            continue

        if not trusted:
            note = p.note or "after an unverified line, the chain cannot be checked"
            results.append(_unverified_result(i, p, note))
            continue

        # A bare expression may annotate either side of the last trusted
        # equation (for example, "12" after "x = 12").  It never implicitly
        # means expression=0, and it does not replace the equation reference.
        if p.kind == "expr" and p.expr is not None and p.set_kind != "unparsed":
            side = None
            if isinstance(ref_eq, sp.Eq) and _polynomial_expression(p.raw_expr, p.expr):
                side = _restated_side(p.expr, ref_eq)
            if side is not None:
                results.append({
                    "index": i,
                    "raw": p.raw,
                    "status": "verified",
                    "note": f"restates the {side} of the previous equation; "
                            "the solution set is unchanged",
                    "solutions": [],
                })
                continue
            # Also catch an explicitly factored bare quadratic expression that fails
            # to match an unfactored quadratic equation (e.g. "(x - 2)(x + 3)" for "x^2 - x - 6 = 0").
            if isinstance(ref_eq, sp.Eq) and _polynomial_expression(p.raw_expr, p.expr):
                ref_nonzero = _nonzero_side_of_zero_eq(ref_eq)
                ref_raw_nonzero = _nonzero_side_of_zero_eq(ref_raw) if isinstance(ref_raw, sp.Eq) else ref_nonzero
                if (
                    ref_nonzero is not None
                    and ref_nonzero.is_polynomial(sym)
                    and sp.Poly(sp.expand(ref_nonzero), sym).degree() == 2
                    and not _is_factored_quadratic(ref_raw_nonzero, sym)
                    and _is_factored_quadratic(p.raw_expr, sym)
                ):
                    break_index = i
                    code = "FACTORIZATION"
                    confidence = 0.9
                    evidence = "the proposed factors do not expand to the quadratic"
                    witness = _expression_witness(ref_nonzero, p.expr, evidence)
                    counterfactual = build_counterfactual(code, p.raw, ref_eq, None, ref_raw, sym)
                    results.append({
                        "index": i,
                        "raw": p.raw,
                        "status": "incorrect",
                        "note": "factors do not expand to the previous quadratic expression",
                        "solutions": [],
                    })
                    continue

            results.append(_unverified_result(
                i, p, "bare expression is not a polynomial side of the previous equation"))
            trusted = False
            continue

        if p.kind != "eq" or p.eq is None or p.set_kind == "unparsed":
            results.append(_unverified_result(i, p, p.note or "could not parse this line as an equation"))
            trusted = False
            continue

        statement_symbols = set(p.eq.free_symbols)
        if p.raw_eq is not None:
            statement_symbols |= set(p.raw_eq.free_symbols)
        if not statement_symbols.issubset(symbols):
            results.append(_unverified_result(i, p, "the line changes or adds a variable"))
            trusted = False
            continue

        cur_set = _domain_checked_set(p.eq, p.raw_eq, sym)
        if cur_set["kind"] == "unknown":
            results.append(_unverified_result(i, p, "solution set could not be determined"))
            trusted = False
            continue

        if same_set(ref_set, cur_set):
            results.append({
                "index": i,
                "raw": p.raw,
                "status": "verified",
                "note": "equivalent to the previous line",
                "solutions": cur_set["symbolic"],
            })
            ref_eq, ref_set, ref_raw = p.eq, cur_set, p.raw_eq
            continue

        # Strict set equality also applies to the last line.  A single valid
        # root is not a complete answer to a multi-root problem.
        break_index = i
        info = classify(
            ref_eq, p.eq, ref_set, cur_set, anchor_set, sym,
            prev_raw=ref_raw, curr_raw=p.raw_eq,
        )
        code = info["code"]
        confidence = info["confidence"]
        evidence = info["evidence"]
        witness = _equation_witness(ref_eq, p.eq, ref_set, cur_set, sym, evidence)
        counterfactual = build_counterfactual(code, p.raw, ref_eq, p.eq, ref_raw, sym)
        results.append({
            "index": i,
            "raw": p.raw,
            "status": "incorrect",
            "note": "not equivalent to the previous line",
            "solutions": cur_set["symbolic"],
        })

    return _final_response(
        anchor_note, break_index, code, confidence, witness, results,
        anchor_set["symbolic"], "solution-set equivalence over the reals",
        anchored=anchored,
        counterfactual=counterfactual,
        domain="math",
        syllabus_tag=tag,
    )
