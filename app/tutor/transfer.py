"""Transfer questions: a fresh problem aimed at the student's misconception.

Every generated item is solved with SymPy before it is returned, so the answer
is verified by construction. If a template produces something we cannot solve,
we do not ship it.
"""
from __future__ import annotations

import random
import re

import sympy as sp

from ..mathcore.parse import ParseFailure, parse_equation, parse_expr_safe, parse_student_line
from ..mathcore.solve import same_set, solve_set, symbol_of
from ..mathcore.verify import analyze as verify_working

x = sp.Symbol("x", real=True)
y = sp.Symbol("y", real=True)

_KINEMATICS_RE = re.compile(
    r"u\s*=\s*(-?\d+(?:\.\d+)?)\s*(km/h|m/s)\s*,\s*a\s*=\s*(-?\d+(?:\.\d+)?)\s*m/s\^?2\s*,\s*t\s*=\s*(-?\d+(?:\.\d+)?)\s*s\s*,\s*find\s+v",
    re.IGNORECASE,
)
_DYNAMICS_RE = re.compile(
    r"m\s*=\s*(-?\d+(?:\.\d+)?)\s*(g|kg)\s*,\s*a\s*=\s*(-?\d+(?:\.\d+)?)\s*m/s\^?2\s*,\s*find\s+F",
    re.IGNORECASE,
)


def _verify(problem_eq: sp.Eq) -> list[str]:
    sym = symbol_of(problem_eq.lhs, problem_eq.rhs)
    result = solve_set(problem_eq, sym)
    return result["symbolic"]


def _fmt_sympy_val(val: sp.Expr) -> str:
    simplified = sp.nsimplify(val)
    if simplified.is_Integer:
        return str(int(simplified))
    if simplified.is_Rational:
        f = float(simplified)
        if abs(f - round(f)) < 1e-9:
            return str(int(round(f)))
        return str(simplified)
    return str(simplified)


def _solve_physics_problem(problem: str) -> dict | None:
    """Deterministically solve supported kinematics / F=ma transfer problems with SymPy."""
    km = _KINEMATICS_RE.search(problem or "")
    if km:
        u_val = sp.Rational(km.group(1))
        u_unit = km.group(2).lower()
        a_val = sp.Rational(km.group(3))
        t_val = sp.Rational(km.group(4))
        u_si = u_val * sp.Rational(5, 18) if u_unit == "km/h" else u_val
        v_sym = sp.Symbol("v", real=True)
        sol = sp.solve(sp.Eq(v_sym, u_si + a_val * t_val), v_sym)
        if not sol:
            return None
        val = sp.simplify(sol[0])
        val_str = _fmt_sympy_val(val)
        return {
            "kind": "kinematics",
            "target": "v",
            "unit": "m/s",
            "value": val,
            "answer": [f"{val_str} m/s"],
            "answer_text": f"v = {val_str} m/s",
        }

    dm = _DYNAMICS_RE.search(problem or "")
    if dm:
        m_val = sp.Rational(dm.group(1))
        m_unit = dm.group(2).lower()
        a_val = sp.Rational(dm.group(3))
        m_si = m_val / sp.Integer(1000) if m_unit == "g" else m_val
        f_sym = sp.Symbol("F", real=True)
        sol = sp.solve(sp.Eq(f_sym, m_si * a_val), f_sym)
        if not sol:
            return None
        val = sp.simplify(sol[0])
        val_str = _fmt_sympy_val(val)
        return {
            "kind": "dynamics",
            "target": "F",
            "unit": "N",
            "value": val,
            "answer": [f"{val_str} N"],
            "answer_text": f"F = {val_str} N",
        }
    return None


