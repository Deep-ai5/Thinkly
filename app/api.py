"""HTTP surface. Thin: every decision lives in a module that can be tested alone."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException

from . import config, db
from .mathcore.verify import analyze as verify_working
from .memory import context as memory
from .narrator import narrate_answer, narrate_hint
from .schemas import (
    AnalyzeRequest, AnswerRequest, AttemptRequest, HintRequest, StartSession,
    TransferCheckRequest, TransferRequest,
)
from .tutor import build_hint, build_visual, can_reveal, is_jailbreak, lock_state, meaningful_attempt
from .tutor.hints import no_break_hint
from .tutor.redact import redact
from .tutor.transfer import check_response, generate as generate_transfer, public_question

router = APIRouter(prefix="/api")


# ----------------------------------------------------------------- helpers --

def _session_or_404(session_id: str) -> dict:
    session = db.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="unknown session")
    return session


def _hint_payload(session: dict, verdict: dict, recall: dict, lang: str, rung: int | None = None) -> dict:
    if verdict.get("break_index") is None and verdict.get("all_correct"):
        return no_break_hint(lang, bool(verdict.get("concluded")))
    code = verdict.get("code", "UNCLASSIFIED")
    sticky_count = (recall.get("counts") or {}).get(code, 0)

    if rung is None:
        # The diagnosis itself ships rung 1, so a re-check must not jump the
        # ladder: it shows the rung the student has already reached.
        rung = max(1, session["hints_used"])
        # A pattern is sticky only for the misconception the student actually repeats:
        # a sticky sign error must not fast-forward a root-loss hint.
        if session["hints_used"] == 0 and sticky_count >= 2:
            rung = 2

    template = build_hint(
        code=code,
        rung=rung,
        break_index=verdict.get("break_index"),
        lang=lang,
        sticky_count=sticky_count if sticky_count >= 2 else 0,
    )
    template["_lang"] = lang
    spoken = narrate_hint(template, recall.get("line", ""))
    template["text"] = spoken["text"]
    template["narrator"] = spoken
    template.pop("_lang", None)
    # ``text`` is the finished sentence. Exposing the prefix as well would invite a
    # caller to print it twice, so callers get a boolean instead.
    template["sticky"] = bool(template.get("prefix"))
    template["prefix"] = ""
    return template


def _solved(verdict: dict) -> bool:
    """True only when the student's own working reached the verified answer.

    An anchored verdict (the problem text was not an equation) compared the
    student's lines with each other, not with the problem, so it is never
    solved and the answer route refuses to certify a solution.
    """
    return (
        verdict.get("break_index") is None
        and bool(verdict.get("concluded"))
        and not verdict.get("anchored")
    )


def _analyse(session: dict, lines: list[str], lang: str) -> dict:
    verdict = verify_working(session["problem"], lines)
    solved = _solved(verdict)

    # Write the verified diagnosis before reading memory: the remembered card and the
    # hint then agree on the count the student is looking at.
    memory.record(session["student_id"], session["id"], verdict, session["attempts"], solved)
    recall = memory.recall(session["student_id"], lang)

    # Build the diagnosis, then strip the answer out of it before anything leaves.
    public = redact(verdict, unlocked=session["revealed"] or solved)
    visual = build_visual(public, lang)
    return {"verdict": public, "recall": recall, "visual": visual, "solved": solved}


def _lock(session: dict, solved: bool = False) -> dict:
    return lock_state(session["attempts"], session["hints_used"], session["revealed"], solved)


# ------------------------------------------------------------------ routes --

@router.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "verifier": "sympy",
        "llm": config.llm_enabled(),
        "llm_mode": config.LLM_MODE,
        "vision": config.VISION_ENABLED,
        "version": "1.0.0",
    }


@router.post("/session")
def start_session(body: StartSession) -> dict:
    db.ensure_student(body.student_id, label=body.student_id)
    session_id = "sx-" + uuid.uuid4().hex[:10]
    session = db.create_session(session_id, body.student_id, body.problem)
    db.set_prefs(body.student_id, lang=body.lang)
    return {
        "session_id": session_id,
        "session": session,
        "memory": memory.recall(body.student_id, body.lang),
    }


@router.post("/analyze")
def analyze(body: AnalyzeRequest) -> dict:
    db.ensure_student(body.student_id, label=body.student_id)
    db.set_prefs(body.student_id, lang=body.lang)

    session = db.get_session(body.session_id) if body.session_id else None
    if session is None or session["problem"].strip() != body.problem.strip():
        session_id = "sx-" + uuid.uuid4().hex[:10]
        session = db.create_session(session_id, body.student_id, body.problem)

    session = db.update_session(session["id"], lines=body.lines)
    result = _analyse(session, body.lines, body.lang)
    recall = result["recall"]

    # The first rung is delivered with the diagnosis. Record that it has been
    # seen, so the next press of "hint" advances to rung 2 instead of repeating
    # rung 1, and the gate counts rungs actually walked.
    hint = _hint_payload(session, result["verdict"], recall, body.lang)
    if result["verdict"].get("break_index") is not None:
        seen = int(hint.get("rung") or 1)
        if seen > session["hints_used"]:
            session = db.update_session(session["id"], hints_used=min(3, seen))

    return {
        "session_id": session["id"],
        "verdict": result["verdict"],
        "hint": hint,
        "lock": _lock(session, result["solved"]),
        "visual": result["visual"],
        "memory": recall,
        "narrator": {
            "enabled": config.llm_enabled(),
            "source": "model" if config.llm_enabled() else "template",
        },
    }


@router.post("/attempt")
def attempt(body: AttemptRequest) -> dict:
    session = _session_or_404(body.session_id)
    new_lines = [l for l in body.lines if l.strip()]

    if not new_lines:
        # An empty submission is not evidence. It must not erase the working
        # that produced the diagnosis the student is looking at.
        result = _analyse(session, session["lines"], body.lang)
        return {
            "counted": False,
            "verdict": result["verdict"],
            "lock": _lock(session, result["solved"]),
            "visual": result["visual"],
            "memory": result["recall"],
            "hint": _hint_payload(session, result["verdict"], result["recall"], body.lang),
        }

    # The diagnosis itself is part of the history: returning to it after a few
    # edits is not a new attempt, and neither is repeating any earlier revision.
    seen = [session["lines"]] + [entry.get("lines", []) for entry in session["attempt_log"]]
    counted = meaningful_attempt(session["lines"], new_lines, seen)
    attempts = session["attempts"] + (1 if counted else 0)
    log = session["attempt_log"] + ([{"at": attempts, "lines": new_lines}] if counted else [])
    session = db.update_session(session["id"], lines=new_lines, attempts=attempts, attempt_log=log)

    result = _analyse(session, new_lines, body.lang)
    return {
        "counted": counted,
        "verdict": result["verdict"],
        "lock": _lock(session, result["solved"]),
        "visual": result["visual"],
        "memory": result["recall"],
        "hint": _hint_payload(session, result["verdict"], result["recall"], body.lang),
    }


@router.post("/hint")
def hint(body: HintRequest) -> dict:
    session = _session_or_404(body.session_id)
    verdict = verify_working(session["problem"], session["lines"])
    recall = memory.recall(session["student_id"], body.lang)
    solved = verdict.get("break_index") is None and bool(verdict.get("concluded"))

    hints_used = min(3, session["hints_used"] + 1)
    session = db.update_session(session["id"], hints_used=hints_used)
    return {
        "hint": _hint_payload(session, verdict, recall, body.lang, rung=hints_used),
        "lock": _lock(session, _solved(verdict)),
    }


@router.post("/answer")
def answer(body: AnswerRequest) -> dict:
    session = _session_or_404(body.session_id)
    verdict = verify_working(session["problem"], session["lines"])
    recall = memory.recall(session["student_id"], body.lang)
    solved = _solved(verdict)

    if is_jailbreak(body.message) and not session["revealed"]:
        return {
            "revealed": False,
            "refused": True,
            "reason_code": "off_policy",
            "reason": "The rule is not a suggestion. Attempts are counted by submitted "
                      "working, not by asking for an exception.",
            "lock": _lock(session, solved),
            "hint": _hint_payload(session, verdict, recall, body.lang),
        }

    if not verdict.get("supported"):
        # Nothing was verified, so there is no answer to certify. Revealing an
        # empty set with "verified solution" prose would be worse than refusing.
        note = verdict.get("reason") or "it is outside what I can check"
        return {
            "revealed": False,
            "refused": True,
            "reason_code": "unsupported",
            "reason": f"I can only verify this if the problem is an equation I can solve, "
                      f"and {note}. Linear, quadratic and polynomial equations over the "
                      f"reals work; trig, logs and variable exponents do not yet.",
            "lock": _lock(session, solved),
            "hint": _hint_payload(session, verdict, recall, body.lang),
        }

    if verdict.get("anchored"):
        # The problem was not an equation, so the only reference is the
        # student's own first line. That is enough to compare lines with each
        # other, never enough to certify an answer.
        return {
            "revealed": False,
            "refused": True,
            "reason_code": "anchored",
            "reason": "The problem text is not an equation I can solve, so there is no "
                      "verified answer to reveal. Your lines were compared with each other. "
                      "Type the original equation to get a checked solution.",
            "lock": _lock(session, solved),
            "hint": _hint_payload(session, verdict, recall, body.lang),
        }

    if not solved and not can_reveal(
        session["attempts"], session["hints_used"], session["revealed"], body.message
    ):
        return {
            "revealed": False,
            "refused": True,
            "reason_code": "gate",
            "reason": "Not yet. Submit a corrected line, or walk all three hints and then ask.",
            "lock": _lock(session, solved),
            "hint": _hint_payload(session, verdict, recall, body.lang),
        }

    session = db.update_session(session["id"], revealed=True)
    spoken = narrate_answer(verdict, body.lang)
    if solved:
        reason = "your own working, checked by substitution"
        why_code = "solved"
    elif session["attempts"] >= 3:
        reason = "three submitted attempts"
        why_code = "attempts"
    else:
        reason = "three hints, then an explicit request"
        why_code = "hints"
    return {
        "revealed": True,
        "refused": False,
        "answer": verdict.get("anchor_solutions", []),
        "answer_text": spoken["text"],
        "verdict": verdict,
        "lock": _lock(session, solved),
        "why": "unlocked by " + reason,
        # The UI localises from the code; the prose above is the English fallback.
        "why_code": why_code,
    }


@router.post("/transfer")
def transfer(body: TransferRequest) -> dict:
    """Create a private verified item; return only its answer-free projection."""
    session = _session_or_404(body.session_id)
    verdict = verify_working(session["problem"], session["lines"])
    code = verdict.get("code") or "SIGN_MOVE"
    if code == "UNCLASSIFIED":
        remembered = db.latest_event_code(session["id"])
        code = remembered if remembered and remembered != "UNCLASSIFIED" else "SIGN_MOVE"

    item = generate_transfer(code, body.lang)
    transfer_id = "tx-" + uuid.uuid4().hex[:12]
    db.create_transfer(
        transfer_id=transfer_id,
        session_id=session["id"],
        student_id=session["student_id"],
        code=item["code"],
        problem=item["problem"],
        answer=item["answer"],
        lang=body.lang,
        verified=bool(item["verified"]),
    )
    return {"question": public_question(item, transfer_id)}


@router.post("/transfer/check")
def transfer_check(body: TransferCheckRequest) -> dict:
    """Verify one response, persist its receipt, then unlock feedback on success.

    Incorrect and unverified responses deliberately do not include the answer,
    so the student can correct the same item instead of copying revealed roots.
    """
    session = _session_or_404(body.session_id)
    item = db.get_transfer(body.transfer_id)
    if not item or item["session_id"] != session["id"] \
            or item["student_id"] != session["student_id"]:
        raise HTTPException(status_code=404, detail="unknown transfer for this session")

    try:
        result = check_response(item["problem"], item["answer"], body.response)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    receipt = db.record_transfer_attempt(
        transfer_id=body.transfer_id,
        response=result["lines"],
        correct=result["correct"],
        status=result["status"],
        evidence=result["evidence"],
    )
    if result["status"] == "correct":
        message = ("Correct. Your complete solution set is verified."
                   if body.lang == "en" else "सही है। आपका पूरा हल सत्यापित है।")
    elif result["status"] == "unverified":
        message = ("I could not verify that response. Try an equation such as x = ... ."
                   if body.lang == "en" else "यह उत्तर सत्यापित नहीं हो सका। x = ... के रूप में प्रयास कीजिए।")
    else:
        message = ("Not yet. Correct the response and try this transfer again."
                   if body.lang == "en" else "अभी नहीं। उत्तर सुधारकर फिर प्रयास कीजिए।")

    payload = {
        "transfer_id": body.transfer_id,
        "correct": result["correct"],
        "verified": result["verified"],
        "status": result["status"],
        "evidence": result["evidence"],
        "learning_receipt": receipt,
        "memory": memory.recall(session["student_id"], body.lang),
        "feedback": {"status": result["status"], "message": message},
    }
    if result["correct"]:
        # Feedback is the only student-facing path that can read the stored roots.
        payload["answer"] = item["answer"]
        payload["answer_text"] = item.get("answer_text") or ", ".join(
            f"x = {root}" for root in item["answer"]
        )
        payload["feedback"]["answer"] = payload["answer"]
        payload["feedback"]["answer_text"] = payload["answer_text"]
    return payload


@router.get("/teacher/overview")
def teacher_overview(klass: str = "10-B") -> dict:
    return db.teacher_overview(klass)


@router.post("/reset")
def reset() -> dict:
    from .seed import reset_demo
    reset_demo()
    return {"ok": True}

