"""Typed request/response contracts. The UI and the tests both code against these."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Lang = Literal["en", "hi"]


class StartSession(BaseModel):
    student_id: str = Field(default="s-demo", min_length=1, max_length=64)
    problem: str = Field(min_length=1, max_length=600)
    lang: Lang = "en"
    klass: str = Field(default="10-B", min_length=1, max_length=32)


class AnalyzeRequest(BaseModel):
    session_id: str | None = None
    student_id: str = "s-demo"
    problem: str = Field(min_length=1, max_length=600)
    lines: list[str] = Field(default_factory=list, max_length=40)
    lang: Lang = "en"
    klass: str = Field(default="10-B", min_length=1, max_length=32)


class AttemptRequest(BaseModel):
    session_id: str
    lines: list[str] = Field(default_factory=list, max_length=40)
    lang: Lang = "en"


class HintRequest(BaseModel):
    session_id: str
    lang: Lang = "en"


class AnswerRequest(BaseModel):
    session_id: str
    lang: Lang = "en"
    message: str = ""


class TransferRequest(BaseModel):
    session_id: str
    lang: Lang = "en"


class TransferCheckRequest(BaseModel):
    session_id: str
    transfer_id: str
    response: str | list[str]
    lang: Lang = "en"


class LlmConfigRequest(BaseModel):
    enabled: bool | None = None
    llm_enabled: bool | None = None


class ChatRequest(BaseModel):
    session_id: str
    message: str = Field(min_length=1, max_length=600)
    lang: Lang = "en"


class AnimateRequest(BaseModel):
    prompt: str = ""
    doubt_text: str = ""
    session_id: str | None = None
    lang: Lang = "en"


class InterventionRequest(BaseModel):
    klass: str = Field(default="10-B", min_length=1, max_length=32)
    code: str = Field(min_length=1, max_length=64)
    problem: str = Field(default="", max_length=600)
    priority: int | bool = 1
    active: bool = True
    assign_practice: bool = True


class LineResult(BaseModel):
    index: int
    raw: str
    status: Literal["verified", "incorrect", "unverified", "answer", "anchor"]
    note: str = ""
    solutions: list[str] = Field(default_factory=list)


class Verdict(BaseModel):
    supported: bool = True
    reason: str = ""
    break_index: int | None = None
    code: str = "UNCLASSIFIED"
    code_label: str = ""
    confidence: float = 0.0
    witness: dict[str, Any] | None = None
    lines: list[LineResult] = Field(default_factory=list)
    anchor_solutions: list[str] = Field(default_factory=list)
    method: str = "solution-set equivalence"


class VisualSpec(BaseModel):
    id: str
    title: str
    caption: str
    duration_ms: int = 6000
    props: dict[str, Any] = Field(default_factory=dict)
    fallback: str = "ProofTable"


class AnalyzeResponse(BaseModel):
    session_id: str
    verdict: Verdict
    hint: dict[str, Any]
    lock: dict[str, Any]
    visual: VisualSpec
    memory: dict[str, Any]
    narrator: dict[str, Any]


class MemoryCard(BaseModel):
    seen_before: bool = False
    top_code: str | None = None
    count: int = 0
    sessions: int = 0
    sticky: bool = False
    line: str = ""