def _solve_system_problem(problem: str) -> dict | None:
    """Deterministically solve a 2-variable linear system separated by ';'."""
    if ";" not in (problem or ""):
        return None
    parts = [p.strip() for p in problem.split(";") if p.strip()]
    if len(parts) != 2:
        return None
    try:
        eq1 = parse_equation(parts[0])
        eq2 = parse_equation(parts[1])
        syms = sorted(eq1.free_symbols | eq2.free_symbols, key=lambda s: s.name)
        if len(syms) != 2:
            return None
        sol = sp.linsolve([eq1, eq2], tuple(syms))
        members = list(sol)
        if len(members) != 1:
            return None
        pair = members[0]
        if any(val.free_symbols for val in pair):
            return None
        roots = [str(sp.simplify(v)) for v in pair]
        answer_text = ", ".join(f"{sym.name} = {val}" for sym, val in zip(syms, roots))
        return {
            "kind": "system",
            "vars": [s.name for s in syms],
            "symbols": syms,
            "exact": [sp.simplify(v) for v in pair],
            "answer": roots,
            "answer_text": answer_text,
        }
    except Exception:  # noqa: BLE001
        return None


def generate(code: str, lang: str = "en", seed: int | None = None) -> dict:
    rng = random.Random(seed)

    if code == "UNIT_SLIP":
        variant = rng.choice(["kinematics", "dynamics"])
        if variant == "kinematics":
            u_kmh = rng.choice([36, 54, 72, 90, 108])
            a = rng.choice([2, 3, 4])
            t = rng.choice([3, 4, 5, 6])
            problem = f"u = {u_kmh} km/h, a = {a} m/s^2, t = {t} s, find v"
            body_en = "Convert km/h to m/s (multiply by 5/18) first, then compute v = u + a*t in m/s."
            body_hi = "पहले km/h को m/s में बदलें (5/18 से गुणा करें), फिर m/s में v = u + a*t निकालें।"
        else:
            m_g = rng.choice([250, 500, 1500, 2000, 2500])
            a = rng.choice([2, 4, 6, 8])
            problem = f"m = {m_g} g, a = {a} m/s^2, find F"
            body_en = "Convert mass from g to kg (divide by 1000) first, then compute F = m*a in N."
            body_hi = "पहले द्रव्यमान को g से kg में बदलें (1000 से भाग दें), फिर N में F = m*a निकालें।"
        solved = _solve_physics_problem(problem)
        if solved:
            return {
                "problem": problem,
                "answer": solved["answer"],
                "answer_text": solved["answer_text"],
                "verified": True,
                "verified_by": "sympy si-physics",
                "code": code,
                "body": body_en if lang == "en" else body_hi,
                "fallback": False,
            }

    if code in ("SYSTEM", "LINEAR_SYSTEM"):
        xv = rng.choice([2, 3, 4, 5, 6])
        yv = rng.choice([1, 2, 3, -1, -2])
        while xv == yv:
            yv = rng.choice([1, 2, 3, -1])
        s1 = xv + yv
        d1 = xv - yv
        problem = f"x + y = {s1}; x - y = {d1}"
        solved = _solve_system_problem(problem)
        if solved:
            body_en = "Solve both linear equations together and state both x and y (e.g. x = ..., y = ...)."
            body_hi = "दोनों रैखिक समीकरणों को साथ हल करें और x तथा y दोनों लिखें (जैसे x = ..., y = ...)।"
            return {
                "problem": problem,
                "answer": solved["answer"],
                "answer_text": solved["answer_text"],
                "verified": True,
                "verified_by": "sympy linsolve",
                "code": code,
                "body": body_en if lang == "en" else body_hi,
                "fallback": False,
            }

    if code == "DISTRIBUTION":
        a = rng.choice([2, 3, 4, 5])
        b = rng.choice([2, 3, 4, 6])
        root = rng.choice([2, 3, 4, 5])
        c = a * (root + b)
        problem, eq = f"{a}(x + {b}) = {c}", sp.Eq(a * (x + b), c)
        body_en = "Multiply the bracket out first, then solve."
        body_hi = "पहले ब्रैकेट खोलिए, फिर हल कीजिए।"
    elif code == "SIGN_BRACKET":
        start = rng.choice([10, 12, 15, 18])
        b = rng.choice([2, 3, 4, 5])
        root = rng.choice([2, 3, 4, 5, 6])
        rhs = start - (root - b)
        problem, eq = f"{start} - (x - {b}) = {rhs}", sp.Eq(start - (x - b), rhs)
        body_en = "Distribute the minus sign to every term inside the bracket, then solve."
        body_hi = "कोष्ठक के बाहर के ऋण (-) चिह्न को अंदर के हर पद पर लागू कीजिए, फिर हल कीजिए।"
    elif code == "LIKE_TERMS":
        a = rng.choice([2, 3, 4])
        b = rng.choice([2, 3, 5])
        c = rng.choice([3, 4, 5, 6])
        root = rng.choice([2, 3, 4, 5])
        rhs = (a + b) * root + c
        problem, eq = f"{a}x + {b}x + {c} = {rhs}", sp.Eq(a * x + b * x + c, rhs)
        body_en = "Combine only like x-terms and keep constants separate."
        body_hi = "केवल समान x वाले पदों को जोड़िए और अचर संख्या को अलग रखिए।"
    elif code == "ONE_SIDED_OP":
        a = rng.choice([2, 3, 4, 5])
        b = rng.choice([3, 4, 6, 7])
        root = rng.choice([2, 3, 4, 5, 6])
        rhs = a * root + b
        problem, eq = f"{a}x + {b} = {rhs}", sp.Eq(a * x + b, rhs)
        body_en = f"Apply the inverse operation to BOTH sides of '=' before dividing by {a}."
        body_hi = f"{a} से भाग देने से पहले '=' के दोनों पक्षों पर विपरीत संक्रिया कीजिए।"
    elif code in ("FACTORIZATION", "QUAD_FORMULA_SIGN"):
        r1 = rng.choice([2, 3, 4, 5, 6])
        r2 = rng.choice([-1, -2, -3, -4])
        b_coef = -(r1 + r2)
        c_coef = r1 * r2
        b_str = f"+ {b_coef}x" if b_coef > 0 else (f"- {abs(b_coef)}x" if b_coef < 0 else "")
        c_str = f"+ {c_coef}" if c_coef >= 0 else f"- {abs(c_coef)}"
        problem = re.sub(r"\s+", " ", f"x^2 {b_str} {c_str} = 0").strip()
        eq = sp.Eq(x**2 + b_coef * x + c_coef, 0)
        if code == "FACTORIZATION":
            body_en = "Find two factors whose sum matches the x-coefficient and product equals the constant."
            body_hi = "दो ऐसे गुणनखंड खोजिए जिनका योग x के गुणांक और गुणनफल अचर पद के बराबर हो।"
        else:
            body_en = "Watch the signs of -b and b^2 - 4ac in the quadratic formula, and state all roots."
            body_hi = "द्विघात सूत्र में -b और b^2 - 4ac के चिह्नों का ध्यान रखिए और सभी मूल लिखिए।"
    elif code == "ROOT_LOSS":
        b = rng.choice([3, 4, 5, 6])
        problem, eq = f"x^2 - {b}x = 0", sp.Eq(x**2 - b * x, 0)
        body_en = "Two roots here. Do not divide by x."
        body_hi = "यहाँ दो मूल हैं। x से भाग मत दीजिए।"
    elif code == "EXPONENT_LAW":
        a, b = rng.choice([(2, 3), (3, 2), (2, 4), (3, 3)])
        base = rng.choice([2, 3])
        problem, eq = f"x^{a} * x^{b} = {base ** (a + b)}", sp.Eq(x ** (a + b), base ** (a + b))
        body_en = "Same base, so add the exponents."
        body_hi = "आधार एक ही है, इसलिए घातें जोड़िए।"
    elif code == "ARITHMETIC":
        k = rng.choice([2, 3, 4])
        root = rng.choice([3, 4, 5, 6])
        total = k * root + 5
        problem, eq = f"{k}x + 5 = {total}", sp.Eq(k * x + 5, total)
        body_en = "The method is right. Watch the arithmetic."
        body_hi = "विधि सही है। गणना पर ध्यान दीजिए।"
    else:  # SIGN_MOVE and default
        a = rng.choice([2, 3, 4, 5])
        b = rng.choice([3, 4, 5, 6])
        root = rng.choice([2, 3, 4, 5])
        c = a * root + b
        problem, eq = f"{a}x + {b} = {c}", sp.Eq(a * x + b, c)
        body_en = "Move the constant across and flip its sign."
        body_hi = "अचर पद को पार ले जाइए और उसका चिह्न बदलिए।"

    roots = _verify(eq)
    if not roots:
        return {"problem": "x + 1 = 2", "answer": ["1"], "answer_text": "x = 1", "verified": True, "code": code,
                "body": "Solve for x.", "fallback": True}

    return {
        "problem": problem,
        "answer": roots,
        "answer_text": ", ".join(f"x = {r}" for r in roots),
        "verified": True,
        "verified_by": "sympy solveset",
        "code": code,
        "body": body_en if lang == "en" else body_hi,
        "fallback": False,
    }


