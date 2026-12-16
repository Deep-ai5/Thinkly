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
    },
    {
        "name": "word problem anchors on the student's own first line",
        "problem": "A number increased by five gives seventeen",
        "lines": ["x + 5 = 17", "x = 12"],
        "expect_break": None,
        "expect_code": "UNCLASSIFIED",
        "expect_all_correct": True,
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
        if case.get("expect_all_correct") and not result.get("all_correct"):
            problems.append("expected all_correct")
        if case.get("expect_unverified") and not any(r["status"] == "unverified" for r in result["lines"]):
            problems.append("expected an unverified line")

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
