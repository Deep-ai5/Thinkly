import json
import urllib.request

B = "http://127.0.0.1:8000/api"


def post(path, body=None):
    req = urllib.request.Request(
        B + path,
        data=json.dumps(body or {}).encode(),
        headers={"Content-Type": "application/json"},
    )
    return json.loads(urllib.request.urlopen(req).read())


s = post("/session", {"student_id": "s-live-be", "problem": "2x + 6 = 10", "lang": "en"})
sid = s["session_id"]
a = post("/analyze", {
    "session_id": sid, "student_id": "s-live-be",
    "problem": "2x + 6 = 10", "lines": ["2x + 6 = 10", "2x + 6"], "lang": "en",
})
v = a["verdict"]
print("bare-expr live: break", v["break_index"], "all_correct", v["all_correct"],
      "statuses", [l["status"] for l in v["lines"]])

html = urllib.request.urlopen("http://127.0.0.1:8000/").read().decode()
print("tokens.css linked:", "tokens.css" in html)
print("learning-loop:", "learning-loop" in html)
js = urllib.request.urlopen("http://127.0.0.1:8000/app.js").read().decode()
print("preventDefault fix:", 'working-form").onsubmit' in js)
print("transfer/check wired:", "/api/transfer/check" in js)
