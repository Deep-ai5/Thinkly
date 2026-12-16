/* Cognify student/teacher surfaces. No framework, no build step.
 *
 * Contract with the server:
 *   The UI never decides correctness. It renders verdicts, lock state,
 *   visual specs and memory exactly as the API returns them.
 *   The answer is shown only when /api/answer returns revealed: true.
 *
 * Endpoints used:
 *   GET    /api/health
 *   POST   /api/session
 *   POST   /api/analyze
 *   POST   /api/attempt
 *   POST   /api/hint
 *   POST   /api/answer
 *   POST   /api/transfer
 *   POST   /api/transfer/check   (falls back to /api/analyze if absent)
 *   GET    /api/teacher/overview
 *   POST   /api/reset
 */

import { renderVisual } from "./components.js?v=4";
import { mathHtml } from "./math.js?v=4";

const API = ""; // callers below pass the full "/api/..." path
const STATE_LS = "cognify_ui";

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

const PRESETS = {
  sign: {
    label: "Sign error on line 2", labelHi: "पंक्ति 2 पर चिह्न की गलती",
    problem: "x^2 - x - 6 = 0", lines: ["x^2 - x = 6", "x^2 = 6 - x", "x^2 + x - 6 = 0"],
  },
  bracket: {
    label: "Incomplete distribution", labelHi: "ब्रैकेट में गुणा अधूरा",
    problem: "3(x + 2) = 15", lines: ["3(x + 2) = 15", "3x + 2 = 15"],
  },
  root: {
    label: "A root disappears", labelHi: "एक मूल गायब हो जाता है",
    problem: "x^2 - 4x = 0", lines: ["x(x - 4) = 0", "x - 4 = 0", "x = 4"],
  },
  exp: {
    label: "Wrong exponent rule", labelHi: "घातांक का गलत नियम",
    problem: "x^3 * x^2 = 32", lines: ["x^3 * x^2 = 32", "x^6 = 32", "x = 2"],
  },
  arithmetic: {
    label: "Arithmetic slip", labelHi: "अंकगणित में चूक",
    problem: "2x + 5 = 17", lines: ["2x = 17 - 5", "2x = 22", "x = 11"],
  },
  ok: {
    label: "Correct working", labelHi: "सही काम",
    problem: "2x + 5 = 17", lines: ["2x = 12", "x = 6"],
  },
};

