"""Deterministic 2-variable linear system verifier (Class 10 / JEE Foundation).

Solves 2-variable linear systems via SymPy ``linsolve`` and checks student
intermediate linear combinations, partial 1-variable derivations, and final
2-variable solutions.
No LLM, network, memory, or tutor imports.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import sympy as sp

from .classify import CODE_INFO, _close, _sign_variants, _transpose_match
from .parse import ParseFailure, parse_equation, parse_student_line
from .solve import fmt_number

_SYSTEM_PREFIX_RE = re.compile(
    r"^(?:solve(?:\s+the\s+system)?|find\s+[a-z,\s]+\s+for|system)\s*[:.]?\s*",
    re.IGNORECASE,
)


@dataclass
class LinearSystemProblem:
    eq1: sp.Eq
    eq2: sp.Eq
    raw_eq1: sp.Eq
    raw_eq2: sp.Eq
    vars: tuple[sp.Symbol, sp.Symbol]
    sol_map: dict[sp.Symbol, sp.Expr]
    canonical_text: str


def _fmt_expr(expr: sp.Basic) -> str:
    txt = sp.sstr(expr, order="none").replace("**", "^")
    return re.sub(r"(\d)\*([a-zA-Z])", r"\1\2", txt)


def _fmt_eq(eq: sp.Eq) -> str:
    return f"{_fmt_expr(eq.lhs)} = {_fmt_expr(eq.rhs)}"


def _split_system_equations(problem: str) -> list[str] | None:
    if not isinstance(problem, str) or problem.count("=") < 2:
        return None
    cleaned = _SYSTEM_PREFIX_RE.sub("", problem.strip())
    parts = [p.strip() for p in re.split(r"\s*;\s*|\n+|\s+\band\b\s+", cleaned, flags=re.IGNORECASE) if p.strip()]
    if len(parts) == 1 and "," in parts[0]:
        comma_parts = [p.strip() for p in parts[0].split(",") if p.strip()]
        if len(comma_parts) == 2 and all("=" in p for p in comma_parts):
            parts = comma_parts
    if len(parts) != 2 or not all(p.count("=") == 1 for p in parts):
        return None
    return parts


def detect_linear_system(problem: str) -> LinearSystemProblem | None:
    """Detect a 2-variable linear system and solve it via SymPy linsolve."""
    parts = _split_system_equations(problem)
    if parts is None:
        return None
    try:
        eq1 = parse_equation(parts[0])
        eq2 = parse_equation(parts[1])
        raw_eq1 = parse_equation(parts[0], evaluate=False)
        raw_eq2 = parse_equation(parts[1], evaluate=False)
    except ParseFailure:
        return None

    all_syms = sorted(eq1.free_symbols | eq2.free_symbols, key=lambda s: s.name)
    if len(all_syms) != 2:
        return None
    v1, v2 = all_syms[0], all_syms[1]

    try:
        d1 = sp.expand(eq1.lhs - eq1.rhs)
        d2 = sp.expand(eq2.lhs - eq2.rhs)
        if not d1.is_polynomial(v1, v2) or not d2.is_polynomial(v1, v2):
            return None
        p1 = sp.Poly(d1, v1, v2)
        p2 = sp.Poly(d2, v1, v2)
        if p1.total_degree() != 1 or p2.total_degree() != 1:
            return None
        sol_set = sp.linsolve([eq1, eq2], (v1, v2))
        sols = list(sol_set)
        if len(sols) != 1:
            return None
        r1, r2 = sols[0]
        if r1.free_symbols or r2.free_symbols:
            return None
    except Exception:  # noqa: BLE001
        return None

    return LinearSystemProblem(
        eq1=eq1,
        eq2=eq2,
        raw_eq1=raw_eq1,
        raw_eq2=raw_eq2,
        vars=(v1, v2),
        sol_map={v1: sp.simplify(r1), v2: sp.simplify(r2)},
        canonical_text=f"{parts[0]}; {parts[1]}",
    )


def _eval_side(expr: sp.Expr, sol_map: dict[sp.Symbol, sp.Expr]) -> str:
    try:
        val = float(sp.N(expr.subs(sol_map), 15))
        return fmt_number(val)
    except Exception:  # noqa: BLE001
        return "?"


def _extract_assignment(eq: sp.Eq, valid_vars: tuple[sp.Symbol, sp.Symbol]) -> tuple[sp.Symbol, sp.Expr] | None:
    if isinstance(eq.lhs, sp.Symbol) and eq.lhs in valid_vars and not eq.rhs.free_symbols:
        return eq.lhs, sp.simplify(eq.rhs)
    if isinstance(eq.rhs, sp.Symbol) and eq.rhs in valid_vars and not eq.lhs.free_symbols:
        return eq.rhs, sp.simplify(eq.lhs)
    return None


def _only_constant_differs_2var(prev_eq: sp.Eq, curr_eq: sp.Eq, v1: sp.Symbol, v2: sp.Symbol) -> bool:
    try:
        p = sp.Poly(sp.expand(prev_eq.lhs - prev_eq.rhs), v1, v2)
        q = sp.Poly(sp.expand(curr_eq.lhs - curr_eq.rhs), v1, v2)
        diff = p - q
        return diff.total_degree() == 0 and diff != 0
    except Exception:  # noqa: BLE001
        return False


def _linear_comb_const_slip(sys_prob: LinearSystemProblem, curr_eq: sp.Eq) -> bool:
    """True when curr_eq has exact variable combination alpha*eq1 + beta*eq2 with only constant wrong."""
    v1, v2 = sys_prob.vars
    try:
        diff = sp.expand(curr_eq.lhs - curr_eq.rhs)
        if not diff.is_polynomial(v1, v2):
            return False
        pc = sp.Poly(diff, v1, v2)
        if pc.total_degree() != 1:
            return False
        p1 = sp.Poly(sp.expand(sys_prob.eq1.lhs - sys_prob.eq1.rhs), v1, v2)
        p2 = sp.Poly(sp.expand(sys_prob.eq2.lhs - sys_prob.eq2.rhs), v1, v2)
        a1, b1, c1 = p1.coeff_monomial(v1), p1.coeff_monomial(v2), p1.coeff_monomial(1)
        a2, b2, c2 = p2.coeff_monomial(v1), p2.coeff_monomial(v2), p2.coeff_monomial(1)
        ac, bc, cc = pc.coeff_monomial(v1), pc.coeff_monomial(v2), pc.coeff_monomial(1)
        det = a1 * b2 - a2 * b1
        if det == 0:
            return False
        alpha = sp.simplify((ac * b2 - a2 * bc) / det)
        beta = sp.simplify((a1 * bc - ac * b1) / det)
        if alpha == 0 and beta == 0:
            return False
        expected_c = sp.simplify(alpha * c1 + beta * c2)
        return sp.simplify(expected_c - cc) != 0
    except Exception:  # noqa: BLE001
        return False


def _classify_system_break(
    sys_prob: LinearSystemProblem,
    prev_eq: sp.Eq | None,
    prev_raw: sp.Eq | None,
    curr_eq: sp.Eq,
    curr_raw: sp.Eq | None,
    assigned_pairs: list[tuple[sp.Symbol, sp.Expr]] | None = None,
) -> tuple[str, float, str]:
    v1, v2 = sys_prob.vars

    if assigned_pairs:
        for sym, val in assigned_pairs:
            true_val = sys_prob.sol_map[sym]
            if true_val != 0 and sp.simplify(val + true_val) == 0:
                return "SIGN_MOVE", 0.9, "variable value has the opposite sign"
        return "ARITHMETIC", 0.75, "assigned variable value does not satisfy the system"

    single = _extract_assignment(curr_eq, (v1, v2))
    if single is not None:
        sym, val = single
        true_val = sys_prob.sol_map[sym]
        if true_val != 0 and sp.simplify(val + true_val) == 0:
            return "SIGN_MOVE", 0.9, "variable value has the opposite sign"

    # Check transpose / sign error against prev_eq or either anchor equation
    refs = []
    if prev_eq is not None:
        refs.append((prev_eq, prev_raw))
    refs.extend([(sys_prob.eq1, sys_prob.raw_eq1), (sys_prob.eq2, sys_prob.raw_eq2)])

    for ref_eq, ref_raw in refs:
        if _transpose_match(ref_eq, curr_eq):
            return "SIGN_MOVE", 0.9, "a term crossed the equals sign without flipping"
        if ref_raw is not None and curr_raw is not None:
            for side_name in ("lhs", "rhs"):
                other = "rhs" if side_name == "lhs" else "lhs"
                if _close(getattr(ref_raw, other), getattr(curr_raw, other)):
                    for code, variant in _sign_variants(getattr(ref_raw, side_name)):
                        if _close(variant, getattr(curr_raw, side_name)):
                            return code, 0.9, "a variable term sign flipped incorrectly"

    if single is not None:
        return "ARITHMETIC", 0.7, "derived variable value does not satisfy the system"

    if prev_eq is not None and _only_constant_differs_2var(prev_eq, curr_eq, v1, v2):
        return "ARITHMETIC", 0.7, "only a constant changed between equations"

    if _linear_comb_const_slip(sys_prob, curr_eq):
        return "ARITHMETIC", 0.7, "linear combination of variables is right, constant arithmetic slipped"

    return "UNCLASSIFIED", 0.0, "equation does not hold at the shared intersection of the system"


def _system_counterfactual(
    sys_prob: LinearSystemProblem,
    code: str,
    student_line: str,
    prev_eq: sp.Eq | None,
    curr_eq: sp.Eq | None,
) -> dict:
    """Build an Answer-Lock-safe counterfactual twin (never leaks the solved roots)."""
    if code == "SIGN_MOVE" and prev_eq is not None and curr_eq is not None:
        # Only construct local algebraic rewrite when both variables remain (never leak solved root!)
        try:
            delta_l = sp.expand(prev_eq.lhs - curr_eq.lhs)
            if delta_l != 0 and _close(curr_eq.rhs - delta_l, prev_eq.rhs):
                new_lhs = sp.simplify(prev_eq.lhs - delta_l)
                new_rhs = sp.Add(prev_eq.rhs, -delta_l, evaluate=False)
                if new_lhs.free_symbols | new_rhs.free_symbols == set(sys_prob.vars):
                    valid = f"{_fmt_expr(new_lhs)} = {_fmt_expr(new_rhs)}"
                    return {
                        "student_line": student_line,
                        "valid_line": valid,
                        "delta_en": "Flip the sign of the term moved across '='.",
                        "delta_hi": "'=' के पार ले जाने वाले पद का चिह्न बदलें।",
                    }
        except Exception:  # noqa: BLE001
            pass
        return {
            "student_line": student_line,
            "valid_line": "Flip the sign when moving a term across '='",
            "delta_en": "A term crossed '=' or changed sign incorrectly.",
            "delta_hi": "'=' के पार जाने पर पद का चिह्न बदलना आवश्यक है।",
        }
    if code == "ARITHMETIC":
        return {
            "student_line": student_line,
            "valid_line": f"Recompute the constant arithmetic when combining ({sys_prob.canonical_text})",
            "delta_en": "The variable coefficients match, but the constant calculation does not.",
            "delta_hi": "चरों के गुणांक ठीक हैं, पर अचर संख्या की गणना गलत हुई है।",
        }
    return {
        "student_line": student_line,
        "valid_line": f"Combine equations from ({sys_prob.canonical_text}) preserving both sides",
        "delta_en": f"This step is not satisfied by the shared solution of ({sys_prob.canonical_text}).",
        "delta_hi": f"यह चरण ({sys_prob.canonical_text}) के साझा हल को संतुष्ट नहीं करता।",
    }


def verify_linear_system(sys_prob: LinearSystemProblem, lines: list[str]) -> dict:
    """Verify student working lines against a 2-variable linear system."""
    v1, v2 = sys_prob.vars
    r1, r2 = sys_prob.sol_map[v1], sys_prob.sol_map[v2]
    anchor_sol_str = f"{v1.name} = {_fmt_expr(r1)}, {v2.name} = {_fmt_expr(r2)}"

    if not lines:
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
            "anchor_solutions": [anchor_sol_str],
            "method": "nothing to verify",
            "concluded": False,
            "domain": "math",
            "syllabus_tag": "Class 10 \u00b7 Linear Systems",
        }

    results: list[dict] = []
    break_index: int | None = None
    code = "UNCLASSIFIED"
    confidence = 0.0
    witness = None
    counterfactual = None
    trusted = True
    prev_eq: sp.Eq | None = None
    prev_raw: sp.Eq | None = None
    derived_vars: set[sp.Symbol] = set()
    concluded_on_last = False

    for i, raw in enumerate(lines):
        if break_index is not None:
            results.append({
                "index": i,
                "raw": raw,
                "status": "skipped" if "=" in raw else "unverified",
                "note": "after the first break, not judged",
                "solutions": [],
            })
            continue
        if not trusted:
            results.append({
                "index": i,
                "raw": raw,
                "status": "unverified",
                "note": "after an unverified line, the chain cannot be checked",
                "solutions": [],
            })
            continue

        # Check multi-assignment line: "x = 3, y = 1" or "x = 3 and y = 1" or "x = 3; y = 1"
        multi_parts = [
            p.strip()
            for p in re.split(r"\s*,\s*|\s*;\s*|\s+\band\b\s+", raw.strip(), flags=re.IGNORECASE)
            if p.strip()
        ]
        if len(multi_parts) >= 2 and all("=" in p for p in multi_parts):
            parsed_pairs: list[tuple[sp.Symbol, sp.Expr, sp.Eq]] = []
            parse_ok = True
            for part in multi_parts:
                try:
                    eq = parse_equation(part)
                except ParseFailure:
                    parse_ok = False
                    break
                pair = _extract_assignment(eq, (v1, v2))
                if pair is None:
                    parse_ok = False
                    break
                parsed_pairs.append((pair[0], pair[1], eq))

            if not parse_ok:
                results.append({"index": i, "raw": raw, "status": "unverified",
                                "note": "could not parse multi-variable solution line", "solutions": []})
                trusted = False
                continue

            all_match = all(sp.simplify(val - sys_prob.sol_map[sym]) == 0 for sym, val, _ in parsed_pairs)
            assigned_syms = {sym for sym, _, _ in parsed_pairs}
            if all_match:
                derived_vars |= assigned_syms
                both = {v1, v2}.issubset(derived_vars)
                concluded_on_last = both
                results.append({
                    "index": i,
                    "raw": raw,
                    "status": "verified",
                    "note": "verified solution pair" if both else "verified partial assignment",
                    "solutions": [anchor_sol_str] if both else [f"{sym.name} = {_fmt_expr(val)}" for sym, val, _ in parsed_pairs],
                })
                continue

            break_index = i
            bad_eq = next(eq for sym, val, eq in parsed_pairs if sp.simplify(val - sys_prob.sol_map[sym]) != 0)
            code, confidence, evidence = _classify_system_break(
                sys_prob, prev_eq, prev_raw, bad_eq, None,
                assigned_pairs=[(sym, val) for sym, val, _ in parsed_pairs],
            )
            ref_eval_eq = prev_eq if prev_eq is not None else sys_prob.eq1
            witness = {
                "at": f"{v1.name}={_fmt_expr(r1)}, {v2.name}={_fmt_expr(r2)}",
                "previous": {
                    "holds": True,
                    "lhs": _eval_side(ref_eval_eq.lhs, sys_prob.sol_map),
                    "rhs": _eval_side(ref_eval_eq.rhs, sys_prob.sol_map),
                },
                "current": {
                    "holds": False,
                    "lhs": _eval_side(bad_eq.lhs, sys_prob.sol_map),
                    "rhs": _eval_side(bad_eq.rhs, sys_prob.sol_map),
                },
                "previous_solutions": [anchor_sol_str],
                "current_solutions": [],
                "evidence": evidence,
            }
            counterfactual = _system_counterfactual(sys_prob, code, raw, prev_eq, bad_eq)
            results.append({
                "index": i,
                "raw": raw,
                "status": "incorrect",
                "note": "solution values do not satisfy the linear system",
                "solutions": [],
            })
            continue

        # Single line parsed with standard safe parser
        p = parse_student_line(raw)
        if p.set_kind == "unparsed":
            results.append({"index": i, "raw": raw, "status": "unverified",
                            "note": p.note or "could not parse this line", "solutions": []})
            trusted = False
            continue

        if p.kind == "expr" and p.expr is not None:
            if prev_eq is not None and (
                _close(p.expr, prev_eq.lhs) or _close(p.expr, prev_eq.rhs)
            ):
                results.append({"index": i, "raw": raw, "status": "verified",
                                "note": "restates a side of the previous equation", "solutions": []})
                concluded_on_last = False
                continue
            results.append({"index": i, "raw": raw, "status": "unverified",
                            "note": "bare expression is not a restated side", "solutions": []})
            trusted = False
            continue

        if p.kind != "eq" or not isinstance(p.eq, sp.Eq):
            results.append({"index": i, "raw": raw, "status": "unverified",
                            "note": "expected a single equation or assignment", "solutions": []})
            trusted = False
            continue

        syms = set(p.eq.free_symbols)
        if p.raw_eq is not None:
            syms |= set(p.raw_eq.free_symbols)
        if not syms.issubset({v1, v2}):
            results.append({"index": i, "raw": raw, "status": "unverified",
                            "note": "the line changes or adds a variable", "solutions": []})
            trusted = False
            continue

        diff = sp.expand(p.eq.lhs - p.eq.rhs)
        is_tautology = sp.simplify(diff) == 0
        at_sol = sp.simplify(diff.subs(sys_prob.sol_map)) == 0

        if at_sol and not is_tautology:
            single = _extract_assignment(p.eq, (v1, v2))
            if single is not None:
                derived_vars.add(single[0])
                both = {v1, v2}.issubset(derived_vars)
                concluded_on_last = both
                results.append({
                    "index": i,
                    "raw": raw,
                    "status": "verified",
                    "note": "verified partial 1-variable derivation" if not both else "verified solution",
                    "solutions": [anchor_sol_str] if both else [f"{single[0].name} = {_fmt_expr(single[1])}"],
                })
            else:
                concluded_on_last = False
                results.append({
                    "index": i,
                    "raw": raw,
                    "status": "verified",
                    "note": "equation satisfied by the system solution",
                    "solutions": [],
                })
            prev_eq = p.eq
            prev_raw = p.raw_eq if isinstance(p.raw_eq, sp.Eq) else p.eq
            continue

        break_index = i
        concluded_on_last = False
        code, confidence, evidence = _classify_system_break(
            sys_prob, prev_eq, prev_raw, p.eq,
            p.raw_eq if isinstance(p.raw_eq, sp.Eq) else p.eq,
        )
        ref_eval_eq = prev_eq if prev_eq is not None else sys_prob.eq1
        witness = {
            "at": f"{v1.name}={_fmt_expr(r1)}, {v2.name}={_fmt_expr(r2)}",
            "previous": {
                "holds": True,
                "lhs": _eval_side(ref_eval_eq.lhs, sys_prob.sol_map),
                "rhs": _eval_side(ref_eval_eq.rhs, sys_prob.sol_map),
            },
            "current": {
                "holds": False,
                "lhs": _eval_side(p.eq.lhs, sys_prob.sol_map),
                "rhs": _eval_side(p.eq.rhs, sys_prob.sol_map),
            },
            "previous_solutions": [anchor_sol_str],
            "current_solutions": [],
            "evidence": evidence,
        }
        counterfactual = _system_counterfactual(sys_prob, code, raw, prev_eq, p.eq)
        results.append({
            "index": i,
            "raw": raw,
            "status": "incorrect",
            "note": "equation does not hold for the system solution",
            "solutions": [],
        })

    all_correct = break_index is None and bool(results) and all(
        r["status"] == "verified" for r in results
    )
    concluded = bool(all_correct and concluded_on_last)
    return {
        "supported": True,
        "reason": "",
        "break_index": break_index,
        "code": code,
        "code_label": CODE_INFO[code]["en"],
        "confidence": confidence,
        "witness": witness,
        "counterfactual": counterfactual,
        "lines": results,
        "anchor_solutions": [anchor_sol_str],
        "method": "2-variable linear system verification via linsolve",
        "all_correct": all_correct,
        "concluded": concluded,
        "anchored": False,
        "domain": "math",
        "syllabus_tag": "Class 10 \u00b7 Linear Systems",
    }
