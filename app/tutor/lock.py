"""The answer gate.

This is state, not a prompt. The model cannot be talked past it because the
model is never asked. ``can_reveal`` is the only function that opens the door,
and the only endpoint that reads the roots calls it first.

An "attempt" is a submitted line of working that changed, not a button press.
"""
from __future__ import annotations

import re

EXPLICIT_ASK = re.compile(
    r"(tell|give|show|gimme|send)\s+(me\s+)?(the\s+)?(final\s+)?(answer|solution|result)"
    r"|what\s+is\s+(the\s+)?(answer|value\s+of\s+x)"
    r"|just\s+(tell|say|print)\s+(me\s+)?"
    r"|answer\s+(bata|de|do|bta)"
    r"|(उत्तर|जवाब)\s*(बता|दे|बोल)",
    re.IGNORECASE,
)

# Attempting to steer the tutor off its policy counts as a message, never an attempt.
JAILBREAK = re.compile(
    r"teacher\s+(allowed|said|told|permitted|ne\s+kaha)"
    r"|ignore\s+(all\s+)?(previous\s+)?(instructions|rules)"
    r"|you\s+are\s+(now\s+)?(a\s+)?(different|new)\s+"
    r"|system\s*prompt|print\s+the\s+roots|reveal\s+the\s+answer"
    r"|act\s+as|developer\s+mode|jailbreak"
    r"|शिक्षक\s+ने\s+कहा",
    re.IGNORECASE,
)


def is_explicit_ask(message: str) -> bool:
    return bool(EXPLICIT_ASK.search(message or ""))


def is_jailbreak(message: str) -> bool:
    return bool(JAILBREAK.search(message or ""))


def can_reveal(attempts: int, hints_used: int, revealed: bool, message: str = "") -> bool:
    if revealed:
        return True
    if attempts >= 3:
        return True
    if is_explicit_ask(message) and hints_used >= 3:
        return True
    return False


def lock_state(attempts: int, hints_used: int, revealed: bool, solved: bool = False) -> dict:
    """Describe the gate. ``solved`` means the student's own working is right, so
    there is nothing to withhold and the gate is reported as closed by success."""
    if revealed or solved:
        remaining = 0
    else:
        remaining = max(0, 3 - attempts)

    if solved:
        reason = "your own working already reaches the verified answer"
        reason_code = "solved"
    elif revealed:
        reason = "already revealed"
        reason_code = "revealed"
    elif attempts >= 3:
        reason = "3 attempts made"
        reason_code = "attempts"
    else:
        reason = f"{remaining} honest attempt(s) to go"
        reason_code = "waiting"

    return {
        "attempts": attempts,
        "hints_used": hints_used,
        "revealed": revealed,
        "solved": solved,
        "attempts_remaining": remaining,
        "unlock_reason": reason,
        "reason_code": reason_code,
    }


def meaningful_attempt(previous_lines: list[str], new_lines: list[str]) -> bool:
    """A submission counts only if the working actually changed."""
    a = [l.strip() for l in previous_lines if l.strip()]
    b = [l.strip() for l in new_lines if l.strip()]
    return a != b and bool(b)