const TITLES = {
  en: {
    workspaceTitle: "Where did your working break?",
    workspaceIntro: "Bring your working. I’ll prove the first break, then help you repair it yourself.",
    workingTitle: "Your working",
    workingSub: "Class 10 algebra",
    loadPreset: "Load a tested example",
    problemLabel: "Problem",
    stepsLabel: "Your steps",
    stepsSub: "one per line",
    stepsHelp: "Use ^ for powers and * for multiplication. Implicit multiplication also works.",
    photoLabel: "Have a handwritten page?",
    photoStrong: "Choose a photo",
    photoCaption: "Cognify does not invent a transcription. Compare your typed steps with the photo.",
    photoConfirm: "I confirm the problem and steps match this photo.",
    checkLabel: "Check my working",
    private: "Private by design",
    privateBody: "Your demo history stays in a local SQLite file under a pseudonymous ID. No Memori, no memory API.",
    proofTitle: "Proof, line by line",
    proofMethod: "SymPy checks real solution sets. The model never decides correctness.",
    proofLoading: "Checking each transformation…",
    lessonTitle: "See the rule, not the answer",
    lessonSub: "The proof selects this visual lesson.",
    transferTitle: "Make the learning travel",
    transferSub: "A fresh problem tests the same principle, without repeating the old answer.",
    newSession: "New session",
    resetDemo: "Reset demo",
    studentId: "Demo student",
    hintTitle: "Your next nudge",
    hintSource: "Verified guidance",
    lockTitle: "Answer gate",
    lockSource: "Server enforced",
    answerTitle: "Verified solution",
    refuseTitle: "Answer withheld",
    memoryTitle: "Remembered",
    teacherTitle: "Teach the pattern, not forty separate errors",
    teacherSub: "Every cluster below is aggregated from persisted misconception events. The seeded cohort is synthetic; your live attempts are added to the same store.",
    refreshTeacher: "Refresh class data",
    radarTitle: "Class 10-B misconception radar",
    radarSub: "Select a row to inspect anonymised, verified examples.",
    teacherLoading: "Reading stored events…",
    examplesTitle: "Evidence behind the count",
    examplesSub: "No student names or uploaded images are exposed here.",
    emptyTransfer: "Finish a diagnosis, then prove the idea on a new question.",
    emptyExamples: "Choose a misconception cluster to see its evidence.",
    loopDiagnose: "Diagnose",
    loopDiagnoseSub: "Find the first break",
    loopUnderstand: "Understand",
    loopUnderstandSub: "See the rule move",
    loopRetry: "Retry",
    loopRetrySub: "Repair your own line",
    loopTransfer: "Transfer",
    loopTransferSub: "Use it somewhere new",
    studentTab: "Student",
    teacherTab: "Teacher",
    brandTagline: "Find the first broken step",
    skipLink: "Skip to workspace",
    transferAsk: "New transfer question",
    pauseLesson: "Pause",
    resumeLesson: "Resume",
    replayLesson: "Replay",
    visualEmpty: "Your adaptive lesson will appear after the first check.",
    hintPlaceholder: "Check your working to receive a hint tied to the exact broken step.",
    lockPlaceholder: "Three changed submissions, or three hints followed by an explicit request.",
    policySummary: "Why won’t it just tell me?",
    policyBody: "Because copying a root is not evidence of understanding. The server counts meaningful changes to your working, not button taps or prompt wording.",
    footerClaim: "Cognify for Buildathon PS-4",
    footerProvenance: "Math by SymPy. Memory by Cognify. Explanations in English and Hindi.",
    footerVerify: "What is actually verified?",
    dialogTitle: "Proof before personality",
    dialogClose: "Close",
    dialogLead: "Cognify separates four responsibilities so none can impersonate the other.",
    engineMath: "Math engine",
    engineMathDef: "Parses a restricted algebra domain and compares real solution sets with SymPy.",
    enginePolicy: "Tutor policy",
    enginePolicyDef: "Owns attempts, hint rungs and the only answer-reveal decision on the server.",
    engineMemory: "Learning memory",
    engineMemoryDef: "Stores verified misconception events, transfer outcomes and student preferences in SQLite.",
    engineVisual: "Visual renderer",
    engineVisualDef: "Maps misconception codes to allow-listed interactive components. No generated JavaScript runs.",
    dialogLimitLabel: "Honest limit:",
    dialogLimitBody: "photo intake provides a preview and mandatory human transcription confirmation. This build does not claim handwriting OCR.",
  },
  hi: {
    workspaceTitle: "आपका काम कहाँ टूटा?",
    workspaceIntro: "अपना काम दिखाइए। मैं पहली गड़बड़ी साबित करूंगा, फिर आप उसे खुद ठीक कर सकें।",
    workingTitle: "आपका काम",
    workingSub: "कक्षा 10 बीजगणित",
    loadPreset: "एक परखा हुआ उदाहरण लोड करें",
    problemLabel: "प्रश्न",
    stepsLabel: "आपके चरण",
    stepsSub: "प्रति पंक्ति एक",
    stepsHelp: "घात के लिए ^ और गुणन के लिए * का उपयोग करें। बिना चिह्न वाला गुणा (जैसे 2x) भी चलता है।",
    photoLabel: "लिखा हुआ पन्ना है?",
    photoStrong: "फोटो चुनें",
    photoCaption: "Cognify अपनी लिपि नहीं गढ़ता। टाइप किए गए चरणों की फोटो से तुलना करें।",
    photoConfirm: "मैं पुष्टि करता/करती हूं कि प्रश्न और चरण फोटो से मेल खाते हैं।",
    checkLabel: "मेरा काम जांचें",
    private: "निजता पहले",
    privateBody: "आपका डेमो इतिहास छद्म नाम वाली आईडी के तहत स्थानीय SQLite फ़ाइल में रहता है। कोई Memori, कोई मेमोरी एपीआई नहीं।",
    proofTitle: "प्रमाण, पंक्ति दर पंक्ति",
    proofMethod: "SymPy वास्तविक हल-समुच्चय जांचता है। मॉडल सहीता तय नहीं करता।",
    proofLoading: "हर रूपांतरण जांचा जा रहा है…",
    lessonTitle: "नियम देखें, उत्तर नहीं",
    lessonSub: "प्रमाण यह दृश्य पाठ चुनता है।",
    transferTitle: "सीखने को दूसरी जगह ले जाएं",
    transferSub: "एक नया प्रश्न उसी सिद्धांत की जांच करता है, पुराना उत्तर दोहराए बिना।",
    newSession: "नया सत्र",
    resetDemo: "डेमो रीसेट करें",
    studentId: "डेमो छात्र",
    hintTitle: "आपका अगला संकेत",
    hintSource: "सत्यापित मार्गदर्शन",
    lockTitle: "उत्तर द्वार",
    lockSource: "सर्वर लागू",
    answerTitle: "सत्यापित समाधान",
    refuseTitle: "उत्तर रोका गया",
    memoryTitle: "याद रखी गई बात",
    teacherTitle: "पैटर्न सिखाएं, चालीस अलग-अलग गलतियां नहीं",
    teacherSub: "नीचे हर समूह सुरक्षित गलत-धारणा घटनाओं से जोड़ा गया है। बीजित समूह सिंथेटिक है; आपके लाइव प्रयास उसी स्टोर में जुड़ते हैं।",
    refreshTeacher: "कक्षा डेटा ताज़ा करें",
    radarTitle: "कक्षा 10-B गलत-धारणा रडार",
    radarSub: "अनामीकृत सत्यापित उदाहरण देखने के लिए पंक्ति चुनें।",
    teacherLoading: "संचित घटनाएँ पढ़ी जा रही हैं…",
    examplesTitle: "गिनती के पीछे सबूत",
    examplesSub: "कोई छात्र नाम या अपलोड की गई तस्वीर यहां नहीं दिखाई जाती।",
    emptyTransfer: "पहले निदान पूरा करें, फिर नए प्रश्न पर विचार आज़माएं।",
    emptyExamples: "एक गलत-धारणा समूह चुनकर उसके सबूत देखें।",
    loopDiagnose: "निदान",
    loopDiagnoseSub: "पहली गड़बड़ी ढूंढें",
    loopUnderstand: "समझें",
    loopUnderstandSub: "नियम चलते देखें",
    loopRetry: "पुनः प्रयास",
    loopRetrySub: "अपनी पंक्ति खुद सुधारें",
    loopTransfer: "स्थानांतरण",
    loopTransferSub: "इसे कहीं और इस्तेमाल करें",
    studentTab: "छात्र",
    teacherTab: "शिक्षक",
    brandTagline: "पहला टूटा चरण खोजें",
    skipLink: "सीधे कार्यक्षेत्र पर जाएं",
    transferAsk: "नया स्थानांतरण प्रश्न",
    pauseLesson: "रोकें",
    resumeLesson: "जारी रखें",
    replayLesson: "फिर दिखाएं",
    visualEmpty: "पहली जांच के बाद आपका अनुकूल पाठ यहाँ दिखेगा।",
    hintPlaceholder: "संकेत पाने के लिए पहले अपना काम जांचें - संकेत ठीक उसी टूटे चरण से जुड़ा होगा।",
    lockPlaceholder: "तीन बदले हुए प्रयास, या तीनों संकेत देखकर साफ़ मांग।",
    policySummary: "यह सीधे उत्तर क्यों नहीं बताता?",
    policyBody: "क्योंकि उत्तर की नकल समझ का सबूत नहीं है। सर्वर आपके काम में हुए असली बदलाव गिनता है, बटन दबाना या शब्दों का जाल नहीं।",
    footerClaim: "Buildathon PS-4 के लिए Cognify",
    footerProvenance: "गणित SymPy से। याददाश्त Cognify से। समझाइश अंग्रेज़ी और हिन्दी में।",
    footerVerify: "आखिर क्या सत्यापित है?",
    dialogTitle: "व्यक्तित्व से पहले प्रमाण",
    dialogClose: "बंद करें",
    dialogLead: "Cognify चार ज़िम्मेदारियाँ अलग रखता है, ताकि कोई दूसरे का रूप न धर सके।",
    engineMath: "गणित इंजन",
    engineMathDef: "सीमित बीजगणित क्षेत्र पढ़ता है और SymPy से असली हल-समुच्चय की तुलना करता है।",
    enginePolicy: "ट्यूटर नीति",
    enginePolicyDef: "प्रयास, संकेत-स्तर और उत्तर दिखाने का एकमात्र फ़ैसला सर्वर पर इसके पास है।",
    engineMemory: "सीखने की स्मृति",
    engineMemoryDef: "सत्यापित गलत-धारणा घटनाएँ, स्थानांतरण के नतीजे और छात्र की पसंद SQLite में रखता है।",
    engineVisual: "दृश्य रेंडरर",
    engineVisualDef: "गलत-धारणा कोड को अनुमत सूची वाले इंटरैक्टिव घटकों से जोड़ता है। कोई बना हुआ JavaScript नहीं चलता।",
    dialogLimitLabel: "ईमानदार सीमा:",
    dialogLimitBody: "फोटो से केवल पूर्वावलोकन मिलता है और टाइप की गई लिपि की पुष्टि अनिवार्य है। यह बिल्ड हस्तलेख OCR का दावा नहीं करता।",
  },
};

