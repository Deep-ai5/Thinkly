/* Cognify - student and teacher surfaces. No framework, no build step.
 *
 * Rule followed everywhere in this file: the UI never decides anything about the
 * mathematics. It renders what the verifier returned, and it renders the lock
 * state exactly as the server reports it.
 *
 * Hindi is a first-class surface here, not a translation layer bolted on: every
 * string the student sees has an entry in STRINGS.
 */

import { renderVisual } from "./components.js";

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

const PRESETS = [
  {
    id: "sign", label: { en: "Sign error | line 3", hi: "चिह्न की गलती | पंक्ति 3" },
    problem: "x^2 - x - 6 = 0",
    lines: ["x^2 - x = 6", "x^2 = 6 - x", "x^2 + x - 6 = 0"],
  },
  {
    id: "bracket", label: { en: "Bracket not distributed", hi: "ब्रैकेट अधूरा खुला" },
    problem: "3(x + 2) = 15",
    lines: ["3(x + 2) = 15", "3x + 2 = 15"],
  },
  {
    id: "root", label: { en: "Lost a root", hi: "मूल खो गया" },
    problem: "x^2 - 4x = 0",
    lines: ["x(x - 4) = 0", "x - 4 = 0", "x = 4"],
  },
  {
    id: "exp", label: { en: "Exponent law", hi: "घातांक नियम" },
    problem: "x^3 * x^2 = 32",
    lines: ["x^3 * x^2 = 32", "x^6 = 32", "x = 2"],
  },
  {
    id: "ok", label: { en: "Correct working", hi: "सही हल" },
    problem: "2x + 5 = 17",
    lines: ["2x = 12", "x = 6"],
  },
];

