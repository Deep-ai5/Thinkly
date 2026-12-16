"""Tier-2 Doubt Visual Scene Generator.

Produces strictly allow-listed, Pydantic-validated multi-frame SVG scene specs
(axes, badge, circle, rect, arrow, arc_arrow, curve, bar) for conceptual
doubts in Math & Physics. Uses deterministic scenes offline and optionally
enhances with a validated LLM scene when ``config.llm_enabled()`` is True.
"""
from __future__ import annotations

import json
import re
from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field

from .. import config
from ..narrator.policy import _call as call_llm
from .redact import redact_text

SAFE_PATH_RE = r"^[MLQCZmlqcz0-9.,\s-]+$"
SAFE_COLOR_RE = r"^(#[0-9a-fA-F]{3,8}|[a-zA-Z]{3,20})$"


class AxesElement(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    kind: Literal["axes"]
    x: float = Field(ge=0, le=520)
    y: float = Field(ge=0, le=320)
    width: float = Field(ge=40, le=500)
    height: float = Field(ge=40, le=300)
    x_label: str | None = Field(default=None, max_length=24)
    y_label: str | None = Field(default=None, max_length=24)


class BadgeElement(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    kind: Literal["badge"]
    x: float = Field(ge=0, le=520)
    y: float = Field(ge=0, le=320)
    text: str = Field(min_length=1, max_length=60)
    color: str = Field(default="#0284C7", pattern=SAFE_COLOR_RE)
    bg: str | None = Field(default=None, pattern=SAFE_COLOR_RE)


class CircleElement(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    kind: Literal["circle"]
    cx: float = Field(ge=0, le=520)
    cy: float = Field(ge=0, le=320)
    r: float = Field(ge=2, le=120)
    color: str = Field(default="#0284C7", pattern=SAFE_COLOR_RE)
    fill: str | None = Field(default=None, pattern=SAFE_COLOR_RE)
    label: str | None = Field(default=None, max_length=28)


class RectElement(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    kind: Literal["rect"]
    x: float = Field(ge=0, le=520)
    y: float = Field(ge=0, le=320)
    width: float = Field(ge=4, le=480)
    height: float = Field(ge=4, le=280)
    color: str = Field(default="#0284C7", pattern=SAFE_COLOR_RE)
    fill: str | None = Field(default=None, pattern=SAFE_COLOR_RE)
    label: str | None = Field(default=None, max_length=36)


class ArrowElement(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    kind: Literal["arrow"]
    x1: float = Field(ge=0, le=520)
    y1: float = Field(ge=0, le=320)
    x2: float = Field(ge=0, le=520)
    y2: float = Field(ge=0, le=320)
    color: str = Field(default="#0284C7", pattern=SAFE_COLOR_RE)
    label: str | None = Field(default=None, max_length=28)


class ArcArrowElement(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    kind: Literal["arc_arrow"]
    x1: float = Field(ge=0, le=520)
    y1: float = Field(ge=0, le=320)
    cx: float = Field(ge=0, le=520)
    cy: float = Field(ge=0, le=320)
    x2: float = Field(ge=0, le=520)
    y2: float = Field(ge=0, le=320)
    color: str = Field(default="#0284C7", pattern=SAFE_COLOR_RE)
    label: str | None = Field(default=None, max_length=28)


class CurveElement(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    kind: Literal["curve"]
    d: str = Field(min_length=4, max_length=800, pattern=SAFE_PATH_RE)
    color: str = Field(default="#0284C7", pattern=SAFE_COLOR_RE)
    dashed: bool | None = None


class BarElement(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    kind: Literal["bar"]
    x: float = Field(ge=0, le=520)
    y: float = Field(ge=0, le=320)
    width: float = Field(ge=4, le=460)
    height: float = Field(ge=4, le=220)
    color: str = Field(default="#0284C7", pattern=SAFE_COLOR_RE)
    label: str | None = Field(default=None, max_length=32)


SceneElement = Annotated[
    Union[
        AxesElement,
        BadgeElement,
        CircleElement,
        RectElement,
        ArrowElement,
        ArcArrowElement,
        CurveElement,
        BarElement,
    ],
    Field(discriminator="kind"),
]


class SceneFrame(BaseModel):
    step_index: int = Field(ge=0, le=10)
    caption_en: str = Field(min_length=1, max_length=220)
    caption_hi: str = Field(min_length=1, max_length=220)
    elements: list[SceneElement] = Field(min_length=1, max_length=18)


class LiveSceneSpec(BaseModel):
    title_en: str = Field(min_length=1, max_length=90)
    title_hi: str = Field(min_length=1, max_length=90)
    subject_tag: Literal["math", "physics", "chemistry", "general"]
    frames: list[SceneFrame] = Field(min_length=2, max_length=5)


def _deterministic_scene(prompt: str) -> LiveSceneSpec:
    low = (prompt or "").lower()

    # 1. Projectile Motion Peak (v_y = 0, v_x constant)
    if re.search(r"projectile|peak|trajectory|vy\s*=\s*0|range|launch", low):
        return LiveSceneSpec.model_validate({
            "title_en": "Projectile Motion: Velocity at Peak",
            "title_hi": "प्रक्षेप्य गति: उच्चतम बिंदु पर वेग",
            "subject_tag": "physics",
            "frames": [
                {
                    "step_index": 0,
                    "caption_en": "At launch, velocity splits into constant horizontal vx and upward vy.",
                    "caption_hi": "प्रक्षेपण पर वेग नियत क्षैतिज vx और ऊर्ध्वाधर vy में बँटता है।",
                    "elements": [
                        {"id": "ax", "kind": "axes", "x": 50, "y": 30, "width": 420, "height": 220, "x_label": "x (m)", "y_label": "y (m)"},
                        {"id": "traj", "kind": "curve", "d": "M 70 230 Q 250 40 430 230", "color": "#94A3B8", "dashed": True},
                        {"id": "ball", "kind": "circle", "cx": 110, "cy": 195, "r": 10, "color": "#0284C7", "fill": "#0284C7", "label": "Ball"},
                        {"id": "vx", "kind": "arrow", "x1": 110, "y1": 195, "x2": 175, "y2": 195, "color": "#059669", "label": "vx"},
                        {"id": "vy", "kind": "arrow", "x1": 110, "y1": 195, "x2": 110, "y2": 135, "color": "#D97706", "label": "vy > 0"},
                    ],
                },
                {
                    "step_index": 1,
                    "caption_en": "Gravity pulls downward, shrinking vy while horizontal vx stays constant.",
                    "caption_hi": "गुरुत्वाकर्षण नीचे खींचता है, जिससे vy घटता है पर vx नियत रहता है।",
                    "elements": [
                        {"id": "ax", "kind": "axes", "x": 50, "y": 30, "width": 420, "height": 220, "x_label": "x (m)", "y_label": "y (m)"},
                        {"id": "traj", "kind": "curve", "d": "M 70 230 Q 250 40 430 230", "color": "#94A3B8", "dashed": True},
                        {"id": "ball", "kind": "circle", "cx": 185, "cy": 145, "r": 10, "color": "#0284C7", "fill": "#0284C7"},
                        {"id": "vx", "kind": "arrow", "x1": 185, "y1": 145, "x2": 250, "y2": 145, "color": "#059669", "label": "vx"},
                        {"id": "vy", "kind": "arrow", "x1": 185, "y1": 145, "x2": 185, "y2": 115, "color": "#D97706", "label": "vy smaller"},
                    ],
                },
                {
                    "step_index": 2,
                    "caption_en": "At the peak, vertical velocity vy = 0, while horizontal vx remains non-zero.",
                    "caption_hi": "शीर्ष पर ऊर्ध्वाधर वेग vy = 0 होता है, पर क्षैतिज वेग vx शून्य नहीं होता।",
                    "elements": [
                        {"id": "ax", "kind": "axes", "x": 50, "y": 30, "width": 420, "height": 220, "x_label": "x (m)", "y_label": "y (m)"},
                        {"id": "traj", "kind": "curve", "d": "M 70 230 Q 250 40 430 230", "color": "#0284C7", "dashed": False},
                        {"id": "ball", "kind": "circle", "cx": 250, "cy": 135, "r": 11, "color": "#DC2626", "fill": "#DC2626", "label": "Peak"},
                        {"id": "vx", "kind": "arrow", "x1": 250, "y1": 135, "x2": 315, "y2": 135, "color": "#059669", "label": "vx = const"},
                        {"id": "vy", "kind": "badge", "x": 205, "y": 85, "text": "vy = 0", "color": "#DC2626", "bg": "#FEE2E2"},
                    ],
                },
            ],
        })

    # 2. Inclined Plane Forces (mg sin theta, mg cos theta, N, f)
    if re.search(r"incline|wedge|slope|normal|friction|mg\s*sin|mg\s*cos|fbd", low):
        return LiveSceneSpec.model_validate({
            "title_en": "Inclined Plane Force Decomposition",
            "title_hi": "आनत तल पर बलों का वियोजन",
            "subject_tag": "physics",
            "frames": [
                {
                    "step_index": 0,
                    "caption_en": "A block rests on an incline at angle θ; gravity mg acts straight downward.",
                    "caption_hi": "कोण θ वाले आनत तल पर गुटका रखा है; गुरुत्व बल mg सीधे नीचे लगता है।",
                    "elements": [
                        {"id": "ramp", "kind": "curve", "d": "M 80 240 L 420 240 L 420 90 Z", "color": "#64748B", "dashed": False},
                        {"id": "blk", "kind": "rect", "x": 225, "y": 132, "width": 56, "height": 38, "color": "#0284C7", "fill": "#E0F2FE", "label": "m"},
                        {"id": "mg", "kind": "arrow", "x1": 253, "y1": 152, "x2": 253, "y2": 230, "color": "#DC2626", "label": "mg"},
                        {"id": "n_vec", "kind": "arrow", "x1": 253, "y1": 152, "x2": 222, "y2": 92, "color": "#059669", "label": "N"},
                    ],
                },
                {
                    "step_index": 1,
                    "caption_en": "Resolve mg into mg·sin(θ) down the ramp and mg·cos(θ) balancing normal force N; friction f opposes slip.",
                    "caption_hi": "mg को ढलान के नीचे mg·sin(θ) और अभिलंब बल N के विपरीत mg·cos(θ) में बाँटें; घर्षण f गति का विरोध करता है।",
                    "elements": [
                        {"id": "ramp", "kind": "curve", "d": "M 80 240 L 420 240 L 420 90 Z", "color": "#64748B", "dashed": False},
                        {"id": "blk", "kind": "rect", "x": 225, "y": 132, "width": 56, "height": 38, "color": "#0284C7", "fill": "#E0F2FE", "label": "m"},
                        {"id": "n_vec", "kind": "arrow", "x1": 253, "y1": 152, "x2": 222, "y2": 92, "color": "#059669", "label": "N = mg cosθ"},
                        {"id": "mgcos", "kind": "arrow", "x1": 253, "y1": 152, "x2": 284, "y2": 212, "color": "#D97706", "label": "mg cosθ"},
                        {"id": "mgsin", "kind": "arrow", "x1": 253, "y1": 152, "x2": 188, "y2": 182, "color": "#DC2626", "label": "mg sinθ"},
                        {"id": "fric", "kind": "arrow", "x1": 253, "y1": 152, "x2": 308, "y2": 127, "color": "#7C3AED", "label": "f"},
                    ],
                },
            ],
        })

    # 3. Thin Convex Lens Optics
    if re.search(r"lens|optics|focal|convex|refraction|ray|image", low):
        return LiveSceneSpec.model_validate({
            "title_en": "Thin Convex Lens Ray Diagram",
            "title_hi": "पतले उत्तल लेंस का किरण आरेख",
            "subject_tag": "physics",
            "frames": [
                {
                    "step_index": 0,
                    "caption_en": "An object sits beyond 2F; a parallel ray approaches the thin convex lens.",
                    "caption_hi": "वस्तु 2F से परे है; मुख्य अक्ष के समानांतर किरण उत्तल लेंस की ओर जाती है।",
                    "elements": [
                        {"id": "axis", "kind": "curve", "d": "M 40 155 L 460 155", "color": "#64748B", "dashed": True},
                        {"id": "lens", "kind": "curve", "d": "M 250 55 Q 272 155 250 255 Q 228 155 250 55 Z", "color": "#0284C7"},
                        {"id": "obj", "kind": "arrow", "x1": 100, "y1": 155, "x2": 100, "y2": 95, "color": "#059669", "label": "Object"},
                        {"id": "ray1", "kind": "arrow", "x1": 100, "y1": 95, "x2": 250, "y2": 95, "color": "#D97706", "label": "Parallel"},
                        {"id": "f_badge", "kind": "badge", "x": 315, "y": 165, "text": "F", "color": "#0F172A", "bg": "#E2E8F0"},
                    ],
                },
                {
                    "step_index": 1,
                    "caption_en": "The parallel ray refracts through focal point F and meets the central ray to form a real inverted image.",
                    "caption_hi": "समानांतर किरण फोकस F से गुजरती है और केंद्र से जाने वाली किरण से मिलकर वास्तविक उल्टा प्रतिबिंब बनाती है।",
                    "elements": [
                        {"id": "axis", "kind": "curve", "d": "M 40 155 L 460 155", "color": "#64748B", "dashed": True},
                        {"id": "lens", "kind": "curve", "d": "M 250 55 Q 272 155 250 255 Q 228 155 250 55 Z", "color": "#0284C7"},
                        {"id": "obj", "kind": "arrow", "x1": 100, "y1": 155, "x2": 100, "y2": 95, "color": "#059669", "label": "Object"},
                        {"id": "ray1", "kind": "curve", "d": "M 100 95 L 250 95 L 400 215", "color": "#D97706"},
                        {"id": "ray2", "kind": "curve", "d": "M 100 95 L 250 155 L 400 215", "color": "#DC2626"},
                        {"id": "img", "kind": "arrow", "x1": 400, "y1": 155, "x2": 400, "y2": 215, "color": "#7C3AED", "label": "Real Image"},
                        {"id": "f_badge", "kind": "badge", "x": 315, "y": 165, "text": "F", "color": "#0F172A", "bg": "#E2E8F0"},
                    ],
                },
            ],
        })

    # 4. Ohm's Law Circuit (V = IR)
    if re.search(r"ohm|circuit|resistor|resistance|current|voltage|v\s*=\s*ir|amp|ma\b", low):
        return LiveSceneSpec.model_validate({
            "title_en": "Ohm's Law Circuit (V = I · R)",
            "title_hi": "ओम का नियम परिपथ (V = I · R)",
            "subject_tag": "physics",
            "frames": [
                {
                    "step_index": 0,
                    "caption_en": "Voltage V pushes current I through resistance R in amperes (1000 mA = 1 A).",
                    "caption_hi": "वोल्टेज V प्रतिरोध R में धारा I (ऐम्पियर में, 1000 mA = 1 A) प्रवाहित करता है।",
                    "elements": [
                        {"id": "loop", "kind": "rect", "x": 90, "y": 65, "width": 320, "height": 160, "color": "#334155", "label": "Closed Loop"},
                        {"id": "bat", "kind": "badge", "x": 65, "y": 132, "text": "V (Volts)", "color": "#0284C7", "bg": "#E0F2FE"},
                        {"id": "res", "kind": "rect", "x": 205, "y": 48, "width": 95, "height": 34, "color": "#D97706", "fill": "#FEF3C7", "label": "R (Ohms)"},
                        {"id": "cur", "kind": "arrow", "x1": 140, "y1": 65, "x2": 195, "y2": 65, "color": "#059669", "label": "I = V/R"},
                    ],
                },
                {
                    "step_index": 1,
                    "caption_en": "Doubling R halves current I for the same voltage V — always keep V in Volts, I in Amps, R in Ohms.",
                    "caption_hi": "समान V के लिए R दोगुना होने पर धारा I आधी हो जाती है — V (वोल्ट), I (ऐम्पियर), R (ओम) में रखें।",
                    "elements": [
                        {"id": "loop", "kind": "rect", "x": 90, "y": 65, "width": 320, "height": 160, "color": "#334155", "label": "V = I * R"},
                        {"id": "bat", "kind": "badge", "x": 65, "y": 132, "text": "V fixed", "color": "#0284C7", "bg": "#E0F2FE"},
                        {"id": "res", "kind": "bar", "x": 195, "y": 115, "width": 110, "height": 80, "color": "#D97706", "label": "2R -> I/2"},
                        {"id": "cur", "kind": "arrow", "x1": 140, "y1": 65, "x2": 180, "y2": 65, "color": "#DC2626", "label": "I/2"},
                    ],
                },
            ],
        })

    # 5. Bracket Area Distribution
    if re.search(r"bracket|distribut|parenthes|area|expand|3\(x", low):
        return LiveSceneSpec.model_validate({
            "title_en": "Bracket Distribution via Area Model",
            "title_hi": "क्षेत्रफल मॉडल से ब्रैकेट विस्तार",
            "subject_tag": "math",
            "frames": [
                {
                    "step_index": 0,
                    "caption_en": "Multiply a(x + b) as a rectangle of height 'a' and total width (x + b).",
                    "caption_hi": "a(x + b) को ऊँचाई 'a' और कुल चौड़ाई (x + b) वाले आयत की तरह देखें।",
                    "elements": [
                        {"id": "outer", "kind": "badge", "x": 55, "y": 132, "text": "a", "color": "#0284C7", "bg": "#E0F2FE"},
                        {"id": "box1", "kind": "rect", "x": 110, "y": 85, "width": 155, "height": 110, "color": "#0284C7", "fill": "#E0F2FE", "label": "a * x"},
                        {"id": "box2", "kind": "rect", "x": 270, "y": 85, "width": 140, "height": 110, "color": "#94A3B8", "fill": "#F1F5F9", "label": "b (unmultiplied!)"},
                    ],
                },
                {
                    "step_index": 1,
                    "caption_en": "Distribute 'a' across BOTH tiles so the full area becomes a·x + a·b.",
                    "caption_hi": "'a' को दोनों भागों से गुणा करें ताकि कुल क्षेत्रफल a·x + a·b बने।",
                    "elements": [
                        {"id": "outer", "kind": "badge", "x": 55, "y": 132, "text": "a", "color": "#059669", "bg": "#D1FAE5"},
                        {"id": "box1", "kind": "rect", "x": 110, "y": 85, "width": 155, "height": 110, "color": "#059669", "fill": "#D1FAE5", "label": "a * x"},
                        {"id": "box2", "kind": "rect", "x": 270, "y": 85, "width": 140, "height": 110, "color": "#059669", "fill": "#D1FAE5", "label": "a * b"},
                        {"id": "arc", "kind": "arc_arrow", "x1": 80, "y1": 120, "cx": 210, "cy": 35, "x2": 340, "y2": 82, "color": "#059669", "label": "Multiply both!"},
                    ],
                },
            ],
        })

    # 6. Quadratic Parabola & Discriminant (Delta = b^2 - 4ac)
    if re.search(r"quadratic|parabola|discriminant|delta|b\^2\s*-\s*4ac|factor|roots", low):
        return LiveSceneSpec.model_validate({
            "title_en": "Quadratic Parabola & Discriminant Δ = b² − 4ac",
            "title_hi": "द्विघात परवलय और विविक्तकर Δ = b² − 4ac",
            "subject_tag": "math",
            "frames": [
                {
                    "step_index": 0,
                    "caption_en": "When Δ = b² − 4ac > 0, the parabola crosses the x-axis at two distinct real roots.",
                    "caption_hi": "जब Δ = b² − 4ac > 0 हो, तो परवलय x-अक्ष को दो अलग वास्तविक मूलों पर काटता है।",
                    "elements": [
                        {"id": "ax", "kind": "axes", "x": 60, "y": 35, "width": 380, "height": 210, "x_label": "x", "y_label": "y"},
                        {"id": "parab", "kind": "curve", "d": "M 130 60 Q 250 280 370 60", "color": "#0284C7"},
                        {"id": "r1", "kind": "circle", "cx": 182, "cy": 188, "r": 7, "color": "#059669", "fill": "#059669", "label": "Root 1"},
                        {"id": "r2", "kind": "circle", "cx": 318, "cy": 188, "r": 7, "color": "#059669", "fill": "#059669", "label": "Root 2"},
                        {"id": "badge", "kind": "badge", "x": 210, "y": 42, "text": "Delta > 0 (2 roots)", "color": "#059669", "bg": "#D1FAE5"},
                    ],
                },
                {
                    "step_index": 1,
                    "caption_en": "When Δ = 0 it touches once; when Δ < 0 the parabola stays above/below the axis with no real roots.",
                    "caption_hi": "Δ = 0 पर एक स्पर्श बिंदु मिलता है; Δ < 0 पर परवलय अक्ष को नहीं काटता (कोई वास्तविक मूल नहीं)।",
                    "elements": [
                        {"id": "ax", "kind": "axes", "x": 60, "y": 35, "width": 380, "height": 210, "x_label": "x", "y_label": "y"},
                        {"id": "parab", "kind": "curve", "d": "M 130 35 Q 250 185 370 35", "color": "#D97706"},
                        {"id": "badge", "kind": "badge", "x": 205, "y": 42, "text": "Delta < 0 (no real)", "color": "#DC2626", "bg": "#FEE2E2"},
                    ],
                },
            ],
        })

    # 7. Sign Flip Across Equals Sign (default math visual explainer)
    return LiveSceneSpec.model_validate({
        "title_en": "Sign Flip Across the Equals Sign",
        "title_hi": "समीकरण '=' के पार चिह्न परिवर्तन",
        "subject_tag": "math",
        "frames": [
            {
                "step_index": 0,
                "caption_en": "Think of '=' as a balance bridge: a term like -a is subtracted on the left side.",
                "caption_hi": "'=' को एक संतुलन पुल समझें: बाईं ओर का पद -a बाएँ पक्ष से घट रहा है।",
                "elements": [
                    {"id": "lhs", "kind": "rect", "x": 55, "y": 95, "width": 165, "height": 90, "color": "#0284C7", "fill": "#E0F2FE", "label": "LHS: x - a"},
                    {"id": "eq", "kind": "badge", "x": 235, "y": 124, "text": "=", "color": "#0F172A", "bg": "#F1F5F9"},
                    {"id": "rhs", "kind": "rect", "x": 280, "y": 95, "width": 165, "height": 90, "color": "#059669", "fill": "#D1FAE5", "label": "RHS: b"},
                    {"id": "term", "kind": "badge", "x": 140, "y": 150, "text": "- a", "color": "#DC2626", "bg": "#FEE2E2"},
                ],
            },
            {
                "step_index": 1,
                "caption_en": "Crossing '=' means adding +a to both sides — so -a flips into +a on the right!",
                "caption_hi": "'=' पार करने का अर्थ दोनों पक्षों में +a जोड़ना है — इसलिए -a दाईं ओर +a बन जाता है!",
                "elements": [
                    {"id": "lhs", "kind": "rect", "x": 55, "y": 95, "width": 165, "height": 90, "color": "#0284C7", "fill": "#E0F2FE", "label": "LHS: x"},
                    {"id": "eq", "kind": "badge", "x": 235, "y": 124, "text": "=", "color": "#0F172A", "bg": "#F1F5F9"},
                    {"id": "rhs", "kind": "rect", "x": 280, "y": 95, "width": 165, "height": 90, "color": "#059669", "fill": "#D1FAE5", "label": "RHS: b + a"},
                    {"id": "arc", "kind": "arc_arrow", "x1": 160, "y1": 145, "cx": 250, "cy": 40, "x2": 375, "y2": 145, "color": "#059669", "label": "Flip sign!"},
                    {"id": "term", "kind": "badge", "x": 360, "y": 150, "text": "+ a", "color": "#059669", "bg": "#D1FAE5"},
                ],
            },
        ],
    })


def _sanitize_scene(spec: LiveSceneSpec, anchor_solutions: list[str] | None, unlocked: bool) -> dict:
    data = spec.model_dump()
    if not unlocked and anchor_solutions:
        data["title_en"] = redact_text(data["title_en"], anchor_solutions, unlocked=False)
        data["title_hi"] = redact_text(data["title_hi"], anchor_solutions, unlocked=False)
        for frame in data["frames"]:
            frame["caption_en"] = redact_text(frame["caption_en"], anchor_solutions, unlocked=False)
            frame["caption_hi"] = redact_text(frame["caption_hi"], anchor_solutions, unlocked=False)
            for el in frame["elements"]:
                for key in ("text", "label"):
                    if isinstance(el.get(key), str):
                        el[key] = redact_text(el[key], anchor_solutions, unlocked=False)
    return data


def generate_doubt_scene(
    prompt: str,
    lang: str = "en",
    problem_context: str = "",
    anchor_solutions: list[str] | None = None,
    unlocked: bool = False,
) -> dict:
    """Generate a validated SVG scene spec for a conceptual doubt."""
    fallback_spec = _deterministic_scene(prompt)

    if config.llm_enabled():
        safe_context = redact_text(problem_context or "", anchor_solutions, unlocked=unlocked)
        sys_msg = (
            "Output ONLY valid JSON matching this schema: "
            "{title_en, title_hi, subject_tag ('math'|'physics'|'chemistry'|'general'), "
            "frames: [{step_index, caption_en, caption_hi, elements: [...]}]}. "
            "Allowed element kinds: axes, badge, circle, rect, arrow, arc_arrow, curve, bar. "
            "Canvas coordinates x in 40..460, y in 30..250. Never reveal any homework answer."
        )
        user_msg = f"Doubt: {prompt}\nRedacted context: {safe_context}"
        raw = call_llm([
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": user_msg},
        ], timeout=8.0)
        if raw:
            try:
                cleaned = raw.strip()
                if cleaned.startswith("```"):
                    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL)
                parsed = LiveSceneSpec.model_validate(json.loads(cleaned))
                scene_dict = _sanitize_scene(parsed, anchor_solutions, unlocked)
                return {
                    "scene": scene_dict,
                    "source": "model",
                    "lang": lang,
                    "title": scene_dict["title_hi" if lang == "hi" else "title_en"],
                }
            except Exception:  # noqa: BLE001 - fall back to deterministic scene on any error
                pass

    scene_dict = _sanitize_scene(fallback_spec, anchor_solutions, unlocked)
    return {
        "scene": scene_dict,
        "source": "deterministic",
        "lang": lang,
        "title": scene_dict["title_hi" if lang == "hi" else "title_en"],
    }
