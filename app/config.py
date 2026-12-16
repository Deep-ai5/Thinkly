"""Runtime configuration. Everything has a working default.

The whole product must run with no network and no API key. The narrator is the
only optional network dependency, and it is off unless explicitly enabled.
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DB_PATH = Path(os.getenv("COGNIFY_DB", ROOT / "cognify.db"))
UI_DIR = ROOT / "ui"

# --- narrator -------------------------------------------------------------
# COGNIFY_LLM=auto|on|off.  "auto" enables it only when a key is present.
LLM_MODE = os.getenv("COGNIFY_LLM", "auto").lower()
LLM_MODEL = os.getenv("COGNIFY_LLM_MODEL", "gpt-4o-mini")
GEMINI_MODEL = os.getenv("COGNIFY_GEMINI_MODEL", "gemini-2.5-flash")
LLM_BASE_URL = os.getenv("COGNIFY_LLM_BASE_URL", "https://api.openai.com/v1")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or ""
LLM_KEY = os.getenv("COGNIFY_LLM_KEY") or os.getenv("OPENAI_API_KEY") or GEMINI_API_KEY or ""

# Runtime toggle (None follows env LLM_MODE; bool overrides when a key exists).
_RUNTIME_LLM_OVERRIDE: bool | None = None

# --- vision ---------------------------------------------------------------
# Photo transcription is optional. Without a provider the UI shows the photo
# and asks the student to confirm typed working. It never invents a reading.
VISION_ENABLED = bool(LLM_KEY) and os.getenv("COGNIFY_VISION", "auto").lower() != "off"

# --- demo -----------------------------------------------------------------
DEMO_CLASS = "10-B"


def _openai_key() -> str:
    return os.getenv("COGNIFY_LLM_KEY") or os.getenv("OPENAI_API_KEY") or ""


def _gemini_key() -> str:
    return os.getenv("GEMINI_API_KEY") or GEMINI_API_KEY or ""


def active_llm_key() -> str:
    """Return the currently active API key (OpenAI-compatible or Gemini fallback)."""
    return _openai_key() or _gemini_key() or LLM_KEY or ""


def llm_key_configured() -> bool:
    """True when any supported LLM API key is configured."""
    return bool(active_llm_key())


def llm_provider() -> str:
    """Return 'openai', 'gemini', or 'none' based on configured keys."""
    if _openai_key() or (LLM_KEY and LLM_KEY != _gemini_key()):
        return "openai"
    if _gemini_key():
        return "gemini"
    return "none"


def set_llm_override(enabled: bool | None) -> None:
    """Set or clear the runtime LLM override flag."""
    global _RUNTIME_LLM_OVERRIDE
    _RUNTIME_LLM_OVERRIDE = None if enabled is None else bool(enabled)


def llm_enabled() -> bool:
    if not llm_key_configured():
        return False
    if _RUNTIME_LLM_OVERRIDE is not None:
        return _RUNTIME_LLM_OVERRIDE
    if LLM_MODE in ("off", "0", "false", "no"):
        return False
    if LLM_MODE in ("on", "1", "true", "yes"):
        return True
    return True


def vision_enabled() -> bool:
    """True when Vision OCR via a cloud model is both configured and enabled."""
    return llm_enabled() and os.getenv("COGNIFY_VISION", "auto").lower() != "off"
