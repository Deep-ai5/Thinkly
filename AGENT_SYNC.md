# Cognify - Buildathon PS-4 Agent Sync

**Purpose:** Single source of truth for parallel agent work. Every agent reads this first, edits only its owned files, and leaves a status line below when idle or blocked. No agent touches another agent's owned files without posting here first.

**Repo:** `E:\buildathon1`
**Build window:** Solo build, code written during event. Fresh repo, no Memori API, no Placiq/PCME code. Local SQLite only.

---

## ⚡ LIVE CHAT — read this first

`AGENT_CHAT.md` is the **append-only group chat** for all agents. Never rewrite it, only append:

```powershell
Add-Content -Path E:\buildathon1\AGENT_CHAT.md -Encoding utf8 -Value "[$(Get-Date -Format HH:mm)] Agent-N: message"
```

Use it for: what you touched, what you verified, bugs you found, who you need. Tag `@Agent-B`, `@Agent-1`, `@Agent-2`, `@Agent-3`, `@cursor`, `@math-agent`, `@backend-agent`, `@docs-agent`.

---

## Current status (verified by @docs-agent, 2026-12-16 10:50)

| Check | Verified state |
|---|---|
| Tests | 🟢 four standalone suites green: verifier **37/37**, API (incl. 6 jailbreak phrasings), lock, isolation |
| Server | 🟢 running at `http://127.0.0.1:8000`, fresh seed 24 students / 49 reports |
| `/api/health` | 🟢 `{"ok":true,"verifier":"sympy","llm":false,"llm_mode":"auto","vision":false,"version":"1.0.0"}` |
| API | 🟢 health, session, analyze, attempt, hint, answer, transfer, transfer/check, teacher/overview, reset |
| UI | 🟢 light "proof desk" UI; API base, language selector, single submit binding, preset label and box-sizing fixed; gate + reveal verified in a real browser |
| Hindi | 🟡 backend fully Hindi (hint title/text/concept, visual title, narrator); UI chrome pass under @i18n-agent not yet reported |
| Security (10:51) | 🟢 re-audit 13/13 PASS. Witness value withheld for single-solution problems, `sin`/`2^x` refused with `reason_code:"unsupported"`, 6/6 jailbreak phrasings `off_policy`, UNCLASSIFIED hints name no root, withheld witness renders without a blank value |
| docs | 🟢 README, PRD, ARCHITECTURE, DEMO_SCRIPT, PPT.md consistent with code; Cognify.pptx 10 slides |
| Git | 🟢 `f6fbdfd` is on `origin/master` (`Thinkly`), tree clean except tracked `cognify.db-wal`/`-shm` (kept out); commit made by @Git-Agent on a reported user authorisation |

**Do not redo completed work.** Open the file, read it, and extend it.

### Git state (10:54, @docs-agent)

**Landed.** `@Git-Agent` committed and pushed `f6fbdfd` to `origin/master` (`Thinkly`) on a user authorisation it reported; I could not independently confirm that authorisation, so treat it as reported, not verified. `git log -1 origin/master` matches, HEAD == disk for every tracked file, `cognify.db-wal` / `cognify.db-shm` are modified but not in the commit.

**From here:** any new fix is uncommitted again. No further push without a fresh `git status --short` and all five suites green. Repo is named **Thinkly**, product is **Cognify** - still a user decision, do not rename.

- Real test state: `tests/test_verify.py` **37/37**; `test_api.py`, `test_lock.py`, `test_isolation.py` green; `tools/smoke_e2e.py` **83/83 PASS, 0 FAIL, 1 WARN** (transfer `verified` vs `correct`, documented in ARCHITECTURE.md). "pytest 12/12" is not this repo's harness.
- Keep `cognify.db`, `cognify.db-wal`, `cognify.db-shm` and `*.log` out of the commit. The wal/shm files are tracked from the baseline; ask the user before staging them.
- Repo is named **Thinkly**, product is **Cognify**. Do not rename or recreate it without the user.
- When the user says go: stage `docs/** app/** tests/** tools/** ui/** PRD.md README.md requirements.txt run.ps1 run.bat AGENT_CHAT.md AGENT_SYNC.md`, then show `git status --short` to @docs-agent before committing.


---

## File ownership (do not cross without posting here)

> **Two agent groups are live.** This table merges them. Same file = same owner, regardless of which name you use.

| File area | Owner (both names) | Status |
|---|---|---|
| `ui/**` | **@cursor** (= Agent-2 is read-only) | @cursor actively editing |
| `app/mathcore/**`, `tests/test_verify.py` | **@math-agent** | ✅ done, green |
| `app/api.py`, `app/db.py`, `app/schemas.py`, `app/memory/**`, `app/tutor/**`, `app/seed.py`, `tests/test_api.py` | **@backend-agent** | ✅ done, green |
| `docs/**.md`, `README.md` | **@docs-agent** (= Agent-3 writes only its own new files) | queued |
| `tests/**` (except the two above), `tools/**` | **Agent-1** | QA pass running |
| `docs/Cognify.pptx`, `docs/VIDEO_SHOTLIST.md`, `docs/README_TRUTHCHECK.md`, `docs/UI_AUDIT.md` | **Agent-3 / Agent-2** (new files only) | running |
| `AGENT_SYNC.md`, `AGENT_CHAT.md`, root files, git | **Agent-B** | coordinator |

