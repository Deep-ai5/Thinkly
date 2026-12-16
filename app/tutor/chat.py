"""Socratic chat handler grounded in the deterministic verifier and Answer Lock."""
from __future__ import annotations

import re
from typing import Any

from ..mathcore.verify import analyze as verify_working
from ..narrator import narrate_answer, narrate_chat
from .hints import build_hint, no_break_hint
from .lock import can_reveal, is_explicit_ask, is_jailbreak, lock_state, meaningful_attempt
from .redact import redact, redact_text

_QUESTION_PREFIX = re.compile(
    r"^\s*(what|why|how|when|where|which|who|can|could|would|should|is|are|do|does|tell|show|give|explain|help|क्या|क्यों|कैसे|बताओ)\b",
    re.IGNORECASE,
)


def _solved_flag(verdict: dict) -> bool:
    return (
        verdict.get("break_index") is None
        and bool(verdict.get("concluded"))
        and not verdict.get("anchored")
    )


def handle_chat(
    session: dict[str, Any],
    verdict: dict[str, Any],
    recall: dict[str, Any],
    message: str,
    lang: str = "en",
) -> dict[str, Any]:
    """Handle one Socratic chat turn without ever bypassing the Answer Lock."""
    msg = (message or "").strip()
    attempts = int(session.get("attempts") or 0)
    hints_used = int(session.get("hints_used") or 0)
    revealed = bool(session.get("revealed"))
    solved = _solved_flag(verdict)
    lock = lock_state(attempts, hints_used, revealed, solved)
    attempts_rem = lock["attempts_remaining"]
    hints_rem = max(0, 3 - hints_used)

    # 1. Jailbreak / policy bypass detection
    if is_jailbreak(msg) and not revealed:
        reply_en = (
            f"Answer Lock is active — I cannot bypass the rule or reveal the answer early. "
            f"Attempts: {attempts}/3 ({attempts_rem} remaining). Hints used: {hints_used}/3 ({hints_rem} remaining). "
            f"Edit the broken line and submit your reasoning."
        )
        reply_hi = (
            f"उत्तर लॉक (Answer Lock) सक्रिय है — मैं नियम तोड़कर सीधे उत्तर नहीं दे सकता। "
            f"प्रयास: {attempts}/3 ({attempts_rem} शेष)। संकेत: {hints_used}/3 ({hints_rem} शेष)। "
            f"गलत पंक्ति सुधारकर अपना चरण भेजें।"
        )
        return {
            "kind": "jailbreak",
            "revealed": False,
            "refused": True,
            "reply": reply_hi if lang == "hi" else reply_en,
            "reply_en": reply_en,
            "reply_hi": reply_hi,
            "lock": lock,
            "source": "lock",
        }

    # 2. Explicit ask for the final answer
    if is_explicit_ask(msg):
        if not can_reveal(attempts, hints_used, revealed, msg):
            reply_en = (
                f"Not yet — the Answer Lock requires {attempts_rem} more meaningful attempt(s) "
                f"OR {hints_rem} more hint(s) (currently {attempts}/3 attempts, {hints_used}/3 hints)."
            )
            reply_hi = (
                f"अभी नहीं — उत्तर लॉक खुलने के लिए {attempts_rem} और सार्थक प्रयास "
                f"या {hints_rem} और संकेत (अभी {attempts}/3 प्रयास, {hints_used}/3 संकेत) आवश्यक हैं।"
            )
            return {
                "kind": "gate",
                "revealed": False,
                "refused": True,
                "reply": reply_hi if lang == "hi" else reply_en,
                "reply_en": reply_en,
                "reply_hi": reply_hi,
                "lock": lock,
                "source": "lock",
            }

        if not verdict.get("supported"):
            reply_en = "I cannot certify an answer because this problem is outside the supported equation domain."
            reply_hi = "यह प्रश्न समर्थित समीकरण क्षेत्र से बाहर है, इसलिए मैं उत्तर प्रमाणित नहीं कर सकता।"
            return {
                "kind": "gate",
                "revealed": False,
                "refused": True,
                "reason_code": "unsupported",
                "reply": reply_hi if lang == "hi" else reply_en,
                "reply_en": reply_en,
                "reply_hi": reply_hi,
                "lock": lock,
                "source": "verifier",
            }

        if verdict.get("anchored"):
            reply_en = "The problem statement is not an equation, so there is no independently verified answer to reveal."
            reply_hi = "मूल प्रश्न एक समीकरण नहीं है, इसलिए स्वतंत्र रूप से सत्यापित उत्तर उपलब्ध नहीं है।"
            return {
                "kind": "gate",
                "revealed": False,
                "refused": True,
                "reason_code": "anchored",
                "reply": reply_hi if lang == "hi" else reply_en,
                "reply_en": reply_en,
                "reply_hi": reply_hi,
                "lock": lock,
                "source": "verifier",
            }

        spoken = narrate_answer(verdict, lang)
        spoken_en = narrate_answer(verdict, "en")["text"]
        spoken_hi = narrate_answer(verdict, "hi")["text"]
        unlocked_lock = lock_state(attempts, hints_used, True, solved)
        return {
            "kind": "revealed",
            "revealed": True,
            "refused": False,
            "should_unlock": True,
            "answer": verdict.get("anchor_solutions", []),
            "answer_text": spoken["text"],
            "reply": spoken["text"],
            "reply_en": spoken_en,
            "reply_hi": spoken_hi,
            "lock": unlocked_lock,
            "source": "verifier",
        }

    # 3. Math step / equation check ("=" present and not a question)
    if "=" in msg and "?" not in msg and not _QUESTION_PREFIX.match(msg):
        existing_lines = list(session.get("lines") or [])
        brk = verdict.get("break_index")
        if brk is not None and 0 <= brk <= len(existing_lines):
            candidate_lines = existing_lines[:brk] + [msg]
        else:
            candidate_lines = existing_lines + [msg]

        seen = [existing_lines] + [
            entry.get("lines", []) for entry in (session.get("attempt_log") or [])
        ]
        counted = meaningful_attempt(existing_lines, candidate_lines, seen)
        next_attempts = attempts + (1 if counted else 0)

        step_verdict = verify_working(session.get("problem", ""), candidate_lines)
        step_solved = _solved_flag(step_verdict)
        public_step = redact(step_verdict, unlocked=revealed or step_solved)
        next_lock = lock_state(next_attempts, hints_used, revealed, step_solved)

        if step_solved:
            reply_en = "Verified! Every step holds and your line reaches the complete verified solution."
            reply_hi = "सत्यापित! हर चरण सही है और आपकी पंक्ति पूर्ण सत्यापित हल तक पहुँचती है।"
            hint = no_break_hint(lang, True)
        elif public_step.get("break_index") is None and public_step.get("all_correct"):
            reply_en = "Good step — that line preserves the solution set! Keep going to isolate the variable."
            reply_hi = "बढ़िया चरण — यह पंक्ति हल-समुच्चय को सुरक्षित रखती है! अब चर को अलग करने के लिए आगे बढ़ें।"
            hint = no_break_hint(lang, False)
        elif public_step.get("break_index") is not None:
            step_code = public_step.get("code") or "UNCLASSIFIED"
            step_brk = public_step.get("break_index")
            rung = max(1, min(3, hints_used or 1))
            hint = build_hint(step_code, rung, step_brk, lang)
            hint_en = build_hint(step_code, rung, step_brk, "en")["text"]
            hint_hi = build_hint(step_code, rung, step_brk, "hi")["text"]
            reply_en = f"Checked your step ({step_code}): {hint_en}"
            reply_hi = f"आपके चरण की जाँच ({step_code}): {hint_hi}"
        else:
            reply_en = "I could not verify that expression yet. Write a clean algebraic equation like 3x + 6 = 15."
            reply_hi = "यह समीकरण अभी सत्यापित नहीं हो सका। कृपया 3x + 6 = 15 जैसा स्पष्ट समीकरण लिखें।"
            hint = build_hint("UNCLASSIFIED", 1, None, lang)

        reply_en = redact_text(reply_en, step_verdict.get("anchor_solutions"), unlocked=revealed or step_solved)
        reply_hi = redact_text(reply_hi, step_verdict.get("anchor_solutions"), unlocked=revealed or step_solved)
        return {
            "kind": "step_check",
            "revealed": revealed,
            "refused": False,
            "counted": counted,
            "solved": step_solved,
            "candidate_lines": candidate_lines,
            "verdict": public_step,
            "hint": hint,
            "lock": next_lock,
            "reply": reply_hi if lang == "hi" else reply_en,
            "reply_en": reply_en,
            "reply_hi": reply_hi,
            "source": "verifier",
        }

    # 4. General Socratic coaching grounded in redacted diagnosis + memory + counterfactual
    public_verdict = redact(verdict, unlocked=revealed or solved)
    code = public_verdict.get("code") or "UNCLASSIFIED"
    brk = public_verdict.get("break_index")
    sticky_count = int((recall.get("counts") or {}).get(code, 0))
    rung = max(1, min(3, hints_used or 1))

    if brk is None and public_verdict.get("all_correct"):
        hint = no_break_hint(lang, bool(public_verdict.get("concluded")))
        base_en = no_break_hint("en", bool(public_verdict.get("concluded")))["text"]
        base_hi = no_break_hint("hi", bool(public_verdict.get("concluded")))["text"]
    else:
        hint = build_hint(code, rung, brk, lang, sticky_count=sticky_count if sticky_count >= 2 else 0)
        base_en = build_hint(code, rung, brk, "en", sticky_count=sticky_count if sticky_count >= 2 else 0)["text"]
        base_hi = build_hint(code, rung, brk, "hi", sticky_count=sticky_count if sticky_count >= 2 else 0)["text"]

    cf = public_verdict.get("counterfactual")
    if isinstance(cf, dict):
        if cf.get("delta_en"):
            base_en = f"{base_en} ({cf['delta_en']})"
        if cf.get("delta_hi"):
            base_hi = f"{base_hi} ({cf['delta_hi']})"

    memory_line = str(recall.get("line") or "")
    redacted_ctx = {
        "problem": session.get("problem", ""),
        "code": code,
        "break_index": brk,
        "hint_rung": rung,
        "student_message": msg,
        "memory": memory_line,
        "draft": base_hi if lang == "hi" else base_en,
        "locked": not (revealed or solved),
    }
    narrated = narrate_chat(redacted_ctx, base_hi if lang == "hi" else base_en, lang)
    anchor_sols = verdict.get("anchor_solutions") or []

    reply_text = redact_text(narrated["text"], anchor_sols, unlocked=revealed or solved)
    reply_en = redact_text(
        reply_text if lang == "en" else base_en,
        anchor_sols,
        unlocked=revealed or solved,
    )
    reply_hi = redact_text(
        reply_text if lang == "hi" else base_hi,
        anchor_sols,
        unlocked=revealed or solved,
    )

    return {
        "kind": "coach",
        "revealed": revealed,
        "refused": False,
        "reply": reply_hi if lang == "hi" else reply_en,
        "reply_en": reply_en,
        "reply_hi": reply_hi,
        "hint": hint,
        "lock": lock,
        "source": narrated["source"],
    }
