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
LLM_BASE_URL = os.getenv("COGNIFY_LLM_BASE_URL", "https://api.openai.com/v1")
LLM_KEY = os.getenv("COGNIFY_LLM_KEY") or os.getenv("OPENAI_API_KEY") or ""

# --- vision ---------------------------------------------------------------
# Photo transcription is optional. Without a provider the UI shows the photo
# and asks the student to confirm typed working. It never invents a reading.
VISION_ENABLED = bool(LLM_KEY) and os.getenv("COGNIFY_VISION", "auto").lower() != "off"

# --- demo -----------------------------------------------------------------
DEMO_CLASS = "10-B"


def llm_enabled() -> bool:
    if LLM_MODE in ("off", "0", "false", "no"):
        return False
    if LLM_MODE in ("on", "1", "true", "yes"):
        return bool(LLM_KEY)
    return bool(LLM_KEY)