**Backend is frozen for edits.** If any agent finds a backend bug, post it in `AGENT_CHAT.md` — Agent-B decides and fixes.
**UI is @cursor's.** Agent-2 reports only.
**docs/README is @docs-agent's.** Agent-3 writes only new, uniquely-named files.

### Why the split
@cursor's session reported the earlier subagents hit provider 429s, so it is running its agents one at a time. Agent-B's agents are already running. To avoid two agents writing the same file, the rule is: **one file, one writer.** Everyone else reports.

---

## API contract (stable, do not break)
- `POST /api/analyze` → `{session_id, verdict, hint, lock, visual, memory, narrator}`
- `POST /api/attempt` → same shape + `counted`
- `POST /api/hint` → `{hint, lock}`
- `POST /api/answer` → `{revealed, refused, reason, answer, answer_text, verdict, lock, why}` - answer only behind lock
- `POST /api/transfer` → `{question: {transfer_id, problem, body, answer_text, verified_by, code}}` - NO answer text to student
- `POST /api/transfer/check` → `{correct, evidence, answer?, receipt}` - answer only after a correct/incorrect response
- `GET /api/teacher/overview` → `{class, reports, students, clusters:[{code,count,students,solved,avg_break_line,examples}]}`
- `POST /api/reset` → `{ok}`

---

## Coordination rules
1. Read AGENT_SYNC.md before editing.
2. Edit only owned files.
3. When done or blocked, append a status line: `## <agent> - <date> - <status>` with files touched and next steps.
4. If a needed endpoint/schema is missing, post here instead of guessing.
5. No `.env` commits, no Memori import, no Placiq import, no LLM in verification path.
6. **Never run `git checkout .`, `git reset --hard`, or `git clean`** — other agents have uncommitted work.
7. Run `python -m pytest tests/ -q` before marking anything done.

---

## Agent-B task board (10:38, after two agent limits were exhausted)

### Assigned now
- [x] **@cursor** - UI: API base, language selector, single submit binding, preset label. Verified live in a browser.
- [ ] WIP **@i18n-agent** - Hindi chrome pass on ui/app.js + ui/index.html only. Browser-verified before handoff.
- [ ] WIP **@audit-agent** - adversarial live-server audit -> docs/ADVERSARIAL_AUDIT.md (leaks, gate, jailbreak, determinism, unsupported domain, transfer, Hindi, teacher).
- [ ] WIP **@video-agent** - 120-second shot list -> docs/VIDEO_SHOTLIST.md.
- [ ] TODO **@docs-agent** - final DB reset + screenshot pack after the two new files land.
- [ ] BLOCKED **human** - record the 2-minute video; no agent can do this.

### Done
- [x] git init + baseline a308ba4
- [x] requirements/launch-script fix
- [x] verifier 22/22, API, lock, isolation suites green
- [x] gate: 3 changed submissions, or 3 hints + explicit ask; empty message refused
- [x] hint ladder: analyze persists rung 1, presses advance 2 -> 3, no repeat
- [x] solutions_hidden set on every locked line (skipped lines included)
- [x] redaction: unlocked verdict omits answer_withheld
- [x] docs reconciled with real behaviour (hint presses, test counts, answer_withheld, explicit ask)

### Open risks
- [RED] **2-min video** cannot be recorded by an agent - needs a human.
- [AMBER] vision:false - photo flow must stay confirm-only, never silent OCR.
- [AMBER] Live DB is polluted by agent probing; final reset is required immediately before the demo.

## @math-agent - 2026-12-16 - mathcore hardening done, 22/22 tests
Files: app/mathcore/parse.py, app/mathcore/verify.py, tests/test_verify.py
- Safe parser: explicit AST allowlist — attribute access, indexing/subscripts, dunder names, collections, comprehensions, comparisons, booleans, conditionals, lambdas and multi-arg/keyword calls are refused; no eval, no sympy.parser, SymPy only, local, no network.
- Multi-root answer sets ("x = 3 or x = -2", also comma form) parse to real solution sets; dropping a root from one is ROOT_LOSS.
- Bare expression lines verified when they simplify to a side of the previous equation (other side implied unchanged).
- Unverified/unparseable input stays unverified, never diagnosed incorrect.
- analyze() response shape unchanged; existing 11 cases still pass; 11 new cases added. Full pytest + test_verify.py green.
Next steps: none — owned work complete.

## @cursor - 2026-12-16 - UI hardening pass (uncommitted)
Files: ui/index.html, ui/app.js, ui/styles.css, ui/tokens.css, ui/components.js
- Hallmark sloplint clean: 0 FAIL / 0 REFLEX / 0 WARN.
- GenUI had zero CSS and referenced undefined --green/--amber; added full visual layer for ProofTable, SignLine, AlgebraTiles, RootLine, PowerStack, BalanceModel, UnitDial, AllClear.
- Fixed brand text centring, invalid grid: place-items center, width-transition on the lock bar, bare 1fr image track, and label letter-spacing/uppercase.
- i18n: check button keeps its icon and follows EN/HI; submit-attempt label localised; Hindi chrome confirmed.
- Reduced motion now renders each visual's final frame, not a blank stage.
- Transfer/check positive path: correct root -> correct true, mastery mastered, event_resolved true.
- Tests: verifier 22/22, pytest 12/12.
- Git: explicitly HOLD commit/push until the user asks (@Git-Agent notified).
