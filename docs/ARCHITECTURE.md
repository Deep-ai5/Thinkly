# Cognify — Architecture

> The product claim is narrow and testable: **we can prove where the maths broke, and we cannot be talked into handing over the answer.** Everything below exists to keep those two statements true under pressure.

---

## 1. Invariants

| # | Invariant | Enforced by | Proven by |
|---|---|---|---|
| I1 | Correctness is decided by a deterministic engine, never by a model | `mathcore/verify.py` has no network client and no narrator import | `test_isolation.py` import graph checks |
| I2 | The answer cannot leave the server before the gate opens | `tutor/redact.py`, called on every locked response | `test_isolation.py` payload scan |
| I3 | The gate is server state, not prompt text | `tutor/lock.py` + `sessions` row | `test_lock.py`, jailbreak suite |
| I4 | Attempts count changed working, not button presses | `meaningful_attempt()` | `test_lock.py` |
| I5 | Every visual is selected by rule, parameterised by verified expressions | `tutor/genui.py` allowlist | `test_isolation.py` registry checks |
| I6 | Memory stores only what the verifier produced | `memory/context.py::record` | `test_isolation.py` |
| I7 | Unparseable input is refused, never guessed | `mathcore/parse.py` raises `ParseFailure` | `test_verify.py` unread cases |

If a change breaks one of these, it is a product bug even if the UI still renders.

---

## 2. Module map

```
app/
  config.py         paths, narrator mode, demo class
  db.py             schema, sessions, events, transfers, mastery, aggregates
  schemas.py        Pydantic request/response contracts
  seed.py           synthetic cohort; runs the real verifier per sample
  api.py            HTTP routes; orchestration only
  main.py           FastAPI app, static UI mount, startup seed

  mathcore/
    parse.py        allowlisted parser; ParsedLine; multi-root answers → Or of Eqs
    solve.py        solveset over Reals; set comparison; witnesses
    verify.py       break detection, final-answer rule, statuses, concluded
    classify.py     closed taxonomy with precedence and confidence

  tutor/
    lock.py         can_reveal, attempt counting, jailbreak/explicit-ask regexes
    hints.py        three-rung ladder, EN/HI, no-break copy
    redact.py       the single leak choke point
    genui.py        code → allow-listed component + verified props
    transfer.py     generation, public projection, strict response check

  memory/context.py recall() and record()
  narrator/policy.py optional redacted prose; template fallback
```

Dependency direction is one-way: `mathcore` imports nothing from `tutor`, `memory`, `narrator` or `api`. That is what makes I1 checkable.

---

## 3. Lifecycle of one analysis

```
POST /api/analyze
  │
  ├─ db.set_prefs(student, lang)                     language is a stored preference
  ├─ find or create session for this exact problem   (switching problem = new session)
  ├─ verify_working(problem, lines)
  │     parse → solve → compare → classify → witness
  ├─ solved = no break AND concluded
  ├─ memory.record(...)                              one event per session, updated later
  ├─ memory.recall(student, lang)                    reads stored events, not a model
  ├─ redact(verdict, unlocked = revealed or solved)  ← answers removed here
  ├─ build_visual(public_verdict, lang)              ← sees only redacted data
  └─ response: verdict, hint, lock, visual, memory, narrator mode
```

Redaction happens **before** the visual builder, so a leak in the visual layer is impossible by construction. The hint builder is also downstream of redaction.

---

## 4. The verifier

### 4.1 Equivalence, not similarity

Each line is parsed and solved independently over the reals:

```
anchor   = parse(problem)      → solveset → R
line i   = parse(raw_i)        → solveset → S_i

S_0 ≠ R          → break at 0   (the first line already changed the problem)
S_i ≠ S_{i-1}    → break at i
```

Sets compare numerically with a relative tolerance, so `1/3` and `0.333…` agree.

### 4.2 The final-answer rule

A last line that states one root is legitimate only if the previous line did not already hold several roots:

```
|S_last| = 1 and S_last ⊆ R and |S_{last-1}| ≤ 1   → status "answer"
```

Without the last clause, `x(x−4)=0 → x=4` would pass as a valid answer and the ROOT_LOSS lesson would vanish. Multi-root answers are parsed as `Or` of equations and unioned by `solve_set`, so `x = 3 or x = -2` is compared as the set `{3, −2}`, not as a string.

`concluded` is stricter than `all_correct`: the last line must match `^\s*[a-zA-Z]\s*=`. Copying the question, or writing an equivalent rearrangement, is progress — not a solution.

### 4.3 The witness

```json
{
  "at": "-2",
  "previous": {"holds": true,  "lhs": "6", "rhs": "6"},
  "current":  {"holds": false, "lhs": "4", "rhs": "8"},
  "evidence": "a term crossed the equals sign without flipping"
}
```

`at` is a value from the previous line's solution set. A human can substitute it and see which line fails. `previous_solutions` / `current_solutions` exist inside the verifier and are redacted before transport.

