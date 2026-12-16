"""HTTP surface. Thin: every decision lives in a module that can be tested alone."""
from __future__ import annotations

import base64
import re
import time
import uuid

from fastapi import APIRouter, HTTPException, Request

from . import config, db
from .mathcore.verify import analyze as verify_working
from .memory import context as memory
from .narrator import narrate_answer, narrate_hint
from .schemas import (
    AnalyzeRequest, AnimateRequest, AnswerRequest, AttemptRequest, ChatRequest,
    HintRequest, InterventionRequest, LlmConfigRequest, StartSession,
    TransferCheckRequest, TransferRequest,
)
from .tutor import (
    build_hint, build_visual, can_reveal, extract_from_bytes, extract_from_sample,
    extract_from_text, generate_doubt_scene, handle_chat, is_jailbreak, lock_state,
    meaningful_attempt,
)
from .tutor.hints import no_break_hint
from .tutor.redact import redact
from .tutor.transfer import (
    _solve_physics_problem, _solve_system_problem, check_response,
    generate as generate_transfer, public_question,
)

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
    t0 = time.perf_counter()
    clean_problem = (session["problem"] or "").strip()
    clean_lines = [ln.strip() for ln in lines if ln.strip()]
    t_parse = time.perf_counter()

    verdict = verify_working(clean_problem, clean_lines)
    t_verify = time.perf_counter()
    solved = _solved(verdict)

    # Write the verified diagnosis before reading memory: the remembered card and the
    # hint then agree on the count the student is looking at.
    memory.record(session["student_id"], session["id"], verdict, session["attempts"], solved)
    recall = memory.recall(session["student_id"], lang)

    # Build the diagnosis, then strip the answer out of it before anything leaves.
    public = redact(verdict, unlocked=session["revealed"] or solved)
    visual = build_visual(public, lang, problem=session["problem"])
    telemetry = {
        "parse_ms": round((t_parse - t0) * 1000.0, 2),
        "verify_ms": round((t_verify - t_parse) * 1000.0, 2),
        "verifier": "sympy",
        "schema_version": "2.0",
    }
    return {
        "verdict": public,
        "recall": recall,
        "visual": visual,
        "solved": solved,
        "telemetry": telemetry,
    }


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
        "llm_key_configured": config.llm_key_configured(),
        "llm_provider": config.llm_provider(),
        "vision": config.vision_enabled() or config.VISION_ENABLED,
        "version": "2.0.0",
    }


@router.post("/config/llm")
def configure_llm(body: LlmConfigRequest) -> dict:
    requested = body.enabled if body.enabled is not None else body.llm_enabled
    if requested is None:
        raise HTTPException(status_code=422, detail="Provide 'enabled' boolean")
    config.set_llm_override(bool(requested))
    active = config.llm_enabled()
    message = ""
    if requested and not config.llm_key_configured():
        message = "No LLM API key configured; keeping deterministic offline mode."
    return {
        "ok": True,
        "llm": active,
        "llm_enabled": active,
        "key_configured": config.llm_key_configured(),
        "provider": config.llm_provider(),
        "message": message,
    }


@router.post("/session")
def start_session(body: StartSession) -> dict:
    db.ensure_student(body.student_id, label=body.student_id, klass=body.klass)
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
    db.ensure_student(body.student_id, label=body.student_id, klass=body.klass)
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
        "telemetry": result["telemetry"],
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
            "telemetry": result["telemetry"],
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
        "telemetry": result["telemetry"],
    }


@router.post("/hint")
def hint(body: HintRequest) -> dict:
    session = _session_or_404(body.session_id)
    verdict = verify_working(session["problem"], session["lines"])
    recall = memory.recall(session["student_id"], body.lang)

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


@router.post("/ocr")
async def ocr_extract(request: Request) -> dict:
    """Extract problem and working lines from a sample, uploaded photo, or pasted text."""
    content_type = (request.headers.get("content-type") or "").lower()
    lang = "en"
    sample_id = ""
    raw_text = ""
    image_bytes = b""
    mime_type = "image/png"

    if "multipart/form-data" in content_type:
        form = await request.form()
        lang = str(form.get("lang") or "en")
        sample_id = str(form.get("sample_id") or "").strip()
        raw_text = str(form.get("raw_text") or "").strip()
        upload = form.get("file") or form.get("image")
        if upload is not None and hasattr(upload, "read"):
            image_bytes = await upload.read()
            mime_type = getattr(upload, "content_type", None) or "image/png"
    else:
        try:
            body = await request.json()
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=400, detail="Invalid OCR request payload") from exc
        if not isinstance(body, dict):
            raise HTTPException(status_code=400, detail="OCR payload must be a JSON object")
        lang = str(body.get("lang") or "en")
        sample_id = str(body.get("sample_id") or "").strip()
        raw_text = str(body.get("raw_text") or "").strip()
        mime_type = str(body.get("mime_type") or "image/png")
        b64 = str(body.get("image_base64") or "").strip()
        if b64:
            b64_clean = re.sub(r"^data:image/[a-zA-Z+]+;base64,", "", b64)
            try:
                image_bytes = base64.b64decode(b64_clean, validate=True)
            except Exception as exc:  # noqa: BLE001
                raise HTTPException(status_code=422, detail="Invalid base64 image") from exc

    lang = "hi" if lang == "hi" else "en"
    if sample_id:
        return extract_from_sample(sample_id, lang=lang)
    if image_bytes:
        return extract_from_bytes(image_bytes, lang=lang, mime_type=mime_type)
    if raw_text:
        return extract_from_text(raw_text, lang=lang)
    raise HTTPException(status_code=422, detail="Provide sample_id, an uploaded image file, or raw_text")