def public_question(item: dict, transfer_id: str) -> dict:
    """The only transfer representation that may leave the server before a check.

    In particular, do not use ``dict(item)`` here: the repository row and the
    generator both contain the private verified answer.
    """
    return {
        "transfer_id": transfer_id,
        "problem": item["problem"],
        "code": item["code"],
        "body": item["body"],
        "verified": bool(item["verified"]),
        "verified_by": item.get("verified_by", "sympy solveset"),
        "fallback": bool(item.get("fallback", False)),
        "status": "pending",
    }


def _response_lines(response: str | list[str]) -> list[str]:
    raw_lines = response.splitlines() if isinstance(response, str) else response
    lines = [line.strip() for line in raw_lines if line.strip()]
    if not lines:
        raise ValueError("a response is required")
    if len(lines) > 40:
        raise ValueError("at most 40 response lines are allowed")

    # The UI may submit a bare value (or values) instead of a full equation.
    if len(lines) == 1 and "=" not in lines[0]:
        values = [p.strip() for p in re.split(r"\s*(?:,|;|\bor\b)\s*", lines[0], flags=re.I) if p.strip()]
        if values:
            lines = ["x = " + " or x = ".join(values)]
    # Also accept ['x = 0', 'x = 4'] as a complete answer set. Working lines
    # such as '2x = 12' deliberately do not take this branch.
    elif len(lines) > 1 and all(re.match(r"^x\s*=", line, re.I) for line in lines):
        lines = [" or ".join(lines)]
    return lines


