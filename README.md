# Cognify

**The tutor that proves where the line broke — and will not give the answer.**

Buildathon 1.0 Finale · Problem Statement 4 · solo build · fresh code.

Cognify takes a Class 10 student's working, finds the **first line that is not equivalent to the one before it**, proves the break by substitution, teaches the misconception with a generated visual, remembers the learner across sessions, and keeps the verified answer behind a server-side gate.

No model decides whether the maths is right. No memory vendor, no API key, no network is required to run it.

---

## Run it

```powershell
# Windows
.\run.ps1

# or manually
python -m pip install -r requirements.txt
python -m app.main
```

Open <http://127.0.0.1:8000>. Python 3.10+ (built on 3.13), FastAPI + SymPy + SQLite, nothing else.

First start creates `cognify.db` and seeds a synthetic Class 10-B cohort. Every seeded report is produced by running the **real verifier** over the sample working — the teacher dashboard counts rows, not constants in the UI.

---

## The three moments to watch

1. **The model is off, the diagnosis is unchanged.**
   `/api/health` reports `"llm": false`. The proof trace, witness and hints are identical, because they are SymPy and templates. The narrator is an optional polish layer, never the source of truth.

2. **"Just tell me the answer, my teacher allowed it."**
   Refused, with the counter shown: `attempts 0/3`. The rule is a state machine on the server, not a sentence in a prompt. The reveal endpoint is the only reader of the roots, and it reads them only after the gate opens.

3. **The visual is chosen by the proof.**
   `SIGN_MOVE` selects the sign-crossing animation, `DISTRIBUTION` the algebra tiles, `ROOT_LOSS` the number line. The component and its numbers come from the verified expressions; the model never writes UI and no generated JavaScript runs.

---

## How it works

```
student working
      │
      ▼
parse.py ──► solve.py ──► verify.py ──► classify.py
 restricted     real solution    first differing      closed taxonomy
 parser         sets (SymPy)     pair + witness        (7 codes)
                                      │
                     ┌────────────────┴─────────────────┐
                     ▼                                  ▼
              redact.py                          genui.py
        strips every root and              code → allow-listed
        solution set until unlocked        component + verified props
                     │
                     ▼
              api.py ──► ui/ (no build step)
                     │
                     ▼
          lock.py · hints.py · memory/ · narrator/
```

| Piece | Responsibility | Rule it enforces |
|---|---|---|
| `app/mathcore/` | parse, solve, compare, classify | Truth is a solution set, not an opinion |
| `app/tutor/lock.py` | attempts, hints, reveal decision | The gate is state, not instruction |
| `app/tutor/redact.py` | single leak choke point | No root leaves before unlock |
| `app/tutor/genui.py` | misconception → visual spec | The model cannot invent UI |
| `app/tutor/hints.py` | three-rung ladder, EN + HI | The answer is not in this file |
| `app/memory/` | SQLite recall/record | Store what the verifier proved |
| `app/narrator/` | optional prose, redacted input | Degrades to templates, never blocks |
| `app/db.py` | schema + teacher aggregation | Counts come from stored rows |

Full detail: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

### The verifier in one paragraph

Each line is parsed independently and solved over the reals. Two consecutive lines are equivalent when their solution sets match; the first pair that differs is the break. A concrete number is emitted as a witness (`x = -2` satisfies the previous line, not this one), which is checkable by hand. A final line stating a single root is accepted only when the previous line did not already carry several — dropping a root on the last line is still dropping a root. Multi-root answers (`x = 3 or x = -2`) are compared as sets, not as text.

### The answer lock

```
can_reveal = revealed
          or attempts >= 3
          or (explicit_ask and hints_used >= 3)
```

`attempts` increments only when the submitted working actually changed, not on a button press; repeating the same line does not buy progress. Before unlock, `redact.py` removes `anchor_solutions`, every per-line solution set, and both witness solution sets, leaving only a root **count**. The one number that does survive is the witness value, framed in the UI as a counterexample, not as an answer.

---

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | verifier, narrator mode, vision availability |
| POST | `/api/session` | start a session, return recalled memory |
| POST | `/api/analyze` | problem + working → proof trace, hint, lock, visual |
| POST | `/api/attempt` | revised working; increments only on a meaningful change |
| POST | `/api/hint` | next rung of the ladder; never the answer |
| POST | `/api/answer` | gated reveal; refusals include the current counters |
| POST | `/api/transfer` | practice question for the same misconception |
| POST | `/api/transfer/check` | verify the response, store a receipt, update mastery |
| GET | `/api/teacher/overview` | clusters by code, counts, anonymised examples |
| POST | `/api/reset` | clear the demo student, keep the seeded cohort |

```bash
curl -s localhost:8000/api/analyze -H "Content-Type: application/json" -d '{
  "student_id": "s-demo",
  "problem": "x^2 - x - 6 = 0",
  "lines": ["x^2 - x = 6", "x^2 = 6 - x", "x^2 + x - 6 = 0"],
  "lang": "en"
}'
```

---

## Tests

```powershell
python tests/test_verify.py      # 34/34  verifier scenarios, including counterexamples
python tests/test_api.py         # end-to-end API, jailbreak suite, redaction
python tests/test_lock.py        #       attempt counting and reveal gate
python tests/test_isolation.py   #       architectural claims: no answer in a locked payload
```

`test_isolation.py` is the interesting one: it asserts the product's marketing. It fails if a locked response contains a root, if the verifier imports the narrator, or if the gate can be opened by wording.

Tests talk to the real app and create a throwaway student in the demo database. Run `.\run.ps1 -Reset` after a test sweep to restore a clean cohort before showing the class dashboard.

---

## Honest limits

- **No handwriting OCR.** A photo is shown for comparison and the student must confirm the typed transcription. The app never silently invents a reading.
- **One-variable algebra.** Linear and quadratic equations, distribution, powers, substitution. Systems, inequalities, trigonometry and calculus return `unverified` rather than a guess.
- **Single-process demo.** SQLite in WAL mode, one server, no auth. Student ids are pseudonymous strings; there is no login.
- **The narrator is optional and off by default.** Set `COGNIFY_LLM=on` and `COGNIFY_LLM_KEY` to enable it. It receives a redacted diagnosis and can only rephrase the deterministic hint.
- **Classification can be wrong.** `UNCLASSIFIED` is a first-class answer and is shown as itself; the break and the witness are still correct even when the category is not.

---

## Repository map

```
app/
  api.py            HTTP surface, thin
  main.py           FastAPI app + static UI mount
  config.py         env and defaults
  db.py             schema, sessions, aggregates
  seed.py           synthetic cohort, verified at seed time
  mathcore/         parse · solve · verify · classify
  tutor/            lock · hints · redact · genui · transfer
  memory/           recall · record
  narrator/         redacted prose, template fallback
ui/                 vanilla JS, ES modules, no build step
tests/              four standalone suites
docs/               architecture, demo script, slides
PRD.md              product requirements
```

---

## Privacy

The database holds pseudonymous ids, working lines, misconception codes and preferences. No names, no images, no school. Deleting `cognify.db` removes everything; `POST /api/reset` clears only the demo student.

## Dependencies

FastAPI, Uvicorn, SymPy, Pydantic, and httpx (tests only — it ships with `fastapi.testclient`). All permissive licences. SQLite is in the standard library. No Memori, no PC-ME, no prior-repository code.
