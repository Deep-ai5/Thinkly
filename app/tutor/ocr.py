"""Honest OCR pipeline for handwritten work.

Supports:
  1. Pre-verified sample OCR (``handwritten_bracket``)
  2. Cloud Vision OCR (Gemini / OpenAI) when ``vision_enabled()`` and a key is set
  3. Local offline RapidOCR fallback (``from rapidocr import RapidOCR``)
  4. Honest fallback asking the student to type and confirm when OCR is unavailable
  5. Structured text extraction from pasted multi-line working
"""
from __future__ import annotations

import base64
import json
import re
import urllib.request
from typing import Any

from .. import config

_RAPID_OCR_INSTANCE: Any = None
_RAPID_OCR_FAILED = False

_STEP_PREFIX = re.compile(r"^(?:step\s*\d+\s*[:.)-]|\d+[.):]\s*)", re.IGNORECASE)
_UNCERTAIN_RE = re.compile(r"[?~]|\[unclear\]", re.IGNORECASE)

SAMPLES: dict[str, dict[str, Any]] = {
    "handwritten_bracket": {
        "problem": "3(x + 2) = 15",
        "extracted_steps": [
            {"text": "3(x + 2) = 15", "confidence": 0.96, "needs_confirm": False},
            {"text": "3x + 2 = 15", "confidence": 0.76, "needs_confirm": True},
            {"text": "3x = 13", "confidence": 0.89, "needs_confirm": False},
        ],
        "source": "sample_ocr",
        "ocr_available": True,
        "needs_confirm": True,
    },
}


def extract_from_sample(sample_id: str, lang: str = "en") -> dict[str, Any]:
    """Return deterministic OCR extraction for a bundled sample image."""
    key = (sample_id or "").strip().lower()
    if key in ("handwritten_bracket_sample", "handwritten_bracket_sample.png"):
        key = "handwritten_bracket"

    sample = SAMPLES.get(key)
    if not sample:
        msg = (
            f"Unknown sample '{sample_id}'. Please upload an image or type your steps."
            if lang == "en"
            else f"अज्ञात नमूना '{sample_id}'। कृपया फ़ोटो अपलोड करें या अपने चरण टाइप करें।"
        )
        return {
            "problem": "",
            "extracted_steps": [],
            "source": "sample_ocr",
            "ocr_available": False,
            "needs_confirm": True,
            "message": msg,
        }

    msg = (
        "Sample handwriting extracted. Please review step 2 (low confidence) and confirm."
        if lang == "en"
        else "नमूना हस्तलेखन पढ़ा गया। कृपया चरण 2 (कम विश्वास) की जाँच कर पुष्टि करें।"
    )
    return {
        "problem": sample["problem"],
        "extracted_steps": [dict(s) for s in sample["extracted_steps"]],
        "source": sample["source"],
        "ocr_available": True,
        "needs_confirm": True,
        "message": msg,
    }


def extract_from_text(raw_text: str, lang: str = "en") -> dict[str, Any]:
    """Parse pasted multi-line working and flag uncertain tokens."""
    lines = [ln.strip() for ln in (raw_text or "").splitlines() if ln.strip()]
    if not lines:
        return {
            "problem": "",
            "extracted_steps": [],
            "source": "text_parse",
            "ocr_available": False,
            "needs_confirm": True,
            "message": (
                "No readable lines found. Please type your problem and steps."
                if lang == "en"
                else "कोई पठनीय पंक्ति नहीं मिली। कृपया अपना प्रश्न और चरण टाइप करें।"
            ),
        }

    problem = _STEP_PREFIX.sub("", lines[0]).strip()
    steps = []
    for line in lines[1:]:
        cleaned = _STEP_PREFIX.sub("", line).strip()
        uncertain = bool(_UNCERTAIN_RE.search(cleaned))
        steps.append({
            "text": cleaned,
            "confidence": 0.62 if uncertain else 0.98,
            "needs_confirm": uncertain,
        })

    needs_confirm = any(s["needs_confirm"] for s in steps) or bool(_UNCERTAIN_RE.search(problem))
    return {
        "problem": problem,
        "extracted_steps": steps,
        "source": "text_parse",
        "ocr_available": True,
        "needs_confirm": needs_confirm,
        "message": (
            "Some tokens look uncertain; please confirm before checking."
            if needs_confirm and lang == "en"
            else ("कुछ चिह्न अस्पष्ट हैं; जाँचने से पहले पुष्टि करें।" if needs_confirm else "")
        ),
    }