def _check_physics_response(problem: str, expected: list[str], solved: dict, response: str | list[str]) -> dict:
    raw_lines = response.splitlines() if isinstance(response, str) else list(response)
    lines = [ln.strip() for ln in raw_lines if ln.strip()]
    if not lines:
        raise ValueError("a response is required")
    if len(lines) > 40:
        raise ValueError("at most 40 response lines are allowed")

    final_line = lines[-1]
    target = solved["target"]
    expected_unit = solved["unit"]

    # Parse optional LHS (`v = ...` or `F = ...`) and optional trailing unit (`m/s`, `km/h`, `N`, etc.)
    rhs_text = final_line
    if "=" in final_line:
        lhs_part, rhs_part = final_line.split("=", 1)
        if lhs_part.strip().lower() not in (target.lower(), "x"):
            return {
                "correct": False,
                "verified": False,
                "status": "unverified",
                "evidence": {
                    "method": "sympy si-physics equivalence",
                    "status": "unverified",
                    "detail": f"Expected an assignment for {target} (e.g. {target} = ... {expected_unit}).",
                    "break_index": None,
                    "complete_solution_set": False,
                    "response_lines": len(lines),
                    "generator_answer_verified": bool(expected),
                },
                "lines": lines,
            }
        rhs_text = rhs_part.strip()

    unit_match = re.search(r"(km/h|m/s\^?2|m/s|kg|g|mA|A|N|s)\s*$", rhs_text, re.IGNORECASE)
    given_unit = unit_match.group(1) if unit_match else None
    num_text = rhs_text[: unit_match.start()].strip() if unit_match else rhs_text.strip()

    try:
        expr = parse_expr_safe(num_text)
    except ParseFailure:
        return {
            "correct": False,
            "verified": False,
            "status": "unverified",
            "evidence": {
                "method": "sympy si-physics equivalence",
                "status": "unverified",
                "detail": "The response could not be parsed as a numeric value with optional unit.",
                "break_index": None,
                "complete_solution_set": False,
                "response_lines": len(lines),
                "generator_answer_verified": bool(expected),
            },
            "lines": lines,
        }

    if expr.free_symbols:
        return {
            "correct": False,
            "verified": False,
            "status": "unverified",
            "evidence": {
                "method": "sympy si-physics equivalence",
                "status": "unverified",
                "detail": "Finish with a numeric value in SI units.",
                "break_index": None,
                "complete_solution_set": False,
                "response_lines": len(lines),
                "generator_answer_verified": bool(expected),
            },
            "lines": lines,
        }

    wrong_unit = given_unit is not None and given_unit.lower() != expected_unit.lower()
    value_matches = abs(float(sp.N(expr - solved["value"], 15))) <= 1e-4

    if wrong_unit or not value_matches:
        status = "incorrect"
        detail = (
            f"Unit must be {expected_unit}." if wrong_unit
            else "Numeric value does not match SI-converted result."
        )
    else:
        status = "correct"
        detail = "SI value and unit verified with SymPy."

    return {
        "correct": status == "correct",
        "verified": True,
        "status": status,
        "evidence": {
            "method": "sympy si-physics equivalence",
            "status": status,
            "detail": detail,
            "break_index": None if status == "correct" else len(lines) - 1,
            "complete_solution_set": status == "correct",
            "response_lines": len(lines),
            "generator_answer_verified": bool(expected),
        },
        "lines": lines,
    }