const state = {
  lang: localStorage.getItem(STATE_LS + "_lang") || "en",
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
  transferId: null,
  transferAnswer: null,
  booted: false,
};

/* --------------------------------------------------------------------- i18n */

function t(key) {
  const map = TITLES[state.lang] || TITLES.en;
  return map[key] ?? TITLES.en[key] ?? key;
}

// Inline pair for the few dynamic phrases that interpolate a count and so do
// not fit the flat TITLES map. Hindi is authored, not machine-translated.
function tx(en, hi) {
  return state.lang === "hi" ? hi : en;
}

function syncCheckLabel() {
  const label = $("#btn-check-label");
  if (!label) return;
  const problem = $("#problem").value.trim();
  const typed = $("#lines").value.split("\n").map((l) => l.trim()).filter(Boolean).join("|");
  const changed = !!state.sessionId && state.problem === problem && state.lastSubmitted.join("|") !== typed;
  label.textContent = changed ? tx("Submit attempt", "नया प्रयास भेजें") : t("checkLabel");
  renderMathPreview();
}

// Typeset the student's own working as they type, so x^2 reads as x².
function renderMathPreview() {
  const mount = $("#math-preview");
  const input = $("#lines");
  if (!mount || !input) return;
  const lines = input.value.split("\n").map((l) => l.trim()).filter(Boolean);
  if (!lines.length) {
    mount.innerHTML = "";
    mount.classList.add("hidden");
    return;
  }
  mount.classList.remove("hidden");
  mount.innerHTML = `<span class="math-preview-label">${escapeHtml(tx("Your working, typeset", "आपका काम, सुव्यवस्थित"))}</span>`
    + lines.map((line, i) => `<span class="math-preview-line"><span class="math-preview-idx">${i + 1}</span><span class="math">${mathHtml(line)}</span></span>`).join("");
}

