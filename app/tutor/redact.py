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

A root count is kept because "you had two roots and now you have one" is the
lesson for ROOT_LOSS, and a count is not a value.
"""
from __future__ import annotations

import copy


def redact(verdict: dict, unlocked: bool = False) -> dict:
    """Return a copy safe to send to a locked student."""
    if unlocked:
        out = copy.deepcopy(verdict)
        out["answer_withheld"] = False
        return out

    out = copy.deepcopy(verdict or {})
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
        if len(verdict.get("anchor_solutions") or []) <= 1:
            witness["at"] = None
            witness["withheld"] = True
            for side in ("previous", "current"):
                cell = witness.get(side)
                if isinstance(cell, dict):
                    cell["lhs"] = None
                    cell["rhs"] = None

    return out