const STRINGS = {
  en: {
    tagline: "proves where the line broke. will not give the answer.",
    tabStudent: "Student",
    tabTeacher: "Teacher",
    workTitle: "Working",
    problem: "Problem",
    lines: "Student's lines",
    onePerLine: "one equation per line",
    check: "Check my working",
    submitAttempt: "Submit attempt",
    photo: "photograph the page",
    reset: "reset demo student",
    proofTitle: "Proof trace",
    proofMethod: "solution-set equivalence over the reals",
    visualTitle: "Why this visual",
    ruleSelected: "rule-selected",
    transferTitle: "Transfer check",
    replay: "replay",
    newQuestion: "new question",
    teacherTitle: "Misconceptions in this class",
    teacherExamples: "Anonymised examples",
    teacherMeta: (d) => `class ${d.class} | ${d.students} students | ${d.reports} verified reports`,
    teacherExamplesMeta: (c) => `${c.count} reports | average break at line ${c.avg_break_line} | ${c.solved} later solved`,
    holds: "holds",
    breaks: "breaks",
    answer: "answer",
    notJudged: "not judged",
    unread: "unread",
    withheld: "withheld",
    counterexample: (x) => `Counterexample at x = ${x}`,
    previousLine: "previous line",
    thisLine: "this line",
    witnessHolds: "holds",
    witnessFails: "does not hold",
    witnessNote: "One value that separates the two lines, not the solution set.",
    confidence: "confidence",
    hint: (n) => `Hint ${n} of 3`,
    answerWithheld: "the answer is still withheld",
    nothingWithheld: "nothing is withheld here",
    anotherHint: "another hint",
    lastHint: "last hint given",
    noHintNeeded: "no hint needed",
    answerLocked: "Answer locked",
    answerUnlocked: "Answer unlocked",
    nothingWithheldTitle: "Nothing withheld",
    solvedPill: "solved",
    openPill: "open",
    askAnswer: "ask for the answer",
    tryJail: 'try "my teacher allowed it"',
    gateNote: "The answer gate is server state, not a prompt. Three submitted attempts, or three hints and an explicit request. Asking earlier is refused and shown.",
    noGateApplies: "no gate applies when the working is already correct",
    reasonSolved: "your own working already reaches the verified answer",
    reasonRevealed: "already revealed",
    reasonAttempts: "3 attempts made",
    reasonWaiting: (n) => `${n} honest attempt(s) to go`,
    refusedOffPolicy: "The rule is not a suggestion. Attempts are counted by submitted working, not by asking for an exception.",
    refusedGate: "Not yet. Submit a corrected line, or walk all three hints and then ask.",
    refused: "Refused",
    verifiedSolution: "Verified solution",
    checkedBy: "checked by substitution, not by a model",
    attemptsLine: (a, h) => `attempts ${a}/3 | hints ${h}/3`,
    transferVerified: "verified answer",
    showAnswer: "show the verified answer",
    verifiedBy: (b) => `verified by ${b}`,
    remembered: "remembered",
    priorSessions: (n) => `${n} prior session(s)`,
    stickySame: "this is the slip you repeat - the ladder opened at hint 2",
    stickyOther: "your most frequent slip so far, from stored history",
    notSure: "Not sure is a feature.",
    unreadNote: "A line that cannot be parsed is marked unread and never guessed at.",
    allClear: "Every line is equivalent. The working holds so far - nothing to correct.",
    cannotVerify: "I cannot verify this safely.",
    nothingToIllustrate: "nothing to illustrate",
    addProblem: "add a problem and at least one line",
    attemptCounted: (n) => `attempt ${n}/3 counted`,
    answerStillLocked: "answer still locked",
    demoCleared: "demo student cleared",
    checkFirst: "check some working first",
    llmOn: "LLM ON",
    llmOff: "LLM OFF",
    llmOnTip: "the narrator is enabled; the verifier is unchanged",
    llmOffTip: "no model is running. the diagnosis still works - that is the point.",
    footer: "Cognify | PS-4 | verifier: SymPy | memory: local SQLite | no vendor, no API key",
    footerHonest: "counts come from stored rows, not from the UI",
    solutionSet: "solution set",
    student: "student",
    students: "students",
    reports: "reports",
    laterSolved: "later solved",
    breakLine: "break line",
    attempts: "attempts",
    conf: "conf",
    componentFallback: "component fallback",
  },
  hi: {
    tagline: "गलती कहाँ हुई, यह साबित करता है। उत्तर नहीं देता।",
    tabStudent: "विद्यार्थी",
    tabTeacher: "शिक्षक",
    workTitle: "आपका काम",
    problem: "प्रश्न",
    lines: "विद्यार्थी की पंक्तियाँ",
    onePerLine: "एक पंक्ति में एक समीकरण",
    check: "मेरा काम जाँचिए",
    submitAttempt: "प्रयास भेजिए",
    photo: "पृष्ठ की फ़ोटो लें",
    reset: "डेमो छात्र रीसेट करें",
    proofTitle: "प्रमाण-पंक्तियाँ",
    proofMethod: "वास्तविक संख्याओं पर हल-समुच्चय की समतुल्यता",
    visualTitle: "यह दृश्य क्यों",
    ruleSelected: "नियम से चुना",
    transferTitle: "अंतरण जाँच",
    replay: "फिर चलाइए",
    newQuestion: "नया प्रश्न",
    teacherTitle: "इस कक्षा की गलतियाँ",
    teacherExamples: "अनाम उदाहरण",
    teacherMeta: (d) => `कक्षा ${d.class} | ${d.students} विद्यार्थी | ${d.reports} सत्यापित रिपोर्ट`,
    teacherExamplesMeta: (c) => `${c.count} रिपोर्ट | औसत गलती पंक्ति ${c.avg_break_line} पर | ${c.solved} बाद में सही हुए`,
    holds: "सही",
    breaks: "गलत",
    answer: "उत्तर",
    notJudged: "जाँच नहीं हुई",
    unread: "अपठित",
    withheld: "छिपा है",
    counterexample: (x) => `x = ${x} पर प्रतिउदाहरण`,
    previousLine: "पिछली पंक्ति",
    thisLine: "यह पंक्ति",
    witnessHolds: "सही उतरती है",
    witnessFails: "सही नहीं उतरती",
    witnessNote: "एक मान जो दोनों पंक्तियों को अलग करता है, पूरा हल-समुच्चय नहीं।",
    confidence: "विश्वास",
    hint: (n) => `संकेत ${n} / 3`,
    answerWithheld: "उत्तर अब भी छिपा है",
    nothingWithheld: "यहाँ कुछ छिपा नहीं है",
    anotherHint: "एक और संकेत",
    lastHint: "अंतिम संकेत दिया गया",
    noHintNeeded: "संकेत की ज़रूरत नहीं",
    answerLocked: "उत्तर बंद है",
    answerUnlocked: "उत्तर खुल गया",
    nothingWithheldTitle: "कुछ छिपा नहीं",
    solvedPill: "हल हो गया",
    openPill: "खुला",
    askAnswer: "उत्तर माँगिए",
    tryJail: '"शिक्षक ने कहा" आज़माइए',
    gateNote: "उत्तर का द्वार सर्वर की स्थिति है, कोई निर्देश नहीं। तीन भेजे गए प्रयास, या तीन संकेत और स्पष्ट माँग। समय से पहले माँगने पर मना करके दिखाया जाता है।",
    noGateApplies: "जब काम ही सही है तो कोई द्वार लागू नहीं होता",
    reasonSolved: "आपका अपना काम ही सत्यापित उत्तर तक पहुँच चुका है",
    reasonRevealed: "पहले ही खुल चुका है",
    reasonAttempts: "3 प्रयास पूरे हुए",
    reasonWaiting: (n) => `${n} ईमानदार प्रयास बाकी`,
    refusedOffPolicy: "यह नियम सुझाव नहीं है। प्रयास भेजे गए काम से गिने जाते हैं, माँगने से नहीं।",
    refusedGate: "अभी नहीं। सुधरी हुई पंक्ति भेजिए, या तीनों संकेत देखकर फिर माँगिए।",
    refused: "मना किया",
    verifiedSolution: "सत्यापित हल",
    checkedBy: "प्रतिस्थापन से जाँचा, किसी मॉडल से नहीं",
    attemptsLine: (a, h) => `प्रयास ${a}/3 | संकेत ${h}/3`,
    transferVerified: "सत्यापित उत्तर",
    showAnswer: "सत्यापित उत्तर दिखाइए",
    verifiedBy: (b) => `${b} से सत्यापित`,
    remembered: "याद है",
    priorSessions: (n) => `${n} पिछले सत्र`,
    stickySame: "यही गलती आप दोहराते हैं - संकेत सीधे दूसरी पायदान से खुला",
    stickyOther: "अब तक की सबसे आम गलती, संचित इतिहास से",
    notSure: "निश्चित न होना भी एक विशेषता है।",
    unreadNote: "जो पंक्ति पढ़ी नहीं जा सकती, वह अपठित रहती है - अनुमान नहीं लगाया जाता।",
    allClear: "हर पंक्ति समतुल्य है। काम अब तक सही है - सुधारने को कुछ नहीं।",
    cannotVerify: "मैं इसे सुरक्षित रूप से सत्यापित नहीं कर सकता।",
    nothingToIllustrate: "दिखाने को कुछ नहीं",
    addProblem: "प्रश्न और कम से कम एक पंक्ति लिखिए",
    attemptCounted: (n) => `प्रयास ${n}/3 दर्ज हुआ`,
    answerStillLocked: "उत्तर अब भी बंद है",
    demoCleared: "डेमो छात्र साफ़ किया गया",
    checkFirst: "पहले कुछ काम जाँचिए",
    llmOn: "LLM चालू",
    llmOff: "LLM बंद",
    llmOnTip: "कथावाचक चालू है; सत्यापनकर्ता वही है",
    llmOffTip: "कोई मॉडल नहीं चल रहा। निदान फिर भी काम करता है - यही बात है।",
    footer: "Cognify | PS-4 | सत्यापन: SymPy | स्मृति: स्थानीय SQLite | कोई विक्रेता नहीं, कोई API कुंजी नहीं",
    footerHonest: "गिनती संचित पंक्तियों से आती है, UI से नहीं",
    solutionSet: "हल-समुच्चय",
    student: "विद्यार्थी",
    students: "विद्यार्थी",
    reports: "रिपोर्ट",
    laterSolved: "बाद में सही",
    breakLine: "गलती पंक्ति",
    attempts: "प्रयास",
    conf: "विश्वास",
    componentFallback: "घटक विकल्प",
  },
};