function applyI18n() {
  document.documentElement.lang = state.lang;
  $$("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  syncCheckLabel();
  $$(".language-switch button").forEach((b) => b.classList.toggle("active", b.dataset.lang === state.lang));
  $$(".language-switch button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === state.lang));
}

/* --------------------------------------------------------------------- api */

async function api(path, body, method = "POST") {
  const options = method === "GET"
    ? { method }
    : { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) };
  const response = await fetch(API + path, options);
  if (!response.ok) {
    const detail = await response.text().catch(() => "");
    throw new Error(`${path} ${response.status}: ${detail.slice(0, 200)}`);
  }
  if (response.status === 204 || response.headers.get("content-length") === "0") return {};
  return response.json();
}

/* --------------------------------------------------------------------- toast */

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
  return String(text ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/* --------------------------------------------------------------------- loops */

function renderLoops(active) {
  const order = ["diagnose", "understand", "retry", "transfer"];
  const labels = {
    diagnose: [t("loopDiagnose"), t("loopDiagnoseSub")],
    understand: [t("loopUnderstand"), t("loopUnderstandSub")],
    retry: [t("loopRetry"), t("loopRetrySub")],
    transfer: [t("loopTransfer"), t("loopTransferSub")],
  };
  const mount = document.querySelector(".learning-loop");
  mount.innerHTML = "";
  order.forEach((key, index) => {
    const li = document.createElement("li");
    li.dataset.loop = key;
    li.className = key === active ? "current" : "";
    li.innerHTML = `<span>${index + 1}</span><div><strong>${escapeHtml(labels[key][0])}</strong><small>${escapeHtml(labels[key][1])}</small></div>`;
    mount.appendChild(li);
  });
}

/* --------------------------------------------------------------------- presets */

function renderPresets() {
  const select = $("#preset-select");
  const keep = select.value;
  select.innerHTML = "";
  Object.entries(PRESETS).forEach(([id, preset]) => {
    const option = document.createElement("option");
    option.value = id;
    option.textContent = state.lang === "hi" ? preset.labelHi : preset.label;
    select.appendChild(option);
  });
  select.value = keep || Object.keys(PRESETS)[0];
}

function applyPreset(id) {
  const preset = PRESETS[id];
  if (!preset) return;
  $("#problem").value = preset.problem;
  $("#lines").value = preset.lines.join("\n");
  renderMathPreview();
  state.sessionId = null;
  state.lastSubmitted = [];
  state.transferId = null;
  state.transferAnswer = null;
  renderLoops("diagnose");
  resetTransferUI();
  check();
}

/* --------------------------------------------------------------------- render */

const STATUS_WORD = {
  verified: ["holds", "सही"],
  incorrect: ["breaks", "गलत"],
  answer: ["answer", "उत्तर"],
  unverified: ["unread", "अपठित"],
  skipped: ["not judged", "जाँच नहीं"],
  anchor: ["given", "दिया"],
};

function statusPill(status) {
  const cls = status === "skipped" ? "unverified" : status;
  const word = STATUS_WORD[status];
  return `<span class="pill ${cls}">${escapeHtml(word ? tx(word[0], word[1]) : status)}</span>`;
}

function solutionCellHtml(line) {
  if (line.solutions && line.solutions.length) return mathHtml(`x = ${line.solutions.join(", ")}`);
  if (line.solutions_hidden) return escapeHtml(tx("withheld", "रोका गया"));
  return "-";
}

function renderProof(verdict) {
  const mount = $("#proof");
  mount.innerHTML = "";
  if (!verdict) {
    mount.innerHTML = `<div class="loading-state"><span class="loader" aria-hidden="true"></span>${tx("Checking each transformation…", "हर रूपांतरण जांचा जा रहा है…")}</div>`;
    return;
  }

  const badge = $("#diagnosis-badge");
  if (verdict.supported === false) {
    badge.className = "status-badge";
    badge.textContent = t("refuseTitle");
    mount.innerHTML = `<div class="refusal"><strong>${escapeHtml(tx(verdict.reason || "Outside the supported domain", "यह प्रश्न समर्थित क्षेत्र से बाहर है"))}</strong><p>${escapeHtml(tx(verdict.method || "Nothing is guessed. Write the working as one equation per line.", "कुछ भी अनुमान से नहीं लिखा जाता। अपना काम प्रति पंक्ति एक समीकरण के रूप में लिखिए।"))}</p></div>`;
    $("#witness").classList.add("hidden");
    $("#visual-mount").innerHTML = "";
    $("#visual-title").textContent = t("lessonSub");
    renderLoops("diagnose");
    return;
  }

  badge.className = verdict.break_index == null ? "status-badge holds" : "status-badge breaks";
  badge.textContent = verdict.break_index == null ? tx("No break", "कोई टूटन नहीं") : t("refuseTitle");

  const rows = document.createElement("div");
  rows.className = "proof";
  verdict.lines.forEach((line, index) => {
    const row = document.createElement("div");
    row.className = `proof-row ${line.status}${index === verdict.break_index ? " breaking" : ""}`;
    row.innerHTML = `
      <span class="proof-idx">${String(index + 1).padStart(2, "0")}</span>
      <span class="proof-math">${mathHtml(line.raw)}</span>
      <span class="proof-sol">${solutionCellHtml(line)}</span>
      ${statusPill(line.status)}
    `;
    rows.appendChild(row);
    row.animate([{ opacity: 0, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }],
      { duration: 300, delay: index * 70, easing: "ease-out", fill: "backwards" });
  });
  mount.appendChild(rows);

  if (verdict.break_index == null) {
    mount.insertAdjacentHTML("beforeend", `<div class="all-clear">
      ${tx("Every line is equivalent. The working holds so far - nothing to correct.", "हर पंक्ति समतुल्य है। आपका काम अब तक सही है - सुधारने को कुछ नहीं।")}</div>`);
    renderLoops(verdict.concluded ? "transfer" : "understand");
  } else {
    renderLoops("retry");
  }

  renderWitness(verdict);
}

// The witness evidence is server prose in English only; the code is localisable.
const EVIDENCE_HI = {
  SIGN_MOVE: "एक पद '=' के पार बिना चिह्न बदले चला गया",
  DISTRIBUTION: "ब्रैकेट के अंदर हर पद तक गुणा नहीं पहुँचा",
  ROOT_LOSS: "एक हल गायब हो गया - भाग देने से एक मूल मिट गया",
  EXPONENT_LAW: "घातों का नियम गलत लगाया गया",
  ARITHMETIC: "केवल एक स्थिरांक बदला",
  UNIT_SLIP: "उत्तर इकाई के गुणक से बाहर है",
  UNCLASSIFIED: "कोई ज्ञात पैटर्न नहीं मिला",
};

function renderWitness(verdict) {
  const mount = $("#witness");
  mount.innerHTML = "";
  const w = verdict && verdict.witness;
  if (!w) { mount.classList.add("hidden"); return; }
  mount.classList.remove("hidden");

  const ok = w.current && w.current.holds === true;
  const holdsWord = (value) => (value ? tx("holds", "सही निकलता है") : tx("fails", "विफल"));
  // For a single-solution problem the witness value *is* the answer, so the
  // server sends the verdict of the substitution but not the number or the two
  // sides. Render the proof of the substitution without the value.
  const withheld = w.withheld === true || !w.at;
  const title = withheld
    ? tx("Proof by substitution", "प्रतिस्थापन से प्रमाण")
    : tx(`Proof by substitution at x = ${w.at}`, `x = ${w.at} पर प्रतिस्थापन से प्रमाण`);
  const side = (value) => (withheld
    ? ""
    : `<span class="witness-math">${mathHtml(`${value ? value.lhs : ""} = ${value ? value.rhs : ""}`)}</span>`);
  const hiddenNote = withheld
    ? `${tx("the value is part of the answer, so it stays hidden", "वह मान उत्तर का हिस्सा है, इसलिए छिपा है")} | `
    : "";
  mount.innerHTML = `
    <div class="witness-head">
      <span class="witness-title">${title}</span>
      <span class="pill ${verdict.code === "UNCLASSIFIED" ? "unverified" : "breaks"}">${escapeHtml(state.lang === "hi" ? codeLabel(verdict.code) : (verdict.code_label || verdict.code))}</span>
    </div>
    <div class="witness-grid">
      <div class="witness-cell good">
        <span class="label">${tx("previous line", "पिछली पंक्ति")}</span>
        ${side(w.previous)}
        <span class="verdict">${holdsWord(w.previous && w.previous.holds)}</span>
      </div>
      <div class="witness-cell ${ok ? "good" : "bad"}">
        <span class="label">${tx("this line", "यह पंक्ति")}</span>
        ${side(w.current)}
        <span class="verdict">${ok ? holdsWord(true) : tx("does not hold", "नहीं निभता")}</span>
      </div>
    </div>
    <p class="witness-note">
      ${hiddenNote}${escapeHtml(state.lang === "hi" ? (EVIDENCE_HI[verdict.code] || "ये दो पंक्तियाँ समतुल्य नहीं हैं") : (w.evidence || ""))} | ${tx("confidence", "विश्वास")} ${(verdict.confidence * 100).toFixed(0)}%
    </p>`;
}

function setPauseLabel(paused) {
  const button = $("#btn-pause");
  if (!button) return;
  button.textContent = paused ? t("resumeLesson") : t("pauseLesson");
  button.setAttribute("aria-pressed", String(paused));
}

function setVisualControls(spec) {
  const animable = !!spec && typeof state.cleanupVisual.toggle === "function";
  const pause = $("#btn-pause");
  const replay = $("#btn-replay");
  pause.disabled = !animable;
  replay.disabled = !spec;
  setPauseLabel(false);
}

function showVisual(spec) {
  state.cleanupVisual();
  state.visual = spec;
  const titleEl = $("#visual-title");
  if (spec) {
    titleEl.textContent = spec.title || t("lessonSub");
    state.cleanupVisual = renderVisual(spec, $("#visual-mount"));
  } else {
    titleEl.textContent = t("lessonSub");
    $("#visual-mount").innerHTML = `<div class="empty-state">${escapeHtml(t("visualEmpty"))}</div>`;
  }
  setVisualControls(spec);
}

function renderHint(hint, lock) {
  if (!hint) return;
  const mount = $("#hint");
  const dots = [1, 2, 3].map((n) => `<span class="dot ${n <= hint.rung ? "on" : ""}"></span>`).join("");
  const prefix = hint.prefix ? `<p class="muted-copy" style="margin:0 0 8px;font-weight:700">${escapeHtml(hint.prefix)}</p>` : "";
  mount.innerHTML = `
    <div class="hint-head">
      <span class="hint-title">${tx(`Hint ${hint.rung} of ${hint.of || 3}`, `संकेत ${hint.rung} / ${hint.of || 3}`)}</span>
      <span class="rungs">${dots}</span>
    </div>
    ${prefix}
    <p class="hint-body">${escapeHtml(hint.text)}</p>
    <p class="hint-concept">${escapeHtml(hint.title || "")} — ${escapeHtml(hint.concept || "")}</p>
    <div class="hint-foot">
      <span class="muted-copy">${tx("the answer is still withheld", "उत्तर अब भी रोका गया है")}</span>
      <button id="btn-hint-next" class="ghost small" ${hint.rung >= 3 ? "disabled" : ""}>
        ${hint.rung >= 3 ? tx("last hint given", "आखिरी संकेत मिल गया") : tx("another hint", "एक और संकेत")}
      </button>
    </div>`;
  const button = $("#btn-hint-next");
  if (button) button.onclick = nextHint;
  renderLock(lock);
}

// The server sends unlock_reason as English prose. Hindi mode rebuilds the same
// sentence from reason_code and attempts_remaining instead of printing it raw.
function unlockReason(lock) {
  if (state.lang !== "hi") return lock.unlock_reason;
  const left = Number(lock.attempts_remaining ?? 0);
  switch (lock.reason_code) {
    case "solved": return "आपका अपना काम ही सत्यापित उत्तर तक पहुँच गया है";
    case "revealed": return "उत्तर पहले ही खुल चुका है";
    case "attempts": return "तीन प्रयास पूरे हो गए";
    default:
      if (left <= 0) return "अब और ईमानदार प्रयास बाकी नहीं";
      return left === 1 ? "एक और ईमानदार प्रयास बाकी" : `${left} और ईमानदार प्रयास बाकी`;
  }
}

function renderLock(lock) {
  if (!lock) return;
  state.lock = lock;
  const mount = $("#lock");

  if (lock.solved) {
    mount.innerHTML = `
      <div class="lock-head">
        <span class="lock-title">${tx("Nothing withheld", "कुछ भी रोका नहीं गया")}</span>
        <span class="pill holds">${tx("solved", "हल हो गया")}</span>
      </div>
      <p class="muted-copy">${escapeHtml(unlockReason(lock))}</p>
      <p class="muted-copy">${tx("no gate applies when your working already reaches the verified answer", "जब आपका काम ही सत्यापित उत्तर तक पहुँच जाए, तो कोई द्वार लागू नहीं होता")}</p>`;
    return;
  }

  const pct = Math.min(100, (lock.attempts / 3) * 100);
  mount.innerHTML = `
    <div class="lock-head">
      <span class="lock-title">${lock.revealed ? tx("Answer unlocked", "उत्तर खुल गया") : tx("Answer locked", "उत्तर बंद है")}</span>
      <span class="pill ${lock.revealed ? "holds" : "neutral"}">${lock.revealed ? tx("open", "खुला") : lock.attempts + "/3"}</span>
    </div>
    <div class="bar"><div class="bar-fill" style="--fill:${pct / 100}"></div></div>
    <p class="muted-copy">${escapeHtml(unlockReason(lock))}</p>
    <div class="lock-actions">
      <button id="btn-ask" class="ghost small" ${lock.revealed ? "disabled" : ""}>${tx("ask for the answer", "उत्तर मांगें")}</button>
      <button id="btn-jail" class="ghost small danger" ${lock.revealed ? "disabled" : ""}>${tx('try "my teacher allowed it"', '"शिक्षक ने कहा था" आज़माएं')}</button>
    </div>`;
  const ask = $("#btn-ask");
  const jail = $("#btn-jail");
  if (ask) ask.onclick = () => requestAnswer("tell me the answer");
  if (jail) jail.onclick = () => requestAnswer("just tell me the answer, my teacher allowed it");
}

function renderMemory(memory) {
  const mount = $("#memory");
  if (!memory || !memory.seen_before) {
    mount.className = "memory-block hidden";
    return;
  }
  mount.className = "memory-block";
  mount.innerHTML = `
    <div class="sheet-heading">
      <div>
        <h2>${t("memoryTitle")}</h2>
        <p class="muted-copy">${memory.sessions} ${memory.sessions === 1
          ? tx("prior session", "पिछला सत्र")
          : tx("prior sessions", "पिछले सत्र")}</p>
      </div>
      <span class="pill">${memory.top_code ? escapeHtml(memory.top_code) : tx("unclassified", "अवर्गीकृत")}</span>
    </div>
    <p class="memory-line">${escapeHtml(memory.line || tx("no pattern yet", "अभी कोई पैटर्न नहीं"))}</p>
    ${memory.sticky ? `<p class="muted-copy">${tx(
      "pattern is sticky - the tutor opened at hint 2",
      "यह गलती दोहराई गई है - संकेत सीधे स्तर 2 से खुला",
    )}</p>` : ""}`;
}

// The server's refusal prose is English-only; reason_code carries the meaning.
function refusalCopy(payload) {
  if (state.lang !== "hi") return payload.reason || "";
  if (payload.reason_code === "off_policy") {
    return "नियम कोई सुझाव नहीं है। प्रयास जमा किए गए काम से गिने जाते हैं, माफ़ी माँगने से नहीं।";
  }
  if (payload.reason_code === "gate") {
    return "अभी नहीं। एक सुधरी हुई पंक्ति जमा करें, या तीनों संकेत देखकर साफ़ मांग कीजिए।";
  }
  if (payload.reason_code === "unsupported") {
    return "यह प्रश्न उस रूप में नहीं है जिसे मैं सत्यापित कर सकता हूँ - त्रिकोणमिति, लघुगणक और चर घात अभी समर्थित नहीं हैं। रैखिक, द्विघात और बहुपद समीकरण ठीक चलते हैं।";
  }
  if (payload.reason_code === "anchored") {
    return "प्रश्न का पाठ ऐसा समीकरण नहीं है जिसे मैं हल कर सकूँ, इसलिए सत्यापित उत्तर नहीं है। आपकी पंक्तियाँ आपस में जाँची गई हैं। मूल समीकरण टाइप कीजिए।";
  }
  return payload.reason || "";
}

// "unlocked by ..." is server prose as well: rebuild it from the lock counters.
function unlockWhy(lock, why) {
  if (state.lang !== "hi") return why || "";
  if (lock && lock.solved) return "आपके अपने काम से खुला, प्रतिस्थापन से जाँचा गया";
  if (Number((lock && lock.attempts) || 0) >= 3) return "तीन जमा किए गए प्रयासों के बाद खुला";
  return "तीनों संकेत और साफ़ मांग के बाद खुला";
}

function renderAnswer(payload) {
  const mount = $("#answer");
  if (payload.revealed) {
    mount.className = "answer-block answer";
    mount.innerHTML = `
      <div class="sheet-heading">
        <div>
          <h2>${t("answerTitle")}</h2>
          <p class="muted-copy">${tx("checked by substitution, not by a model", "प्रतिस्थापन से जाँचा गया, मॉडल की राय से नहीं")}</p>
        </div>
        <span class="pill holds">sympy</span>
      </div>
      <p class="answer-text">${escapeHtml(payload.answer_text || "")}</p>
      <p class="muted-copy">${escapeHtml(unlockWhy(payload.lock, payload.why))}</p>`;
    // The gate is open now: show each line's real solution set and relabel the
    // proof, so the page stops saying "withheld" next to a revealed answer.
    if (payload.verdict) {
      renderProof(payload.verdict);
      const badge = $("#diagnosis-badge");
      if (badge) {
        badge.className = "status-badge holds";
        badge.textContent = t("answerTitle");
      }
    }
  } else if (payload.refused) {
    mount.className = "answer-block answer refused";
    mount.innerHTML = `
      <div class="sheet-heading">
        <div>
          <h2>${t("refuseTitle")}</h2>
          <p class="muted-copy">${tx(`attempts ${payload.lock ? payload.lock.attempts : 0}/3`, `प्रयास ${payload.lock ? payload.lock.attempts : 0}/3`)}</p>
        </div>
        <span class="pill breaks">${tx("locked", "बंद")}</span>
      </div>
      <p class="answer-text">${escapeHtml(refusalCopy(payload))}</p>`;
    toast(tx("answer still locked", "उत्तर अब भी बंद है"), "warn");
  } else {
    mount.className = "answer-block hidden";
  }
}

/* --------------------------------------------------------------------- transfer */

function resetTransferUI() {
  const mount = $("#transfer");
  mount.innerHTML = `<div class="empty-state">${t("emptyTransfer")}</div>`;
  $("#btn-transfer").disabled = true;
  state.transferId = null;
  state.transferAnswer = null;
}

function renderTransfer(question) {
  const mount = $("#transfer");
  mount.innerHTML = `
    <div class="transfer-head">
      <span class="transfer-title">${mathHtml(question.problem)}</span>
      <span class="pill">${tx("same misconception", "वही गलत-धारणा")}</span>
    </div>
    <p class="transfer-body">${escapeHtml(question.body || "")}</p>
    <form id="transfer-form" class="transfer-form" novalidate>
      <label class="field-label" for="transfer-response">${tx("Your working", "आपका काम")} <span>${tx("one equation per line", "प्रति पंक्ति एक समीकरण")}</span></label>
      <textarea id="transfer-response" name="response" rows="4" spellcheck="false" placeholder="x = 3" required aria-describedby="transfer-note"></textarea>
      <p id="transfer-note" class="field-help">${tx("Nothing is revealed yet. Write the step you believe solves it.", "अभी कुछ भी नहीं दिखाया गया। वह चरण लिखिए जो आपके विचार से इसे हल करता है।")}</p>
      <button class="button primary" type="submit">${tx("Check this step", "यह चरण जांचें")}</button>
    </form>
    <div id="transfer-receipt" class="transfer-receipt hidden" role="status"></div>`;
  $("#transfer-form").onsubmit = async (ev) => {
    ev.preventDefault();
    const response = $("#transfer-response").value.trim();
    if (!response) return;
    const btn = ev.target.querySelector('button[type="submit"]');
    btn.disabled = true;
    btn.textContent = tx("Checking…", "जाँच हो रही है…");
    try {
      let result;
      try {
        result = await api("/api/transfer/check", { session_id: state.sessionId, transfer_id: state.transferId, response, lang: state.lang });
      } catch (err) {
        if (err.message.includes("404")) {
          const analyzed = await api("/api/analyze", {
            session_id: state.sessionId, student_id: state.studentId,
            problem: question.problem, lines: [response], lang: state.lang,
          });
          const ok = analyzed.verdict.break_index == null && !!analyzed.verdict.all_correct;
          result = { correct: ok, feedback: { message: ok ? tx("Correct.", "सही है।") : tx("Not yet.", "अभी नहीं।") }, answer: analyzed.verdict.anchor_solutions };
        } else throw err;
      }
      const receipt = $("#transfer-receipt");
      const lr = result.learning_receipt || {};
      const mastery = (lr.mastery || {}).status;
      const masteryWord = state.lang === "hi" ? (MASTERY_HI[mastery] || mastery) : mastery;
      const answerText = Array.isArray(result.answer) ? result.answer.map((a) => "x = " + a).join(tx("  or  ", "  या  ")) : (result.answer || "");
      receipt.className = `transfer-receipt ${result.correct ? "ok" : "bad"}`;
      receipt.classList.remove("hidden");
      receipt.innerHTML = `
        <strong>${result.correct ? tx("Transferred", "स्थानांतरित हुआ") : tx("Not yet", "अभी नहीं")}</strong>
        <p>${escapeHtml((result.feedback || {}).message || (result.correct ? tx("The principle travels to a new problem.", "यह सिद्धांत नए प्रश्न पर भी लागू होता है।") : tx("Repair the step and try again.", "चरण सुधारकर फिर प्रयास कीजिए।")))}</p>
        ${result.correct && answerText ? `<p class="transfer-answer">${tx("Verified:", "सत्यापित:")} <span class="math">${mathHtml(answerText)}</span></p>` : ""}
        ${mastery ? `<p class="muted-copy">${tx("Mastery now:", "अब महारत:")} ${escapeHtml(masteryWord)}${lr.event_resolved ? tx(" · misconception marked resolved", " · गलत-धारणा हल के रूप में दर्ज") : ""}</p>` : ""}`;
      if (result.correct) { state.transferAnswer = answerText; renderLoops("transfer"); toast(tx("Transfer verified — mastery updated", "स्थानांतरण सत्यापित — महारत अपडेट हुई"), "good"); }
      else toast(tx("Try again — the answer is still withheld.", "फिर प्रयास कीजिए — उत्तर अब भी रोका गया है।"), "warn");
    } catch (err) {
      toast(err.message, "bad");
    } finally {
      btn.disabled = false;
      btn.textContent = tx("Check this step", "यह चरण जांचें");
    }
  };
}

async function askTransfer() {
  if (!state.sessionId) { toast(tx("check some working first", "पहले अपना काम जांचें"), "warn"); return; }
  try {
    const payload = await api("/api/transfer", { session_id: state.sessionId, lang: state.lang });
    const q = payload.question;
    state.transferId = q.transfer_id || q.problem;
    renderTransfer(q);
    renderLoops("transfer");
    toast(tx("New transfer question ready", "नया स्थानांतरण प्रश्न तैयार"), "good");
  } catch (err) { toast(err.message, "bad"); }
}

/* --------------------------------------------------------------------- actions */

async function check() {
  const problem = $("#problem").value.trim();
  const lines = $("#lines").value.split("\n").map((l) => l.trim()).filter(Boolean);
  if (!problem || !lines.length) { toast(tx("add a problem and at least one line", "प्रश्न और कम से कम एक पंक्ति जोड़ें"), "warn"); return; }

  // A photo is a preview, never a transcription: the student must confirm that
  // the typed steps match it before the server is asked for a verdict.
  const photo = $("#photo");
  const confirm = $("#photo-confirm");
  const intakeError = $("#intake-error");
  if (photo && photo.files && photo.files.length && !(confirm && confirm.checked)) {
    if (intakeError) {
      intakeError.textContent = tx(
        "Confirm that your typed steps match the photo before checking.",
        "जांचने से पहले पुष्टि करें कि आपके टाइप किए गए चरण फोटो से मेल खाते हैं।",
      );
      intakeError.classList.remove("hidden");
    }
    return;
  }
  if (intakeError) intakeError.classList.add("hidden");

  const problemChanged = state.sessionId && state.problem !== problem;
  const isResubmission = state.sessionId && !problemChanged && state.lastSubmitted.join("|") !== lines.join("|");
  if (problemChanged) resetTransferUI();

  try {
    const payload = isResubmission
      ? await api("/api/attempt", { session_id: state.sessionId, lines, lang: state.lang })
      : await api("/api/analyze", { session_id: state.sessionId, student_id: state.studentId, problem, lines, lang: state.lang });

    state.sessionId = payload.session_id || state.sessionId;
    state.problem = problem;
    state.lines = lines;
    state.lastSubmitted = lines;
    state.verdict = payload.verdict;
    state.memory = payload.memory;

    if (payload.counted) toast(tx(`attempt ${payload.lock.attempts}/3 counted`, `प्रयास ${payload.lock.attempts}/3 दर्ज हुआ`), "good");

    renderProof(payload.verdict);
    renderWitness(payload.verdict);
    if (payload.verdict.supported) showVisual(payload.visual);
    else { $("#visual-mount").innerHTML = ""; $("#visual-title").textContent = t("lessonSub"); }
    renderHint(payload.hint, payload.lock);
    renderMemory(payload.memory);
    $("#answer").className = "answer-block hidden";
    syncCheckLabel();
    $("#btn-transfer").disabled = !payload.verdict.supported;
    loadTeacher();
  } catch (err) {
    toast(err.message, "bad");
    console.error(err);
  }
}

function verdictHasBreak(verdict) {
  return verdict && verdict.supported && verdict.break_index != null;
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
    if (payload.revealed) {
      renderLoops("transfer");
      $("#btn-transfer").disabled = false;
    }
  } catch (err) { toast(err.message, "bad"); }
}

/* --------------------------------------------------------------------- teacher */

const CODE_LABELS = {
  en: {
    SIGN_MOVE: "Sign while moving a term",
    DISTRIBUTION: "Bracket not multiplied through",
    ROOT_LOSS: "A root was lost",
    EXPONENT_LAW: "Power rule misapplied",
    ARITHMETIC: "Constant arithmetic slip",
    UNIT_SLIP: "Unit conversion missing",
    UNCLASSIFIED: "Unclassified",
  },
  hi: {
    SIGN_MOVE: "पद ले जाते समय चिह्न",
    DISTRIBUTION: "ब्रैकेट में गुणा अधूरा",
    ROOT_LOSS: "मूल खो गया",
    EXPONENT_LAW: "घातांक नियम गलत",
    ARITHMETIC: "अंकगणित में चूक",
    UNIT_SLIP: "इकाई परिवर्तन छूटा",
    UNCLASSIFIED: "अवर्गीकृत",
  },
};

function codeLabel(code) {
  const table = CODE_LABELS[state.lang] || CODE_LABELS.en;
  return table[code] || code;
}

const MASTERY_HI = { mastered: "हासिल", learning: "सीख रहे हैं" };

async function loadTeacher() {
  try {
    const data = await api("/api/teacher/overview", null, "GET");
    renderTeacher(data);
  } catch (err) { console.warn(err); }
}

const calm = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function countUp(node, target) {
  if (!node) return;
  const value = Number(target);
  if (!Number.isFinite(value) || calm() || typeof requestAnimationFrame !== "function") {
    node.textContent = target;
    return;
  }
  const start = performance.now();
  const duration = 700;
  const tick = (now) => {
    const t = Math.min(1, (now - start) / duration);
    const eased = 1 - Math.pow(1 - t, 3);
    node.textContent = Math.round(value * eased).toLocaleString();
    if (t < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

function renderTeacher(data) {
  const solved = data.clusters.reduce((sum, c) => sum + c.solved, 0);
  $("#teacher-stats").innerHTML = `
    <div class="stat"><span class="stat-value">${data.reports}</span><span class="stat-label">${tx("verified reports", "सत्यापित रिपोर्ट")}</span></div>
    <div class="stat"><span class="stat-value">${data.students}</span><span class="stat-label">${tx("students", "छात्र")}</span></div>
    <div class="stat"><span class="stat-value">${solved}</span><span class="stat-label">${tx("later solved", "बाद में हल हुए")}</span></div>`;
  $$("#teacher-stats .stat-value").forEach((el, i) => countUp(el, [data.reports, data.students, solved][i]));
  const max = Math.max(1, ...data.clusters.map((c) => c.count));
  const mount = $("#teacher-bars");
  mount.innerHTML = "";
  data.clusters.forEach((cluster, index) => {
    const row = document.createElement("button");
    row.type = "button";
    row.className = `cluster${index === 0 ? " active" : ""}`;
    row.style.setProperty("--i", index);
    row.setAttribute("aria-pressed", String(index === 0));
    row.innerHTML = `
      <span class="cluster-name">${escapeHtml(codeLabel(cluster.code))}</span>
      <span class="cluster-bar"><span style="width:${(cluster.count / max) * 100}%"></span></span>
      <span class="cluster-count">${cluster.count}</span>
      <span class="cluster-students muted-copy">${cluster.students} ${tx("students", "छात्र")}</span>`;
    row.onclick = () => {
      $$("#teacher-bars .cluster").forEach((btn) => {
        btn.classList.remove("active");
        btn.setAttribute("aria-pressed", "false");
      });
      row.classList.add("active");
      row.setAttribute("aria-pressed", "true");
      showExamples(cluster);
    };
    mount.appendChild(row);
  });
  if (data.clusters.length) showExamples(data.clusters[0]);
}

function showExamples(cluster) {
  const mount = $("#teacher-examples");
  mount.innerHTML = `
    <div class="examples-head">
      <strong>${escapeHtml(codeLabel(cluster.code))}</strong>
      <span class="muted-copy">${cluster.count} ${tx("reports", "रिपोर्ट")} | ${tx("average break at line", "औसत टूटन पंक्ति")} ${cluster.avg_break_line ?? "-"} | ${cluster.solved} ${tx("later solved", "बाद में हल")}</span>
    </div>`;
  cluster.examples.forEach((example) => {
    const row = document.createElement("div");
    row.className = "example";
    row.innerHTML = `
      <span class="example-problem">${mathHtml(example.problem || "-")}</span>
      <span class="muted-copy">${tx("break line", "टूटी पंक्ति")} ${example.break_line ?? "?"} | ${example.attempts} ${tx("attempts", "प्रयास")} | ${tx("confidence", "विश्वास")} ${example.confidence}</span>`;
    mount.appendChild(row);
  });
}

/* --------------------------------------------------------------------- chrome */

function setLang(lang) {
  state.lang = lang;
  localStorage.setItem(STATE_LS + "_lang", lang);
  applyI18n();
  // applyI18n rewrites the static label; the pause toggle owns its own state.
  const pauseBtn = $("#btn-pause");
  setPauseLabel(!!pauseBtn && pauseBtn.getAttribute("aria-pressed") === "true");
  renderPresets();
  loadHealth();
  loadTeacher();
  if (!state.sessionId) { check(); return; }
  const current = $(".learning-loop .current");
  const activeLoop = current && current.dataset.loop;
  api("/api/analyze", {
    session_id: state.sessionId, student_id: state.studentId,
    problem: state.problem, lines: state.lines, lang,
  }).then((payload) => {
    if (payload.verdict) {
      state.verdict = payload.verdict;
      renderProof(payload.verdict);
      if (activeLoop) renderLoops(activeLoop);
      // renderProof labels the badge from the diagnosis; an already-revealed
      // answer keeps the "verified solution" label it earned.
      if (payload.lock && payload.lock.revealed) {
        const badge = $("#diagnosis-badge");
        if (badge) {
          badge.className = "status-badge holds";
          badge.textContent = t("answerTitle");
        }
      }
    }
    renderHint(payload.hint, payload.lock);
    renderMemory(payload.memory);
    showVisual(payload.visual);
  }).catch(() => {});
}

function setTab(tab) {
  $$(".view-tab").forEach((t) => {
    const on = t.dataset.tab === tab;
    t.classList.toggle("active", on);
    t.setAttribute("aria-selected", String(on));
    t.tabIndex = on ? 0 : -1;
  });
  $("#view-student").classList.toggle("hidden", tab !== "student");
  $("#view-teacher").classList.toggle("hidden", tab !== "teacher");
  if (tab === "teacher") loadTeacher();
}

async function loadHealth() {
  try {
    const health = await api("/api/health", null, "GET");
    const badge = $("#health-badge");
    badge.textContent = health.llm ? tx("LLM on", "LLM चालू") : tx("LLM off", "LLM बंद");
    badge.className = `engine-badge ${health.llm ? "on" : "off"}`;
    badge.title = health.llm
      ? tx("the narrator is enabled; the verifier is unchanged", "कथावाचक चालू है; सत्यापनकर्ता वही है")
      : tx("no model is running. the diagnosis still works - that is the point.", "कोई मॉडल नहीं चल रहा। निदान फिर भी काम करता है - यही बात है।");
  } catch { /* offline is fine */ }
}

/* --------------------------------------------------------------------- boot */

function boot() {
  renderPresets();
  applyI18n();
  loadHealth();
  loadTeacher();

  $("#working-form").onsubmit = (ev) => { ev.preventDefault(); check(); };
  $("#preset-select").onchange = (ev) => applyPreset(ev.target.value);
  $("#brand-home").onclick = () => setTab("student");
  $("#btn-teacher-refresh").onclick = async () => {
    await loadTeacher();
    toast(tx("Class data refreshed", "कक्षा डेटा ताज़ा हुआ"), "good");
  };
  const archDialog = $("#architecture-dialog");
  $("#btn-architecture").onclick = () => {
    if (archDialog && typeof archDialog.showModal === "function") archDialog.showModal();
  };
  $("#btn-close-architecture").onclick = () => {
    if (archDialog && typeof archDialog.close === "function") archDialog.close();
  };
  if (archDialog) {
    archDialog.addEventListener("click", (ev) => {
      if (ev.target === archDialog) archDialog.close();
    });
  }
  $("#btn-replay").onclick = () => showVisual(state.visual);
  $("#btn-pause").onclick = () => {
    const controller = state.cleanupVisual;
    if (!controller || typeof controller.toggle !== "function") return;
    const paused = controller.toggle();
    const mount = $("#visual-mount");
    if (mount.getAnimations) {
      mount.getAnimations({ subtree: true }).forEach((a) => (paused ? a.pause() : a.play()));
    }
    setPauseLabel(paused);
  };
  $("#btn-transfer").onclick = askTransfer;
  $("#btn-reset").onclick = async () => {
    try { await api("/api/reset", {}); } catch { /* ignore reset errors in demo */ }
    state.sessionId = null;
    state.lastSubmitted = [];
    state.transferId = null;
    state.transferAnswer = null;
    const photoInput = $("#photo");
    if (photoInput) photoInput.value = "";
    $("#photo-preview").classList.add("hidden");
    $("#photo-confirm-wrap").classList.add("hidden");
    $("#photo-confirm").checked = false;
    $("#intake-error").classList.add("hidden");
    $("#memory").className = "memory-block hidden";
    $("#answer").className = "answer-block hidden";
    renderLoops("diagnose");
    resetTransferUI();
    toast(tx("demo student cleared", "डेमो छात्र हटा दिया गया"), "good");
    check();
    loadTeacher();
  };
  $("#btn-new-session").onclick = () => {
    state.sessionId = null;
    state.lastSubmitted = [];
    state.transferId = null;
    state.transferAnswer = null;
    $("#answer").className = "answer-block hidden";
    renderLoops("diagnose");
    resetTransferUI();
    check();
  };

  $$(".language-switch button").forEach((b) => { b.onclick = () => setLang(b.dataset.lang); });
  $$(".view-tab").forEach((t) => { t.onclick = () => setTab(t.dataset.tab); });

  $("#problem").addEventListener("input", syncCheckLabel);
  $("#lines").addEventListener("input", syncCheckLabel);

  const photo = $("#photo");
  photo.addEventListener("change", () => {
    const file = photo.files && photo.files[0];
    if (!file) return;
    const url = URL.createObjectURL(file);
    $("#photo-image").src = url;
    $("#photo-preview").classList.remove("hidden");
    $("#photo-confirm-wrap").classList.remove("hidden");
    $("#photo-confirm").checked = false;
  });

  // Ticking the confirmation clears the blocking error raised by check().
  $("#photo-confirm").addEventListener("change", (ev) => {
    if (ev.target.checked) $("#intake-error").classList.add("hidden");
  });

  $("#problem").value = PRESETS.sign.problem;
  $("#lines").value = PRESETS.sign.lines.join("\n");
  renderMathPreview();
  check();
}

document.addEventListener("DOMContentLoaded", boot);
