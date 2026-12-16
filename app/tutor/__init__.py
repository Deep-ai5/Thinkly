"""Session policy, the answer gate and the hint ladder wiring."""
from .lock import can_reveal, lock_state, meaningful_attempt, is_jailbreak, is_explicit_ask
from .hints import build_hint, closing_hint
from .genui import build_visual
from .chat import handle_chat
from .ocr import extract_from_bytes, extract_from_sample, extract_from_text
from .scene import generate_doubt_scene

__all__ = [
    "can_reveal", "lock_state", "meaningful_attempt", "is_jailbreak", "is_explicit_ask",
    "build_hint", "closing_hint", "build_visual",
    "handle_chat", "extract_from_bytes", "extract_from_sample", "extract_from_text",
    "generate_doubt_scene",
]