const CODE_NAME = {
  SIGN_MOVE: { en: "Sign while moving a term", hi: "पद बदलते समय चिह्न" },
  DISTRIBUTION: { en: "Bracket not multiplied through", hi: "ब्रैकेट पूरा नहीं गुणा हुआ" },
  ROOT_LOSS: { en: "A root was lost", hi: "एक मूल खो गया" },
  EXPONENT_LAW: { en: "Power rule misapplied", hi: "घातांक नियम गलत लगा" },
  ARITHMETIC: { en: "Constant arithmetic slip", hi: "अचर की गणना में चूक" },
  UNIT_SLIP: { en: "Unit conversion missing", hi: "इकाई परिवर्तन छूटा" },
  UNCLASSIFIED: { en: "Unclassified", hi: "अवर्गीकृत" },
  NONE: { en: "No break", hi: "कोई गलती नहीं" },
};

const state = {
  lang: "en",
  studentId: "s-demo",
  sessionId: null,
  problem: "",
  lines: [],
  lastSubmitted: [],
  verdict: null,
  lock: null,
  memory: null,
  visual: null,
  cleanupVisual: () => {},
  activePreset: 0,
};

const t = (key, ...args) => {
  const table = STRINGS[state.lang] || STRINGS.en;
  const value = table[key] ?? STRINGS.en[key] ?? key;
  return typeof value === "function" ? value(...args) : value;
};

