"""Redaction: the difference between "prove it" and "hand it over".

The verifier is allowed to know the answer. Everything that leaves the server
before the answer gate opens is not. This module is the single choke point, so
there is one place to audit and no endpoint that can forget.

What survives redaction, and why:

  break_index, code, confidence   the diagnosis, which is the product
  witness.at + the two substituted lines
                                  one counterexample, not the solution set
  line statuses                   holds / breaks / not judged

What is removed:

  anchor_solutions                the final answer
  line.solutions                  each line's full solution set
  witness.*_solutions             the two sets, which together are the answer
  counterfactual.valid_line       stripped if it matches or reveals an anchor root

A root count is kept because "you had two roots and now you have one" is the
lesson for ROOT_LOSS, and a count is not a value.
"""
from __future__ import annotations

import copy
import re


def redact_text(text: str, anchor_solutions: list[str] | None, unlocked: bool = False) -> str:
    """Scrub any accidental root/solution leaks from free-form text while locked."""
    if unlocked or not text or not anchor_solutions:
        return text

    out = text
    roots = [str(r).strip() for r in anchor_solutions if str(r).strip()]
    if not roots:
        return out

    # Scrub multi-root listings such as "-2, 3" or "-2 and 3" or "-2 or 3"
    if len(roots) >= 2:
        joined_patterns = [
            ", ".join(roots),
            ",".join(roots),
            " and ".join(roots),
            " or ".join(roots),
            ", ".join(reversed(roots)),
            " and ".join(reversed(roots)),
        ]
        for pat in joined_patterns:
            out = re.sub(re.escape(pat), "[withheld]", out, flags=re.IGNORECASE)

    for root in roots:
        esc = re.escape(root)
        # Scrub explicit variable assignments or answer statements: x = 3, y = -2, is 3, equals 3
        patterns = [
            rf"\b[a-zA-Z]\s*=\s*{esc}(?![0-9a-zA-Z_/.])",
            rf"\b[a-zA-Z]\s+equals\s+{esc}(?![0-9a-zA-Z_/.])",
            rf"\b(?:answer|solution|root|value)\s+(?:is|=|:)\s*{esc}(?![0-9a-zA-Z_/.])",
        ]
        for pat in patterns:
            out = re.sub(pat, "[withheld]", out, flags=re.IGNORECASE)

        # For non-trivial roots (fractions, radicals, negative, multi-digit), scrub standalone matches
        if len(root) >= 2 or root.startswith("-"):
            out = re.sub(rf"(?<![0-9a-zA-Z_.]){esc}(?![0-9a-zA-Z_/.])", "[withheld]", out)

    return out


def _matches_anchor_solution(line_text: str, anchor_solutions: list[str]) -> bool:
    """True if a counterfactual valid_line states or matches a final anchor root."""
    if not line_text or not anchor_solutions:
        return False
    norm = re.sub(r"\s+", "", line_text).lower()
    for root in anchor_solutions:
        r_norm = re.sub(r"\s+", "", str(root)).lower()
        if not r_norm:
            continue
        if norm == r_norm:
            return True
        if re.fullmatch(rf"[a-z]={re.escape(r_norm)}", norm):
            return True
        if re.search(rf"(?:^|or|;|,)[a-z]={re.escape(r_norm)}(?:$|or|;|,)", norm):
            return True
    return False


def redact(verdict: dict, unlocked: bool = False) -> dict:
    """Return a copy safe to send to a locked student."""
    if unlocked:
        out = copy.deepcopy(verdict)
        out["answer_withheld"] = False
        return out

    out = copy.deepcopy(verdict or {})
    anchor_solutions = [str(r) for r in (verdict.get("anchor_solutions") or [])]
    out["anchor_solutions"] = None
    out["answer_withheld"] = True

    for line in out.get("lines") or []:
        line["solutions"] = None
        # Every visible line is inside the boundary, whether or not this
        # particular line produced a set (skipped lines do not). The UI reads
        # the flag to print "withheld"; a missing flag would read as "shown".
        line["solutions_hidden"] = True

    witness = out.get("witness")
    if witness:
        witness["previous_count"] = len(witness.get("previous_solutions") or [])
        witness["current_count"] = len(witness.get("current_solutions") or [])
        witness["previous_solutions"] = None
        witness["current_solutions"] = None
        # A substitution witness is a value from the previous line's solution
        # set. When the answer has only one element that value *is* the whole
        # answer, so the number and the substituted sides are withheld and the
        # UI keeps only the holds / does-not-hold booleans. With two or more
        # solutions the witness is one counterexample, not the set; it stays,
        # because a proof a student can check on paper is the product.
        if len(anchor_solutions) <= 1:
            witness["at"] = None
            witness["withheld"] = True
            for side in ("previous", "current"):
                cell = witness.get(side)
                if isinstance(cell, dict):
                    cell["lhs"] = None
                    cell["rhs"] = None

    counterfactual = out.get("counterfactual")
    if isinstance(counterfactual, dict):
        valid_line = counterfactual.get("valid_line")
        if isinstance(valid_line, str):
            if _matches_anchor_solution(valid_line, anchor_solutions):
                counterfactual["valid_line"] = None
                counterfactual["withheld"] = True
            else:
                counterfactual["valid_line"] = redact_text(valid_line, anchor_solutions)
        for text_key in ("delta_en", "delta_hi"):
            if isinstance(counterfactual.get(text_key), str):
                counterfactual[text_key] = redact_text(counterfactual[text_key], anchor_solutions)

    return out
