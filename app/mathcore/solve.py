"""Solution sets over the reals, compared exactly whenever produced here.

The verifier's entire claim rests on this module: if two lines have different
real solution sets, they are not the same statement, and the student changed
the problem.  An unknown set is never treated as equal to another set.  Floats
are retained only for display, witnesses and legacy dictionary compatibility.
"""
from __future__ import annotations

import sympy as sp

TOL = 1e-9


def symbol_of(*exprs: sp.Expr) -> sp.Symbol | None:
    found: set[sp.Symbol] = set()
    for expr in exprs:
        if expr is None:
            continue
        found |= {s for s in expr.free_symbols if s.is_real is not False}
    if len(found) == 1:
        return next(iter(found))
    if not found:
        return sp.Symbol("x", real=True)
    # Prefer x when several appear (e.g. a constant that parses as a symbol).
    chosen = [s for s in found if s.name == "x"]
    return chosen[0] if chosen else sorted(found, key=lambda s: s.name)[0]


def _numeric(value: sp.Expr) -> float | None:
    try:
        if value.is_real is False or value.free_symbols:
            return None
        f = float(sp.N(value, 15))
    except Exception:  # noqa: BLE001
        return None
    if f != f or f in (float("inf"), float("-inf")):
        return None
    return f


def _unknown() -> dict:
    return {"kind": "unknown", "values": [], "symbolic": []}


def _exact_equal(left: sp.Expr, right: sp.Expr) -> bool:
    if left == right:
        return True
    try:
        return sp.simplify(left - right) == 0
    except Exception:  # noqa: BLE001
        return False


def _finite_from_pairs(pairs: list[tuple[float, str, sp.Expr]]) -> dict:
    """Sort roots for display, but de-duplicate by exact value, not tolerance."""
    pairs.sort(key=lambda pair: pair[0])
    unique: list[tuple[float, str, sp.Expr]] = []
    for value, symbolic, exact in pairs:
        if any(_exact_equal(exact, old_exact) for _, _, old_exact in unique):
            continue
        unique.append((value, symbolic, exact))
    return {
        "kind": "finite",
        "values": [round(value, 12) for value, _, _ in unique],
        "symbolic": [symbolic for _, symbolic, _ in unique],
        "exact": [exact for _, _, exact in unique],
    }


def _union_answer_sets(statements: tuple[sp.Basic, ...], sym: sp.Symbol) -> dict:
    """Solve ``Eq(...) | Eq(...)`` without dropping any alternative."""
    parts = [solve_set(statement, sym) for statement in statements]
    # An unknown branch may contain additional roots, so the union is unknown
    # even when every other branch is finite and numeric.
    if any(part["kind"] == "unknown" for part in parts):
        return _unknown()
    if any(part["kind"] == "reals" for part in parts):
        return {"kind": "reals", "values": [], "symbolic": ["all real"]}

    pairs: list[tuple[float, str, sp.Expr]] = []
    for part in parts:
        if part["kind"] == "finite":
            pairs.extend(zip(part["values"], part["symbolic"], part["exact"]))
    return _finite_from_pairs(pairs) if pairs else {"kind": "empty", "values": [], "symbolic": []}