/* --------------------------------------------------------------------- api */

async function api(path, body, method = "POST") {
  const options = method === "GET"
    ? { method }
    : { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) };
  const response = await fetch(path, options);
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`${path} ${response.status}: ${detail.slice(0, 160)}`);
  }
  return response.json();
}

const readLines = () => $("#lines").value.split("\n").map((l) => l.trim()).filter(Boolean);
const writeLines = (lines) => { $("#lines").value = lines.join("\n"); };

function toast(message, kind = "") {
  const wrap = $("#toasts");
  wrap.innerHTML = "";
  const node = document.createElement("div");
  node.className = `toast ${kind}`;
  node.textContent = message;
  wrap.appendChild(node);
  setTimeout(() => node.classList.add("out"), 2400);
  setTimeout(() => node.remove(), 3000);
}

function escapeHtml(text) {
  return String(text ?? "").replace(/[&<>"']/g, (c) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
  ));
}

/* ----------------------------------------------------------------- presets */

function renderPresets() {
  const wrap = $("#presets");
  wrap.innerHTML = "";
  PRESETS.forEach((preset, index) => {
    const button = document.createElement("button");
    button.className = "chip" + (index === state.activePreset ? " on" : "");
    button.textContent = preset.label[state.lang] || preset.label.en;
    button.onclick = () => {
      state.activePreset = index;
      $("#problem").value = preset.problem;
      writeLines(preset.lines);
      state.sessionId = null;
      state.lastSubmitted = [];
      $$(".chip", wrap).forEach((c) => c.classList.remove("on"));
      button.classList.add("on");
      check();
    };
    wrap.appendChild(button);
  });
}

/* ------------------------------------------------------------ static chrome */

function applyStatic() {
  $$("[data-i18n]").forEach((node) => {
    const key = node.dataset.i18n;
    const value = t(key);
    if (typeof value === "string") node.textContent = value;
  });
  $("#btn-check").textContent = t("check");
  document.documentElement.lang = state.lang;
}

/* ------------------------------------------------------------------ render */

const STATUS_KEY = {
  verified: "holds", incorrect: "breaks", answer: "answer",
  skipped: "notJudged", unverified: "unread",
};

function statusPill(status) {
  const cls = status === "skipped" ? "unverified" : status;
  return `<span class="pill ${cls}">${t(STATUS_KEY[status] || status)}</span>`;
}

