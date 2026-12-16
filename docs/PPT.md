# Ten slides

Paste-ready content for a 10-slide deck. Each slide has **on-slide** text and **notes** to say. The deck is deliberately plain: the demo is the spectacle, the slides are the argument.

---

## 1 — Title

**Cognify**
*The tutor that proves where the line broke — and will not give the answer.*

Buildathon 1.0 Finale · PS-4 · solo build
`localhost:8000` · no API key required

> **Notes.** Open with the constraint, not the feature: "Every tutor says it won't give the answer. Watch one that cannot — because the answer is not in the response."

---

## 2 — The gap

**Two ways tutoring software fails a struggling student**

| The marker | The chatbot |
|---|---|
| "Wrong. Try again." | Explains the whole solution |
| No line. No reason. | The explanation *is* the answer |
| Teaches nothing | Teaches copying |

**The insight:** a hint that contains the answer is just a slower answer.

> **Notes.** Most teams in this room will ship a prompt that says "never reveal the answer" and lose a live jailbreak. The interesting problem is not the wording — it is the architecture that makes the wording irrelevant.

---

## 3 — The product

**Four steps, one loop**

```
1 Diagnose   find the first line that is not equivalent
2 Understand see the rule move (generated visual)
3 Retry      repair your own line, three changed submissions
4 Transfer   prove it on a fresh problem
```

Class 10 algebra · English and Hindi · works offline

> **Notes.** Walk the loop on screen rather than describing it. The point to land: every step is driven by a verified fact, including the choice of visual.

---

## 4 — The proof

**Two consecutive lines are equivalent when their real solution sets match.**

```
problem   x^2 - x - 6 = 0        →  { -2, 3 }
line 1    x^2 - x = 6            →  { -2, 3 }   holds
line 2    x^2 = 6 - x            →  { -3, 2 }   breaks
line 3    x^2 + x - 6 = 0        →  not judged
```

**Witness:** at `x = -2`, line 1 gives `6 = 6`; line 2 gives `4 = 8`.

> **Notes.** Emphasise "a number a human can check by hand". That is the difference between a diagnosis and an opinion. Mention that a final answer stating one root is only accepted when the previous line did not already hold several — so losing a root on the last line is still caught.

---

## 5 — The gate

**The answer is a state transition, not a sentence**

```
can_reveal = revealed
          or attempts >= 3
          or (explicit_ask and hints_used >= 3)
```

- `attempts` counts **changed working**, not button presses
- the reveal endpoint is the only reader of the roots
- "my teacher allowed it" → `off_policy`, counters shown

> **Notes.** Show the refusal live if there is time: `attempts 0/3`, no roots anywhere in the payload. The model is never asked, so it cannot be persuaded.

---

## 6 — The redaction boundary

**One choke point between the verifier and every response**

| Removed until unlock | Kept |
|---|---|
| `anchor_solutions` | break line, code, confidence |
| every `line.solutions` | line statuses |
| both witness solution sets | one counterexample value |
| — | root **counts** (`2 → 1`) |

> **Notes.** Explain the two deliberate residues: a count is the lesson for ROOT_LOSS ("two roots went in, one came out"); one substituted value is what makes the proof checkable. `test_isolation.py` fails if any root appears in a locked response.

---

## 7 — Generative UI, without generated UI

**The misconception selects the component; the verified expressions fill it.**

| Code | Component |
|---|---|
| `SIGN_MOVE` | term crosses `=` and flips |
| `DISTRIBUTION` | factor reaches every tile |
| `ROOT_LOSS` | a root falls off the number line |
| `EXPONENT_LAW` | exponents add vs multiply |
| `ARITHMETIC` | the scale tips |
| `UNIT_SLIP` | the dial turns 3.6× |
| `UNCLASSIFIED` | the proof table |

Allow-listed components · props from SymPy · deterministic fallback · reduced-motion honoured

> **Notes.** The model never writes UI and no generated JavaScript runs. If the id is unknown, the client renders the proof table. A rendering failure is never a blank screen.

---

## 8 — Memory and the teacher

**Memory stores what the verifier proved, never what the model said.**

```
events              written by the verifier only
prefs               written by the student only
transfers + mastery written by the transfer check
```

- one event per session; a later correct chain resolves it — not a second "misconception"
- a repeated code opens the hint ladder higher, with a remembered card
- teacher view: SQL counts by code, anonymised examples, no names

> **Notes.** If challenged on the seeded class: every seeded report is produced by running the real verifier over sample working, and the dashboard counts stored rows. Open the DB and read them.

---

## 9 — Architecture and honest limits

**Four responsibilities, none able to impersonate another**

```
mathcore   decides truth      (SymPy, no network)
tutor      owns the gate      (state, not prose)
memory     stores facts       (SQLite, no vendor)
genui      renders lessons    (allowlist, no eval)
```

**Not built:** handwriting OCR (photo is confirmed by the student), systems/inequalities, accounts, multi-subject.

> **Notes.** Naming limits first buys credibility for the claims. The photo flow is a preview plus a mandatory confirmation — no invented transcription. Unsupported maths returns "unverified" rather than a guess.

---

## 10 — Close

**Three separations**

1. **Proof, not opinion** — solution sets and a checkable witness.
2. **State, not instruction** — the gate cannot be talked past.
3. **Verified facts, not vibes** — memory the model cannot write.

*The model is optional. The maths is not.*

`localhost:8000` · tests green · README states what does not work

> **Notes.** End on the three separations, then invite the jury to try to break the gate themselves. Hand them the keyboard — the refusal is the demo.

---

## Appendix (keep in the file, not on screen)

**Rubric mapping**

| Criterion | Where it is answered |
|---|---|
| Problem fit 25% | Slide 3 loop, slide 4 witness, Hindi toggle, teacher view |
| Working product 30% | Live diagnosis, refusal, unlock, transfer |
| Technical depth 25% | Slides 4–8: verifier, gate, redaction, GenUI, memory |
| Presentation 20% | One story, one loop, honest limits, this deck |

**Numbers**

- 7 codes, 3 hint rungs, 2 languages, 8 visual components.
- Gate: 3 changed submissions, or 3 hints + explicit ask.
- Seeded class: 24 students, ~50 verified reports.
- Four test suites: verifier, API + jailbreaks, lock, isolation.

**Do not say**

- "AI tutor" as the headline — the verifier is the headline.
- "OCR" — it is a photo with human confirmation.
- "It understands handwriting" — it does not.