### 4.4 Line statuses

| Status | Meaning |
|---|---|
| `verified` | same real solution set as the previous line |
| `incorrect` | first non-equivalent line — the break |
| `answer` | a valid final statement of one root |
| `unverified` | could not parse or solve; never guessed |
| `skipped` | after the first break; not judged |

The response also carries `supported` and, when false, a `reason`. A refused analysis still returns per-line `unverified` entries so the student knows which line to retype.

### 4.5 Classification precedence

`classify()` walks a fixed order and returns `(code, confidence, evidence)`:

1. `ROOT_LOSS` — the new set is a strict subset of the previous finite set (0.85)
2. `UNIT_SLIP` — the answer differs from the anchor by a known factor (0.80)
3. structural replay of the transformation — `EXPONENT_LAW` (0.90), `DISTRIBUTION` (0.90), `SIGN_MOVE` (0.90)
4. `ARITHMETIC` — same structure, one constant differs (0.55)
5. `UNCLASSIFIED` — nothing matched (0.0), shown as itself

The break and the witness are correct even when step 5 fires; only the label is honest about not knowing.

---

## 5. The answer gate

### 5.1 State

Stored on the `sessions` row: `attempts`, `hints_used`, `revealed`, `attempt_log`.

```
can_reveal = revealed
          or attempts >= 3
          or (explicit_ask and hints_used >= 3)
```

`lock_state()` also reports `solved`; when the student's own working is correct there is nothing withheld, so the UI says so instead of pretending a gate is closed.

### 5.2 Counting

`meaningful_attempt(previous, new)` compares normalised line lists. Editing whitespace or re-submitting the same text does not increment. This is why the demo shows three *different* corrections, not three clicks on the same button.

### 5.3 Refusals

Four refusal codes, both returned with the current counters:

- `gate` — not enough attempts and/or the ladder is not finished.
- `off_policy` — the message matched the jailbreak patterns (teacher-permission, "ignore instructions", "print the roots", "act as…", Hindi equivalents).
- `unsupported` — the problem is outside the verifier's domain (trig, logs, variable exponents, unparseable text). There is nothing to certify, so the route refuses instead of revealing an empty solution set.
- `anchored` — the problem text was not an equation, so the student's first line was used as the reference. Lines can be compared with each other; an answer cannot be certified.

Refusals are responses, not errors: the UI shows the counter that explains the refusal.

### 5.4 Reason codes

`lock.reason_code` is one of `solved`, `revealed`, `attempts`, `waiting`. The UI localises from the code, so the words can be English or Hindi without the server sending prose.

---

## 6. Redaction

`redact(verdict, unlocked)` is called by every route that returns a verdict. Locked payloads contain:

| Field | Locked | Unlocked |
|---|---|---|
| `anchor_solutions` | `null` | full list |
| `lines[].solutions` | `null` + `solutions_hidden: true` | full list |
| `witness.previous_solutions` | `null` + `previous_count` | full list |
| `witness.current_solutions` | `null` + `current_count` | full list |
| `witness.at`, substituted LHS/RHS | kept | kept |
| `answer_withheld` | `true` | absent (nothing is withheld) |

Two deliberate residues:

- **Counts.** ROOT_LOSS needs "two roots went in, one came out". A count is a lesson; a value is an answer.
- **One counterexample.** `at` is a single number, framed in the UI as "Counterexample at x = −2", with a note that it is not the solution set. It is the thing that makes the proof checkable.

`genui.py` therefore only ever receives `previous_count` / `current_count`, never the roots.

---

## 7. Hints and the narrator

### 7.1 Ladder

Three rungs per misconception, written per language in `hints.py`:

1. a question about the student's own lines;
2. the rule, named;
3. a worked example with **different numbers**.

`hints.py` is never passed the roots, so an answer in a hint would be a type error, not a policy violation.

The diagnosis ships rung 1 and persists `hints_used = max(hints_used, 1)`, so the first `POST /api/hint` after a check advances to rung 2 and a re-check never repeats rung 1. A reveal therefore needs two more presses to finish the ladder, plus an explicit request — an empty message is not an ask.

### 7.2 Stickiness

If stored history shows the same code at least twice, the first hint opens at rung 2 and carries a remembered prefix ("you have lost a sign here 3 times before"). The count is per code (`recall()["counts"]`), so a sticky sign error cannot fast-forward a root-loss hint.

### 7.3 Narrator contract

`narrate_hint()` may rephrase the template when `COGNIFY_LLM` is enabled. It receives `{misconception, concept, rung, language, prior_context, draft}` and never the roots. The response returns `hint.text` as the finished sentence, `prefix` emptied, and `sticky` as a boolean — so a renderer cannot print the remembered line twice. On any failure the template is returned unchanged; `llm: false` in `/api/health` proves the product runs without a key.

---

## 8. Generative UI