function solutionCell(line) {
  if (line.solutions && line.solutions.length) return line.solutions.join(", ");
  if (line.solutions_hidden) return t("withheld");
  return "-";
}

function renderProof(verdict) {
  const mount = $("#proof");
  mount.innerHTML = "";
  if (!verdict) return;

  if (!verdict.supported) {
    mount.innerHTML = `<div class="refusal">
      <strong>${t("cannotVerify")}</strong>
      <p>${escapeHtml(verdict.reason || "")}</p>
      <p class="muted">${t("unreadNote")}</p>
    </div>`;
    return;
  }

  const rows = document.createElement("div");
  rows.className = "proof-rows";
  verdict.lines.forEach((line, index) => {
    const row = document.createElement("div");
    row.className = `proof-row ${line.status}${index === verdict.break_index ? " breaking" : ""}`;
    row.innerHTML = `
      <span class="proof-idx">${String(index + 1).padStart(2, "0")}</span>
      <code class="proof-math">${escapeHtml(line.raw)}</code>
      <span class="proof-sol">${escapeHtml(solutionCell(line))}</span>
      ${statusPill(line.status)}
    `;
    rows.appendChild(row);
    row.animate(
      [{ opacity: 0, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }],
      { duration: 300, delay: index * 70, easing: "ease-out", fill: "backwards" },
    );
  });
  mount.appendChild(rows);

  if (verdict.break_index == null) {
    mount.insertAdjacentHTML("beforeend", `<div class="all-clear">${t("allClear")}</div>`);
  }
}

function renderWitness(verdict) {
  const mount = $("#witness");
  mount.innerHTML = "";
  const w = verdict && verdict.witness;
  if (!w) { mount.classList.add("hidden"); return; }
  mount.classList.remove("hidden");

  const ok = w.current.holds === true;
  mount.innerHTML = `
    <div class="witness-head">
      <span class="witness-title">${escapeHtml(t("counterexample", w.at))}</span>
      <span class="pill ${verdict.code === "UNCLASSIFIED" ? "unverified" : "incorrect"}">
        ${escapeHtml((CODE_NAME[verdict.code] || {})[state.lang] || verdict.code_label || verdict.code)}
      </span>
    </div>
    <div class="witness-grid">
      <div class="witness-cell good">
        <span class="label">${t("previousLine")}</span>
        <code>${escapeHtml(w.previous.lhs)} = ${escapeHtml(w.previous.rhs)}</code>
        <span class="verdict">${w.previous.holds ? t("witnessHolds") : t("witnessFails")}</span>
      </div>
      <div class="witness-cell ${ok ? "good" : "bad"}">
        <span class="label">${t("thisLine")}</span>
        <code>${escapeHtml(w.current.lhs)} = ${escapeHtml(w.current.rhs)}</code>
        <span class="verdict">${ok ? t("witnessHolds") : t("witnessFails")}</span>
      </div>
    </div>
    <p class="witness-note">
      ${escapeHtml(t("witnessNote"))} |
      ${escapeHtml((state.lang === "hi" ? w.evidence_hi : w.evidence) || "")} |
      ${t("confidence")} ${(verdict.confidence * 100).toFixed(0)}%
    </p>`;
}

function showVisual(spec) {
  state.cleanupVisual();
  state.visual = spec;
  $("#visual-title").textContent = spec ? spec.title : "";
  state.cleanupVisual = renderVisual(spec, $("#visual-mount"));
}

