"""The verifier.

Read the whole file. There is no model, no network, no heuristic scoring, and no
import of the memory or narrator packages. That is the point: this module is the
only authority on mathematical truth in the product, and it is deterministic.

Proof strategy: two consecutive lines of working are *equivalent* when they have
the same real solution set. The first pair that differs is the exact step the
student broke. Every break ships with a witness value a human can check by hand.
"""
from __future__ import annotations

import re

import sympy as sp

from .classify import CODE_INFO, classify
from .parse import ParseFailure, parse_equation, parse_student_line
from .solve import evaluate_line, same_set, solve_set, symbol_of, value_in
from .solve import fmt_number

# A line that states a value, e.g. "x = 3". Only such a line can close a session:
# rewriting the original equation is not an answer.
_ANSWER_FORM = re.compile(r"^\s*[a-zA-Z]\s*=")


def _line_status_verified(note: str = "solution set unchanged") -> dict:
    return {"status": "verified", "note": note}


def analyze(problem: str, lines: list[str]) -> dict:
    """Return the full verdict for a problem and a list of student working lines."""
    lines = [ln for ln in (l.strip() for l in lines) if ln]

    anchor_eq: sp.Eq | None = None
    anchor_raw: sp.Eq | None = None
    anchor_note = ""
    try:
        anchor_eq = parse_equation(problem)
        try:
            anchor_raw = parse_equation(problem, evaluate=False)
        except Exception:  # noqa: BLE001
            anchor_raw = anchor_eq
    except ParseFailure as exc:
        anchor_note = str(exc)

    parsed = [parse_student_line(ln) for ln in lines]
    parseable = [p for p in parsed if p.kind == "eq" and p.eq is not None]

    if anchor_eq is None:
        # Fall back to the student's own first line as the anchor, and say so.
        if parseable:
            anchor_eq = parseable[0].eq
            anchor_raw = parseable[0].raw_eq
            anchor_note = "anchored on the student's first line (problem text was not an equation)"
        else:
            return {
                "supported": False,
                "reason": f"outside the supported domain ({anchor_note or 'no equation found'})",
                "break_index": None,
                "code": "UNCLASSIFIED",
                "code_label": CODE_INFO["UNCLASSIFIED"]["en"],
                "confidence": 0.0,
                "witness": None,
                "lines": [
                    {"index": i, "raw": p.raw, "status": "unverified", "note": p.note or "not parsed", "solutions": []}
                    for i, p in enumerate(parsed)
                ],
                "anchor_solutions": [],
                "method": "refused: unsupported input",
                "concluded": False,
            }

    sym = symbol_of(anchor_eq.lhs, anchor_eq.rhs)
    anchor_set = solve_set(anchor_eq, sym)

    results = []
    break_index: int | None = None
    code = "UNCLASSIFIED"
    confidence = 0.0
    evidence = ""
    witness = None

    ref_eq = anchor_eq
    ref_set = anchor_set
    ref_raw = anchor_raw
    ref_kind = "anchor"

    for i, p in enumerate(parsed):
        if p.kind != "eq" or p.eq is None or p.set_kind == "unparsed":
            results.append({
                "index": i, "raw": p.raw, "status": "unverified",
                "note": p.note or "could not parse this line", "solutions": [],
            })
            continue

        cur_set = solve_set(p.eq, sym)
        is_last = i == len(parsed) - 1

        if cur_set["kind"] == "unknown":
            results.append({
                "index": i, "raw": p.raw, "status": "unverified",
                "note": "solution set could not be determined", "solutions": [],
            })
            continue

        if same_set(ref_set, cur_set):
            results.append({
                "index": i, "raw": p.raw, "status": "verified",
                "note": "equivalent to the previous line",
                "solutions": cur_set["symbolic"],
            })
            ref_eq, ref_set = p.eq, cur_set
            ref_raw = p.raw_eq
            continue

        # A legitimate final answer may state one of the roots - but only when the
        # previous line did not already carry more than one. Dropping a root on the
        # last line is still dropping a root, and that is the lesson.
        previous_multi = ref_set["kind"] == "finite" and len(ref_set["values"]) > 1
        if is_last and not previous_multi and cur_set["kind"] == "finite" \
                and len(cur_set["values"]) == 1 and value_in(cur_set["values"][0], anchor_set):
            results.append({
                "index": i, "raw": p.raw, "status": "answer",
                "note": "one valid root stated as the final answer",
                "solutions": cur_set["symbolic"],
            })
            ref_eq, ref_set = p.eq, cur_set
            ref_raw = p.raw_eq
            continue

        # Otherwise this is the break.
        if break_index is None:
            break_index = i
            info = classify(ref_eq, p.eq, ref_set, cur_set, anchor_set, sym,
                            prev_raw=ref_raw, curr_raw=p.raw_eq)
            code = info["code"]
            confidence = info["confidence"]
            evidence = info["evidence"]

            at = ref_set["values"][0] if ref_set["values"] else 1.0
            witness = {
                "at": fmt_number(at),
                "previous": evaluate_line(ref_eq, sym, at),
                "current": evaluate_line(p.eq, sym, at),
                "previous_solutions": ref_set["symbolic"],
                "current_solutions": cur_set["symbolic"],
                "evidence": evidence,
                "evidence_hi": info.get("evidence_hi", ""),
            }

        results.append({
            "index": i, "raw": p.raw, "status": "incorrect",
            "note": "not equivalent to the previous line",
            "solutions": cur_set["symbolic"],
        })
        ref_eq, ref_set = p.eq, cur_set

    # Lines after the first break are not judged.
    if break_index is not None:
        for r in results[break_index + 1:]:
            if r["status"] in ("incorrect", "verified", "answer"):
                r["status"] = "skipped"
                r["note"] = "after the first break, not judged"

    if not parsed:
        return {
            "supported": False,
            "reason": "no working was submitted",
            "break_index": None, "code": "UNCLASSIFIED",
            "code_label": CODE_INFO["UNCLASSIFIED"]["en"],
            "confidence": 0.0, "witness": None, "lines": [],
            "anchor_solutions": anchor_set["symbolic"],
            "method": "nothing to verify",
            "concluded": False,
        }

    # "Solved" requires a final line that states a value. Writing an equivalent
    # form of the problem, or copying the question, is progress, not an answer.
    concluded = False
    if break_index is None and results:
        tail = results[-1]
        concluded = (
            tail["status"] in ("verified", "answer")
            and bool(_ANSWER_FORM.match(tail["raw"]))
        )

    return {
        "supported": True,
        "reason": anchor_note,
        "break_index": break_index,
        "code": code,
        "code_label": CODE_INFO[code]["en"],
        "confidence": confidence,
        "witness": witness,
        "lines": results,
        "anchor_solutions": anchor_set["symbolic"],
        "method": "solution-set equivalence over the reals",
        "all_correct": break_index is None and all(
            r["status"] in ("verified", "answer") for r in results
        ),
        "concluded": concluded,
    }
