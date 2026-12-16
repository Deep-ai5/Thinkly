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

from .config import DB_PATH, DEMO_CLASS
from .mathcore.classify import CODE_INFO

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
    is_seeded   INTEGER NOT NULL DEFAULT 0,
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

CREATE TABLE IF NOT EXISTS interventions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    klass       TEXT NOT NULL,
    code        TEXT NOT NULL,
    problem     TEXT NOT NULL DEFAULT '',
    answer      TEXT NOT NULL DEFAULT '[]',
    priority    INTEGER NOT NULL DEFAULT 1,
    active      INTEGER NOT NULL DEFAULT 1,
    created_at  REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_interventions_klass ON interventions(klass, active);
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
        try:
            conn.execute("ALTER TABLE events ADD COLUMN is_seeded INTEGER NOT NULL DEFAULT 0")
        except sqlite3.OperationalError:
            pass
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


def get_student_class(student_id: str) -> str:
    with connect() as conn:
        row = conn.execute("SELECT klass FROM students WHERE id=?", (student_id,)).fetchone()
    return str(row["klass"]) if row and row["klass"] else DEMO_CLASS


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
    return get_session(session_id)  # type: ignore[return-value]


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
    is_seeded: bool = False,
) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO events(student_id, session_id, code, break_line, attempts, solved, confidence, is_seeded, created_at)"
            " VALUES (?,?,?,?,?,?,?,?,?)",
            (student_id, session_id, code, break_line, attempts, int(solved), confidence, int(is_seeded), _now()),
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


# ----------------------------------------------------------- interventions --

def upsert_intervention(
    klass: str,
    code: str,
    problem: str = "",
    answer: list[str] | None = None,
    priority: int | bool = 1,
    active: bool = True,
) -> dict[str, Any]:
    """Create or update a teacher intervention for (klass, code)."""
    now = _now()
    prio_val = int(priority) if isinstance(priority, bool) else int(priority)
    active_val = 1 if active else 0
    ans_json = json.dumps(answer or [])

    with connect() as conn:
        existing = conn.execute(
            "SELECT id, problem, answer FROM interventions WHERE klass=? AND code=? ORDER BY id DESC LIMIT 1",
            (klass, code),
        ).fetchone()
        if existing:
            new_problem = problem if problem else existing["problem"]
            new_answer = ans_json if (problem or answer) else existing["answer"]
            conn.execute(
                "UPDATE interventions SET problem=?, answer=?, priority=?, active=?, created_at=? WHERE id=?",
                (new_problem, new_answer, prio_val, active_val, now, existing["id"]),
            )
            row_id = int(existing["id"])
        else:
            cur = conn.execute(
                "INSERT INTO interventions(klass, code, problem, answer, priority, active, created_at) "
                "VALUES (?,?,?,?,?,?,?)",
                (klass, code, problem, ans_json, prio_val, active_val, now),
            )
            row_id = int(cur.lastrowid)

        row = conn.execute("SELECT * FROM interventions WHERE id=?", (row_id,)).fetchone()

    return {
        "id": int(row["id"]),
        "klass": row["klass"],
        "code": row["code"],
        "problem": row["problem"],
        "priority": int(row["priority"]),
        "active": bool(row["active"]),
        "created_at": row["created_at"],
    }


def list_interventions(
    klass: str,
    active_only: bool = True,
    include_answer: bool = False,
) -> list[dict[str, Any]]:
    query = "SELECT * FROM interventions WHERE klass=?"
    if active_only:
        query += " AND active=1"
    query += " ORDER BY priority DESC, created_at DESC"
    with connect() as conn:
        rows = conn.execute(query, (klass,)).fetchall()
    out: list[dict[str, Any]] = []
    for r in rows:
        item: dict[str, Any] = {
            "id": int(r["id"]),
            "klass": r["klass"],
            "code": r["code"],
            "problem": r["problem"],
            "priority": int(r["priority"]),
            "active": bool(r["active"]),
            "created_at": r["created_at"],
        }
        if include_answer:
            item["answer"] = json.loads(r["answer"])
        out.append(item)
    return out


# ---------------------------------------------------------------- teacher ----

