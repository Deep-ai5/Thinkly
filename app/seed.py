"""Seed the demo cohorts across multiple classes.

These are synthetic students. The teacher dashboard counts *these stored rows*
with SQL — the UI holds no hard-coded numbers. Every seeded event is produced by
the deterministic verifier itself, never invented by hand.
"""
from __future__ import annotations

import json
import random
import time

from . import db
from .config import DEMO_CLASS

COHORTS: dict[str, list[tuple[str, str]]] = {
    "10-B": [
        (f"s-a{i:02d}", f"Student {i:02d}") for i in range(1, 25)
    ],
    "9-A": [
        (f"s-9a-{i:02d}", f"Grade 9 Student {i:02d}") for i in range(1, 13)
    ],
    "11-JEE": [
        (f"s-11j-{i:02d}", f"11-JEE Student {i:02d}") for i in range(1, 13)
    ],
    "12-JEE": [
        (f"s-12j-{i:02d}", f"12-JEE Student {i:02d}") for i in range(1, 11)
    ],
}

CLASS_WEIGHTS: dict[str, list[tuple[str, int]]] = {
    "10-B": [
        ("SIGN_MOVE", 12), ("DISTRIBUTION", 6), ("SIGN_BRACKET", 4),
        ("ARITHMETIC", 4), ("FACTORIZATION", 4), ("ROOT_LOSS", 3),
        ("EXPONENT_LAW", 2), ("LIKE_TERMS", 2), ("SYSTEM", 2), ("UNCLASSIFIED", 1),
    ],
    "9-A": [
        ("LIKE_TERMS", 7), ("ONE_SIDED_OP", 6), ("SIGN_BRACKET", 5),
        ("DISTRIBUTION", 4), ("SIGN_MOVE", 4), ("ARITHMETIC", 3),
    ],
    "11-JEE": [
        ("UNIT_SLIP", 8), ("QUAD_FORMULA_SIGN", 5), ("FACTORIZATION", 4),
        ("ROOT_LOSS", 3), ("SYSTEM", 3), ("EXPONENT_LAW", 2),
    ],
    "12-JEE": [
        ("UNIT_SLIP", 7), ("QUAD_FORMULA_SIGN", 5), ("SYSTEM", 4),
        ("SIGN_BRACKET", 3), ("ROOT_LOSS", 3),
    ],
}