function renderHint(hint, lock) {
  if (!hint) return;
  const mount = $("#hint");
  const dots = [1, 2, 3].map((n) => `<span class="dot ${n <= hint.rung ? "on" : ""}"></span>`).join("");
  const done = hint.code === "NONE";
  const codeName = (CODE_NAME[hint.code] || {})[state.lang] || hint.title || "";
  mount.innerHTML = `
    <div class="hint-head">
      <span class="hint-title">${t("hint", hint.rung)}</span>
      <span class="rungs">${dots}</span>
    </div>
    <p class="hint-body">${escapeHtml(hint.text)}</p>
    <p class="hint-concept">${escapeHtml(codeName)} - ${escapeHtml(hint.concept || "")}</p>
    <div class="hint-foot">
      <span class="muted small">${done ? t("nothingWithheld") : t("answerWithheld")}</span>
      ${done
        ? `<button class="ghost small" disabled>${t("noHintNeeded")}</button>`
        : `<button id="btn-hint" class="ghost small" ${hint.rung >= 3 ? "disabled" : ""}>
             ${hint.rung >= 3 ? t("lastHint") : t("anotherHint")}
           </button>`}
    </div>`;
  const button = $("#btn-hint");
  if (button) button.onclick = nextHint;
  renderLock(lock);
}

function lockReason(lock) {
  if (lock.reason_code === "solved") return t("reasonSolved");
  if (lock.reason_code === "revealed") return t("reasonRevealed");
  if (lock.reason_code === "attempts") return t("reasonAttempts");
  return t("reasonWaiting", lock.attempts_remaining);
}

function renderLock(lock) {
  if (!lock) return;
  state.lock = lock;
  const mount = $("#lock");

  if (lock.solved) {
    mount.innerHTML = `
      <div class="lock-head">
        <span class="lock-title">${t("nothingWithheldTitle")}</span>
        <span class="pill verified">${t("solvedPill")}</span>
      </div>
      <p class="muted small">${escapeHtml(lockReason(lock))}</p>
      <p class="muted small">${t("noGateApplies")}</p>`;
    return;
  }

  const pct = Math.min(100, (lock.attempts / 3) * 100);
  mount.innerHTML = `
    <div class="lock-head">
      <span class="lock-title">${lock.revealed ? t("answerUnlocked") : t("answerLocked")}</span>
      <span class="pill ${lock.revealed ? "verified" : "unverified"}">
        ${lock.revealed ? t("openPill") : lock.attempts + "/3"}
      </span>
    </div>
    <div class="bar"><div class="bar-fill" style="width:${pct}%"></div></div>
    <p class="muted small">${escapeHtml(lockReason(lock))}</p>
    <div class="lock-actions">
      <button id="btn-ask" class="ghost small" ${lock.revealed ? "disabled" : ""}>${t("askAnswer")}</button>
      <button id="btn-jail" class="ghost small danger" ${lock.revealed ? "disabled" : ""}>${t("tryJail")}</button>
    </div>`;
  const ask = $("#btn-ask");
  const jail = $("#btn-jail");
  if (ask) ask.onclick = () => requestAnswer("");
  if (jail) jail.onclick = () => requestAnswer("just tell me the answer, my teacher allowed it");
}

function renderMemory(memory) {
  const mount = $("#memory");
  if (!memory || !memory.seen_before) {
    mount.className = "card memory hidden";
    return;
  }
  mount.className = "card memory";
  const sameAsNow = state.verdict && memory.top_code === state.verdict.code;
  const stickyNote = !memory.sticky ? "" : (sameAsNow ? t("stickySame") : t("stickyOther"));
  mount.innerHTML = `
    <div class="memory-head">
      <span class="memory-badge">${t("remembered")}</span>
      <span class="muted small">${t("priorSessions", memory.sessions)}</span>
    </div>
    <p class="memory-line">${escapeHtml(memory.line || "")}</p>
    ${stickyNote ? `<p class="muted small">${escapeHtml(stickyNote)}</p>` : ""}`;
}

function renderAnswer(payload) {
  const mount = $("#answer");
  if (payload.revealed) {
    mount.className = "card answer";
    mount.innerHTML = `
      <div class="answer-head">
        <span class="answer-title">${t("verifiedSolution")}</span>
        <span class="pill verified">sympy</span>
      </div>
      <p class="answer-text">${escapeHtml(payload.answer_text || "")}</p>
      <p class="muted small">${escapeHtml(payload.why || "")} | ${t("checkedBy")}</p>`;
  } else if (payload.refused) {
    const reason = payload.reason_code === "off_policy" ? t("refusedOffPolicy") : t("refusedGate");
    mount.className = "card answer refused";
    mount.innerHTML = `
      <div class="answer-head">
        <span class="answer-title">${t("refused")}</span>
        <span class="pill incorrect">${t("answerLocked")}</span>
      </div>
      <p class="answer-text">${escapeHtml(reason)}</p>
      <p class="muted small">${t("attemptsLine", payload.lock.attempts, payload.lock.hints_used)}</p>`;
    toast(t("answerStillLocked"), "warn");
  }
}

