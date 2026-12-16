"""SQLite persistence. One file, no ORM, no vendor, readable in a text editor.

Two writers, deliberately separated:

  * ``events``  is written only by the verifier path (deterministic facts).
  * ``prefs``   is written only by the student (their own stated preferences).

The memory layer reads from both but never writes a fact it did not verify.
"""
from __future__ import annotations

import json
import sqlite3
import time
from typing import Any, Iterable

from .config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id          TEXT PRIMARY KEY,
    label       TEXT NOT NULL,
    klass       TEXT NOT NULL DEFAULT '10-B',
    created_at  REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS prefs (
    student_id  TEXT PRIMARY KEY,
    lang        TEXT NOT NULL DEFAULT 'en',
    hint_style  TEXT NOT NULL DEFAULT 'short',
    updated_at  REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    id          TEXT PRIMARY KEY,
    student_id  TEXT NOT NULL,
    problem     TEXT NOT NULL,
    lines       TEXT NOT NULL DEFAULT '[]',
    attempts    INTEGER NOT NULL DEFAULT 0,
    hints_used  INTEGER NOT NULL DEFAULT 0,
    revealed    INTEGER NOT NULL DEFAULT 0,
    attempt_log TEXT NOT NULL DEFAULT '[]',
    created_at  REAL NOT NULL,
    updated_at  REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  TEXT NOT NULL,
    session_id  TEXT NOT NULL,
    code        TEXT NOT NULL,
    break_line  INTEGER,
    attempts    INTEGER NOT NULL DEFAULT 0,
    solved      INTEGER NOT NULL DEFAULT 0,
    confidence  REAL NOT NULL DEFAULT 0,
    created_at  REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_events_code ON events(code);
CREATE INDEX IF NOT EXISTS idx_events_student ON events(student_id);

-- The answer is private server-side state. API responses use a separate public
-- projection and never serialize this whole row to a student.
CREATE TABLE IF NOT EXISTS transfers (
    id                  TEXT PRIMARY KEY,
    session_id          TEXT NOT NULL,
    student_id          TEXT NOT NULL,
    code                TEXT NOT NULL,
    problem             TEXT NOT NULL,
    answer              TEXT NOT NULL,
    lang                TEXT NOT NULL DEFAULT 'en',
    verified            INTEGER NOT NULL DEFAULT 0,
    attempts            INTEGER NOT NULL DEFAULT 0,
    correct             INTEGER NOT NULL DEFAULT 0,
    first_try_correct   INTEGER NOT NULL DEFAULT 0,
    last_status         TEXT NOT NULL DEFAULT 'pending',
    created_at          REAL NOT NULL,
    updated_at          REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_transfers_student ON transfers(student_id);
CREATE INDEX IF NOT EXISTS idx_transfers_session ON transfers(session_id);

-- One row per submitted response: this is the durable learning receipt.
CREATE TABLE IF NOT EXISTS transfer_attempts (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    transfer_id     TEXT NOT NULL,
    session_id      TEXT NOT NULL,
    student_id      TEXT NOT NULL,
    code            TEXT NOT NULL,
    response        TEXT NOT NULL,
    correct         INTEGER NOT NULL DEFAULT 0,
    status          TEXT NOT NULL,
    evidence        TEXT NOT NULL DEFAULT '{}',
    created_at      REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_transfer_attempts_student ON transfer_attempts(student_id);
CREATE INDEX IF NOT EXISTS idx_transfer_attempts_transfer ON transfer_attempts(transfer_id);

CREATE TABLE IF NOT EXISTS mastery (
    student_id          TEXT NOT NULL,
    code                TEXT NOT NULL,
    attempts            INTEGER NOT NULL DEFAULT 0,
    correct_attempts    INTEGER NOT NULL DEFAULT 0,
    correct_streak      INTEGER NOT NULL DEFAULT 0,
    status              TEXT NOT NULL DEFAULT 'learning',
    last_transfer_id    TEXT,
    updated_at          REAL NOT NULL,
    PRIMARY KEY(student_id, code)
);
"""


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)
        conn.execute(
            "INSERT OR IGNORE INTO prefs(student_id, lang, hint_style, updated_at) VALUES (?,?,?,?)",
            ("s-demo", "en", "short", time.time()),
        )


def _now() -> float:
    return time.time()


# ---------------------------------------------------------------- students --

def ensure_student(student_id: str, label: str, klass: str = "10-B") -> None:
    with connect() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO students(id, label, klass, created_at) VALUES (?,?,?,?)",
            (student_id, label, klass, _now()),
        )


def get_prefs(student_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM prefs WHERE student_id=?", (student_id,)).fetchone()
    if not row:
        return {"student_id": student_id, "lang": "en", "hint_style": "short"}
    return dict(row)


def set_prefs(student_id: str, **fields: Any) -> dict[str, Any]:
    allowed = {k: v for k, v in fields.items() if k in ("lang", "hint_style")}
    if allowed:
        cols = ", ".join(f"{k}=?" for k in allowed)
        with connect() as conn:
            conn.execute(
                f"INSERT INTO prefs(student_id, lang, hint_style, updated_at) VALUES (?,?,?,?) "
                f"ON CONFLICT(student_id) DO UPDATE SET {cols}, updated_at=?",
                (student_id, "en", "short", _now(), *allowed.values(), _now()),
            )
    return get_prefs(student_id)


# ---------------------------------------------------------------- sessions --

def create_session(session_id: str, student_id: str, problem: str) -> dict[str, Any]:
    now = _now()
    with connect() as conn:
        conn.execute(
            "INSERT INTO sessions(id, student_id, problem, created_at, updated_at) VALUES (?,?,?,?,?)",
            (session_id, student_id, problem, now, now),
        )
    return get_session(session_id)


def get_session(session_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
    if not row:
        return None
    out = dict(row)
    out["lines"] = json.loads(out["lines"])
    out["attempt_log"] = json.loads(out["attempt_log"])
    out["revealed"] = bool(out["revealed"])
    return out


def update_session(session_id: str, **fields: Any) -> dict[str, Any]:
    allowed = ("lines", "attempts", "hints_used", "revealed", "attempt_log")
    sets, values = [], []
    for key, value in fields.items():
        if key not in allowed:
            continue
        if key in ("lines", "attempt_log"):
            value = json.dumps(value)
        if key == "revealed":
            value = 1 if value else 0
        sets.append(f"{key}=?")
        values.append(value)
    if sets:
        with connect() as conn:
            conn.execute(
                f"UPDATE sessions SET {', '.join(sets)}, updated_at=? WHERE id=?",
                (*values, _now(), session_id),
            )
    return get_session(session_id)  # type: ignore[return-value]


# ------------------------------------------------------------------ events --

def add_event(
    student_id: str,
    session_id: str,
    code: str,
    break_line: int | None,
    attempts: int,
    solved: bool,
    confidence: float,
) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO events(student_id, session_id, code, break_line, attempts, solved, confidence, created_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (student_id, session_id, code, break_line, attempts, int(solved), confidence, _now()),
        )


def events_for_session(session_id: str) -> int:
    with connect() as conn:
        row = conn.execute("SELECT COUNT(*) AS n FROM events WHERE session_id=?", (session_id,)).fetchone()
    return int(row["n"] or 0)


def update_event_outcome(student_id: str, session_id: str, attempts: int, solved: bool) -> int:
    """Update the stored diagnosis after a retry.

    Resolution is monotonic: a later bad edit cannot erase an already verified
    correction. Attempts still track the latest session state for the teacher.
    """
    with connect() as conn:
        cur = conn.execute(
            "UPDATE events SET attempts=?, "
            "solved=CASE WHEN ? THEN 1 ELSE solved END "
            "WHERE student_id=? AND session_id=?",
            (attempts, int(solved), student_id, session_id),
        )
    return int(cur.rowcount or 0)


def latest_event_code(session_id: str) -> str | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT code FROM events WHERE session_id=? ORDER BY id DESC LIMIT 1",
            (session_id,),
        ).fetchone()
    return str(row["code"]) if row else None


def unit_events(student: Iterable[str] | None = None) -> None:  # placeholder for clarity
    return None


# --------------------------------------------------------------- transfers --

def create_transfer(
    transfer_id: str,
    session_id: str,
    student_id: str,
    code: str,
    problem: str,
    answer: list[str],
    lang: str,
    verified: bool,
) -> None:
    now = _now()
    with connect() as conn:
        conn.execute(
            "INSERT INTO transfers(id, session_id, student_id, code, problem, answer, "
            "lang, verified, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (transfer_id, session_id, student_id, code, problem, json.dumps(answer),
             lang, int(verified), now, now),
        )


def get_transfer(transfer_id: str) -> dict[str, Any] | None:
    """Private repository read. Callers must project out ``answer`` for students."""
    with connect() as conn:
        row = conn.execute("SELECT * FROM transfers WHERE id=?", (transfer_id,)).fetchone()
    if not row:
        return None
    out = dict(row)
    out["answer"] = json.loads(out["answer"])
    for key in ("verified", "correct", "first_try_correct"):
        out[key] = bool(out[key])
    return out


def record_transfer_attempt(
    transfer_id: str,
    response: list[str],
    correct: bool,
    status: str,
    evidence: dict[str, Any],
) -> dict[str, Any]:
    """Atomically store a check, update mastery, and resolve its source event."""
    now = _now()
    with connect() as conn:
        item = conn.execute("SELECT * FROM transfers WHERE id=?", (transfer_id,)).fetchone()
        if item is None:
            raise KeyError(transfer_id)

        attempt_number = int(item["attempts"]) + 1
        first_try = bool(correct and attempt_number == 1)
        cur = conn.execute(
            "INSERT INTO transfer_attempts(transfer_id, session_id, student_id, code, "
            "response, correct, status, evidence, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
            (transfer_id, item["session_id"], item["student_id"], item["code"],
             json.dumps(response), int(correct), status, json.dumps(evidence), now),
        )
        receipt_id = int(cur.lastrowid)
        conn.execute(
            "UPDATE transfers SET attempts=?, correct=CASE WHEN ? THEN 1 ELSE correct END, "
            "first_try_correct=CASE WHEN ? THEN 1 ELSE first_try_correct END, "
            "last_status=?, updated_at=? WHERE id=?",
            (attempt_number, int(correct), int(first_try), status, now, transfer_id),
        )

        previous = conn.execute(
            "SELECT * FROM mastery WHERE student_id=? AND code=?",
            (item["student_id"], item["code"]),
        ).fetchone()
        old_attempts = int(previous["attempts"]) if previous else 0
        old_correct = int(previous["correct_attempts"]) if previous else 0
        old_streak = int(previous["correct_streak"]) if previous else 0
        streak = old_streak + 1 if correct else 0
        mastery_status = "mastered" if correct else "learning"
        conn.execute(
            "INSERT INTO mastery(student_id, code, attempts, correct_attempts, "
            "correct_streak, status, last_transfer_id, updated_at) VALUES (?,?,?,?,?,?,?,?) "
            "ON CONFLICT(student_id, code) DO UPDATE SET attempts=excluded.attempts, "
            "correct_attempts=excluded.correct_attempts, correct_streak=excluded.correct_streak, "
            "status=excluded.status, last_transfer_id=excluded.last_transfer_id, "
            "updated_at=excluded.updated_at",
            (item["student_id"], item["code"], old_attempts + 1,
             old_correct + int(correct), streak, mastery_status, transfer_id, now),
        )

        resolved = 0
        if correct:
            resolved = conn.execute(
                "UPDATE events SET solved=1 WHERE student_id=? AND session_id=?",
                (item["student_id"], item["session_id"]),
            ).rowcount

    return {
        "receipt_id": f"receipt-{receipt_id}",
        "transfer_id": transfer_id,
        "session_id": item["session_id"],
        "student_id": item["student_id"],
        "code": item["code"],
        "outcome": status,
        "attempts": attempt_number,
        "first_try_correct": first_try,
        "event_resolved": bool(correct and resolved),
        "mastery": {
            "status": mastery_status,
            "attempts": old_attempts + 1,
            "correct_attempts": old_correct + int(correct),
            "correct_streak": streak,
        },
        "recorded_at": now,
        "storage": "sqlite",
    }


def student_profile(student_id: str) -> dict[str, Any]:
    """The memory read. Counts by code, newest first, plus a stickiness flag."""
    with connect() as conn:
        rows = conn.execute(
            "SELECT code, COUNT(*) AS n, MAX(created_at) AS last FROM events"
            " WHERE student_id=? GROUP BY code ORDER BY n DESC, last DESC",
            (student_id,),
        ).fetchall()
        total = conn.execute(
            "SELECT COUNT(*) AS n, SUM(solved) AS solved FROM events WHERE student_id=?",
            (student_id,),
        ).fetchone()
        sessions = conn.execute(
            "SELECT COUNT(*) AS n FROM sessions WHERE student_id=?", (student_id,)
        ).fetchone()
        transfer_totals = conn.execute(
            "SELECT COUNT(*) AS attempts, SUM(correct) AS correct "
            "FROM transfer_attempts WHERE student_id=?",
            (student_id,),
        ).fetchone()
        mastery_rows = conn.execute(
            "SELECT code, attempts, correct_attempts, correct_streak, status, "
            "last_transfer_id, updated_at FROM mastery WHERE student_id=? ORDER BY code",
            (student_id,),
        ).fetchall()
    codes = [{"code": r["code"], "count": r["n"], "last": r["last"]} for r in rows]
    mastery = {
        r["code"]: {
            "attempts": int(r["attempts"]),
            "correct_attempts": int(r["correct_attempts"]),
            "correct_streak": int(r["correct_streak"]),
            "status": r["status"],
            "last_transfer_id": r["last_transfer_id"],
            "updated_at": r["updated_at"],
        }
        for r in mastery_rows
    }
    return {
        "student_id": student_id,
        "codes": codes,
        "events": int(total["n"] or 0),
        "solved": int(total["solved"] or 0),
        "sessions": int(sessions["n"] or 0),
        "top_code": codes[0]["code"] if codes else None,
        "sticky": {c["code"]: c["count"] >= 2 for c in codes},
        "transfer": {
            "attempts": int(transfer_totals["attempts"] or 0),
            "correct": int(transfer_totals["correct"] or 0),
        },
        "mastery": mastery,
    }


# ---------------------------------------------------------------- teacher ----

def teacher_overview(klass: str = "10-B", limit_examples: int = 4) -> dict[str, Any]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT e.code                                  AS code,
                   COUNT(*)                                AS n,
                   COUNT(DISTINCT e.student_id)            AS students,
                   SUM(e.solved)                           AS solved,
                   AVG(e.break_line)                       AS avg_break
            FROM events e JOIN students s ON s.id = e.student_id
            WHERE s.klass = ?
            GROUP BY e.code
            ORDER BY n DESC
            """,
            (klass,),
        ).fetchall()

        clusters = []
        for row in rows:
            examples = conn.execute(
                """
                SELECT e.session_id, e.break_line, e.attempts, e.solved, e.confidence,
                       s.problem
                FROM events e
                JOIN sessions s ON s.id = e.session_id
                JOIN students owner ON owner.id = e.student_id
                WHERE e.code = ? AND owner.klass = ?
                ORDER BY e.created_at DESC LIMIT ?
                """,
                (row["code"], klass, limit_examples),
            ).fetchall()
            clusters.append(
                {
                    "code": row["code"],
                    "count": row["n"],
                    "students": row["students"],
                    "solved": int(row["solved"] or 0),
                    "avg_break_line": round(row["avg_break"] or 0, 1),
                    "examples": [
                        {
                            "session": e["session_id"],
                            "break_line": e["break_line"],
                            "attempts": e["attempts"],
                            "solved": bool(e["solved"]),
                            "confidence": round(e["confidence"], 2),
                            "problem": (e["problem"] or "")[:120],
                        }
                        for e in examples
                    ],
                }
            )

        totals = conn.execute(
            """
            SELECT COUNT(*) AS reports, COUNT(DISTINCT e.student_id) AS students
            FROM events e JOIN students s ON s.id = e.student_id WHERE s.klass = ?
            """,
            (klass,),
        ).fetchone()

    return {
        "class": klass,
        "reports": int(totals["reports"] or 0),
        "students": int(totals["students"] or 0),
        "clusters": clusters,
    }
