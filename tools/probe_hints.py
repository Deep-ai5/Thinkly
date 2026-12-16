import re
import sys

import httpx

sys.stdout.reconfigure(encoding="utf-8")
c = httpx.Client(timeout=20)
B = "http://127.0.0.1:8000"


def post(path, **body):
    return c.post(B + path, json=body).json()


# The verifier labels this pair UNCLASSIFIED (no known pattern).
a = post("/api/analyze", student_id="p-unc2", problem="(x - 1)(x - 2) = 0",
         lines=["(x - 1)(x - 3) = 0"], lang="en")
sid = a["session_id"]
print("code", a["verdict"]["code"], "break", a["verdict"]["break_index"])
texts = [a["hint"]["text"]]
for _ in range(2):
    h = post("/api/hint", session_id=sid, lang="en")
    texts.append(h["hint"]["text"])
for i, t in enumerate(texts, 1):
    print(f"rung {i}: {t}")

leaks = [t for t in texts if re.search(r"(?:^|\s)x\s*=\s*-?\d", t)]
print("hint names a root:", bool(leaks))

# Hindi ladder for the flagship problem: no root value, Devanagari throughout.
b = post("/api/analyze", student_id="p-hi2", problem="(x - 1)(x - 2) = 0",
         lines=["(x - 1)(x - 3) = 0"], lang="hi")
sid = b["session_id"]
htexts = [b["hint"]["text"]]
for _ in range(2):
    htexts.append(post("/api/hint", session_id=sid, lang="hi")["hint"]["text"])
for i, t in enumerate(htexts, 1):
    print(f"hi rung {i}: {t}")
print("hindi has devanagari:", all(re.search(r"[\u0900-\u097F]", t) for t in htexts))
print("hindi hint names a root:", any(re.search(r"(?:^|\s)x\s*=\s*-?\d", t) for t in htexts))