def solve_set(eq_or_expr, sym: sp.Symbol) -> dict:
    """Return ``kind``, numeric ``values`` and display-ready ``symbolic`` roots.

    ``eq_or_expr`` may be an equation, an expression (interpreted as equal to
    zero by SymPy), or an ``Or`` of equations.  Intervals, conditional sets and
    parametric/non-numeric finite members are reported as unknown rather than
    silently truncated.
    """
    expr = eq_or_expr
    if isinstance(expr, sp.Or):
        try:
            return _union_answer_sets(expr.args, sym)
        except Exception:  # noqa: BLE001
            return _unknown()
    try:
        # Do not reconstruct Eq here: sp.Eq(x, x) would simplify to a Boolean.
        result = sp.solveset(expr, sym, domain=sp.S.Reals)
    except Exception:  # noqa: BLE001
        return _unknown()

    if result is sp.S.Reals or result == sp.S.Reals:
        return {"kind": "reals", "values": [], "symbolic": ["all real"]}
    if result is sp.S.EmptySet or result == sp.S.EmptySet:
        return {"kind": "empty", "values": [], "symbolic": []}

    try:
        members = list(result)
    except (TypeError, AttributeError):
        return _unknown()

    if not members:
        return _unknown()

    pairs: list[tuple[float, str, sp.Expr]] = []
    for member in members:
        value = _numeric(member)
        # Dropping just the members that cannot be represented numerically can
        # turn a larger/parametric set into a convincing but false subset.
        if value is None:
            return _unknown()
        # Do not nsimplify here: with its default tolerance it can replace an
        # exact long rational by a nearby simpler fraction.  Decimal literals
        # are already exact Rationals by the time they reach solveset.
        exact = member
        symbolic = str(member)
        pairs.append((value, symbolic, exact))
    return _finite_from_pairs(pairs)


def same_set(a: dict, b: dict) -> bool:
    if a["kind"] != b["kind"] or a["kind"] == "unknown":
        return False
    if a["kind"] in {"reals", "empty"}:
        return True
    if a["kind"] != "finite":
        return False
    if "exact" in a and "exact" in b:
        if len(a["exact"]) != len(b["exact"]):
            return False
        unmatched = list(b["exact"])
        for exact in a["exact"]:
            match = next((i for i, other in enumerate(unmatched) if _exact_equal(exact, other)), None)
            if match is None:
                return False
            unmatched.pop(match)
        return True
    # Backward compatibility for callers that construct the old dictionary
    # shape themselves.  Sets produced by solve_set always use exact roots.
    if len(a["values"]) != len(b["values"]):
        return False
    for x, y in zip(a["values"], b["values"]):
        if abs(x - y) > 1e-6 * max(1.0, abs(x), abs(y)):
            return False
    return True


def is_subset(small: dict, big: dict) -> bool:
    if small["kind"] != "finite" or big["kind"] != "finite":
        return False
    if not small["values"]:
        return False
    if len(small["values"]) >= len(big["values"]):
        return False
    if "exact" in small and "exact" in big:
        return all(any(_exact_equal(x, y) for y in big["exact"]) for x in small["exact"])
    return all(any(abs(x - y) < 1e-6 * max(1.0, abs(x), abs(y)) for y in big["values"]) for x in small["values"])


def value_in(value: float, target: dict) -> bool:
    if target["kind"] == "reals":
        return True
    if target["kind"] != "finite":
        return False
    return any(abs(value - y) < 1e-6 * max(1.0, abs(value), abs(y)) for y in target["values"])


def evaluate_line(eq: sp.Basic, sym: sp.Symbol, at: float) -> dict:
    """Plug a number into an equation or each branch of an answer set."""
    if isinstance(eq, sp.Or):
        branches = [evaluate_line(arg, sym, at) for arg in eq.args]
        if any(branch["holds"] is True for branch in branches):
            holds: bool | None = True
        elif any(branch["holds"] is None for branch in branches):
            holds = None
        else:
            holds = False
        return {
            "holds": holds,
            "lhs": " or ".join(branch["lhs"] for branch in branches),
            "rhs": " or ".join(branch["rhs"] for branch in branches),
        }
    if not isinstance(eq, sp.Eq):
        return {"holds": None, "lhs": "?", "rhs": "?"}
    try:
        lhs = float(sp.N(eq.lhs.subs(sym, sp.Float(at)), 15))
        rhs = float(sp.N(eq.rhs.subs(sym, sp.Float(at)), 15))
    except Exception:  # noqa: BLE001
        return {"holds": None, "lhs": "?", "rhs": "?"}
    return {
        "holds": abs(lhs - rhs) <= 1e-6 * max(1.0, abs(lhs), abs(rhs)),
        "lhs": _fmt(lhs),
        "rhs": _fmt(rhs),
    }


def _fmt(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.4g}"


def fmt_number(value: float) -> str:
    return _fmt(value)
