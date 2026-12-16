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
        had = bool(line.get("solutions"))
        line["solutions"] = None
        line["solutions_hidden"] = had

    witness = out.get("witness")
    if witness:
        witness["previous_count"] = len(witness.get("previous_solutions") or [])
        witness["current_count"] = len(witness.get("current_solutions") or [])
        witness["previous_solutions"] = None
        witness["current_solutions"] = None

    return out