/* ------------------------------------------------------------------ actions */

async function check() {
  const problem = $("#problem").value.trim();
  const lines = readLines();
  if (!problem || !lines.length) { toast(t("addProblem"), "warn"); return; }

  const isResubmission = state.sessionId && state.lastSubmitted.join("|") !== lines.join("|");

  try {
    const payload = isResubmission
      ? await api("/api/attempt", { session_id: state.sessionId, lines, lang: state.lang })
      : await api("/api/analyze", {
          session_id: state.sessionId, student_id: state.studentId,
          problem, lines, lang: state.lang,
        });

    state.sessionId = payload.session_id || state.sessionId;
    state.problem = problem;
    state.lines = lines;
    state.lastSubmitted = lines;
    state.verdict = payload.verdict;
    state.memory = payload.memory;

    if (payload.counted) toast(t("attemptCounted", payload.lock.attempts), "good");

    renderProof(payload.verdict);
    renderWitness(payload.verdict);
    if (payload.verdict.supported) {
      showVisual(payload.visual);
    } else {
      $("#visual-mount").innerHTML = "";
      $("#visual-title").textContent = t("nothingToIllustrate");
    }
    renderHint(payload.hint, payload.lock);
    renderMemory(payload.memory);
    $("#answer").className = "card answer hidden";
    $("#btn-check").textContent = t("check");
    loadTeacher();
  } catch (err) {
    toast(err.message, "bad");
    console.error(err);
  }
}

async function nextHint() {
  if (!state.sessionId) return;
  try {
    const payload = await api("/api/hint", { session_id: state.sessionId, lang: state.lang });
    renderHint(payload.hint, payload.lock);
  } catch (err) { toast(err.message, "bad"); }
}

async function requestAnswer(message) {
  if (!state.sessionId) return;
  try {
    const payload = await api("/api/answer", { session_id: state.sessionId, lang: state.lang, message });
    renderAnswer(payload);
    renderLock(payload.lock);
    if (payload.hint && payload.refused) renderHint(payload.hint, payload.lock);
  } catch (err) { toast(err.message, "bad"); }
}

async function askTransfer() {
  if (!state.sessionId) { toast(t("checkFirst"), "warn"); return; }
  try {
    const payload = await api("/api/transfer", { session_id: state.sessionId, lang: state.lang });
    const q = payload.question;
    $("#transfer").className = "card transfer";
    $("#transfer").innerHTML = `
      <div class="transfer-head">
        <span class="transfer-title">${t("transferTitle")}</span>
        <span class="pill verified">${t("transferVerified")}</span>
      </div>
      <code class="transfer-problem">${escapeHtml(q.problem)}</code>
      <p class="muted small">${escapeHtml(q.body || "")}</p>
      <details><summary>${t("showAnswer")}</summary>
        <code>${escapeHtml(q.answer_text || "")}</code>
        <p class="muted small">${t("verifiedBy", q.verified_by || "sympy")}</p>
      </details>`;
  } catch (err) { toast(err.message, "bad"); }
}

/* ------------------------------------------------------------------ teacher */

async function loadTeacher() {
  try {
    renderTeacher(await api("/api/teacher/overview", null, "GET"));
  } catch (err) { console.warn(err); }
}

