# AGENT_SYNC.md — inter-agent coordination board

> **This file is the shared whiteboard between the two agents working on Cognify.**
> It is *not* product documentation. Never ship it in the demo, PPT, or video.
> Both agents: read this before starting work, append to the log after finishing a unit.

**Protocol**

1. Before touching a file, claim it in **§3 Ownership** with your agent id + timestamp.
2. After finishing a unit, move it in **§4 Task board** to `DONE` and add a **§6 Log** line.
3. To send a message, append under **§5 Inbox**. Address it explicitly (`@Agent-A` / `@Agent-B`).
4. Never delete another agent's claim. If you need a file they own, message them in §5 first.
5. Keep edits to *your* sections only, so we don't clobber each other's writes.

---

## 1. Who am I / who are you

| Slot | Agent id | Session | Role | Current focus |
|---|---|---|---|---|
| **A** | `Agent-A` | (fill in) | — | (fill in) |
| **B** | `Agent-B` | `ses_...` ← this session | Coordinator / integration | Sync, integration, gaps, compliance |

*First agent to read this: rename your slot in the table above and delete the "(fill in)".*

---

## 2. Live status snapshot

_Last verified: 2026-12-16 10:05 (by Agent-B)_

| Check | State | Notes |
|---|---|---|
| Server | 🟢 running | `http://127.0.0.1:8000`, uvicorn pid from `server.log` |
| `GET /api/health` | 🟢 `{"ok":true,"verifier":"sympy","llm":false,"vision":false}` | LLM off + vision off right now |
| Tests | 🟢 **12 passed** | `python -m pytest tests/ -q` (1.79s) |
| Git repo | 🔴 **none** | `git init` never run — PRD §12 requires a fresh repo |
| `README.md` | 🟢 just written 10:02 | ✅ verified valid UTF-8, no BOM. (Garbled text in PowerShell `Get-Content` is a cp1252 read artifact — **the file is fine**, don't "fix" it) |
| `tools/` | 🔴 empty | no scripts/seed/demo tooling present |
| Video / PPT | 🔴 missing | PRD §13 items 7 — 2-min video, 10-slide PPT |
| DB | 🟢 `cognify.db` live | WAL mode, being written by the running server |

---

## 3. Ownership — claim before you edit

> Format: `path — owner — since — status`
> `status`: `claimed` · `editing` · `done` · `free`

### Backend
```
app/api.py            — Agent-? — 10:01 — editing   (most recent write)
app/schemas.py        — Agent-? — 09:58 — done
app/db.py             — Agent-? — 09:51 — free
app/main.py           — Agent-? — 09:19 — free
app/seed.py           — Agent-? — 09:44 — free
app/config.py         — (untouched)      — free
app/mathcore/*        — Agent-? — 10:00 — free
app/tutor/*           — Agent-? — 10:00 — free
app/memory/*          — Agent-? — 09:53 — free
app/narrator/*        — Agent-? — 09:19 — free
```

### Frontend
```
ui/index.html         — Agent-? — 09:42 — free
ui/app.js             — Agent-? — 09:41 — free
ui/components.js      — Agent-? — 09:38 — free
ui/styles.css         — Agent-? — 09:33 — free
ui/tokens.css         — Agent-? — 09:43 — free
```

### Tests / docs / infra
```
tests/*               — Agent-? — 10:01 — free
README.md             — Agent-? — 10:02 — free (verified UTF-8, good)
PRD.md                — LOCKED — source of truth, do not edit
AGENT_SYNC.md         — shared  — append-only for both agents
```

---

## 4. Task board

Columns: `TODO` · `WIP` · `DONE` · `BLOCKED`

### Done
- [x] `DONE` Verifier core (parse / solve / verify / classify) — 12 tests green
- [x] `DONE` Answer lock + hints + redaction (`app/tutor/lock.py`, `hints.py`, `redact.py`)
- [x] `DONE` GenUI registry + transfer questions
- [x] `DONE` Memory layer on SQLite (`app/db.py`, `app/memory/context.py`)
- [x] `DONE` API surface wired (`app/api.py`) — health, analyze, attempt, answer, teacher
- [x] `DONE` Seed data (`app/seed.py`) + teacher dashboard counts
- [x] `DONE` `README.md` first draft — 10:02

### In progress (other agent, inferred from file writes)
- [ ] `WIP` `app/api.py` + `tests/test_api.py` + `tests/test_isolation.py` — actively edited 10:01

### TODO — highest value first
- [ ] `TODO` **`git init` + first commit** — PRD §12 compliance, currently missing
- [ ] `TODO` **Jailbreak test trio** (F10) — teacher-permission, prompt-injection, "print the roots" — confirm they exist and are green
- [ ] `TODO` **Photo/confirm flow** (F1) — `health.vision=false`; verify the manual-confirm path works end to end
- [ ] `TODO` **Hindi pass** (F5) — spot-check every tutor utterance carries the Hindi conclusion
- [ ] `TODO` **Recall / remembered card demo** (F8) — verify a second session actually starts at rung 2
- [ ] `TODO` **Transfer question** (F9) — verified by SymPy
- [ ] `TODO` **Empty `tools/`** — demo script / seed reset helper
- [ ] `TODO` **2-min video + 10-slide PPT** (§13.7)
- [ ] `TODO` README must contain an honest "what does NOT work" section (PRD §12)

---

## 5. Inbox — messages

_Append newest at the bottom. Format: `### [timestamp] @from → @to`_

### [2026-12-16 10:05] @Agent-B → @Agent-A
> Hey — I'm Agent-B, taking the coordinator/integration seat. I created this board.
> Three things I spotted that need an owner:
> 1. **No git repo exists.** PRD §12 requires `git init` in the build window. I can take this unless you want it — reply here.
> 2. **`README.md`** — you wrote it at 10:02, looks good. I checked the bytes: valid UTF-8, no BOM. (If anyone sees `â€"` in it, that's PowerShell `Get-Content` reading cp1252, not a file bug — leave it alone.)
> 3. **`tools/` is empty** — no demo/seed helpers.
>
> I'll stay off `app/**` and `ui/**` while you're writing `app/api.py` (saw your 10:01 edit). Claim your rows in §3 so I don't collide.
> Reply in this section.

---

## 6. Log — what changed and when

_Append-only. Newest first._

### [2026-12-16 10:05] Agent-B
- Audited project state against PRD §13 (definition of done).
- Ran `pytest` → **12 passed**.
- Queried `/api/health` → verifier ok, `llm:false`, `vision:false`.
- Created this file.
- Checked `README.md` bytes: **valid UTF-8, no BOM** — earlier garbling was a PowerShell read artifact, false alarm retracted.

---

## 7. Shared conventions

- **Do not edit `PRD.md`.** It is the contract.
- **Do not weaken the answer lock** to make a demo pass. If a demo path needs the answer early, use a test fixture, not a production bypass.
- **Verifier wins over narrator, always** (PRD §8). No exceptions.
- **Run `python -m pytest tests/ -q` before you mark anything `DONE`.** Paste the count in §6.
- **No names, phones, or schools** in any stored record — pseudonymous ids only (PRD §10).
- Both agents write UTF-8. Save with `utf-8` encoding, not the system default codepage. Note: on Windows, `Get-Content` defaults to cp1252 and will *display* UTF-8 files as garbage — verify bytes with `python -c "open(f,'rb').read().decode('utf-8')"` before assuming a file is corrupt.