def _vision_extract_openai(image_bytes: bytes, mime_type: str) -> dict[str, Any] | None:
    key = config.active_llm_key()
    if not key:
        return None
    b64 = base64.b64encode(image_bytes).decode("ascii")
    prompt = (
        "Extract the math or physics problem and the student's working lines from this image. "
        "Return strict JSON with keys: problem (string) and extracted_steps "
        "(list of {text: string, confidence: number 0..1, needs_confirm: boolean}). "
        "Be honest about unclear handwriting: set confidence < 0.85 and needs_confirm=true when unsure."
    )
    payload = json.dumps({
        "model": config.LLM_MODEL,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64}"}},
                ],
            }
        ],
        "temperature": 0.1,
        "max_tokens": 500,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{config.LLM_BASE_URL.rstrip('/')}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    with urllib.request.urlopen(req, timeout=12.0) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    content = body["choices"][0]["message"]["content"]
    return json.loads(content)


def _vision_extract_gemini(image_bytes: bytes, mime_type: str) -> dict[str, Any] | None:
    key = config.active_llm_key()
    if not key:
        return None
    prompt = (
        "Extract the math or physics problem statement and the student's working lines from this image. "
        "Return ONLY valid JSON: "
        '{"problem": "...", "extracted_steps": [{"text": "...", "confidence": 0.9, "needs_confirm": false}]}. '
        "If any symbol or sign is smudged or unclear, set confidence < 0.85 and needs_confirm: true."
    )
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )
        return json.loads((response.text or "").strip())
    except Exception:  # noqa: BLE001
        b64 = base64.b64encode(image_bytes).decode("ascii")
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{config.GEMINI_MODEL}:generateContent?key={key}"
        )
        payload = json.dumps({
            "contents": [{
                "parts": [
                    {"inline_data": {"mime_type": mime_type, "data": b64}},
                    {"text": prompt},
                ]
            }],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
        }).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=12.0) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        text = body["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(text)


def _normalize_vision_payload(parsed: dict[str, Any] | None) -> dict[str, Any] | None:
    if not isinstance(parsed, dict):
        return None
    problem = str(parsed.get("problem") or parsed.get("problem_text") or "").strip()
    raw_steps = parsed.get("extracted_steps") or parsed.get("steps") or []
    if not problem and not raw_steps:
        return None
    steps = []
    for item in raw_steps:
        if isinstance(item, str):
            text = item.strip()
            conf = 0.8
            nc = True
        elif isinstance(item, dict):
            text = str(item.get("text") or "").strip()
            conf = float(item.get("confidence", 0.85))
            nc = bool(item.get("needs_confirm", conf < 0.88))
        else:
            continue
        if not text:
            continue
        steps.append({
            "text": text,
            "confidence": round(max(0.0, min(1.0, conf)), 2),
            "needs_confirm": bool(nc or conf < 0.85 or _UNCERTAIN_RE.search(text)),
        })
    return {
        "problem": problem,
        "extracted_steps": steps,
        "source": "vision_ocr",
        "ocr_available": True,
        "needs_confirm": True,
    }


def _run_rapidocr(image_bytes: bytes) -> list[tuple[str, float]]:
    global _RAPID_OCR_INSTANCE, _RAPID_OCR_FAILED
    if _RAPID_OCR_FAILED:
        return []
    try:
        from rapidocr import RapidOCR

        if _RAPID_OCR_INSTANCE is None:
            _RAPID_OCR_INSTANCE = RapidOCR()
        res = _RAPID_OCR_INSTANCE(image_bytes)
        lines: list[tuple[str, float]] = []
        txts = getattr(res, "txts", None)
        scores = getattr(res, "scores", None)
        if txts:
            score_list = list(scores) if scores else [0.8] * len(txts)
            for txt, sc in zip(txts, score_list):
                t = str(txt or "").strip()
                if t:
                    lines.append((t, float(sc)))
            return lines
        if isinstance(res, tuple) and res and isinstance(res[0], list):
            for entry in res[0]:
                if isinstance(entry, (list, tuple)) and len(entry) >= 3:
                    t = str(entry[1] or "").strip()
                    sc = float(entry[2])
                    if t:
                        lines.append((t, sc))
            return lines
        return []
    except Exception:  # noqa: BLE001
        _RAPID_OCR_FAILED = True
        return []


def extract_from_bytes(
    image_bytes: bytes,
    lang: str = "en",
    mime_type: str = "image/png",
) -> dict[str, Any]:
    """Extract problem and working steps from uploaded image bytes."""
    if not image_bytes:
        return {
            "problem": "",
            "extracted_steps": [],
            "source": "offline_fallback",
            "ocr_available": False,
            "needs_confirm": True,
            "message": (
                "No image data received. Please type your problem and steps and confirm."
                if lang == "en"
                else "कोई छवि डेटा नहीं मिला। कृपया अपना प्रश्न और चरण टाइप करके पुष्टि करें।"
            ),
        }

    if config.vision_enabled() and config.llm_key_configured():
        try:
            provider = config.llm_provider()
            raw = (
                _vision_extract_openai(image_bytes, mime_type)
                if provider == "openai"
                else _vision_extract_gemini(image_bytes, mime_type)
            )
            normalized = _normalize_vision_payload(raw)
            if normalized is not None:
                normalized["message"] = (
                    "Transcribed via Vision OCR. Please check any highlighted lines and confirm."
                    if lang == "en"
                    else "विज़न OCR से पढ़ा गया। कृपया चिह्नित पंक्तियों की जाँच कर पुष्टि करें।"
                )
                return normalized
        except Exception:  # noqa: BLE001 - degrade to local RapidOCR or honest fallback
            pass

    rapid_lines = _run_rapidocr(image_bytes)
    if rapid_lines:
        problem_text, prob_conf = rapid_lines[0]
        steps = []
        for text, conf in rapid_lines[1:]:
            cleaned = _STEP_PREFIX.sub("", text).strip()
            if not cleaned:
                continue
            low_conf = conf < 0.85 or bool(_UNCERTAIN_RE.search(cleaned))
            steps.append({
                "text": cleaned,
                "confidence": round(max(0.0, min(1.0, conf)), 2),
                "needs_confirm": low_conf,
            })
        return {
            "problem": _STEP_PREFIX.sub("", problem_text).strip(),
            "extracted_steps": steps,
            "source": "rapidocr",
            "ocr_available": True,
            "needs_confirm": True if (prob_conf < 0.85 or any(s["needs_confirm"] for s in steps) or not steps) else True,
            "message": (
                "Extracted with local offline OCR. Please review and confirm each line."
                if lang == "en"
                else "स्थानीय ऑफ़लाइन OCR से पढ़ा गया। कृपया हर पंक्ति की समीक्षा कर पुष्टि करें।"
            ),
        }

    return {
        "problem": "",
        "extracted_steps": [],
        "source": "offline_fallback",
        "ocr_available": False,
        "needs_confirm": True,
        "message": (
            "Automatic OCR could not read this image offline. Please type your problem and steps below and confirm."
            if lang == "en"
            else "ऑफ़लाइन OCR इस छवि को स्पष्ट रूप से नहीं पढ़ सका। कृपया नीचे अपना प्रश्न और चरण टाइप करके पुष्टि करें।"
        ),
    }