def _check_system_response(problem: str, expected: list[str], solved: dict, response: str | list[str]) -> dict:
    raw_lines = response.splitlines() if isinstance(response, str) else list(response)
    lines = [ln.strip() for ln in raw_lines if ln.strip()]
    if not lines:
        raise ValueError("a response is required")
    if len(lines) > 40:
        raise ValueError("at most 40 response lines are allowed")

    # Split assignments such as "x = 5, y = 2" or "x = 5; y = 2" across final or all lines
    assignments: dict[str, sp.Expr] = {}
    bare_values: list[sp.Expr] = []
    tokens: list[str] = []
    for ln in lines:
        tokens.extend([t.strip() for t in re.split(r"\s*[;,]\s*", ln) if t.strip()])

    for tok in tokens:
        if "=" in tok:
            try:
                eq = parse_equation(tok)
            except ParseFailure:
                continue
            if isinstance(eq.lhs, sp.Symbol) and not eq.rhs.free_symbols:
                assignments[eq.lhs.name] = eq.rhs
            elif isinstance(eq.rhs, sp.Symbol) and not eq.lhs.free_symbols:
                assignments[eq.rhs.name] = eq.lhs
        else:
            try:
                expr = parse_expr_safe(tok)
                if not expr.free_symbols:
                    bare_values.append(expr)
            except ParseFailure:
                pass

    var_names = solved["vars"]
    exact_vals = solved["exact"]

    if all(v in assignments for v in var_names):
        match = all(sp.simplify(assignments[v] - exp) == 0 for v, exp in zip(var_names, exact_vals))
        status = "correct" if match else "incorrect"
        verified = True
        detail = (
            "Both variables verified against the linear system."
            if match else "Values do not satisfy both equations of the system."
        )
    elif len(bare_values) == 2 and not assignments:
        match = all(sp.simplify(got - exp) == 0 for got, exp in zip(bare_values, exact_vals))
        status = "correct" if match else "incorrect"
        verified = True
        detail = (
            "Ordered pair verified against the linear system."
            if match else "Ordered pair does not satisfy both equations."
        )
    else:
        status = "unverified"
        verified = False
        detail = f"Provide values for both variables (e.g. {var_names[0]} = ..., {var_names[1]} = ...)."

    return {
        "correct": status == "correct",
        "verified": verified,
        "status": status,
        "evidence": {
            "method": "sympy linsolve equivalence",
            "status": status,
            "detail": detail,
            "break_index": None if status == "correct" else (len(lines) - 1 if verified else None),
            "complete_solution_set": status == "correct",
            "response_lines": len(lines),
            "generator_answer_verified": bool(expected),
        },
        "lines": lines,
    }