def _cluster_insights(
    code: str,
    count: int,
    students: int,
    solved: int,
    avg_break: float,
    avg_attempts: float,
) -> tuple[str, str]:
    info = CODE_INFO.get(code, CODE_INFO["UNCLASSIFIED"])
    solved_pct = int(round((solved / count) * 100)) if count else 0
    insight_en = (
        f"{count} event(s) across {students} student(s); {solved_pct}% resolved, "
        f"avg break line {avg_break:.1f}, avg attempts {avg_attempts:.1f} — {info['concept_en']}."
    )
    insight_hi = (
        f"{students} छात्र(ों) में {count} घटनाएँ; {solved_pct}% हल, "
        f"औसत त्रुटि पंक्ति {avg_break:.1f}, औसत प्रयास {avg_attempts:.1f} — {info['concept_hi']}।"
    )
    return insight_en, insight_hi


def teacher_overview(klass: str = "10-B", limit_examples: int = 4) -> dict[str, Any]:
    with connect() as conn:
        class_rows = conn.execute(
            "SELECT DISTINCT klass FROM students ORDER BY klass"
        ).fetchall()
        classes = [str(r["klass"]) for r in class_rows if r["klass"]]
        if klass not in classes:
            classes.append(klass)
            classes.sort()

        rows = conn.execute(
            """
            SELECT e.code                                  AS code,
                   COUNT(*)                                AS n,
                   COUNT(DISTINCT e.student_id)            AS students,
                   SUM(e.solved)                           AS solved,
                   AVG(e.break_line)                       AS avg_break,
                   AVG(e.attempts)                         AS avg_attempts,
                   AVG(e.confidence)                       AS avg_confidence
            FROM events e JOIN students s ON s.id = e.student_id
            WHERE s.klass = ?
            GROUP BY e.code
            ORDER BY n DESC
            """,
            (klass,),
        ).fetchall()

        interventions = list_interventions(klass, active_only=True, include_answer=False)
        iv_by_code = {iv["code"]: iv for iv in interventions}

        clusters = []
        for row in rows:
            code = row["code"]
            iv = iv_by_code.get(code)
            examples = conn.execute(
                """
                SELECT e.session_id, e.break_line, e.attempts, e.solved, e.confidence,
                       e.is_seeded, s.problem
                FROM events e
                JOIN sessions s ON s.id = e.session_id
                JOIN students owner ON owner.id = e.student_id
                WHERE e.code = ? AND owner.klass = ?
                ORDER BY e.created_at DESC LIMIT ?
                """,
                (code, klass, limit_examples),
            ).fetchall()
            avg_break = round(row["avg_break"] or 0.0, 1)
            avg_attempts = round(row["avg_attempts"] or 0.0, 2)
            avg_conf = round(row["avg_confidence"] or 0.0, 2)
            solved_count = int(row["solved"] or 0)
            insight_en, insight_hi = _cluster_insights(
                code, int(row["n"]), int(row["students"]), solved_count, avg_break, avg_attempts
            )
            clusters.append(
                {
                    "code": code,
                    "count": int(row["n"]),
                    "students": int(row["students"]),
                    "solved": solved_count,
                    "priority": int(iv["priority"]) if iv else 0,
                    "is_priority": bool(iv and iv["priority"]),
                    "assigned_practice": iv["problem"] if (iv and iv["problem"]) else None,
                    "avg_attempts": avg_attempts,
                    "avg_break_line": avg_break,
                    "avg_confidence": avg_conf,
                    "insight_en": insight_en,
                    "insight_hi": insight_hi,
                    "examples": [
                        {
                            "session": e["session_id"],
                            "break_line": e["break_line"],
                            "attempts": e["attempts"],
                            "solved": bool(e["solved"]),
                            "confidence": round(e["confidence"], 2),
                            "problem": (e["problem"] or "")[:120],
                            "is_seeded": bool(e["is_seeded"]),
                            "source": "seeded" if e["is_seeded"] else "live",
                        }
                        for e in examples
                    ],
                }
            )

        totals = conn.execute(
            """
            SELECT COUNT(*) AS reports,
                   COUNT(DISTINCT e.student_id) AS students,
                   SUM(CASE WHEN e.is_seeded = 0 THEN 1 ELSE 0 END) AS live_reports,
                   SUM(CASE WHEN e.is_seeded = 1 THEN 1 ELSE 0 END) AS seeded_reports
            FROM events e JOIN students s ON s.id = e.student_id WHERE s.klass = ?
            """,
            (klass,),
        ).fetchone()

    return {
        "class": klass,
        "klass": klass,
        "classes": classes,
        "reports": int(totals["reports"] or 0),
        "students": int(totals["students"] or 0),
        "live_reports": int(totals["live_reports"] or 0),
        "seeded_reports": int(totals["seeded_reports"] or 0),
        "clusters": clusters,
        "interventions": interventions,
    }