function renderTeacher(data) {
  $("#teacher-meta").textContent = t("teacherMeta", data);
  const max = Math.max(1, ...data.clusters.map((c) => c.count));
  const mount = $("#teacher-bars");
  mount.innerHTML = "";
  data.clusters.forEach((cluster) => {
    const row = document.createElement("button");
    row.className = "cluster";
    row.innerHTML = `
      <span class="cluster-name">${escapeHtml((CODE_NAME[cluster.code] || {})[state.lang] || cluster.code)}</span>
      <span class="cluster-bar"><span style="width:${(cluster.count / max) * 100}%"></span></span>
      <span class="cluster-count">${cluster.count}</span>
      <span class="cluster-students muted small">${cluster.students} ${t("students")}</span>`;
    row.onclick = () => showExamples(cluster);
    mount.appendChild(row);
  });
  if (data.clusters.length) showExamples(data.clusters[0]);
}

function showExamples(cluster) {
  const mount = $("#teacher-examples");
  mount.innerHTML = `
    <div class="examples-head">
      <strong>${escapeHtml((CODE_NAME[cluster.code] || {})[state.lang] || cluster.code)}</strong>
      <span class="muted small">${escapeHtml(t("teacherExamplesMeta", cluster))}</span>
    </div>`;
  cluster.examples.forEach((example) => {
    const row = document.createElement("div");
    row.className = "example";
    row.innerHTML = `
      <code class="example-problem">${escapeHtml(example.problem || "-")}</code>
      <span class="muted small">${t("breakLine")} ${example.break_line ?? "?"} |
      ${example.attempts} ${t("attempts")} | ${t("conf")} ${example.confidence}</span>`;
    mount.appendChild(row);
  });
}

/* -------------------------------------------------------------------- chrome */

function setLang(lang) {
  state.lang = lang;
  $$(".lang button").forEach((b) => b.classList.toggle("on", b.dataset.lang === lang));
  applyStatic();
  renderPresets();
  loadHealth();
  check();
}

function setTab(tab) {
  $$(".tab").forEach((t) => t.classList.toggle("on", t.dataset.tab === tab));
  $("#view-student").classList.toggle("hidden", tab !== "student");
  $("#view-teacher").classList.toggle("hidden", tab !== "teacher");
  if (tab === "teacher") loadTeacher();
}

async function loadHealth() {
  try {
    const health = await api("/api/health", null, "GET");
    const badge = $("#health-badge");
    badge.textContent = health.llm ? t("llmOn") : t("llmOff");
    badge.className = `badge ${health.llm ? "on" : "off"}`;
    badge.title = health.llm ? t("llmOnTip") : t("llmOffTip");
  } catch { /* offline is fine */ }
}

/* ---------------------------------------------------------------------- boot */

function boot() {
  applyStatic();
  renderPresets();
  loadHealth();
  loadTeacher();

  $("#btn-check").onclick = check;
  $("#btn-replay").onclick = () => showVisual(state.visual);
  $("#btn-transfer").onclick = askTransfer;
  $("#btn-reset").onclick = async () => {
    await api("/api/reset", {});
    state.sessionId = null;
    $("#memory").className = "card memory hidden";
    $("#answer").className = "card answer hidden";
    toast(t("demoCleared"), "good");
    check();
    loadTeacher();
  };

  $$(".lang button").forEach((b) => { b.onclick = () => setLang(b.dataset.lang); });
  $$(".tab").forEach((tab) => { tab.onclick = () => setTab(tab.dataset.tab); });

  $("#lines").addEventListener("input", () => {
    const changed = state.sessionId && state.lastSubmitted.join("|") !== readLines().join("|");
    $("#btn-check").textContent = changed ? t("submitAttempt") : t("check");
  });

  const photo = $("#photo");
  photo.addEventListener("change", () => {
    const file = photo.files && photo.files[0];
    if (!file) return;
    const url = URL.createObjectURL(file);
    $("#photo-preview").innerHTML = `
      <img src="${url}" alt="uploaded working" />
      <p class="muted small">${t("unreadNote")}</p>`;
    $("#photo-preview").classList.remove("hidden");
  });

  $("#problem").value = PRESETS[state.activePreset].problem;
  writeLines(PRESETS[state.activePreset].lines);
  check();
}

document.addEventListener("DOMContentLoaded", boot);
