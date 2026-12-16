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


def _call_openai(messages: list[dict], timeout: float = 6.0) -> str | None:
    key = config.active_llm_key()
    if not key:
        return None
    payload = json.dumps({
        "model": config.LLM_MODEL,
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": 180,
    }).encode()
    request = urllib.request.Request(
        f"{config.LLM_BASE_URL.rstrip('/')}/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode())
    return body["choices"][0]["message"]["content"].strip()


def _call_gemini(messages: list[dict], timeout: float = 6.0) -> str | None:
    key = config.active_llm_key()
    if not key:
        return None
    system_parts = [m["content"] for m in messages if m.get("role") == "system"]
    user_parts = [m["content"] for m in messages if m.get("role") != "system"]
    system_text = "\n".join(system_parts)
    user_text = "\n".join(user_parts)
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=key)
        res = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=user_text,
            config=types.GenerateContentConfig(
                system_instruction=system_text or None,
                temperature=0.4,
                max_output_tokens=180,
            ),
        )
        return (res.text or "").strip() or None
    except Exception:  # noqa: BLE001
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{config.GEMINI_MODEL}:generateContent?key={key}"
        )
        payload = json.dumps({
            "system_instruction": {"parts": [{"text": system_text}]} if system_text else None,
            "contents": [{"parts": [{"text": user_text}]}],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 180},
        }).encode()
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode())
        return body["candidates"][0]["content"]["parts"][0]["text"].strip()


def _call(messages: list[dict], timeout: float = 6.0) -> str | None:
    if not config.llm_enabled():
        return None
    try:
        if config.llm_provider() == "gemini":
            return _call_gemini(messages, timeout=timeout)
        return _call_openai(messages, timeout=timeout)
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


def narrate_chat(context: dict, fallback_text: str, lang: str = "en") -> dict:
    """Optional Socratic chat narration over strictly redacted diagnosis context."""
    if not config.llm_enabled():
        return {"text": fallback_text, "source": "template", "llm": False}

    sys_prompt = (
        "You are Cognify, a Socratic Class 10 maths and physics tutor. "
        "Reply in 2 concise, encouraging sentences in "
        + ("Hindi (Devanagari script)" if lang == "hi" else "English")
        + ". Never state or hint at the final numerical answer or roots. "
        "Coach only the misconception and broken line provided in the JSON context."
    )
    text = _call([
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": json.dumps(context, ensure_ascii=False)},
    ])
    return {"text": text or fallback_text, "source": "model" if text else "template", "llm": True}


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
