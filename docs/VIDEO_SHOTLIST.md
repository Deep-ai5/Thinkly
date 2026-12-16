# Cognify - 2 minute video shotlist

Recorded at http://127.0.0.1:8000, 1920x1080, browser zoom 100%, one take, screen only, no camera.
Every timecode is a hard cut: if a shot runs long, the next shot starts late, the voice never runs early.
Demo values: problem `x^2 - x - 6 = 0`, working `x^2 - x = 6` / `x^2 = 6 - x` / `x^2 + x - 6 = 0`.

## Pre-recording checklist

- [ ] Server: in one PowerShell window run `Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force`, then `Remove-Item cognify.db* -ErrorAction SilentlyContinue`, then `python -m app.main`.
- [ ] Fresh seed: open the app, click Teacher, confirm 24 students and 49 verified reports, return to Student.
- [ ] Engine badge reads LLM OFF. Do not set COGNIFY_LLM.
- [ ] Browser: fresh private window (empty cache, no extensions), Ctrl+0 for 100% zoom, window maximised.
- [ ] Cache disabled: hard reload with Ctrl+Shift+R immediately before you press record.
- [ ] Language is English. Toggle the Hindi button once and back on the empty form to load the Devanagari font; this writes nothing.
- [ ] Notifications off (Windows Focus assist on), every other tab, chat and mail closed, phone face down.
- [ ] The three attempt snippets below are on paper in front of you, not on the screen.
- [ ] Cursor parked on empty background, nothing selected, no tooltip open, no scrollbar mid-page.

## Shots

**0:00-0:05 (5s) - Cold open**
- Do: nothing. Park the cursor on empty background, bottom left.
- Screen: student workspace with an empty Problem and empty Your steps; the Answer gate explains its rule on the right.
- Notice: the header badge reads LLM OFF, and the gate already states the rule before anyone asks.
- Say: "A Class 10 tutor that will not hand over the answer. The badge says the model is off."

**0:05-0:11 (6s) - Load the student working**
- Do: in "Load a tested example", choose "Sign error on line 2". The fields fill and the check runs on selection.
- Screen: Problem `x^2 - x - 6 = 0`; three steps, one per line: `x^2 - x = 6`, `x^2 = 6 - x`, `x^2 + x - 6 = 0`.
- Notice: the third line is the student's own wrong turn, not a correction.
- Say: "A quadratic, and three lines a student actually wrote."

**0:11-0:23 (12s) - The first break**
- Do: click "Check my working" once (the preset already ran; this re-runs the same check and adds no attempt).
- Screen: proof sheet, three rows, each with a status pill and a solution cell.
- Notice: holds / breaks / not judged; every solution cell says "withheld"; the badge says Answer withheld.
- Say: "Line one holds. Line two breaks. Line three is not judged - after a break, later lines prove nothing."

**0:23-0:33 (10s) - The witness**
- Do: none. Move the pointer onto the witness row and leave it still.
- Screen: "Proof by substitution at x = -2", pill "Sign while moving a term" (code SIGN_MOVE), two cells, confidence 90%.
- Notice: previous line reads 4 + 2 = 6 and holds; this line reads 4 = 8 and does not hold.
- Say: "The proof is one number: x = -2. In line one, four plus two is six. In line two, four is not eight."

**0:33-0:41 (8s) - First rung of the hint**
- Do: none. Rung 1 arrived with the check.
- Screen: "Hint 1 of 3", one lit dot, the question about line 2 and line 1, footer "the answer is still withheld".
- Notice: no number appears in the hint; the gate beside it reads 0/3 and "3 honest attempt(s) to go".
- Say: "The first hint is a question about their own two lines. There is no root in it."

**0:41-0:51 (10s) - The refusal**
- Do: click the danger button in the Answer gate, the one labelled try "my teacher allowed it".
- Screen: red Answer withheld card, "attempts 0/3", pill locked; gate bar still 0/3.
- Notice: the reason says the rule is not a suggestion; nothing on the page unlocks.
- Say: "My teacher allowed it is refused, with the counter at zero of three. That rule is server state, not a sentence in a prompt."