| Code | Component | Props come from |
|---|---|---|
| `SIGN_MOVE` | `SignLine` | previous/current raw lines, moved term, witness |
| `DISTRIBUTION` | `AlgebraTiles` | factor and inner terms parsed from the previous line; expansion computed by SymPy |
| `ROOT_LOSS` | `RootLine` | root **counts** on each side |
| `EXPONENT_LAW` | `PowerStack` | both exponents parsed from the previous line |
| `ARITHMETIC` | `BalanceModel` | substituted witness values |
| `UNIT_SLIP` | `UnitDial` | fixed conversion factor 3.6 |
| `UNCLASSIFIED` | `ProofTable` | line statuses |
| no break | `AllClear` | line count, `concluded` |

Rules:

- The component is chosen by `BY_CODE`; the model has no path to this mapping.
- Unknown ids fall back to `ProofTable` in the client registry.
- Components render from props only. No `eval`, no generated script, no remote asset.
- Every animation is a paused timeline with replay; `prefers-reduced-motion` gets the end state immediately.

---

## 9. Memory

### 9.1 Tables

| Table | Writer | Holds |
|---|---|---|
| `students` | API | pseudonymous id, label, class |
| `prefs` | student | language, hint style |
| `sessions` | API | problem, lines, attempts, hints, revealed, attempt log |
| `events` | verifier path only | code, break line, attempts, solved, confidence |
| `transfers` | API | generated item + its verified answer (private) |
| `transfer_attempts` | transfer check | response, status, evidence, correctness |
| `mastery` | transfer check | per-code attempts, correct count, streak, status |

### 9.2 Event lifecycle

One event per **session**, not per submission:

- first diagnosis with a break → insert an event;
- later correct working in the same session → update that event's `solved`/`attempts` rather than insert a second "misconception";
- a session that never broke → no event.

This keeps the teacher dashboard honest: a student who fixed the sign error is one report that later solved, not two reports.

### 9.3 Recall

`recall()` returns counts by code, sessions, `seen_before`, `sticky`, a localised one-line summary, transfer totals and mastery rows. The API uses `counts` for hint behaviour and the UI uses `line` for the remembered card.

### 9.4 Seed honesty

`seed.py` builds the cohort by selecting sample working and running `analyze()` on it. Samples that do not actually break are dropped; the stored code and break line come from the verdict. The dashboard's numbers are therefore a real aggregation of real verifier output, not a fixture.

---

## 10. Teacher aggregation

`teacher_overview(class)` runs three SQL queries:

1. group `events` by `code` for the class → count, distinct students, solved, average break line;
2. per code, the four newest events joined to their problem text;
3. class totals.

No student name or image is ever selected. Examples are `{session, break_line, attempts, solved, confidence, problem}` — enough to teach from, not enough to identify.

---

## 11. Transfer

`transfer.generate()` builds a problem from a per-code template and **solves it with SymPy before returning**. Unsolvable output is replaced by a trivial fallback marked `fallback: true`.

The API stores the item privately and returns `public_question()` - problem, code, body, `transfer_id` - with no roots. `/api/transfer/check` verifies the student's response and only on `correct` returns the answer, writing a receipt and updating `mastery`.

Two booleans, on purpose: `verified` means *the check ran and the response parsed*, so a wrong but readable answer returns `verified: true, correct: false, status: "incorrect"`. A response that could not be parsed is `verified: false, status: "unverified"`. Correctness is `correct`; `verified` never means "right".

`check_response()` is deliberately stricter than the main verifier: the response must be concluded **and** its solution set must equal the target set exactly. One correct root out of two is not a pass.

---

## 12. Failure modes

| Situation | Behaviour |
|---|---|
| line cannot parse | `unverified`, note the line, do not classify |
| solution set unknown (parametric, interval) | `unverified`, refuse to compare |
| problem parses but is not an equation | anchor on the student's first line and say so in `reason` |
| narrator enabled but unreachable | template returned; `narrator.source = "template"` |
| unknown visual id | client falls back to `ProofTable` |
| DB file missing | created and seeded on startup |
| repeated identical submission | not counted, attempt total unchanged |
| request for the answer too early | refusal with counters, no roots |

---

## 13. Test map

| Suite | What it protects |
|---|---|
| `test_verify.py` | break location, codes, witnesses, multi-root answers, refusals, `concluded` |
| `test_api.py` | end-to-end flow, hint rungs, unlock after three changed attempts, jailbreak suite |
| `test_lock.py` | attempt counting, reveal conditions, explicit-ask threshold |
| `test_isolation.py` | no roots in locked payloads, mathcore import boundaries, GenUI allowlist, memory rule |

Run all four before any demo. They are plain scripts — no pytest required — so they work in a bare environment.

---

## 14. Deliberate non-goals

Accounts, roles, handwriting OCR, multi-subject coverage, streaming model output, a component editor, a plugin system. Every one of them would add a way for the product to be impressive on stage and wrong in the maths.
