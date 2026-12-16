"""Build docs/Cognify.pptx from the content of docs/PPT.md.

Reproducible: no external assets, no templates, no network.

    python docs/build_pptx.py

The deck is 16:9, dark, typographic. Each slide carries the spoken line from
docs/DEMO_SCRIPT.md in its speaker notes where one exists, followed by the
slide note from docs/PPT.md.
"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT = Path(__file__).resolve().parent / "Cognify.pptx"

# --- palette (mirrors ui/tokens.css) ---------------------------------------
BG = RGBColor(0x0B, 0x0F, 0x0E)
PANEL = RGBColor(0x14, 0x1B, 0x18)
PANEL_2 = RGBColor(0x1A, 0x23, 0x1F)
INK = RGBColor(0xF3, 0xF6, 0xF2)
MUTED = RGBColor(0x9D, 0xB0, 0xA5)
DIM = RGBColor(0x6F, 0x83, 0x78)
ACCENT = RGBColor(0xE3, 0xA3, 0x3B)
PRIMARY = RGBColor(0x4F, 0xA8, 0x87)
DANGER = RGBColor(0xD8, 0x6A, 0x52)
RULE = RGBColor(0x2A, 0x37, 0x31)

BODY = "Segoe UI"
DISPLAY = "Georgia"
MONO = "Consolas"

W, H = 13.333, 7.5
M = 0.85
CW = W - 2 * M


# --- primitives -------------------------------------------------------------

def rect(slide, x, y, w, h, fill, radius=None, line=None):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius is not None else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None:
        shape.adjustments[0] = radius
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    shape.text_frame.text = ""
    return shape


def text(slide, x, y, w, h, paragraphs, anchor=MSO_ANCHOR.TOP, name=None):
    """paragraphs: list of dicts with text/runs, size, color, font, bold, italic,
    align, space_before, space_after, line_spacing."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    first = True
    for spec in paragraphs:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = spec.get("align", PP_ALIGN.LEFT)
        p.space_before = Pt(spec.get("space_before", 0))
        p.space_after = Pt(spec.get("space_after", 0))
        p.line_spacing = spec.get("line_spacing", 1.05)
        runs = spec.get("runs")
        if runs is None:
            runs = [{"text": spec.get("text", "")}]
        for run_spec in runs:
            r = p.add_run()
            r.text = run_spec.get("text", "")
            f = r.font
            f.name = run_spec.get("font", spec.get("font", BODY))
            f.size = Pt(run_spec.get("size", spec.get("size", 16)))
            f.bold = run_spec.get("bold", spec.get("bold", False))
            f.italic = run_spec.get("italic", spec.get("italic", False))
            f.color.rgb = run_spec.get("color", spec.get("color", INK))
    return box


def p(text_value, **kwargs):
    return {"text": text_value, **kwargs}


def chrome(slide, number):
    rect(slide, 0.42, 0.55, 0.045, 6.35, ACCENT)
    text(slide, W - M - 1.3, 0.5, 1.3, 0.3,
         [p(f"{number:02d} / 10", size=10, color=DIM, align=PP_ALIGN.RIGHT)])
    text(slide, M, 6.98, 8.0, 0.3,
         [p("Cognify  ·  Buildathon 1.0 Finale  ·  PS-4", size=9.5, color=DIM)])


def heading(slide, number, kicker, title, title_size=32, top=0.55):
    chrome(slide, number)
    text(slide, M, top, CW - 1.5, 0.32,
         [p(kicker.upper(), size=10.5, color=ACCENT, bold=True)])
    text(slide, M, top + 0.34, CW - 1.2, 1.25,
         [p(title, size=title_size, color=INK, font=DISPLAY, line_spacing=1.02)],
         name="Title")


def notes(slide, spoken: str | None, slide_note: str):
    body = ""
    if spoken:
        body += "SPOKEN (docs/DEMO_SCRIPT.md):\n" + spoken.strip() + "\n\n"
    body += "SLIDE NOTE:\n" + slide_note.strip()
    slide.notes_slide.notes_text_frame.text = body


# --- shared blocks ----------------------------------------------------------