@router.post("/chat")
def chat_turn(body: ChatRequest) -> dict:
    """Socratic chat turn that strictly enforces the server-side Answer Lock."""
    session = _session_or_404(body.session_id)
    verdict = verify_working(session["problem"], session["lines"])
    recall = memory.recall(session["student_id"], body.lang)
    reply = handle_chat(session, verdict, recall, body.message, body.lang)

    if reply.get("should_unlock"):
        session = db.update_session(session["id"], revealed=True)
        reply["lock"] = _lock(session, _solved(verdict))
    elif reply.get("kind") == "step_check":
        new_lines = reply.pop("candidate_lines", session["lines"])
        counted = bool(reply.get("counted"))
        if counted:
            attempts = session["attempts"] + 1
            log = session["attempt_log"] + [{"at": attempts, "lines": new_lines}]
            session = db.update_session(session["id"], lines=new_lines, attempts=attempts, attempt_log=log)
        else:
            session = db.update_session(session["id"], lines=new_lines)
        raw_step_verdict = verify_working(session["problem"], new_lines)
        step_solved = _solved(raw_step_verdict)
        memory.record(session["student_id"], session["id"], raw_step_verdict, session["attempts"], step_solved)
        recall = memory.recall(session["student_id"], body.lang)
        public_step = redact(raw_step_verdict, unlocked=session["revealed"] or step_solved)
        reply["verdict"] = public_step
        reply["visual"] = build_visual(public_step, body.lang, problem=session["problem"])
        reply["memory"] = recall
        reply["lock"] = _lock(session, step_solved)

    return reply


@router.post("/genui/animate")
def animate_doubt(body: AnimateRequest) -> dict:
    """Generate a validated Tier-2 animated SVG scene for a conceptual doubt."""
    prompt = (body.prompt or body.doubt_text or "").strip()
    if not prompt:
        raise HTTPException(status_code=422, detail="prompt is required")

    problem_context = ""
    anchor_solutions: list[str] | None = None
    unlocked = False
    if body.session_id:
        session = db.get_session(body.session_id)
        if session:
            problem_context = session["problem"]
            verdict = verify_working(session["problem"], session["lines"])
            anchor_solutions = verdict.get("anchor_solutions") or []
            unlocked = bool(session["revealed"]) or _solved(verdict)

    result = generate_doubt_scene(
        prompt=prompt,
        lang=body.lang,
        problem_context=problem_context,
        anchor_solutions=anchor_solutions,
        unlocked=unlocked,
    )
    return {"ok": True, **result}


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
        phys = _solve_physics_problem(item["problem"])
        sys_sol = _solve_system_problem(item["problem"])
        if phys:
            answer_text = phys["answer_text"]
        elif sys_sol:
            answer_text = sys_sol["answer_text"]
        else:
            answer_text = ", ".join(f"x = {root}" for root in item["answer"])
        payload["answer_text"] = item.get("answer_text") or answer_text
        payload["feedback"]["answer"] = payload["answer"]
        payload["feedback"]["answer_text"] = payload["answer_text"]
    return payload


@router.get("/teacher/overview")
def teacher_overview(klass: str = "10-B") -> dict:
    return db.teacher_overview(klass)


@router.post("/teacher/intervention")
def teacher_intervention(body: InterventionRequest) -> dict:
    """Create or update a classroom intervention and optionally assign verified practice."""
    problem = body.problem.strip()
    answer_list: list[str] = []

    if not problem and body.assign_practice:
        generated = generate_transfer(body.code, "en")
        problem = generated["problem"]
        answer_list = list(generated["answer"])
    elif problem:
        phys = _solve_physics_problem(problem)
        sys_sol = _solve_system_problem(problem)
        if phys:
            answer_list = phys["answer"]
        elif sys_sol:
            answer_list = sys_sol["answer"]
        else:
            v = verify_working(problem, [problem])
            if v.get("supported") and v.get("anchor_solutions"):
                answer_list = list(v["anchor_solutions"])

    intervention = db.upsert_intervention(
        klass=body.klass,
        code=body.code,
        problem=problem,
        answer=answer_list,
        priority=body.priority,
        active=body.active,
    )
    return {
        "ok": True,
        "intervention": intervention,
        "overview": db.teacher_overview(body.klass),
    }


@router.post("/reset")
def reset() -> dict:
    from .seed import reset_demo
    reset_demo()
    return {"ok": True}