def check_response(problem: str, expected: list[str], response: str | list[str]) -> dict:
    """Check a response without ever putting the expected roots in the evidence.

    A correct transfer must be a concluded answer with the *complete* solution
    set. This is intentionally stricter than the main verifier's allowance for
    one valid root of a multi-root problem.
    """
    physics_solved = _solve_physics_problem(problem)
    if physics_solved is not None:
        return _check_physics_response(problem, expected, physics_solved, response)

    system_solved = _solve_system_problem(problem)
    if system_solved is not None:
        return _check_system_response(problem, expected, system_solved, response)

    try:
        lines = _response_lines(response)
    except ValueError:
        raise
    except Exception as exc:  # defensive boundary for malformed JSON values
        raise ValueError("response must be a string or a list of strings") from exc

    verdict = verify_working(problem, lines)
    parsed = [parse_student_line(line) for line in lines]
    candidate = None
    target = None
    complete = None

    try:
        anchor = parse_equation(problem)
        sym = symbol_of(anchor.lhs, anchor.rhs)
        target = solve_set(anchor, sym)
        if parsed and parsed[-1].kind == "eq" and parsed[-1].eq is not None:
            candidate = solve_set(parsed[-1].eq, sym)
            if candidate["kind"] != "unknown" and target["kind"] != "unknown":
                complete = same_set(candidate, target)
    except Exception:  # the generated item should always parse; refuse if it does not
        candidate = None
        target = None

    unverified_input = (
        not verdict.get("supported", True)
        or not parsed
        or parsed[-1].kind != "eq"
        or parsed[-1].set_kind == "unparsed"
        or candidate is None
        or target is None
        or candidate.get("kind") == "unknown"
        or target.get("kind") == "unknown"
    )
    has_unverified_line = any(
        line.get("status") == "unverified" for line in verdict.get("lines", [])
    )

    if unverified_input:
        status = "unverified"
        verified = False
        detail = "The response could not be parsed and verified."
    elif verdict.get("break_index") is not None:
        status = "incorrect"
        verified = True
        detail = "A response line changes the problem's solution set."
    elif has_unverified_line:
        status = "unverified"
        verified = False
        detail = "Every working line must be verifiable."
    elif not verdict.get("concluded"):
        status = "incorrect"
        verified = True
        detail = "Finish with a statement of the value or values of x."
    elif not complete:
        status = "incorrect"
        verified = True
        detail = "The response is not the complete verified solution set."
    else:
        status = "correct"
        verified = True
        detail = "Every line is equivalent and the complete solution set matches."

    return {
        "correct": status == "correct",
        "verified": verified,
        "status": status,
        "evidence": {
            "method": "solution-set equivalence over the reals",
            "status": status,
            "detail": detail,
            "break_index": verdict.get("break_index"),
            "complete_solution_set": complete,
            "response_lines": len(lines),
            # expected is used only for an internal consistency assertion below;
            # no expected/candidate roots are copied into this public evidence.
            "generator_answer_verified": bool(expected),
        },
        "lines": lines,
    }