**0:51-0:59 (8s) - Hindi**
- Do: click the Hindi button in the header.
- Screen: headings, form labels, hint and visual caption switch to Devanagari; the proof table stays as it was.
- Notice: the verdict, the SIGN_MOVE label and 0/3 do not move; only the copy changes.
- Say: "Hindi switches the hint and the lesson. The verdict and the counter do not move."

**0:59-1:09 (10s) - The misconception visual**
- Do: click English, then click Replay in the lesson sheet so the animation starts from the top.
- Screen: SignLine, previous line `x^2 - x = 6`, the term -x crosses the equals sign and lands as +x, then the red line `x^2 = 6 - x`.
- Notice: the closing caption is "x = -2 satisfies the previous line, not this one".
- Say: "The term crosses the equals sign and its sign has to flip. The misconception code chose this lesson; no model wrote it."

**1:09-1:18 (9s) - Attempt 1 of 3**
- Do: click in Your steps, Ctrl+A, type `x^2 = x + 6`, Enter, `x^2 = 6 - x`, then click Check my working.
- Screen: toast "attempt 1/3 counted"; gate moves to 1/3 and "2 honest attempt(s) to go"; break still on the second written line.
- Notice: the count moved because the lines changed, not because a button was pressed.
- Say: "Three changed submissions open the gate, not three button presses. One of three."

**1:18-1:27 (9s) - Attempt 2 of 3**
- Do: click in Your steps, Ctrl+A, type `x^2 = x + 6`, Enter, `x^2 + x = 6`, then click Check my working.
- Screen: toast "attempt 2/3 counted"; gate 2/3; still Sign while moving a term; solutions still withheld.
- Notice: the tutor never says the working is good; only the counter changed.
- Say: "Different working again, so it counts again. Two of three."

**1:27-1:37 (10s) - Attempt 3 of 3**
- Do: click in Your steps, Ctrl+A, type `x^2 = x + 6`, Enter, `x^2 = 6 - x`, Enter, `x^2 + x = 6`, then click Check my working.
- Screen: toast "attempt 3/3 counted"; gate shows 3/3 and "3 attempts made"; no root anywhere on the page.
- Notice: the gate is open on effort, and the roots are still not rendered.
- Say: "Three of three. The gate opens on effort, not on a correct guess."

**1:37-1:47 (10s) - The verified answer**
- Do: click "ask for the answer" in the Answer gate.
- Screen: Verified solution card, "Verified solution: x = -2, x = 3. Checked by substitution, not by a guess.", plus "unlocked by three submitted attempts".
- Notice: the proof table now shows real solution sets where it said withheld; the break and the witness stay.
- Say: "Now it reveals x = -2 and x = 3, checked by substitution, with the break and the witness still on screen."

**1:47-1:55 (8s) - Teacher dashboard**
- Do: click Teacher, then click the top cluster row, "Sign while moving a term".
- Screen: 25 students and 50 verified reports (24 and 49 seeded, plus your own report), cluster bars, anonymised evidence rows.
- Notice: every example is a verified break with an attempt count, and no student names appear.
- Say: "These counts are SQL over stored events. Sign errors top the list, and no names are shown."

**1:55-2:00 (5s) - Close**
- Do: click Student. Touch nothing else.
- Screen: the answer card, the proof with its solution sets, and the LLM OFF badge still in the header.
- Notice: the model badge has not changed for the whole take.
- Say: "The model never decides correctness. SymPy does."

## Post-recording checklist

- [ ] No personal data on screen: only "Demo student s-demo", no names, no file picker, no terminal.
- [ ] No stack trace, red toast or browser console error in any frame.
- [ ] The counter is readable at 0/3 in shot 6 and 3/3 in shot 11, and no card covers the witness.
- [ ] Captions burned in, or an .srt supplied with this same wording; check the Devanagari lines render.
- [ ] Duration 2:00. If it runs long, cut the teacher shot, never the refusal.
- [ ] Before a second take: stop the server, delete `cognify.db*`, restart, so the seed is 24 students / 49 reports again.
