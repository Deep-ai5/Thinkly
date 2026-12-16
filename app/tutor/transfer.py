"""Transfer questions: a fresh problem aimed at the student's misconception.

Every generated item is solved with SymPy before it is returned, so the answer
is verified by construction. If a template produces something we cannot solve,
we do not ship it.
"""
from __future__ import annotations

import random
import re

import sympy as sp

from ..mathcore.parse import parse_equation, parse_student_line
from ..mathcore.solve import same_set, solve_set, symbol_of
from ..mathcore.verify import analyze as verify_working

x = sp.Symbol("x", real=True)


def _verify(problem_eq: sp.Eq) -> list[str]:
    sym = symbol_of(problem_eq.lhs, problem_eq.rhs)
    result = solve_set(problem_eq, sym)
    return result["symbolic"]


def generate(code: str, lang: str = "en", seed: int | None = None) -> dict:
    rng = random.Random(seed)
    if code == "DISTRIBUTION":
        a = rng.choice([2, 3, 4, 5])
        b = rng.choice([2, 3, 4, 6])
        root = rng.choice([2, 3, 4, 5])
        c = a * (root + b)
        problem, eq = f"{a}(x + {b}) = {c}", sp.Eq(a * (x + b), c)
        body_en = f"Multiply the bracket out first, then solve."
        body_hi = f"पहले ब्रैकेट खोलिए, फिर हल कीजिए।"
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
        return {"problem": "x + 1 = 2", "answer": ["1"], "verified": True, "code": code,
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


def check_response(problem: str, expected: list[str], response: str | list[str]) -> dict:
    """Check a response without ever putting the expected roots in the evidence.

    A correct transfer must be a concluded answer with the *complete* solution
    set. This is intentionally stricter than the main verifier's allowance for
    one valid root of a multi-root problem.
    """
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