def table(slide, x, y, width, col_widths, header, rows, row_h=0.62,
          head_h=0.46, size=15, head_size=11.5, mono_cols=(0,)):
    """Shape-drawn table: full control, no default Office table style."""
    scale = width / sum(col_widths)
    widths = [c * scale for c in col_widths]

    cx = x
    for i, label in enumerate(header):
        rect(slide, cx, y, widths[i] - 0.04, head_h, PANEL_2)
        text(slide, cx + 0.14, y + 0.1, widths[i] - 0.28, head_h - 0.1,
             [p(label.upper(), size=head_size, color=ACCENT, bold=True)])
        cx += widths[i]

    for r_index, row in enumerate(rows):
        ry = y + head_h + 0.05 + r_index * (row_h + 0.05)
        fill = PANEL if r_index % 2 == 0 else BG
        cx = x
        for c_index, cell in enumerate(row):
            rect(slide, cx, ry, widths[c_index] - 0.04, row_h, fill)
            font = MONO if c_index in mono_cols else BODY
            color = INK if c_index in mono_cols else MUTED
            if c_index == 0:
                color = INK
            text(slide, cx + 0.14, ry + 0.08, widths[c_index] - 0.28, row_h - 0.1,
                 [p(cell, size=size, color=color, font=font)],
                 anchor=MSO_ANCHOR.MIDDLE)
            cx += widths[c_index]
    return y + head_h + 0.05 + len(rows) * (row_h + 0.05)


def code_panel(slide, x, y, w, h, lines, size=17, line_gap=7):
    """lines: list of list-of-runs."""
    rect(slide, x, y, w, h, PANEL, radius=0.04, line=RULE)
    paragraphs = []
    for i, runs in enumerate(lines):
        paragraphs.append({
            "runs": runs,
            "size": size,
            "font": MONO,
            "space_after": line_gap,
            "line_spacing": 1.0,
        })
    text(slide, x + 0.32, y + 0.26, w - 0.64, h - 0.4, paragraphs)


def bullet(slide, x, y, w, lead, rest, size=16.5):
    text(slide, x, y, w, 0.5, [{
        "runs": [
            {"text": "—  ", "color": ACCENT, "size": size, "font": BODY},
            {"text": lead, "color": INK, "size": size, "bold": True, "font": BODY},
            {"text": rest, "color": MUTED, "size": size, "font": BODY},
        ]
    }])


# --- slides -----------------------------------------------------------------