# Every pool item is verified by mathcore.verify.analyze before insertion.
PROBLEMS: dict[str, list[tuple[str, list[str]]]] = {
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
    "SIGN_BRACKET": [
        ("10 - (x - 3) = 5", ["10 - (x - 3) = 5", "10 - x - 3 = 5", "x = 2"]),
        ("14 - (2x - 4) = 6", ["14 - (2x - 4) = 6", "14 - 2x - 4 = 6", "x = 2"]),
    ],
    "LIKE_TERMS": [
        ("3x + 2 = 17", ["3x + 2 = 17", "5x = 17"]),
        ("4x + 3 = 19", ["4x + 3 = 19", "7x = 19"]),
    ],
    "ONE_SIDED_OP": [
        ("2x + 5 = 17", ["2x + 5 = 17", "2x = 17"]),
        ("3x - 4 = 11", ["3x - 4 = 11", "3x = 11"]),
    ],
    "FACTORIZATION": [
        ("x^2 - x - 6 = 0", ["x^2 - x - 6 = 0", "(x + 3)(x - 2) = 0"]),
        ("x^2 - 5x + 6 = 0", ["x^2 - 5x + 6 = 0", "(x + 2)(x + 3) = 0"]),
    ],
    "QUAD_FORMULA_SIGN": [
        ("x^2 - 3x - 4 = 0", ["x^2 - 3x - 4 = 0", "x = (-3 + sqrt(25))/2 or x = (-3 - sqrt(25))/2"]),
        ("x^2 - 5x + 6 = 0", ["x^2 - 5x + 6 = 0", "x = (-5 + sqrt(1))/2 or x = (-5 - sqrt(1))/2"]),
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
    "UNIT_SLIP": [
        ("u = 72 km/h, a = 2 m/s^2, t = 5 s, find v", ["v = u + a*t", "v = 72 + 10 = 82"]),
        ("u = 54 km/h, a = 3 m/s^2, t = 4 s, find v", ["v = u + a*t", "v = 54 + 12 = 66"]),
        ("m = 500 g, a = 4 m/s^2, find F", ["F = m*a", "F = 500 * 4 = 2000"]),
    ],
    "SYSTEM": [
        ("x + y = 7; x - y = 3", ["2x = 10", "x = 5", "y = -2"]),
        ("2x + y = 11; x - y = 1", ["3x = 12", "x = 4", "y = -3"]),
    ],
    "UNCLASSIFIED": [
        ("1/2 x + 3 = 7", ["1/2 x = 4", "x = 4"]),
        ("x/4 - 1 = 2", ["x/4 = 3", "x = 3"]),
    ],
}


def seed(force: bool = False) -> dict:
    db.init_db()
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

    rng = random.Random(20261216)
    now = time.time()
    total_students = 0
    created = 0
    seeded_classes: list[str] = []

    with db.connect() as conn:
        for klass, students in COHORTS.items():
            if not force:
                row = conn.execute(
                    "SELECT COUNT(*) AS n FROM events e JOIN students s ON s.id = e.student_id WHERE s.klass=?",
                    (klass,),
                ).fetchone()
                if int(row["n"] or 0) > 0:
                    continue

            codes: list[str] = []
            for code, weight in CLASS_WEIGHTS.get(klass, CLASS_WEIGHTS[DEMO_CLASS]):
                codes.extend([code] * weight)

            seeded_classes.append(klass)
            for student_id, label in students:
                conn.execute(
                    "INSERT OR IGNORE INTO students(id, label, klass, created_at) VALUES (?,?,?,?)",
                    (student_id, label, klass, now),
                )
                total_students += 1
                for n in range(rng.randint(1, 3)):
                    code = rng.choice(codes)
                    if code not in pools:
                        code = rng.choice(list(pools))
                    problem, lines, verdict = rng.choice(pools[code])
                    actual = verdict["code"]
                    session_id = f"seed-{klass.lower()}-{student_id}-{n}"
                    attempts = rng.randint(1, 3)
                    conn.execute(
                        "INSERT OR IGNORE INTO sessions(id, student_id, problem, lines, attempts,"
                        " hints_used, revealed, attempt_log, created_at, updated_at)"
                        " VALUES (?,?,?,?,?,?,?,?,?,?)",
                        (session_id, student_id, problem, json.dumps(lines), attempts,
                         rng.randint(0, 3), 1 if rng.random() > 0.5 else 0, "[]",
                         now - rng.randint(0, 86400), now),
                    )
                    conn.execute(
                        "INSERT INTO events(student_id, session_id, code, break_line, attempts, solved, confidence, is_seeded, created_at)"
                        " VALUES (?,?,?,?,?,?,?,?,?)",
                        (student_id, session_id, actual, verdict["break_index"] + 1,
                         attempts, int(rng.random() > 0.45), float(verdict["confidence"]), 1, now),
                    )
                    created += 1

        conn.execute(
            "INSERT OR IGNORE INTO students(id, label, klass, created_at) VALUES (?,?,?,?)",
            ("s-demo", "You (demo)", DEMO_CLASS, now),
        )
    if not seeded_classes:
        return {"seeded": False, "reason": "cohorts already present"}
    return {
        "seeded": True,
        "classes": seeded_classes,
        "students": total_students,
        "events": created,
    }


def reset_demo() -> None:
    """Clear the demo student's own history, keeping the seeded cohort."""
    with db.connect() as conn:
        conn.execute("DELETE FROM transfer_attempts WHERE student_id='s-demo'")
        conn.execute("DELETE FROM transfers WHERE student_id='s-demo'")
        conn.execute("DELETE FROM mastery WHERE student_id='s-demo'")
        conn.execute("DELETE FROM events WHERE student_id='s-demo'")
        conn.execute("DELETE FROM sessions WHERE student_id='s-demo'")
        conn.execute("DELETE FROM prefs WHERE student_id='s-demo'")
