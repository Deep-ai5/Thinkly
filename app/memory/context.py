"""Persistent context memory — written here, on SQLite, with no vendor.

Two writers, one rule:

    events   are written only by the verifier path (deterministic facts)
    prefs    are written only by the student (their own stated preferences)

Nothing a model produced is ever stored as a fact. That is the whole difference
between memory that helps a tutor and memory that lies about the maths.
"""
from __future__ import annotations

from .. import db

CODE_PHRASE = {
    "en": {
        "SIGN_MOVE": "you have lost a sign moving a term",
        "DISTRIBUTION": "you have left a bracket partly multiplied",
        "SIGN_BRACKET": "a minus sign outside a bracket was not distributed",
        "ROOT_LOSS": "you have divided by the variable and lost a root",
        "EXPONENT_LAW": "you have mixed up the exponent rules",
        "ARITHMETIC": "a constant calculation has slipped",
        "UNIT_SLIP": "a unit conversion has been missed",
        "LIKE_TERMS": "unlike variable and constant terms were merged",
        "FACTORIZATION": "the factor pair signs or product slipped",
        "QUAD_FORMULA_SIGN": "a sign slipped in the quadratic formula",
        "ONE_SIDED_OP": "an operation was applied to only one side",
        "UNCLASSIFIED": "an unfamiliar break has appeared",
    },
    "hi": {
        "SIGN_MOVE": "पद बदलते समय चिह्न छूटा है",
        "DISTRIBUTION": "ब्रैकेट का गुणा अधूरा रहा है",
        "SIGN_BRACKET": "कोष्ठक के बाहर का ऋण चिह्न अंदर नहीं लागू हुआ",
        "ROOT_LOSS": "चर से भाग देकर मूल खोया है",
        "EXPONENT_LAW": "घातांक नियम में गड़बड़ हुई है",
        "ARITHMETIC": "संख्या की गणना में चूक हुई है",
        "UNIT_SLIP": "इकाई बदलनी छूटी है",
        "LIKE_TERMS": "असमान पदों को जोड़ दिया गया है",
        "FACTORIZATION": "गुणनखंड के चिह्न या गुणनफल में चूक हुई है",
        "QUAD_FORMULA_SIGN": "द्विघात सूत्र में चिह्न की गलती हुई है",
        "ONE_SIDED_OP": "संक्रिया केवल एक पक्ष पर की गई है",
        "UNCLASSIFIED": "एक नई तरह की गलती मिली है",
    },
}


def recall(student_id: str, lang: str = "en") -> dict:
    """Read the profile and turn it into something the tutor can act on."""
    profile = db.student_profile(student_id)
    counts = {c["code"]: c["count"] for c in profile["codes"]}
    top = profile["top_code"]
    count = counts.get(top, 0) if top else 0
    sticky = bool(top and count >= 2)

    line = ""
    if top and count:
        phrase = CODE_PHRASE.get(lang, CODE_PHRASE["en"]).get(top, "")
        if lang == "hi":
            line = (f"पहली बार दर्ज हुआ: {phrase}।"
                    if count == 1 else f"याद है: {phrase} — अब तक {count} बार।")
        else:
            line = (f"First time recorded: {phrase}. I will remember it."
                    if count == 1 else f"I remember this: {phrase} — {count} times so far.")

    klass = db.get_student_class(student_id)
    teacher_interventions = db.list_interventions(klass, active_only=True, include_answer=False)

    return {
        "profile": profile,
        "seen_before": profile["events"] > 0,
        "top_code": top,
        "top_count": count,
        "counts": counts,
        "sessions": profile["sessions"],
        "sticky": sticky,
        "line": line,
        "transfer": profile["transfer"],
        "mastery": profile["mastery"],
        "teacher_interventions": teacher_interventions,
    }


def record(student_id: str, session_id: str, verdict: dict, attempts: int, solved: bool) -> None:
    """Write one verified fact and keep its outcome current across retries.

    The original diagnosis remains one event per session. A later correct chain
    resolves that event; it is not inserted as a second misconception and cannot
    remain ``solved=0`` merely because the first submission was wrong.
    """
    if not verdict.get("supported", True):
        return

    has_event = db.events_for_session(session_id) > 0
    if verdict.get("break_index") is None:
        if has_event:
            db.update_event_outcome(student_id, session_id, attempts, solved)
        return

    if has_event:
        db.update_event_outcome(student_id, session_id, attempts, solved=False)
        return

    code = verdict.get("code") or "UNCLASSIFIED"
    break_index = verdict.get("break_index")
    db.add_event(
        student_id=student_id,
        session_id=session_id,
        code=code,
        break_line=(break_index + 1) if break_index is not None else None,
        attempts=attempts,
        solved=solved,
        confidence=float(verdict.get("confidence") or 0.0),
        is_seeded=False,
    )
