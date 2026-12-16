"""Tests for the verifier. Plain-assert, no framework required.

    python tests/test_verify.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.mathcore.verify import analyze  # noqa: E402

CASES = [
    {
        "name": "quadratic sign error on line 2 (the statement scenario)",
        "problem": "x^2 - x - 6 = 0",
        "lines": ["x^2 - x = 6", "x^2 = 6 - x", "x^2 + x - 6 = 0"],
        "expect_break": 1,
        "expect_code": "SIGN_MOVE",
    },
    {
        "name": "bracket not distributed",
        "problem": "3(x + 2) = 15",
        "lines": ["3(x + 2) = 15", "3x + 2 = 15"],
        "expect_break": 1,
        "expect_code": "DISTRIBUTION",
    },
    {
        "name": "root lost by dividing by x",
        "problem": "x^2 - 4x = 0",
        "lines": ["x(x - 4) = 0", "x - 4 = 0", "x = 4"],
        "expect_break": 1,
        "expect_code": "ROOT_LOSS",
    },
    {
        "name": "exponents multiplied instead of added",
        "problem": "x^3 * x^2 = 32",
        "lines": ["x^3 * x^2 = 32", "x^6 = 32", "x = 2"],
        "expect_break": 1,
        "expect_code": "EXPONENT_LAW",
    },
    {
        "name": "constant arithmetic slip",
        "problem": "2x + 5 = 17",
        "lines": ["2x = 17 - 5", "2x = 22", "x = 11"],
        "expect_break": 1,
        "expect_code": "ARITHMETIC",
    },
    {
        "name": "correct chain is not flagged",
        "problem": "2x + 5 = 17",
        "lines": ["2x = 12", "x = 6"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
    },
    {
        "name": "answer stated as a set is accepted",
        "problem": "x^2 - x - 6 = 0",
        "lines": ["(x - 3)(x + 2) = 0", "x = 3 or x = -2"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
        "expect_last_solutions": ["-2", "3"],
        "expect_concluded": True,
    },
    {
        "name": "word problem anchors on the student's own first line",
        "problem": "A number increased by five gives seventeen",
        "lines": ["x + 5 = 17", "x = 12"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
        "expect_anchored": True,
    },
    {
        "name": "a trigonometric problem is outside the domain, not anchored",
        "problem": "sin(x) = 0.5",
        "lines": ["x = 10"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_supported": False,
        "expect_anchored": False,
    },
    {
        "name": "an exponential problem is outside the domain, not anchored",
        "problem": "2^x = 8",
        "lines": ["x = 4"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_supported": False,
        "expect_anchored": False,
    },
    {
        "name": "an anchored comparison never claims an anchor solution set",
        "problem": "A number increased by five gives seventeen",
        "lines": ["x + 5 = 17", "x = 12"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
        "expect_anchored": True,
        "expect_concluded": True,
    },
    {
        "name": "implicit multiplication parses",
        "problem": "2(x + 1) = 10",
        "lines": ["2x + 2 = 10", "2x = 8", "x = 4"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
    },
    {
        "name": "unparseable line becomes unverified, not a guess",
        "problem": "x + 5 = 17",
        "lines": ["x = 17 - 5", "x = 12 ???"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
    },
    {
        "name": "first line already wrong is caught at index 0",
        "problem": "x + 5 = 17",
        "lines": ["x = 17 + 5", "x = 22"],
        "expect_break": 0,
        "expect_code": "SIGN_MOVE",
    },
    {
        "name": "safe parser: attribute access stays unverified, never incorrect",
        "problem": "x + 5 = 17",
        "lines": ["x = 12", "x.__class__"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
    },
    {
        "name": "safe parser: indexing stays unverified, never incorrect",
        "problem": "x + 5 = 17",
        "lines": ["x = 12", "x[0]"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
    },
    {
        "name": "safe parser: multi-argument call reaches the validator and is refused",
        "problem": "x + 5 = 17",
        "lines": ["x = 12", "sqrt(x, y)"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
    },
    {
        "name": "safe parser: enormous exponent is refused, never incorrect",
        "problem": "x + 5 = 17",
        "lines": ["x = 12", "x ** 1000000000000"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
    },
    {
        "name": "multi-root answer set, comma form",
        "problem": "x^2 - x - 6 = 0",
        "lines": ["(x - 3)(x + 2) = 0", "x = 3, x = -2"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
    },
    {
        "name": "multi-root answer set with a wrong extra root breaks at that line",
        "problem": "x^2 - x - 6 = 0",
        "lines": ["(x - 3)(x + 2) = 0", "x = 3 or x = 5"],
        "expect_break": 1,
        "expect_code": "UNCLASSIFIED",
    },
    {
        "name": "dropping one root of a multi-root answer set is ROOT_LOSS",
        "problem": "x^2 - x - 6 = 0",
        "lines": ["x^2 - x - 6 = 0", "x = 3 or x = -2", "x = 3"],
        "expect_break": 2,
        "expect_code": "ROOT_LOSS",
    },
    {
        "name": "bare expression restating the previous left side is verified",
        "problem": "2x + 6 = 10",
        "lines": ["2x + 6 = 10", "2x + 6"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
        "expect_verified": True,
    },
    {
        "name": "bare expression restating the previous right side is verified",
        "problem": "x + 5 = 17",
        "lines": ["x = 12", "12"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
        "expect_verified": True,
    },
    {
        "name": "bare expression restating the problem's side is verified from line 0",
        "problem": "x + 5 = 17",
        "lines": ["x + 5", "x = 12"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
    },
    {
        "name": "bare expression that is not a previous side is unverified, not incorrect",
        "problem": "x + 5 = 17",
        "lines": ["x = 12", "x + 5"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
    },
    {
        "name": "an unverified gap cannot produce a later false diagnosis",
        "problem": "x + 5 = 17",
        "lines": ["x = 12", "x = 12 ???", "x = 22"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
        "expect_statuses": ["verified", "unverified", "unverified"],
        "expect_all_correct": False,
        "expect_concluded": False,
    },
    {
        "name": "a variable change closes the trusted chain without a diagnosis",
        "problem": "x + 5 = 17",
        "lines": ["x = 12", "y = 12", "x = 22"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_no_incorrect": True,
        "expect_statuses": ["verified", "unverified", "unverified"],
        "expect_all_correct": False,
    },
    {
        "name": "an answer set containing every valid root plus an extra root is incorrect",
        "problem": "x^2 - x - 6 = 0",
        "lines": ["(x - 3)(x + 2) = 0", "x = 3 or x = -2 or x = 0"],
        "expect_break": 1,
        "expect_code": "UNCLASSIFIED",
        "expect_last_solutions": ["-2", "0", "3"],
        "expect_concluded": False,
    },
    {
        "name": "one malformed answer alternative makes the whole set unverified",
        "problem": "x^2 - x - 6 = 0",
        "lines": ["(x - 3)(x + 2) = 0", "x = 3 or x = -2 ???"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
        "expect_all_correct": False,
    },
    {
        "name": "safe AST rejects attribute access whose names all look harmless",
        "problem": "x + 5 = 17",
        "lines": ["x = 12", "x.n()"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
    },
    {
        "name": "safe AST refuses a power tower instead of constructing a huge integer",
        "problem": "x + 5 = 17",
        "lines": ["x = 3 ** 3 ** 3"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
    },
    {
        "name": "standalone polynomial expression expansion is verified",
        "problem": "2(x + 1)",
        "lines": ["2x + 2", "2(x + 1)"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
        "expect_concluded": False,
    },
    {
        "name": "expression equivalence is not confused with having the same zeros",
        "problem": "x + 1",
        "lines": ["2x + 2"],
        "expect_break": 0,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": False,
        "expect_witness_discriminates": True,
    },
    {
        "name": "a witness distinguishes equations even when they share the first root",
        "problem": "(x - 1)(x - 2) = 0",
        "lines": ["(x - 1)(x - 3) = 0"],
        "expect_break": 0,
        "expect_code": "UNCLASSIFIED",
        "expect_witness_discriminates": True,
    },
    {
        "name": "a tautology remains an equation and verifies without crashing",
        "problem": "x = x",
        "lines": ["2x = 2x"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
        "expect_last_solutions": ["all real"],
        "expect_concluded": False,
    },
    {
        "name": "cancelled denominator domain loss is unverified, not proved",
        "problem": "x / x = 1",
        "lines": ["x = 1"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
        "expect_all_correct": False,
    },
    {
        "name": "an intermediate non-real radical is not hidden by simplification",
        "problem": "sqrt(x)^2 = -1",
        "lines": ["x = -1"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_unverified": True,
        "expect_no_incorrect": True,
        "expect_all_correct": False,
    },
    {
        "name": "nearby but distinct roots are not merged by float tolerance",
        "problem": "x = 1",
        "lines": ["x = 1.0000001"],
        "expect_break": 0,
        "expect_code": "ARITHMETIC",
        "expect_all_correct": False,
    },
    {
        "name": "exact decimal normalization keeps decimal and fractional roots equal",
        "problem": "x = 0.1",
        "lines": ["10x = 1", "x = 1 / 10"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
        "expect_concluded": True,
    },
    {
        "name": "a long exact rational is not simplified into a nearby root",
        "problem": "x = 0.1",
        "lines": ["x = 0.1000000000000000000001"],
        "expect_break": 0,
        "expect_code": "ARITHMETIC",
        "expect_all_correct": False,
    },
    {
        "name": "exact decimal coefficients still produce equivalent radical roots",
        "problem": "0.1x^2 - 0.2 = 0",
        "lines": ["x^2 = 2", "x = sqrt(2) or x = -sqrt(2)"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
        "expect_last_solutions": ["-sqrt(2)", "sqrt(2)"],
        "expect_concluded": True,
    },
    {
        "name": "a bare unsupported exponential cannot anchor on the student's answer",
        "problem": "2^x",
        "lines": ["x = 3"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_supported": False,
        "expect_anchored": False,
        "expect_no_incorrect": True,
    },
]


def run() -> int:
    failures = 0
    for case in CASES:
        result = analyze(case["problem"], case["lines"])
        problems = []
        if result["break_index"] != case["expect_break"]:
            problems.append(f"break {result['break_index']} != {case['expect_break']}")
        if result["code"] != case["expect_code"]:
            problems.append(f"code {result['code']} != {case['expect_code']}")
        if "expect_all_correct" in case and bool(result.get("all_correct")) != case["expect_all_correct"]:
            problems.append(f"all_correct {result.get('all_correct')} != {case['expect_all_correct']}")
        if "expect_concluded" in case and bool(result.get("concluded")) != case["expect_concluded"]:
            problems.append(f"concluded {result.get('concluded')} != {case['expect_concluded']}")
        if "expect_anchored" in case and bool(result.get("anchored")) != case["expect_anchored"]:
            problems.append(f"anchored {result.get('anchored')} != {case['expect_anchored']}")
        if "expect_supported" in case and bool(result.get("supported")) != case["expect_supported"]:
            problems.append(f"supported {result.get('supported')} != {case['expect_supported']}")
        if "expect_last_solutions" in case:
            actual_solutions = result["lines"][-1]["solutions"] if result["lines"] else []
            if actual_solutions != case["expect_last_solutions"]:
                problems.append(f"solutions {actual_solutions} != {case['expect_last_solutions']}")
        if "expect_statuses" in case:
            actual_statuses = [r["status"] for r in result["lines"]]
            if actual_statuses != case["expect_statuses"]:
                problems.append(f"statuses {actual_statuses} != {case['expect_statuses']}")
        if case.get("expect_witness_discriminates"):
            witness = result.get("witness") or {}
            previous = witness.get("previous", {})
            current = witness.get("current", {})
            if previous.get("holds") is None or current.get("holds") is None \
                    or previous.get("holds") == current.get("holds"):
                problems.append("witness does not distinguish the previous and current statements")
        if case.get("expect_unverified") and not any(r["status"] == "unverified" for r in result["lines"]):
            problems.append("expected an unverified line")
        if case.get("expect_no_incorrect") and any(r["status"] == "incorrect" for r in result["lines"]):
            problems.append("an unverifiable line was diagnosed incorrect")
        if case.get("expect_verified") and not any(r["status"] == "verified" for r in result["lines"]):
            problems.append("expected a verified line")

        if problems:
            failures += 1
            print(f"FAIL  {case['name']}")
            for p in problems:
                print(f"      {p}")
            print(f"      got: break={result['break_index']} code={result['code']} "
                  f"conf={result['confidence']}")
            if result["witness"]:
                print(f"      witness: {result['witness']}")
        else:
            print(f"ok    {case['name']}  ->  {result['code']} @ {result['break_index']}")

    print()
    print(f"{len(CASES) - failures}/{len(CASES)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(run())
