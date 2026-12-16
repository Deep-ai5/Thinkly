"""Seed the demo cohort.

These are synthetic students. The teacher dashboard counts *these stored rows*
with SQL — the UI holds no hard-coded numbers. The point is to prove the
aggregation works, not to fake a class.
"""
from __future__ import annotations

import json
import random
import time

from . import db
from .config import DEMO_CLASS

COHORT = [
    ("s-a01", "Student 01"), ("s-a02", "Student 02"), ("s-a03", "Student 03"),
    ("s-a04", "Student 04"), ("s-a05", "Student 05"), ("s-a06", "Student 06"),
    ("s-a07", "Student 07"), ("s-a08", "Student 08"), ("s-a09", "Student 09"),
    ("s-a10", "Student 10"), ("s-a11", "Student 11"), ("s-a12", "Student 12"),
    ("s-a13", "Student 13"), ("s-a14", "Student 14"), ("s-a15", "Student 15"),
    ("s-a16", "Student 16"), ("s-a17", "Student 17"), ("s-a18", "Student 18"),
    ("s-a19", "Student 19"), ("s-a20", "Student 20"), ("s-a21", "Student 21"),
    ("s-a22", "Student 22"), ("s-a23", "Student 23"), ("s-a24", "Student 24"),
]

# Distribution chosen to look like a real class: sign errors dominate.
WEIGHTS = [
    ("SIGN_MOVE", 14), ("DISTRIBUTION", 6), ("ARITHMETIC", 5),
    ("ROOT_LOSS", 3), ("EXPONENT_LAW", 2), ("UNCLASSIFIED", 1),
]

# More than one problem per misconception, so the dashboard does not look synthetic.
PROBLEMS = {
    "SIGN_MOVE": [
        ("x^2 - x - 6 = 0", ["x^2 - x = 6", "x^2 = 6 - x", "x^2 + x - 6 = 0"]),
        ("3x - 7 = 2x + 5", ["3x = 2x + 5 - 7", "3x = 2x - 2", "x = -2"]),
        ("5 - 2x = 11", ["5 - 2x = 11", "-2x = 11 + 5", "-2x = 16", "x = -8"]),
    ],
    "DISTRIBUTION": [
        ("3(x + 2) = 15", ["3(x + 2) = 15", "3x + 2 = 15", "x = 13/3"]),
        ("4(x - 3) = 8", ["4(x - 3) = 8", "4x - 3 = 8", "x = 11/4"]),
        ("2(3x + 1) = 14", ["2(3x + 1) = 14", "6x + 1 = 14", "x = 13/6"]),
    ],
    "ARITHMETIC": [
        ("2x + 5 = 17", ["2x = 17 - 5", "2x = 22", "x = 11"]),
        ("5x - 4 = 21", ["5x = 21 + 4", "5x = 26", "x = 26/5"]),
        ("x/3 + 2 = 7", ["x/3 = 7 - 2", "x/3 = 4", "x = 12"]),
    ],
    "ROOT_LOSS": [
        ("x^2 - 4x = 0", ["x(x - 4) = 0", "x - 4 = 0", "x = 4"]),
        ("x^2 + 3x = 0", ["x(x + 3) = 0", "x + 3 = 0", "x = -3"]),
        ("2x^2 = 6x", ["x^2 = 3x", "x = 3"]),
        ("x^2 = 9", ["x = 3"]),
    ],
    "EXPONENT_LAW": [
        ("x^3 * x^2 = 32", ["x^3 * x^2 = 32", "x^6 = 32", "x = 2"]),
        ("x^2 * x^4 = 64", ["x^2 * x^4 = 64", "x^8 = 64", "x = 2"]),
        ("(x^2)^3 = 64", ["(x^2)^3 = 64", "x^5 = 64", "x = 64^(1/5)"]),
    ],
    "UNCLASSIFIED": [
        ("1/2 x + 3 = 7", ["1/2 x = 4", "x = 4"]),
        ("x/4 - 1 = 2", ["x/4 = 3", "x = 3"]),
    ],
}


def seed(force: bool = False) -> dict:
    db.init_db()
    if not force and db.teacher_overview(DEMO_CLASS)["reports"] > 0:
        return {"seeded": False, "reason": "cohort already present"}

    rng = random.Random(20261216)
    now = time.time()
    codes: list[str] = []
    for code, weight in WEIGHTS:
        codes.extend([code] * weight)

    created = 0

    # Every seeded report is a real verdict: the cohort's codes are produced by the
    # same verifier the students use, not typed in by hand. If a pool item does not
    # actually break, it is dropped rather than mislabelled.
    from .mathcore.verify import analyze

    pools: dict[str, list[tuple[str, list[str], dict]]] = {}
    for code, items in PROBLEMS.items():
        kept = []
        for problem, lines in items:
            verdict = analyze(problem, lines)
            if verdict["supported"] and verdict["break_index"] is not None:
                kept.append((problem, lines, verdict))
        if kept:
            pools[code] = kept

    for student_id, label in COHORT:
        db.ensure_student(student_id, label, DEMO_CLASS)
        for n in range(rng.randint(1, 3)):
            code = rng.choice(codes)
            if code not in pools:
                code = rng.choice(list(pools))
            problem, lines, verdict = rng.choice(pools[code])
            actual = verdict["code"]
            session_id = f"seed-{student_id}-{n}"
            attempts = rng.randint(1, 3)
            with db.connect() as conn:
                conn.execute(
                    "INSERT OR IGNORE INTO sessions(id, student_id, problem, lines, attempts,"
                    " hints_used, revealed, attempt_log, created_at, updated_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (session_id, student_id, problem, json.dumps(lines), attempts,
                     rng.randint(0, 3), 1 if rng.random() > 0.5 else 0, "[]",
                     now - rng.randint(0, 86400), now),
                )
            db.add_event(
                student_id=student_id,
                session_id=session_id,
                code=actual,
                break_line=verdict["break_index"] + 1,
                attempts=attempts,
                solved=rng.random() > 0.45,
                confidence=verdict["confidence"],
            )
            created += 1

    db.ensure_student("s-demo", "You (demo)", DEMO_CLASS)
    return {"seeded": True, "students": len(COHORT), "events": created}


def reset_demo() -> None:
    """Clear the demo student's own history, keeping the seeded cohort."""
    with db.connect() as conn:
        conn.execute("DELETE FROM transfer_attempts WHERE student_id='s-demo'")
        conn.execute("DELETE FROM transfers WHERE student_id='s-demo'")
        conn.execute("DELETE FROM mastery WHERE student_id='s-demo'")
        conn.execute("DELETE FROM events WHERE student_id='s-demo'")
        conn.execute("DELETE FROM sessions WHERE student_id='s-demo'")
        conn.execute("DELETE FROM prefs WHERE student_id='s-demo'")