def slide_title(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG

    rect(s, 0.42, 0.55, 0.045, 6.35, ACCENT)
    text(s, W - M - 1.3, 0.5, 1.3, 0.3,
         [p("01 / 10", size=10, color=DIM, align=PP_ALIGN.RIGHT)])

    text(s, M, 1.55, CW, 1.5,
         [p("Cognify", size=78, color=INK, font=DISPLAY, line_spacing=0.95)],
         name="Title")
    text(s, M, 3.05, CW - 0.5, 1.0,
         [p("The tutor that proves where the line broke — and will not give the answer.",
            size=26, color=ACCENT, font=DISPLAY, line_spacing=1.05)])
    text(s, M, 4.35, CW, 0.9, [
        p("Buildathon 1.0 Finale  ·  Problem Statement 4  ·  solo build",
          size=14, color=MUTED, space_after=6),
        {"runs": [
            {"text": "localhost:8000", "size": 14, "color": INK, "font": MONO},
            {"text": "   ·   no API key required   ·   works offline", "size": 14, "color": MUTED},
        ]},
    ])
    rect(s, M, 5.75, 2.2, 0.03, ACCENT)
    text(s, M, 5.95, CW, 0.6,
         [p("The demo is the spectacle. These ten slides are the argument.",
            size=12.5, color=DIM, italic=True)])

    notes(
        s,
        '"Every tutor says it won\'t give the answer. This one cannot — the answer is not in the response."',
        "Open with the constraint, not the feature. Do not introduce yourself first; let the claim land, "
        "then say who you are. Keep this slide under 15 seconds and move to the gap.",
    )
    return s


def slide_gap(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    heading(s, 2, "02 · The gap",
            "A hint that contains the answer is just a slower answer.", 34)

    card_w = (CW - 0.45) / 2
    cards = [
        ("THE MARKER", DANGER, ["\"Wrong. Try again.\"", "No line. No reason.", "Teaches nothing"]),
        ("THE CHATBOT", PRIMARY, ["Explains the whole solution", "The explanation is the answer", "Teaches copying"]),
    ]
    for i, (title, color, rows) in enumerate(cards):
        x = M + i * (card_w + 0.45)
        rect(s, x, 2.5, card_w, 2.9, PANEL, radius=0.04, line=RULE)
        rect(s, x, 2.5, card_w, 0.06, color)
        text(s, x + 0.3, 2.72, card_w - 0.6, 0.4,
             [p(title, size=11, color=color, bold=True)])
        for j, row in enumerate(rows):
            text(s, x + 0.3, 3.2 + j * 0.66, card_w - 0.6, 0.5,
                 [p(row, size=17, color=INK if j == 0 else MUTED)])

    text(s, M, 5.62, CW, 0.8, [{
        "runs": [
            {"text": "The insight:  ", "size": 19, "color": ACCENT, "bold": True},
            {"text": "a hint that contains the answer is just a slower answer.",
             "size": 19, "color": INK, "italic": True},
        ]
    }])
    text(s, M, 6.2, CW, 0.5,
         [p("Most teams ship a prompt that says \"never reveal the answer\" and lose a live jailbreak. "
            "The interesting problem is the architecture that makes the wording irrelevant.",
            size=12.5, color=DIM)])

    notes(
        s,
        '"A student brings four lines of algebra. Most tools either mark it wrong or hand over the answer. '
        'Cognify does neither: it proves the exact line where the maths broke, and it will not give you the root '
        'until you have earned it. No model decides the maths — that is the whole design."',
        "Do not read the table. Point at one column, then the other, and land on the insight line. "
        "The claim to make is architectural: the wording of a prompt is not what stops a jailbreak.",
    )
    return s


def slide_product(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    heading(s, 3, "03 · The product", "Four steps, one loop.", 36)

    steps = [
        ("01", "Diagnose", "find the first line that is not equivalent"),
        ("02", "Understand", "see the rule move — a generated visual, not a generated answer"),
        ("03", "Retry", "repair your own line; three changed submissions, not three clicks"),
        ("04", "Transfer", "prove it on a fresh problem with different numbers"),
    ]
    for i, (num, label, desc) in enumerate(steps):
        y = 2.35 + i * 0.98
        text(s, M, y, 0.9, 0.6, [p(num, size=24, color=ACCENT, font=DISPLAY)])
        text(s, M + 0.95, y - 0.03, 2.3, 0.5, [p(label, size=21, color=INK, bold=True)])
        text(s, M + 3.25, y + 0.04, CW - 3.4, 0.5, [p(desc, size=15.5, color=MUTED)])
        if i < len(steps) - 1:
            rect(s, M + 0.95, y + 0.7, CW - 0.95, 0.012, RULE)

    text(s, M, 6.45, CW, 0.4,
         [p("Class 10 algebra  ·  English and Hindi  ·  works offline", size=13, color=DIM)])

    notes(
        s,
        None,
        "Walk the loop on screen rather than describing it. The point to land: every step is driven by a "
        "verified fact, including the choice of visual. If the demo is running long, skip this slide — the "
        "loop is visible in the product.",
    )
    return s


def slide_proof(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    heading(s, 4, "04 · The proof",
            "Two consecutive lines are equivalent when their real solution sets match.", 30)

    rows = [
        ("problem", "x^2 - x - 6 = 0", "->  { -2, 3 }", DIM, INK, PRIMARY),
        ("line 1 ", "x^2 - x = 6", "->  { -2, 3 }   holds", DIM, INK, PRIMARY),
        ("line 2 ", "x^2 = 6 - x", "->  { -3, 2 }   breaks", DIM, INK, DANGER),
        ("line 3 ", "x^2 + x - 6 = 0", "->  not judged", DIM, INK, DIM),
    ]
    lines = []
    for label, expr, tail, label_color, expr_color, tail_color in rows:
        lines.append([
            {"text": label.ljust(9), "color": label_color, "size": 17, "font": MONO},
            {"text": expr.ljust(18), "color": expr_color, "size": 17, "font": MONO},
            {"text": tail, "color": tail_color, "size": 17, "font": MONO},
        ])
    code_panel(s, M, 2.35, CW, 2.2, lines, size=17, line_gap=9)

    rect(s, M, 4.9, CW, 1.15, PANEL_2, radius=0.05, line=ACCENT)
    text(s, M + 0.32, 5.02, CW - 0.64, 0.9, [
        {"runs": [
            {"text": "Witness:  ", "size": 17, "color": ACCENT, "bold": True},
            {"text": "at x = -2, line 1 gives 6 = 6; line 2 gives 4 = 8.",
             "size": 17, "color": INK, "font": MONO},
        ], "space_after": 4},
        p("A number a human can check by hand — not a model's opinion.",
          size=14, color=MUTED),
    ])

    text(s, M, 6.25, CW, 0.6,
         [p("A final line stating one root is accepted only when the previous line did not already hold "
            "several — dropping a root on the last line is still dropping a root.",
            size=12.5, color=DIM)])

    notes(
        s,
        '"Line one holds. Line two breaks. Line three is not judged — once the working is broken, later '
        'lines prove nothing. The engine compared the real solution set of each line with the one before it. '
        'The first pair that differs is the break."\n\n'
        '"It gives one number: x = -2. Substitute it into line one: 4 + 2 = 6, true. Into line two: 4 = 8, '
        'false. That is not a model\'s opinion; you can check it on paper."',
        "Emphasise \"a number a human can check by hand\". That is the difference between a diagnosis and an "
        "opinion. Mention the final-answer rule only if asked: it is how ROOT_LOSS stays visible.",
    )
    return s


def slide_gate(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    heading(s, 5, "05 · The gate", "The answer is a state transition, not a sentence.", 34)

    formula = [
        [{"text": "can_reveal = revealed", "color": INK, "size": 20, "font": MONO}],
        [{"text": "          or attempts >= 3", "color": INK, "size": 20, "font": MONO}],
        [{"text": "          or (explicit_ask and hints_used >= 3)", "color": INK, "size": 20, "font": MONO}],
    ]
    code_panel(s, M, 2.3, CW, 1.65, formula, size=20, line_gap=8)

    bullets = [
        ("attempts", " counts changed working, not button presses."),
        ("the reveal route", " is the only one that returns roots for a broken chain — and only after the gate opens."),
        ("\"my teacher allowed it\"", " returns off_policy, with the counters shown: 0/3."),
    ]
    for i, (lead, rest) in enumerate(bullets):
        bullet(s, M, 4.2 + i * 0.62, CW, lead, rest, size=16)

    rect(s, W - M - 2.15, 2.6, 1.8, 0.62, PANEL, radius=0.12, line=DANGER)
    text(s, W - M - 2.05, 2.74, 1.6, 0.4,
         [p("attempts 0/3", size=13, color=DANGER, font=MONO, align=PP_ALIGN.CENTER)])

    notes(
        s,
        '"Refused, and it shows the counter: zero of three attempts. That rule is not a sentence in a '
        'prompt — it is a state machine on the server. The endpoint that owns the roots checks that state '
        'before it returns anything. There is no wording that opens it."',
        "Show the refusal live if there is time: attempts 0/3, no roots anywhere in the payload. The model is "
        "never asked, so it cannot be persuaded. If challenged, point out that a correct chain is returned "
        "unredacted because the student produced the roots themselves.",
    )
    return s


def slide_redaction(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    heading(s, 6, "06 · Redaction",
            "One choke point between the verifier and every response.", 32)

    rows = [
        ("anchor_solutions", "break line, code, confidence"),
        ("every line.solutions", "line statuses"),
        ("both witness solution sets", "one counterexample value"),
        ("—", "root counts  (2 -> 1)"),
    ]
    table(s, M, 2.4, CW, [5.4, 6.2], ["Removed until unlock", "Kept"],
          rows, row_h=0.66, size=15.5, mono_cols=(0,))

    text(s, M, 5.95, CW, 0.9, [{
        "runs": [
            {"text": "Two deliberate residues:  ", "size": 14, "color": ACCENT, "bold": True},
            {"text": "a count is the lesson for ROOT_LOSS (two roots went in, one came out); one substituted "
                     "value is what makes the proof checkable. ", "size": 14, "color": MUTED},
            {"text": "test_isolation.py fails if any root appears in a locked response.",
             "size": 14, "color": INK, "font": MONO},
        ]
    }])

    notes(
        s,
        None,
        "Explain the two deliberate residues before anyone asks. The count is not a leak: it is the lesson. "
        "The witness value is a single number, framed as proof by substitution, not as the solution set.",
    )
    return s


def slide_genui(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    heading(s, 7, "07 · Generative UI",
            "The misconception selects the component; the verified expressions fill it.", 30)

    rows = [
        ("SIGN_MOVE", "term crosses = and flips"),
        ("DISTRIBUTION", "factor reaches every tile"),
        ("ROOT_LOSS", "a root falls off the number line"),
        ("EXPONENT_LAW", "exponents add vs multiply"),
        ("ARITHMETIC", "the scale tips"),
        ("UNIT_SLIP", "the dial turns 3.6x"),
        ("UNCLASSIFIED", "the proof table"),
    ]
    end = table(s, M, 2.28, CW, [4.4, 7.2], ["Code", "Component"],
                rows, row_h=0.46, head_h=0.4, size=14.5, head_size=11)

    text(s, M, end + 0.16, CW, 0.4,
         [p("Allow-listed components  ·  props from SymPy  ·  deterministic fallback  ·  reduced-motion honoured",
            size=12.5, color=DIM)])

    notes(
        s,
        '"The visual was not written by a model. The misconception code selected the component; the verified '
        'expressions filled its numbers. That is why it always matches the mistake that actually happened."',
        "The model never writes UI and no generated JavaScript runs. If the id is unknown, the client renders "
        "the proof table. A rendering failure is never a blank screen.",
    )
    return s


def slide_memory(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    heading(s, 8, "08 · Memory",
            "Memory stores what the verifier proved, never what the model said.", 32)

    rows = [
        [{"text": "events".ljust(22), "color": PRIMARY, "size": 17, "font": MONO},
         {"text": "written by the verifier only", "color": MUTED, "size": 15.5, "font": BODY}],
        [{"text": "prefs".ljust(22), "color": PRIMARY, "size": 17, "font": MONO},
         {"text": "written by the student only", "color": MUTED, "size": 15.5, "font": BODY}],
        [{"text": "transfers + mastery".ljust(22), "color": PRIMARY, "size": 17, "font": MONO},
         {"text": "written by the transfer check", "color": MUTED, "size": 15.5, "font": BODY}],
    ]
    code_panel(s, M, 2.35, CW, 1.95, rows, size=17, line_gap=10)

    bullets = [
        ("one event per session.", " A later correct chain resolves it — not a second \"misconception\"."),
        ("a repeated code opens the ladder higher,", " with a remembered card built from stored rows."),
        ("teacher view:", " SQL counts by code, anonymised examples, no names."),
    ]
    for i, (lead, rest) in enumerate(bullets):
        bullet(s, M, 4.55 + i * 0.6, CW, lead, rest, size=16)

    text(s, M, 6.42, CW, 0.4,
         [p("Every seeded report is the real verifier's output; the dashboard counts stored rows, not constants.",
            size=12.5, color=DIM)])

    notes(
        s,
        '"Same student, new problem. It already knows this is the slip they repeat — from stored rows, not '
        'from a model summary — and the ladder opens at rung two."\n\n'
        '"One class, 24 students, about 50 verified reports. Sign errors dominate. Every row is a SQL '
        'aggregation over stored events, and every example is a real break the engine found."',
        "If asked how memory cannot lie: events are written only by the verifier path; the model has no write "
        "access. You can read every row in SQLite.",
    )
    return s


def slide_architecture(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    heading(s, 9, "09 · Architecture",
            "Four responsibilities, none able to impersonate another.", 32)

    left_w = 7.3
    rows = [
        [{"text": "mathcore".ljust(9), "color": ACCENT, "size": 17, "font": MONO},
         {"text": "decides truth      (SymPy, no network)", "color": INK, "size": 15}],
        [{"text": "tutor".ljust(9), "color": ACCENT, "size": 17, "font": MONO},
         {"text": "owns the gate      (state, not prose)", "color": INK, "size": 15}],
        [{"text": "memory".ljust(9), "color": ACCENT, "size": 17, "font": MONO},
         {"text": "stores facts       (SQLite, no vendor)", "color": INK, "size": 15}],
        [{"text": "genui".ljust(9), "color": ACCENT, "size": 17, "font": MONO},
         {"text": "renders lessons    (allowlist, no eval)", "color": INK, "size": 15}],
    ]
    code_panel(s, M, 2.45, left_w, 2.55, rows, size=16, line_gap=11)

    rx = M + left_w + 0.4
    rw = CW - left_w - 0.4
    rect(s, rx, 2.45, rw, 2.55, PANEL, radius=0.05, line=RULE)
    text(s, rx + 0.28, 2.62, rw - 0.56, 0.35,
         [p("NOT BUILT", size=10.5, color=DANGER, bold=True)])
    limits = [
        "handwriting OCR — the photo is compared, the student types",
        "systems, inequalities, trigonometry, calculus",
        "accounts, roles, multi-subject coverage",
    ]
    for i, item in enumerate(limits):
        text(s, rx + 0.28, 3.05 + i * 0.55, rw - 0.56, 0.5,
             [p("—  " + item, size=13.5, color=MUTED)])

    text(s, M, 5.45, CW, 0.9, [{
        "runs": [
            {"text": "The claim is narrow and testable:  ", "size": 15, "color": ACCENT, "bold": True},
            {"text": "we can prove where the maths broke, and we cannot be talked into handing over the "
                     "answer. Naming limits first buys credibility for the claims.",
             "size": 15, "color": INK},
        ]
    }])
    text(s, M, 6.4, CW, 0.4,
         [p("Unsupported maths returns \"unverified\" rather than a guess.", size=12.5, color=DIM)])

    notes(
        s,
        None,
        "Name the limits first. The photo flow is a preview plus a confirmation step — no invented "
        "transcription. Unsupported mathematics is refused rather than guessed. Do not call it OCR.",
    )
    return s


def slide_close(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    heading(s, 10, "10 · Close", "Three separations.", 38)

    items = [
        ("01", "Proof, not opinion", "solution sets and a checkable witness."),
        ("02", "State, not instruction", "the gate cannot be talked past."),
        ("03", "Verified facts, not vibes", "memory the model cannot write."),
    ]
    for i, (num, lead, rest) in enumerate(items):
        y = 2.25 + i * 1.05
        text(s, M, y, 0.9, 0.6, [p(num, size=22, color=ACCENT, font=DISPLAY)])
        text(s, M + 0.9, y - 0.02, 4.2, 0.5, [p(lead, size=22, color=INK, bold=True)])
        text(s, M + 5.2, y + 0.06, CW - 5.2, 0.5, [p(rest, size=15.5, color=MUTED)])
        if i < len(items) - 1:
            rect(s, M + 0.9, y + 0.72, CW - 0.9, 0.012, RULE)

    text(s, M, 5.55, CW, 0.6,
         [p("The model is optional. The maths is not.", size=30, color=ACCENT, font=DISPLAY, italic=True)])
    text(s, M, 6.3, CW, 0.4,
         [p("localhost:8000  ·  tests green  ·  README states what does not work",
            size=12.5, color=DIM, font=MONO)])

    notes(
        s,
        '"Deterministic proof instead of model opinion. A gate that is state, not phrasing. Memory that '
        'stores what was proven. The model is optional, the maths is not. That is Cognify."',
        "End on the three separations, then invite the jury to try to break the gate themselves. Hand them "
        "the keyboard — the refusal is the demo.",
    )
    return s


# --- build ------------------------------------------------------------------

def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    prs.core_properties.title = "Cognify — the tutor that proves where the line broke"
    prs.core_properties.author = "Cognify"
    prs.core_properties.subject = "Buildathon 1.0 Finale · PS-4"

    slide_title(prs)
    slide_gap(prs)
    slide_product(prs)
    slide_proof(prs)
    slide_gate(prs)
    slide_redaction(prs)
    slide_genui(prs)
    slide_memory(prs)
    slide_architecture(prs)
    slide_close(prs)

    prs.save(OUT)
    return OUT


def verify(path: Path) -> int:
    prs = Presentation(path)
    print(f"file: {path}")
    print(f"slides: {len(prs.slides)}")
    print(f"size: {prs.slide_width.inches:.3f} x {prs.slide_height.inches:.3f} in")
    for index, slide in enumerate(prs.slides, start=1):
        title = None
        for shape in slide.shapes:
            if shape.name == "Title" and shape.has_text_frame:
                title = " ".join(shape.text_frame.text.split())
                break
        note = slide.notes_slide.notes_text_frame.text.strip().splitlines()
        first_note = note[0] if note else "(none)"
        print(f"  {index:02d}  {title or '(no title)'}")
        print(f"      notes: {first_note[:88]}")
    return len(prs.slides)


if __name__ == "__main__":
    path = build()
    count = verify(path)
    if count != 10:
        raise SystemExit(f"expected 10 slides, found {count}")

