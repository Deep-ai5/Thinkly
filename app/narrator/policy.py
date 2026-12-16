"""The narrator: optional, redacted, and never in the path of the maths.

Input is a redacted verdict — misconception code, break index, attempt counters,
language, memory line. The roots are not passed in. If the model is disabled or
the call fails, the deterministic template is returned unchanged. That is why
the product works with the network unplugged.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request

from .. import config

SYSTEM = (
    "You are Cognify, a Class 10 maths tutor. You are given a verified diagnosis of a "
    "student's mistake. Write two sentences of warm, specific coaching in the requested "
    "language. Never state the final answer. Never mention that you are an AI. "
    "Do not add mathematics that is not in the diagnosis."
)


def _call(messages: list[dict], timeout: float = 6.0) -> str | None:
    if not config.llm_enabled():
        return None
    payload = json.dumps({
        "model": config.LLM_MODEL,
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": 160,
    }).encode()
    request = urllib.request.Request(
        f"{config.LLM_BASE_URL.rstrip('/')}/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {config.LLM_KEY}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = json.loads(response.read().decode())
        return body["choices"][0]["message"]["content"].strip()
    except Exception:  # noqa: BLE001 - any failure degrades to the template
        return None


def narrate_hint(template: dict, memory_line: str = "") -> dict:
    """Polish a hint. The template text is always the fallback and the source of truth."""
    base = (template.get("prefix") + " " + template.get("text", "")).strip()
    if not config.llm_enabled():
        return {"text": base, "source": "template", "llm": False}

    redacted = {
        "misconception": template.get("code"),
        "concept": template.get("concept"),
        "hint_rung": template.get("rung"),
        "language": "Hindi" if template.get("of") and template.get("_lang") == "hi" else "English",
        "prior_context": memory_line,
        "draft": base,
    }
    text = _call([
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": json.dumps(redacted, ensure_ascii=False)},
    ])
    return {"text": text or base, "source": "model" if text else "template", "llm": True}


def narrate_answer(verdict: dict, lang: str = "en") -> dict:
    roots = verdict.get("anchor_solutions") or []
    if not roots:
        text = (
            "कोई वास्तविक हल नहीं है। यह प्रतिस्थापन और वास्तविक हल-समुच्चय से जाँचा गया है।"
            if lang == "hi"
            else "No real solution. Checked by real-domain solving, not by a guess."
        )
        return {"text": text, "source": "verifier", "llm": False}
    if lang == "hi":
        text = "सत्यापित हल: " + ", ".join(f"x = {r}" for r in roots) + \
               "। यह प्रतिस्थापन से जाँचा गया है, किसी अनुमान से नहीं।"
    else:
        text = "Verified solution: " + ", ".join(f"x = {r}" for r in roots) + \
               ". Checked by substitution, not by a guess."
    return {"text": text, "source": "verifier", "llm": False}
