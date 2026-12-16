"""Narrator package: language only, never mathematics."""
from .policy import narrate_hint, narrate_answer, narrate_chat

__all__ = ["narrate_hint", "narrate_answer", "narrate_chat"]
