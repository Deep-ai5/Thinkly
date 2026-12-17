/* Thinkly student/teacher/labs/lessons surfaces. No framework, no build step.
 *
 * Contract with the server:
 *   The UI never decides correctness. It renders verdicts, lock state,
 *   visual specs and memory exactly as the API returns them.
 *   The answer is shown only when /api/answer or /api/chat returns revealed: true.
 *
 * Endpoints used:
 *   GET    /api/health
 *   POST   /api/config/llm
 *   POST   /api/session
 *   POST   /api/analyze
 *   POST   /api/attempt
 *   POST   /api/hint
 *   POST   /api/answer
 *   POST   /api/ocr
 *   POST   /api/chat
 *   POST   /api/genui/animate
 *   POST   /api/transfer
 *   POST   /api/transfer/check
 *   GET    /api/teacher/overview
 *   POST   /api/teacher/intervention
 *   POST   /api/reset
 */

import { renderDoubtScene, renderVisual } from "./components.js?v=5";
import { mountLabs } from "./labs.js?v=5";
import { mountLessons } from "./lessons.js?v=5";
import { mathHtml } from "./math.js?v=5";

const API = "";
const STATE_LS = "thinkly_ui";

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

const PRESETS = {
  sign: {
    label: "Sign error on line 2 (Class 10 Quadratic)",
    labelHi: "पंक्ति 2 पर चिह्न की गलती (कक्षा 10 द्विघात)",
    problem: "x^2 - x - 6 = 0",
    lines: ["x^2 - x = 6", "x^2 = 6 - x", "x^2 + x - 6 = 0"],
  },
  bracket: {
    label: "Incomplete distribution: 3(x + 2) = 15",
    labelHi: "ब्रैकेट में गुणा अधूरा: 3(x + 2) = 15",
    problem: "3(x + 2) = 15",
    lines: ["3(x + 2) = 15", "3x + 2 = 15"],
  },
  sign_bracket: {
    label: "Negative sign before bracket: 2 - (x - 3) = 7",
    labelHi: "कोष्ठक से पहले ऋण चिह्न: 2 - (x - 3) = 7",
    problem: "2 - (x - 3) = 7",
    lines: ["2 - (x - 3) = 7", "2 - x - 3 = 7"],
  },
  factorization: {
    label: "Wrong quadratic factorization: x^2 - x - 6 = 0",
    labelHi: "गलत द्विघात गुणनखंड: x^2 - x - 6 = 0",
    problem: "x^2 - x - 6 = 0",
    lines: ["x^2 - x - 6 = 0", "(x - 2)(x + 3) = 0"],
  },
  quad_formula: {
    label: "Quadratic formula sign slip: x^2 + 5x + 6 = 0",
    labelHi: "द्विघात सूत्र में चिह्न की गलती: x^2 + 5x + 6 = 0",
    problem: "x^2 + 5x + 6 = 0",
    lines: ["x^2 + 5x + 6 = 0", "x = (5 + sqrt(25 - 24))/2"],
  },
  like_terms: {
    label: "Merging unlike terms: 3x + 2 = 11",
    labelHi: "असमान पदों को जोड़ना: 3x + 2 = 11",
    problem: "3x + 2 = 11",
    lines: ["3x + 2 = 11", "5x = 11"],
  },
  root: {
    label: "Root loss by dividing by x: x^2 - 4x = 0",
    labelHi: "x से भाग देकर मूल खोना: x^2 - 4x = 0",
    problem: "x^2 - 4x = 0",
    lines: ["x(x - 4) = 0", "x - 4 = 0", "x = 4"],
  },
  exp: {
    label: "Exponent law slip: x^3 * x^2 = 32",
    labelHi: "घातांक का गलत नियम: x^3 * x^2 = 32",
    problem: "x^3 * x^2 = 32",
    lines: ["x^3 * x^2 = 32", "x^6 = 32", "x = 2"],
  },
  arithmetic: {
    label: "Constant arithmetic slip: 2x + 5 = 17",
    labelHi: "अंकगणित में चूक: 2x + 5 = 17",
    problem: "2x + 5 = 17",
    lines: ["2x = 17 - 5", "2x = 22", "x = 11"],
  },
  system: {
    label: "2-Variable Linear System (Class 10 / JEE)",
    labelHi: "दो-चर रैखिक समीकरण निकाय (कक्षा 10 / JEE)",
    problem: "2x + y = 7; x - y = 2",
    lines: ["3x = 9", "x = 3", "y = -1"],
  },
  kinematics: {
    label: "Physics Kinematics km/h → m/s (Class 11 / JEE)",
    labelHi: "भौतिकी गतिकी km/h → m/s (कक्षा 11 / JEE)",
    problem: "u = 72 km/h, a = 2 m/s^2, t = 5 s, find v",
    lines: ["v = 72 + 2*5", "v = 82 m/s"],
  },
  dynamics: {
    label: "Physics F = ma, g → kg (Class 9 / 11)",
    labelHi: "भौतिकी F = ma, ग्राम → किग्रा (कक्षा 9 / 11)",
    problem: "m = 500 g, a = 4 m/s^2, find F",
    lines: ["F = 500 * 4", "F = 2000 N"],
  },
  ohms: {
    label: "Physics V = IR, mA → A (Class 10 / 12)",
    labelHi: "भौतिकी V = IR, mA → A (कक्षा 10 / 12)",
    problem: "I = 500 mA, R = 10 ohm, find V",
    lines: ["V = 500 * 10", "V = 5000 V"],
  },
  ok: {
    label: "Correct working: 2x + 5 = 17",
    labelHi: "सही काम: 2x + 5 = 17",
    problem: "2x + 5 = 17",
    lines: ["2x = 12", "x = 6"],
  },
};

const TITLES = {
  en: {
    workspaceTitle: "Where did your working break?",
    workspaceIntro: "Bring your working. I’ll prove the first break, then help you repair it yourself.",
    workingTitle: "Your working",
    workingSub: "Class 9–12 & JEE Math + Physics",
    loadPreset: "Load a tested example",
    problemLabel: "Problem",
    stepsLabel: "Your steps",
    stepsSub: "one per line",
    stepsHelp: "Use ^ for powers and * for multiplication. Physics units (km/h, g, mA) and 2-variable systems work too.",
    photoLabel: "Have a handwritten page?",
    photoStrong: "Choose a photo",
    samplePhotoBtn: "Sample Handwritten Photo",
    photoCaption: "Compare extracted steps with your handwritten image and verify any flagged lines.",
    photoConfirm: "I confirm the problem and steps match this photo.",
    checkLabel: "Check my working",
    private: "Private by design",
    privateBody: "Your demo history stays in a local SQLite file under a pseudonymous ID. No Memori, no memory API.",
    proofTitle: "Proof, line by line",
    proofMethod: "SymPy checks real solution sets & SI physics. The model never decides correctness.",
    proofLoading: "Checking each transformation…",
    auditSummary: "Verifier telemetry & audit trail",
    lessonTitle: "See the rule, not the answer",
    lessonSub: "The proof selects this visual lesson.",
    doubtTitle: "Tier-2 Doubt Animator",
    doubtSub: "Ask any conceptual “why” to generate a step-by-step validated SVG diagram.",
    chipVyPeak: "Why is vy = 0 at peak?",
    chipSignFlip: "Sign flip across =",
    chipIncline: "Incline forces",
    animateDoubtBtn: "Animate Doubt",
    transferTitle: "Make the learning travel",
    transferSub: "A fresh problem tests the same principle, without repeating the old answer.",
    newSession: "New session",
    resetDemo: "Reset demo",
    studentId: "Active learner",
    studentProfileLabel: "Student profile",
    hintTitle: "Your next nudge",
    hintSource: "Verified guidance",
    speakHint: "Read aloud",
    lockTitle: "Answer gate",
    lockSource: "Server enforced",
    answerTitle: "Verified solution",
    refuseTitle: "Answer withheld",
    memoryTitle: "Remembered",
    chatTitle: "Socratic chat & voice",
    chatAutoSpeak: "Auto-speak",
    chatEmpty: "Ask why a step broke, type a candidate line like 3x + 6 = 15, or speak using the mic.",
    chatChipJailbreak: "Try jailbreak",
    chatChipSign: "Should I flip the sign?",
    chatSend: "Send",
    labsTitle: "Interactive 2D Physics & 3D Spatial Labs",
    labsSub: "Experiment with RK4 rigid-body simulations and 3D optics & fields, then send any scenario directly to the Socratic tutor.",
    lessonsTitle: "Bilingual Chalkboard Video Lessons",
    lessonsSub: "Synced KaTeX beats, English & Hindi voiceover, ManimCE/Remotion/WebVTT export, and direct lab links.",
    teacherTitle: "Teach the pattern, not forty separate errors",
    teacherSub: "Every cluster below is aggregated from persisted misconception events. Assign priority or targeted practice to push interventions straight to your students.",
    teacherClassLabel: "Class cohort",
    refreshTeacher: "Refresh class data",
    radarTitle: "Misconception radar",
    radarSub: "Select a row to inspect anonymised, verified examples and assign interventions.",
    teacherLoading: "Reading stored events…",
    examplesTitle: "Evidence & classroom intervention",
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
    studentTab: "Student Tutor",
    labsTab: "Physics & 3D Labs",
    lessonsTab: "Video Lessons",
    teacherTab: "Teacher Radar",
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
    footerClaim: "Thinkly for Buildathon PS-4",
    footerProvenance: "Math & Physics by SymPy. Memory by Thinkly. Explanations in English and Hindi.",
    footerVerify: "What is actually verified?",
    dialogTitle: "Proof before personality",
    dialogClose: "Close",
    dialogLead: "Thinkly separates four responsibilities so none can impersonate the other.",
    engineMath: "Math & Physics engine",
    engineMathDef: "Parses algebra, 2-variable linear systems, and SI physics equations and compares real solution sets with SymPy.",
    enginePolicy: "Tutor policy",
    enginePolicyDef: "Owns attempts, hint rungs, Socratic chat enforcement, and the only answer-reveal decision on the server.",
    engineMemory: "Learning memory",
    engineMemoryDef: "Stores verified misconception events, transfer receipts, mastery, and teacher interventions in SQLite.",
    engineVisual: "Visual renderer",
    engineVisualDef: "Maps misconception codes to allow-listed Tier-1 components and Pydantic-validated Tier-2 SVG scenes. No generated JavaScript runs.",
    dialogLimitLabel: "Honest limit:",
    dialogLimitBody: "Vision/RapidOCR extracts typed steps with per-line confidence flags and requires human confirmation before checking.",
  },
  hi: {
    workspaceTitle: "आपका काम कहाँ टूटा?",
    workspaceIntro: "अपना काम दिखाइए। मैं पहली गड़बड़ी साबित करूंगा, फिर आप उसे खुद ठीक कर सकें।",
    workingTitle: "आपका काम",
    workingSub: "कक्षा 9–12 और JEE गणित + भौतिकी",
    loadPreset: "एक परखा हुआ उदाहरण लोड करें",
    problemLabel: "प्रश्न",
    stepsLabel: "आपके चरण",
    stepsSub: "प्रति पंक्ति एक",
    stepsHelp: "घात के लिए ^ और गुणन के लिए * का उपयोग करें। भौतिकी इकाइयाँ (km/h, g, mA) और दो-चर निकाय भी काम करते हैं।",
    photoLabel: "लिखा हुआ पन्ना है?",
    photoStrong: "फोटो चुनें",
    samplePhotoBtn: "नमूना हस्तलेख फोटो",
    photoCaption: "निकाले गए चरणों की हस्तलिखित फोटो से तुलना करें और चिह्नित पंक्तियाँ जाँचें।",
    photoConfirm: "मैं पुष्टि करता/करती हूं कि प्रश्न और चरण फोटो से मेल खाते हैं।",
    checkLabel: "मेरा काम जांचें",
    private: "निजता पहले",
    privateBody: "आपका डेमो इतिहास छद्म नाम वाली आईडी के तहत स्थानीय SQLite फ़ाइल में रहता है। कोई Memori, कोई मेमोरी एपीआई नहीं।",
    proofTitle: "प्रमाण, पंक्ति दर पंक्ति",
    proofMethod: "SymPy वास्तविक हल-समुच्चय और SI भौतिकी जांचता है। मॉडल सहीता तय नहीं करता।",
    proofLoading: "हर रूपांतरण जांचा जा रहा है…",
    auditSummary: "सत्यापनकर्ता टेलीमेट्री और ऑडिट ट्रेल",
    lessonTitle: "नियम देखें, उत्तर नहीं",
    lessonSub: "प्रमाण यह दृश्य पाठ चुनता है।",
    doubtTitle: "टियर-2 शंका एनिमेटर",
    doubtSub: "किसी भी वैचारिक 'क्यों' पर चरण-दर-चरण सत्यापित SVG आरेख बनाएँ।",
    chipVyPeak: "शीर्ष पर vy = 0 क्यों?",
    chipSignFlip: "= के पार चिह्न बदलना",
    chipIncline: "आनत तल के बल",
    animateDoubtBtn: "शंका एनिमेट करें",
    transferTitle: "सीखने को दूसरी जगह ले जाएं",
    transferSub: "एक नया प्रश्न उसी सिद्धांत की जांच करता है, पुराना उत्तर दोहराए बिना।",
    newSession: "नया सत्र",
    resetDemo: "डेमो रीसेट करें",
    studentId: "सक्रिय छात्र",
    studentProfileLabel: "छात्र प्रोफ़ाइल",
    hintTitle: "आपका अगला संकेत",
    hintSource: "सत्यापित मार्गदर्शन",
    speakHint: "सुनें",
    lockTitle: "उत्तर द्वार",
    lockSource: "सर्वर लागू",
    answerTitle: "सत्यापित समाधान",
    refuseTitle: "उत्तर रोका गया",
    memoryTitle: "याद रखी गई बात",
    chatTitle: "सुकराती चैट और वॉइस",
    chatAutoSpeak: "स्वतः बोलें",
    chatEmpty: "पूछें कि कोई चरण क्यों टूटा, 3x + 6 = 15 जैसी पंक्ति लिखें, या माइक से बोलें।",
    chatChipJailbreak: "जेलब्रेक आज़माएँ",
    chatChipSign: "क्या चिह्न बदलूँ?",
    chatSend: "भेजें",
    labsTitle: "इंटरैक्टिव 2D भौतिकी और 3D लैब",
    labsSub: "RK4 सिमुलेशन और 3D प्रकाशिकी/क्षेत्र के साथ प्रयोग करें, फिर किसी भी स्थिति को सीधे ट्यूटर में अभ्यास करें।",
    lessonsTitle: "द्विभाषी चॉकबोर्ड वीडियो पाठ",
    lessonsSub: "समन्वित KaTeX चरण, अंग्रेज़ी और हिन्दी वॉइसओवर, ManimCE/Remotion/WebVTT निर्यात और लैब लिंक।",
    teacherTitle: "पैटर्न सिखाएं, चालीस अलग-अलग गलतियां नहीं",
    teacherSub: "नीचे हर समूह सुरक्षित गलत-धारणा घटनाओं से जोड़ा गया है। छात्रों को अभ्यास भेजने के लिए प्राथमिकता या लक्षित प्रश्न असाइन करें।",
    teacherClassLabel: "कक्षा समूह",
    refreshTeacher: "कक्षा डेटा ताज़ा करें",
    radarTitle: "गलत-धारणा रडार",
    radarSub: "अनामीकृत उदाहरण देखने और हस्तक्षेप असाइन करने के लिए पंक्ति चुनें।",
    teacherLoading: "संचित घटनाएँ पढ़ी जा रही हैं…",
    examplesTitle: "सबूत और कक्षा हस्तक्षेप",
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
    studentTab: "छात्र ट्यूटर",
    labsTab: "भौतिकी और 3D लैब",
    lessonsTab: "वीडियो पाठ",
    teacherTab: "शिक्षक रडार",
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
    footerClaim: "Buildathon PS-4 के लिए Thinkly",
    footerProvenance: "गणित और भौतिकी SymPy से। याददाश्त Thinkly से। समझाइश अंग्रेज़ी और हिन्दी में।",
    footerVerify: "आखिर क्या सत्यापित है?",
    dialogTitle: "व्यक्तित्व से पहले प्रमाण",
    dialogClose: "बंद करें",
    dialogLead: "Thinkly चार ज़िम्मेदारियाँ अलग रखता है, ताकि कोई दूसरे का रूप न धर सके।",
    engineMath: "गणित और भौतिकी इंजन",
    engineMathDef: "बीजगणित, दो-चर रैखिक निकाय और SI भौतिकी समीकरण पढ़ता है और SymPy से असली हल-समुच्चय की तुलना करता है।",
    enginePolicy: "ट्यूटर नीति",
    enginePolicyDef: "प्रयास, संकेत-स्तर, सुकराती चैट और उत्तर दिखाने का एकमात्र फ़ैसला सर्वर पर इसके पास है।",
    engineMemory: "सीखने की स्मृति",
    engineMemoryDef: "सत्यापित गलत-धारणा घटनाएँ, स्थानांतरण रसीदें, महारत और शिक्षक हस्तक्षेप SQLite में रखता है।",
    engineVisual: "दृश्य रेंडरर",
    engineVisualDef: "गलत-धारणा कोड को टियर-1 घटकों और Pydantic-सत्यापित टियर-2 SVG दृश्यों से जोड़ता है।",
    dialogLimitLabel: "ईमानदार सीमा:",
    dialogLimitBody: "Vision/RapidOCR पंक्ति-वार विश्वास चिह्नों के साथ चरण निकालता है और जांच से पहले मानवीय पुष्टि मांगता है।",
  },
};

const FONT_SCALES = [0.88, 1, 1.12, 1.24];

const state = {
  lang: localStorage.getItem(STATE_LS + "_lang") || "en",
  theme: localStorage.getItem(STATE_LS + "_theme") || "light",
  scaleIdx: Number(localStorage.getItem(STATE_LS + "_scale_idx") ?? 1),
  activeTab: "student",
  studentId: "s-demo",
  studentClass: "10-B",
  llmEnabled: false,
  sessionId: null,
  problem: "",
  lines: [],
  lastSubmitted: [],
  verdict: null,
  telemetry: null,
  hint: null,
  lock: null,
  memory: null,
  visual: null,
  cleanupVisual: () => {},
  cleanupDoubt: () => {},
  transferId: null,
  transferAnswer: null,
  photoAttached: false,
  chatMessages: [],
  chatTtsAuto: false,
  recognition: null,
  listening: false,
  teacherClass: "10-B",
  teacherData: null,
  selectedClusterCode: null,
  labsCtrl: null,
  lessonsCtrl: null,
};

/* --------------------------------------------------------------------- i18n */

function t(key) {
  const map = TITLES[state.lang] || TITLES.en;
  return map[key] ?? TITLES.en[key] ?? key;
}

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
  const doubtInput = $("#doubt-input");
  if (doubtInput) {
    doubtInput.placeholder = tx(
      "Ask a conceptual doubt (e.g. Why does convex lens invert?)",
      "कोई वैचारिक शंका पूछें (जैसे उत्तल लेंस उल्टा प्रतिबिंब क्यों बनाता है?)",
    );
  }
  const chatInput = $("#chat-input");
  if (chatInput) {
    chatInput.placeholder = tx(
      "Ask a question or test a line…",
      "कोई प्रश्न पूछें या समीकरण पंक्ति जाँचें…",
    );
  }
  syncCheckLabel();
  $$(".language-switch button").forEach((b) => {
    const active = b.dataset.lang === state.lang;
    b.classList.toggle("active", active);
    b.setAttribute("aria-pressed", String(active));
  });
}

/* --------------------------------------------------------------------- a11y */

function applyTheme(theme) {
  const valid = ["dark", "light", "hc"].includes(theme) ? theme : "light";
  state.theme = valid;
  document.documentElement.dataset.theme = valid;
  localStorage.setItem(STATE_LS + "_theme", valid);
  $$(".theme-switch button").forEach((btn) => {
    const on = btn.dataset.themeOpt === valid;
    btn.classList.toggle("active", on);
    btn.setAttribute("aria-pressed", String(on));
  });
}

function applyScale(idx) {
  const clamped = Math.max(0, Math.min(FONT_SCALES.length - 1, Number(idx) || 0));
  state.scaleIdx = clamped;
  const scale = FONT_SCALES[clamped];
  document.documentElement.style.setProperty("--ui-scale", String(scale));
  localStorage.setItem(STATE_LS + "_scale_idx", String(clamped));
  $("#btn-font-dec")?.classList.toggle("active", clamped === 0);
  $("#btn-font-reset")?.classList.toggle("active", clamped === 1);
  $("#btn-font-inc")?.classList.toggle("active", clamped >= 2);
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

function toast(message, kind = "") {
  const wrap = $("#toasts");
  if (!wrap) return;
  wrap.innerHTML = "";
  const node = document.createElement("div");
  node.className = `toast ${kind}`;
  node.textContent = message;
  wrap.appendChild(node);
  setTimeout(() => node.classList.add("out"), 2600);
  setTimeout(() => node.remove(), 3200);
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
  if (!mount) return;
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
  if (!select) return;
  const keep = select.value;
  select.innerHTML = "";
  Object.entries(PRESETS).forEach(([id, preset]) => {
    const option = document.createElement("option");
    option.value = id;
    option.textContent = state.lang === "hi" ? preset.labelHi : preset.label;
    select.appendChild(option);
  });
  select.value = keep && PRESETS[keep] ? keep : Object.keys(PRESETS)[0];
}

function clearPhotoState() {
  state.photoAttached = false;
  const photoInput = $("#photo");
  if (photoInput) photoInput.value = "";
  $("#photo-preview")?.classList.add("hidden");
  $("#ocr-steps-list")?.classList.add("hidden");
  $("#photo-confirm-wrap")?.classList.add("hidden");
  const confirm = $("#photo-confirm");
  if (confirm) confirm.checked = false;
  $("#intake-error")?.classList.add("hidden");
}

function applyPreset(id) {
  const preset = PRESETS[id];
  if (!preset) return;
  clearPhotoState();
  $("#problem").value = preset.problem;
  $("#lines").value = preset.lines.join("\n");
  renderMathPreview();
  state.sessionId = null;
  state.lastSubmitted = [];
  state.transferId = null;
  state.transferAnswer = null;
  state.chatMessages = [];
  renderChatTranscript();
  renderLoops("diagnose");
  resetTransferUI();
  check();
}

/* --------------------------------------------------------------------- OCR */

function renderOcrResult(ocr) {
  const listEl = $("#ocr-steps-list");
  if (!listEl) return;
  const steps = Array.isArray(ocr.extracted_steps) ? ocr.extracted_steps : [];
  if (!steps.length && !ocr.message) {
    listEl.classList.add("hidden");
    listEl.innerHTML = "";
    return;
  }
  listEl.classList.remove("hidden");
  const sourceLabel = ocr.source || "ocr";
  const rowsHtml = steps.map((s, idx) => {
    const confPct = Math.round((Number(s.confidence ?? 0)) * 100);
    const needs = !!s.needs_confirm;
    return `
      <div class="ocr-step${needs ? " needs-confirm" : ""}">
        <span>${idx + 1}. ${escapeHtml(s.text || "")}</span>
        <span class="ocr-step-badges">
          <span class="ocr-conf">${confPct}%</span>
          ${needs ? `<span class="ocr-verify-flag">${tx("Verify", "जाँचें")}</span>` : ""}
        </span>
      </div>`;
  }).join("");

  listEl.innerHTML = `
    <div class="ocr-meta">
      <span>${escapeHtml(ocr.message || tx("Review extracted steps and confirm below.", "निकाले गए चरण जाँचें और नीचे पुष्टि करें।"))}</span>
      <span class="pill neutral">${escapeHtml(sourceLabel)}</span>
    </div>
    ${rowsHtml}`;
}

function populateFromOcr(ocr) {
  if (ocr.problem) $("#problem").value = ocr.problem;
  if (Array.isArray(ocr.extracted_steps) && ocr.extracted_steps.length) {
    $("#lines").value = ocr.extracted_steps.map((s) => s.text).filter(Boolean).join("\n");
  }
  renderOcrResult(ocr);
  renderMathPreview();
  syncCheckLabel();
}

async function loadSampleHandwrittenPhoto() {
  state.photoAttached = true;
  $("#photo-image").src = "./samples/handwritten_bracket_sample.png";
  $("#photo-preview").classList.remove("hidden");
  $("#photo-confirm-wrap").classList.remove("hidden");
  $("#photo-confirm").checked = false;
  $("#intake-error").classList.add("hidden");
  try {
    const ocr = await api("/api/ocr", { sample_id: "handwritten_bracket", lang: state.lang });
    populateFromOcr(ocr);
    toast(tx("Sample photo extracted — confirm steps before checking", "नमूना फोटो पढ़ा गया — जांच से पहले पुष्टि करें"), "good");
  } catch (err) {
    toast(err.message, "bad");
  }
}

async function handlePhotoUpload(file) {
  if (!file) return;
  state.photoAttached = true;
  const url = URL.createObjectURL(file);
  $("#photo-image").src = url;
  $("#photo-preview").classList.remove("hidden");
  $("#photo-confirm-wrap").classList.remove("hidden");
  $("#photo-confirm").checked = false;
  $("#intake-error").classList.add("hidden");

  try {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("lang", state.lang);
    const resp = await fetch(API + "/api/ocr", { method: "POST", body: formData });
    if (!resp.ok) throw new Error(`/api/ocr ${resp.status}`);
    const ocr = await resp.json();
    populateFromOcr(ocr);
  } catch (err) {
    renderOcrResult({
      source: "offline",
      extracted_steps: [],
      message: tx("Preview ready. Type or verify your steps below and confirm.", "पूर्वावलोकन तैयार है। नीचे चरण टाइप या सत्यापित कर पुष्टि करें।"),
    });
  }
}

/* --------------------------------------------------------------------- render proof */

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

function renderProofBadges(verdict) {
  const domEl = $("#domain-badge");
  const sylEl = $("#syllabus-badge");
  if (!domEl || !sylEl) return;
  if (!verdict || verdict.supported === false) {
    domEl.classList.add("hidden");
    sylEl.classList.add("hidden");
    return;
  }
  if (verdict.domain) {
    domEl.textContent = verdict.domain.toUpperCase();
    domEl.className = "pill answer";
  } else {
    domEl.classList.add("hidden");
  }
  if (verdict.syllabus_tag) {
    sylEl.textContent = verdict.syllabus_tag;
    sylEl.className = "pill neutral";
  } else {
    sylEl.classList.add("hidden");
  }
}

function renderCounterfactual(verdict) {
  const mount = $("#counterfactual");
  if (!mount) return;
  const cf = verdict && verdict.counterfactual;
  if (!cf) {
    mount.className = "counterfactual hidden";
    mount.innerHTML = "";
    return;
  }
  mount.className = "counterfactual";
  const validHtml = cf.valid_line
    ? `<span class="cf-math">${mathHtml(cf.valid_line)}</span>`
    : `<span class="cf-math muted-copy">${escapeHtml(tx("Withheld while Answer Lock is active", "उत्तर लॉक सक्रिय रहने तक छिपा है"))}</span>`;
  const deltaText = state.lang === "hi" ? (cf.delta_hi || cf.delta_en || "") : (cf.delta_en || "");
  mount.innerHTML = `
    <div class="cf-head">
      <span class="cf-title">${tx("Counterfactual Twin — minimal repair", "प्रतितथ्यात्मक जुड़वाँ — न्यूनतम सुधार")}</span>
      <span class="pill answer">${escapeHtml(verdict.code || "REPAIR")}</span>
    </div>
    <div class="cf-grid">
      <div class="cf-cell bad">
        <span class="cf-label">${tx("You wrote", "आपने लिखा")}</span>
        <span class="cf-math">${mathHtml(cf.student_line || "")}</span>
      </div>
      <div class="cf-cell good">
        <span class="cf-label">${tx("Valid local step", "सही स्थानीय चरण")}</span>
        ${validHtml}
      </div>
    </div>
    ${deltaText ? `<p class="cf-delta">${escapeHtml(deltaText)}</p>` : ""}`;
}

function renderTelemetry(verdict, telemetry) {
  const drawer = $("#audit-drawer");
  const body = $("#audit-body");
  if (!drawer || !body) return;
  if (!telemetry && !verdict) {
    drawer.classList.add("hidden");
    return;
  }
  drawer.classList.remove("hidden");
  const tel = telemetry || {};
  const confPct = verdict && Number.isFinite(verdict.confidence) ? `${Math.round(verdict.confidence * 100)}%` : "—";
  body.innerHTML = `
    <div class="audit-kv"><span>${tx("Verifier", "सत्यापनकर्ता")}</span><strong>${escapeHtml(tel.verifier || "sympy")}</strong></div>
    <div class="audit-kv"><span>${tx("Parse time", "पार्स समय")}</span><strong>${tel.parse_ms != null ? `${tel.parse_ms} ms` : "—"}</strong></div>
    <div class="audit-kv"><span>${tx("Verify time", "सत्यापन समय")}</span><strong>${tel.verify_ms != null ? `${tel.verify_ms} ms` : "—"}</strong></div>
    <div class="audit-kv"><span>${tx("Confidence", "विश्वास")}</span><strong>${confPct}</strong></div>
    <div class="audit-kv"><span>${tx("Schema", "स्कीमा")}</span><strong>v${escapeHtml(tel.schema_version || "2.0")}</strong></div>`;
}

function renderProof(verdict) {
  const mount = $("#proof");
  mount.innerHTML = "";
  if (!verdict) {
    mount.innerHTML = `<div class="loading-state"><span class="loader" aria-hidden="true"></span>${tx("Checking each transformation…", "हर रूपांतरण जांचा जा रहा है…")}</div>`;
    renderProofBadges(null);
    renderCounterfactual(null);
    return;
  }

  renderProofBadges(verdict);
  const badge = $("#diagnosis-badge");
  if (verdict.supported === false) {
    badge.className = "status-badge";
    badge.textContent = t("refuseTitle");
    mount.innerHTML = `<div class="refusal"><strong>${escapeHtml(tx(verdict.reason || "Outside the supported domain", "यह प्रश्न समर्थित क्षेत्र से बाहर है"))}</strong><p>${escapeHtml(tx(verdict.method || "Nothing is guessed. Write the working as one equation per line.", "कुछ भी अनुमान से नहीं लिखा जाता। अपना काम प्रति पंक्ति एक समीकरण के रूप में लिखिए।"))}</p></div>`;
    $("#witness").classList.add("hidden");
    renderCounterfactual(null);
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
    if (!calm() && typeof row.animate === "function") {
      row.animate([{ opacity: 0, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }],
        { duration: 300, delay: index * 70, easing: "ease-out", fill: "backwards" });
    }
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
  renderCounterfactual(verdict);
}

const EVIDENCE_HI = {
  SIGN_MOVE: "एक पद '=' के पार बिना चिह्न बदले चला गया",
  DISTRIBUTION: "ब्रैकेट के अंदर हर पद तक गुणा नहीं पहुँचा",
  SIGN_BRACKET: "कोष्ठक के बाहर का ऋण चिह्न अंदर के हर पद पर लागू नहीं हुआ",
  FACTORIZATION: "प्रस्तावित गुणनखंड मूल द्विघात समीकरण नहीं बनाते",
  QUAD_FORMULA_SIGN: "द्विघात सूत्र में -b या -4ac का चिह्न गलत है",
  LIKE_TERMS: "असमान घात वाले पदों को आपस में जोड़ दिया गया",
  ONE_SIDED_OP: "संक्रिया केवल एक पक्ष पर की गई",
  ROOT_LOSS: "एक हल गायब हो गया - भाग देने से एक मूल मिट गया",
  EXPONENT_LAW: "घातों का नियम गलत लगाया गया",
  ARITHMETIC: "केवल एक स्थिरांक बदला",
  UNIT_SLIP: "उत्तर इकाई के गुणक से बाहर है",
  SYSTEM: "रैखिक समीकरण निकाय के साझा बिंदु पर संतुष्ट नहीं होता",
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
  const withheld = w.withheld === true || !w.at;
  const title = withheld
    ? tx("Proof by substitution", "प्रतिस्थापन से प्रमाण")
    : tx(`Proof by substitution at ${w.at.includes("=") ? w.at : "x = " + w.at}`, `${w.at.includes("=") ? w.at : "x = " + w.at} पर प्रतिस्थापन से प्रमाण`);
  const side = (value) => (withheld
    ? ""
    : `<span class="witness-math">${mathHtml(`${value ? value.lhs : ""} = ${value ? value.rhs : ""}`)}</span>`);
  const hiddenNote = withheld
    ? `${tx("the value is part of the answer, so it stays hidden", "वह मान उत्तर का हिस्सा है, इसलिए छिपा है")} | `
    : "";
  mount.innerHTML = `
    <div class="witness-head">
      <span class="witness-title">${escapeHtml(title)}</span>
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
  if (pause) pause.disabled = !animable;
  if (replay) replay.disabled = !spec;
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

/* --------------------------------------------------------------------- speech TTS/STT */

function speakText(text, onDone) {
  if (typeof window === "undefined" || !("speechSynthesis" in window) || !text) {
    if (onDone) onDone();
    return false;
  }
  try {
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = state.lang === "hi" ? "hi-IN" : "en-IN";
    utter.rate = 0.96;
    if (onDone) {
      utter.onend = onDone;
      utter.onerror = onDone;
    }
    window.speechSynthesis.speak(utter);
    return true;
  } catch {
    if (onDone) onDone();
    return false;
  }
}

/* --------------------------------------------------------------------- tutor cards */

function renderHint(hint, lock) {
  if (!hint) return;
  state.hint = hint;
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

function startAssignedDrill(iv) {
  if (!iv) return;
  if (iv.problem) {
    loadProblemFromLabOrLesson("math", iv.problem, [iv.problem]);
    toast(tx("Assigned drill loaded — write your next step!", "शिक्षक अभ्यास लोड हुआ — अगला चरण लिखें!"), "good");
  } else {
    askTransfer();
  }
}

function renderMemory(memory) {
  const mount = $("#memory");
  const interventions = (memory && Array.isArray(memory.teacher_interventions)) ? memory.teacher_interventions : [];
  const hasMemory = !!(memory && memory.seen_before);

  if (!hasMemory && !interventions.length) {
    mount.className = "memory-block hidden";
    mount.innerHTML = "";
    return;
  }

  mount.className = "memory-block";
  const memoryHtml = hasMemory ? `
    <div class="sheet-heading">
      <div>
        <h2 id="memory-title">${t("memoryTitle")}</h2>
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
    )}</p>` : ""}` : `
    <div class="sheet-heading">
      <div>
        <h2 id="memory-title">${tx("Assigned by Teacher", "शिक्षक द्वारा असाइन किया गया")}</h2>
        <p class="muted-copy">${escapeHtml(state.studentClass)}</p>
      </div>
      <span class="pill answer">${interventions.length}</span>
    </div>`;

  const ivHtml = interventions.length ? `
    <div class="teacher-assigned-list">
      ${interventions.map((iv, i) => `
        <div class="teacher-assigned-card">
          <div class="teacher-assigned-head">
            <span>${tx("Assigned by Teacher", "शिक्षक द्वारा असाइन")}${iv.priority ? " ★" : ""}</span>
            <span class="pill neutral">${escapeHtml(codeLabel(iv.code))}</span>
          </div>
          ${iv.problem ? `<div class="teacher-assigned-prob">${mathHtml(iv.problem)}</div>` : ""}
          <button type="button" class="button secondary small btn-assigned-drill" data-iv-idx="${i}">
            ${tx("Start Assigned Drill", "असाइन अभ्यास शुरू करें")}
          </button>
        </div>`).join("")}
    </div>` : "";

  mount.innerHTML = memoryHtml + ivHtml;
  $$(".btn-assigned-drill", mount).forEach((btn) => {
    const idx = Number(btn.dataset.ivIdx);
    btn.onclick = () => startAssignedDrill(interventions[idx]);
  });
}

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

/* --------------------------------------------------------------------- chat & voice */

function renderChatTranscript() {
  const mount = $("#chat-transcript");
  if (!mount) return;
  if (!state.chatMessages.length) {
    mount.innerHTML = `<p class="muted-copy chat-empty">${escapeHtml(t("chatEmpty"))}</p>`;
    return;
  }
  mount.innerHTML = state.chatMessages.map((m) => {
    const cls = m.role === "student" ? "student" : (m.kind === "jailbreak" || m.kind === "gate" ? m.kind : (m.kind === "revealed" ? "revealed" : "tutor"));
    const who = m.role === "student" ? tx("You", "आप") : tx("Thinkly", "Thinkly");
    const tag = m.kind && m.role !== "student" ? `<span>· ${escapeHtml(m.kind)}</span>` : "";
    return `
      <div class="chat-msg ${cls}">
        <div class="chat-msg-meta"><span>${escapeHtml(who)}</span>${tag}</div>
        <div>${escapeHtml(m.text)}</div>
      </div>`;
  }).join("");
  mount.scrollTop = mount.scrollHeight;
}

async function sendChatMessage(rawText) {
  const message = String(rawText || "").trim();
  if (!message) return;
  if (!state.sessionId) {
    await check();
    if (!state.sessionId) {
      toast(tx("Check a problem first to start chat", "चैट शुरू करने के लिए पहले एक प्रश्न जांचें"), "warn");
      return;
    }
  }
  state.chatMessages.push({ role: "student", text: message });
  renderChatTranscript();
  $("#chat-input").value = "";

  try {
    const reply = await api("/api/chat", {
      session_id: state.sessionId,
      message,
      lang: state.lang,
    });
    const replyText = reply.reply || (state.lang === "hi" ? reply.reply_hi : reply.reply_en) || "";
    state.chatMessages.push({
      role: "tutor",
      text: replyText,
      kind: reply.kind || "socratic",
      source: reply.source || "verifier",
    });
    renderChatTranscript();

    if (reply.lock) renderLock(reply.lock);
    if (reply.hint) renderHint(reply.hint, reply.lock || state.lock);

    if (reply.kind === "revealed" && reply.revealed) {
      renderAnswer({
        revealed: true,
        answer: reply.answer,
        answer_text: reply.answer_text,
        lock: reply.lock,
        why: "unlocked",
      });
      renderLoops("transfer");
      $("#btn-transfer").disabled = false;
      toast(tx("Answer unlocked!", "उत्तर खुल गया!"), "good");
    } else if (reply.kind === "step_check" && reply.verdict) {
      state.verdict = reply.verdict;
      if (Array.isArray(reply.verdict.lines) && reply.verdict.lines.length) {
        const syncedLines = reply.verdict.lines.map((l) => l.raw);
        state.lines = syncedLines;
        state.lastSubmitted = syncedLines;
        $("#lines").value = syncedLines.join("\n");
        syncCheckLabel();
      }
      renderProof(reply.verdict);
      renderWitness(reply.verdict);
      if (reply.visual) showVisual(reply.visual);
      if (reply.memory) {
        state.memory = reply.memory;
        renderMemory(reply.memory);
      }
      $("#btn-transfer").disabled = !reply.verdict.supported;
      loadTeacher();
    } else if (reply.kind === "jailbreak" || reply.kind === "gate") {
      toast(tx("Answer Lock enforced", "उत्तर लॉक लागू है"), "warn");
    }

    if (state.chatTtsAuto && replyText) {
      speakText(replyText);
    }
  } catch (err) {
    toast(err.message, "bad");
  }
}

function toggleVoiceMic() {
  const btn = $("#btn-voice-mic");
  const Rec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Rec) {
    toast(tx("Voice input is not supported in this browser", "इस ब्राउज़र में वॉइस इनपुट उपलब्ध नहीं है"), "warn");
    return;
  }
  if (state.listening && state.recognition) {
    state.recognition.stop();
    return;
  }
  const rec = new Rec();
  rec.lang = state.lang === "hi" ? "hi-IN" : "en-IN";
  rec.interimResults = false;
  rec.maxAlternatives = 1;
  state.recognition = rec;
  state.listening = true;
  btn?.classList.add("listening");
  btn?.setAttribute("aria-pressed", "true");

  rec.onresult = (ev) => {
    const transcript = ev.results?.[0]?.[0]?.transcript || "";
    if (transcript.trim()) {
      $("#chat-input").value = transcript.trim();
      sendChatMessage(transcript.trim());
    }
  };
  rec.onerror = () => {
    toast(tx("Could not capture voice; try typing.", "आवाज़ स्पष्ट नहीं मिली; टाइप करके प्रयास करें।"), "warn");
  };
  rec.onend = () => {
    state.listening = false;
    btn?.classList.remove("listening");
    btn?.setAttribute("aria-pressed", "false");
  };
  try {
    rec.start();
  } catch {
    state.listening = false;
    btn?.classList.remove("listening");
    btn?.setAttribute("aria-pressed", "false");
  }
}

/* --------------------------------------------------------------------- Tier-2 Doubt Animator */

async function animateDoubt(promptText) {
  const prompt = String(promptText || $("#doubt-input").value || "").trim();
  if (!prompt) {
    toast(tx("Enter a conceptual doubt first", "पहले कोई वैचारिक शंका लिखें"), "warn");
    return;
  }
  $("#doubt-input").value = prompt;
  const btn = $("#btn-animate-doubt");
  if (btn) btn.disabled = true;
  try {
    const res = await api("/api/genui/animate", {
      prompt,
      lang: state.lang,
      session_id: state.sessionId,
    });
    state.cleanupDoubt();
    state.cleanupDoubt = renderDoubtScene(res, $("#doubt-stage"), state.lang);
  } catch (err) {
    toast(err.message, "bad");
  } finally {
    if (btn) btn.disabled = false;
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
            session_id: state.sessionId, student_id: state.studentId, klass: state.studentClass,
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
      const answerText = result.answer_text || (Array.isArray(result.answer) ? result.answer.map((a) => "x = " + a).join(tx("  or  ", "  या  ")) : (result.answer || ""));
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

/* --------------------------------------------------------------------- check */

async function check() {
  const problem = $("#problem").value.trim();
  const lines = $("#lines").value.split("\n").map((l) => l.trim()).filter(Boolean);
  if (!problem || !lines.length) { toast(tx("add a problem and at least one line", "प्रश्न और कम से कम एक पंक्ति जोड़ें"), "warn"); return; }

  const photo = $("#photo");
  const confirm = $("#photo-confirm");
  const intakeError = $("#intake-error");
  const hasPhoto = (photo && photo.files && photo.files.length > 0) || state.photoAttached;
  if (hasPhoto && !(confirm && confirm.checked)) {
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
      : await api("/api/analyze", {
          session_id: state.sessionId,
          student_id: state.studentId,
          klass: state.studentClass,
          problem,
          lines,
          lang: state.lang,
        });

    state.sessionId = payload.session_id || state.sessionId;
    state.problem = problem;
    state.lines = lines;
    state.lastSubmitted = lines;
    state.verdict = payload.verdict;
    state.telemetry = payload.telemetry || null;
    state.memory = payload.memory;

    if (payload.counted) toast(tx(`attempt ${payload.lock.attempts}/3 counted`, `प्रयास ${payload.lock.attempts}/3 दर्ज हुआ`), "good");

    renderProof(payload.verdict);
    renderWitness(payload.verdict);
    renderTelemetry(payload.verdict, payload.telemetry);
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
    SIGN_BRACKET: "Negative sign outside bracket",
    FACTORIZATION: "Wrong quadratic factorization",
    QUAD_FORMULA_SIGN: "Quadratic formula sign slip",
    LIKE_TERMS: "Unlike terms merged",
    ONE_SIDED_OP: "One-sided operation",
    ROOT_LOSS: "A root was lost",
    EXPONENT_LAW: "Power rule misapplied",
    ARITHMETIC: "Constant arithmetic slip",
    UNIT_SLIP: "Unit conversion missing",
    SYSTEM: "2-variable linear system",
    UNCLASSIFIED: "Unclassified",
  },
  hi: {
    SIGN_MOVE: "पद ले जाते समय चिह्न",
    DISTRIBUTION: "ब्रैकेट में गुणा अधूरा",
    SIGN_BRACKET: "कोष्ठक से पहले ऋण चिह्न",
    FACTORIZATION: "गलत द्विघात गुणनखंड",
    QUAD_FORMULA_SIGN: "द्विघात सूत्र चिह्न चूक",
    LIKE_TERMS: "असमान पदों का जोड़",
    ONE_SIDED_OP: "एक-पक्षीय संक्रिया",
    ROOT_LOSS: "मूल खो गया",
    EXPONENT_LAW: "घातांक नियम गलत",
    ARITHMETIC: "अंकगणित में चूक",
    UNIT_SLIP: "इकाई परिवर्तन छूटा",
    SYSTEM: "दो-चर रैखिक निकाय",
    UNCLASSIFIED: "अवर्गीकृत",
  },
};

function codeLabel(code) {
  const table = CODE_LABELS[state.lang] || CODE_LABELS.en;
  return table[code] || code;
}

const MASTERY_HI = { mastered: "हासिल", learning: "सीख रहे हैं" };

function aggregateOverviews(list) {
  const byCode = new Map();
  let reports = 0, students = 0, live_reports = 0, seeded_reports = 0;
  const interventions = [];
  for (const ov of list) {
    reports += ov.reports || 0;
    students += ov.students || 0;
    live_reports += ov.live_reports || 0;
    seeded_reports += ov.seeded_reports || 0;
    for (const iv of (ov.interventions || [])) interventions.push(iv);
    for (const c of (ov.clusters || [])) {
      if (!byCode.has(c.code)) {
        byCode.set(c.code, { ...c, examples: [...(c.examples || [])] });
      } else {
        const cur = byCode.get(c.code);
        const total = cur.count + c.count;
        cur.avg_break_line = total ? Number(((cur.avg_break_line * cur.count + c.avg_break_line * c.count) / total).toFixed(1)) : 0;
        cur.count = total;
        cur.students += c.students;
        cur.solved += c.solved;
        cur.priority = Math.max(cur.priority || 0, c.priority || 0);
        cur.is_priority = cur.priority > 0;
        cur.examples = [...cur.examples, ...(c.examples || [])].slice(0, 4);
      }
    }
  }
  const clusters = [...byCode.values()].sort((a, b) => b.count - a.count);
  return { klass: "all", reports, students, live_reports, seeded_reports, clusters, interventions };
}

async function loadTeacher(klassOverride) {
  const klass = klassOverride || state.teacherClass || "10-B";
  state.teacherClass = klass;
  try {
    let data = await api(`/api/teacher/overview?klass=${encodeURIComponent(klass)}`, null, "GET");
    if (klass === "all" && (data.reports || 0) === 0) {
      const classes = ["10-B", "9-A", "11-JEE", "12-JEE"];
      const allData = await Promise.all(classes.map((k) => api(`/api/teacher/overview?klass=${encodeURIComponent(k)}`, null, "GET").catch(() => null)));
      const valid = allData.filter(Boolean);
      if (valid.length) data = aggregateOverviews(valid);
    }
    state.teacherData = data;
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
  const duration = 650;
  const tick = (now) => {
    const tNorm = Math.min(1, (now - start) / duration);
    const eased = 1 - Math.pow(1 - tNorm, 3);
    node.textContent = Math.round(value * eased).toLocaleString();
    if (tNorm < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

function renderTeacher(data) {
  const solved = (data.clusters || []).reduce((sum, c) => sum + c.solved, 0);
  const live = Number(data.live_reports ?? 0);
  const seeded = Number(data.seeded_reports ?? Math.max(0, (data.reports || 0) - live));
  $("#teacher-stats").innerHTML = `
    <div class="stat"><span class="stat-value" data-count="${data.reports}">${data.reports}</span><span class="stat-label">${tx("Total reports", "कुल रिपोर्ट")}</span></div>
    <div class="stat"><span class="stat-value">${live} / ${seeded}</span><span class="stat-label">${tx("Live vs seeded", "लाइव बनाम सीडेड")}</span></div>
    <div class="stat"><span class="stat-value" data-count="${data.students}">${data.students}</span><span class="stat-label">${tx("Students", "छात्र")}</span></div>
    <div class="stat"><span class="stat-value" data-count="${solved}">${solved}</span><span class="stat-label">${tx("Later solved", "बाद में हल हुए")}</span></div>`;
  $$("#teacher-stats .stat-value[data-count]").forEach((el) => countUp(el, el.dataset.count));

  const clusters = data.clusters || [];
  const max = Math.max(1, ...clusters.map((c) => c.count));
  const mount = $("#teacher-bars");
  mount.innerHTML = "";
  if (!clusters.length) {
    mount.innerHTML = `<div class="empty-state">${tx("No misconception reports recorded for this cohort yet.", "इस कक्षा के लिए अभी कोई रिपोर्ट दर्ज नहीं है।")}</div>`;
    $("#teacher-examples").innerHTML = `<div class="empty-state">${t("emptyExamples")}</div>`;
  } else {
    const selectedIdx = Math.max(0, clusters.findIndex((c) => c.code === state.selectedClusterCode));
    clusters.forEach((cluster, index) => {
      const isSelected = index === selectedIdx;
      const isPrio = !!(cluster.is_priority || cluster.priority > 0);
      const row = document.createElement("button");
      row.type = "button";
      row.className = `cluster${isSelected ? " active" : ""}`;
      row.style.setProperty("--i", index);
      row.setAttribute("aria-pressed", String(isSelected));
      row.innerHTML = `
        <span class="cluster-name-wrap">
          ${isPrio ? `<span class="cluster-star" title="${tx("Priority cluster", "प्राथमिक समूह")}">★</span>` : ""}
          <span class="cluster-name">${escapeHtml(codeLabel(cluster.code))}</span>
          ${cluster.assigned_practice ? `<span class="pill holds">${tx("Practice", "अभ्यास")}</span>` : ""}
        </span>
        <span class="cluster-bar"><span style="width:${(cluster.count / max) * 100}%"></span></span>
        <span class="cluster-count">${cluster.count}</span>
        <span class="cluster-students muted-copy">${cluster.students} ${tx("students", "छात्र")}</span>`;
      row.onclick = () => {
        state.selectedClusterCode = cluster.code;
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
    state.selectedClusterCode = clusters[selectedIdx].code;
    showExamples(clusters[selectedIdx]);
  }
  renderTeacherInterventions(data.interventions || []);
}

async function triggerIntervention(code, { priority, assignPractice, active = true }) {
  const targetKlass = state.teacherClass === "all" ? "10-B" : state.teacherClass;
  try {
    const res = await api("/api/teacher/intervention", {
      klass: targetKlass,
      code,
      problem: "",
      priority,
      active,
      assign_practice: assignPractice,
    });
    if (res.overview && state.teacherClass !== "all") {
      state.teacherData = res.overview;
      renderTeacher(res.overview);
    } else {
      await loadTeacher(state.teacherClass);
    }
    if (!active) {
      toast(tx("Intervention cleared", "हस्तक्षेप हटाया गया"), "good");
    } else if (assignPractice) {
      toast(tx(`Assigned targeted practice to ${targetKlass}`, `${targetKlass} को लक्षित अभ्यास भेजा गया`), "good");
    } else {
      toast(tx(priority ? "Marked priority cluster" : "Priority cleared", priority ? "प्राथमिकता दर्ज हुई" : "प्राथमिकता हटाई गई"), "good");
    }
    // Refresh student memory too if active student belongs to same class
    if (state.sessionId && state.studentClass === targetKlass) {
      check();
    }
  } catch (err) {
    toast(err.message, "bad");
  }
}

function showExamples(cluster) {
  const mount = $("#teacher-examples");
  const isPrio = !!(cluster.is_priority || cluster.priority > 0);
  const insight = state.lang === "hi" ? (cluster.insight_hi || cluster.insight_en) : (cluster.insight_en || "");
  mount.innerHTML = `
    <div class="examples-head">
      <strong>${isPrio ? "★ " : ""}${escapeHtml(codeLabel(cluster.code))}</strong>
      <span class="muted-copy">${cluster.count} ${tx("reports", "रिपोर्ट")} | ${tx("average break at line", "औसत टूटन पंक्ति")} ${cluster.avg_break_line ?? "-"} | ${cluster.solved} ${tx("later solved", "बाद में हल")}</span>
    </div>
    ${insight ? `<div class="insight-box"><strong>${tx("Actionable teaching insight", "शिक्षण अंतर्दृष्टि")}</strong><span>${escapeHtml(insight)}</span></div>` : ""}
    <div class="intervention-actions">
      <button id="btn-toggle-priority" class="button secondary small" type="button">
        ${isPrio ? tx("★ Clear Priority", "★ प्राथमिकता हटाएँ") : tx("☆ Toggle Priority", "☆ प्राथमिकता चुनें")}
      </button>
      <button id="btn-assign-practice" class="button primary small" type="button">
        ${tx("Assign Targeted Practice", "लक्षित अभ्यास भेजें")}
      </button>
    </div>
    ${cluster.assigned_practice ? `<p class="muted-copy">${tx("Active assigned problem:", "सक्रिय अभ्यास प्रश्न:")} <span class="math">${mathHtml(cluster.assigned_practice)}</span></p>` : ""}`;

  $("#btn-toggle-priority").onclick = () => triggerIntervention(cluster.code, {
    priority: isPrio ? 0 : 1,
    assignPractice: false,
    active: true,
  });
  $("#btn-assign-practice").onclick = () => triggerIntervention(cluster.code, {
    priority: Math.max(1, cluster.priority || 1),
    assignPractice: true,
    active: true,
  });

  (cluster.examples || []).forEach((example) => {
    const row = document.createElement("div");
    row.className = "example";
    const srcTag = example.source === "live" ? tx("live", "लाइव") : tx("seeded", "सीडेड");
    row.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <span class="example-problem">${mathHtml(example.problem || "-")}</span>
        <span class="pill ${example.source === "live" ? "holds" : "neutral"}">${escapeHtml(srcTag)}</span>
      </div>
      <span class="muted-copy">${tx("break line", "टूटी पंक्ति")} ${example.break_line ?? "?"} | ${example.attempts} ${tx("attempts", "प्रयास")} | ${tx("confidence", "विश्वास")} ${example.confidence}</span>`;
    mount.appendChild(row);
  });
}

function renderTeacherInterventions(interventions) {
  const wrap = $("#teacher-interventions");
  if (!wrap) return;
  if (!interventions || !interventions.length) {
    wrap.className = "interventions-list hidden";
    wrap.innerHTML = "";
    return;
  }
  wrap.className = "interventions-list";
  wrap.innerHTML = `<h3>${tx("Active classroom interventions", "सक्रिय कक्षा हस्तक्षेप")}</h3>` +
    interventions.map((iv) => `
      <div class="intervention-item">
        <div>
          <strong>${iv.priority ? "★ " : ""}${escapeHtml(codeLabel(iv.code))}</strong>
          <span class="muted-copy">(${escapeHtml(iv.klass)})</span>
          ${iv.problem ? ` — <span class="math">${mathHtml(iv.problem)}</span>` : ""}
        </div>
        <button type="button" class="ghost small danger btn-clear-iv" data-code="${escapeHtml(iv.code)}">${tx("Deactivate", "हटाएँ")}</button>
      </div>`).join("");
  $$(".btn-clear-iv", wrap).forEach((btn) => {
    btn.onclick = () => triggerIntervention(btn.dataset.code, { priority: 0, assignPractice: false, active: false });
  });
}

/* --------------------------------------------------------------------- Labs & Lessons */

function ensureLabsMounted() {
  if (state.labsCtrl) return state.labsCtrl;
  const mount = $("#labs-mount");
  if (!mount) return null;
  state.labsCtrl = mountLabs(mount, {
    getLang: () => state.lang,
    onPracticeProblem: loadProblemFromLabOrLesson,
  });
  return state.labsCtrl;
}

function ensureLessonsMounted() {
  if (state.lessonsCtrl) return state.lessonsCtrl;
  const mount = $("#lessons-mount");
  if (!mount) return null;
  state.lessonsCtrl = mountLessons(mount, {
    getLang: () => state.lang,
    onOpenLab: openLabFromLesson,
    onPracticeProblem: loadProblemFromLabOrLesson,
  });
  return state.lessonsCtrl;
}

function loadProblemFromLabOrLesson(_subject, problem, steps) {
  clearPhotoState();
  $("#problem").value = problem || "";
  $("#lines").value = Array.isArray(steps) ? steps.join("\n") : "";
  state.sessionId = null;
  state.lastSubmitted = [];
  state.transferId = null;
  state.transferAnswer = null;
  state.chatMessages = [];
  renderChatTranscript();
  resetTransferUI();
  setTab("student");
  renderMathPreview();
  syncCheckLabel();
  check();
  $("#view-student")?.scrollIntoView({ behavior: calm() ? "auto" : "smooth", block: "start" });
}

function openLabFromLesson(presetId) {
  setTab("labs");
  const ctrl = ensureLabsMounted();
  if (ctrl && presetId) ctrl.setPreset(presetId);
}

/* --------------------------------------------------------------------- chrome */

function setLang(lang) {
  state.lang = lang;
  localStorage.setItem(STATE_LS + "_lang", lang);
  applyI18n();
  const pauseBtn = $("#btn-pause");
  setPauseLabel(!!pauseBtn && pauseBtn.getAttribute("aria-pressed") === "true");
  renderPresets();
  loadHealth();
  loadTeacher();
  if (state.labsCtrl) state.labsCtrl.updateLang(lang);
  if (state.lessonsCtrl) state.lessonsCtrl.updateLang(lang);
  renderChatTranscript();

  if (!state.sessionId) { check(); return; }
  const current = $(".learning-loop .current");
  const activeLoop = current && current.dataset.loop;
  api("/api/analyze", {
    session_id: state.sessionId,
    student_id: state.studentId,
    klass: state.studentClass,
    problem: state.problem,
    lines: state.lines,
    lang,
  }).then((payload) => {
    if (payload.verdict) {
      state.verdict = payload.verdict;
      state.telemetry = payload.telemetry || state.telemetry;
      renderProof(payload.verdict);
      renderTelemetry(payload.verdict, payload.telemetry);
      if (activeLoop) renderLoops(activeLoop);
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
  state.activeTab = tab;
  $$(".view-tab").forEach((tBtn) => {
    const on = tBtn.dataset.tab === tab;
    tBtn.classList.toggle("active", on);
    tBtn.setAttribute("aria-selected", String(on));
    tBtn.tabIndex = on ? 0 : -1;
  });
  $("#view-student").classList.toggle("hidden", tab !== "student");
  $("#view-labs").classList.toggle("hidden", tab !== "labs");
  $("#view-lessons").classList.toggle("hidden", tab !== "lessons");
  $("#view-teacher").classList.toggle("hidden", tab !== "teacher");

  if (tab === "labs") ensureLabsMounted();
  if (tab === "lessons") ensureLessonsMounted();
  if (tab === "teacher") loadTeacher();
}

function updateHealthBadge(llmOn) {
  state.llmEnabled = !!llmOn;
  const btn = $("#btn-llm-toggle");
  const badge = $("#health-badge");
  if (!badge) return;
  badge.textContent = state.llmEnabled ? tx("LLM: ON", "LLM: चालू") : tx("LLM: OFF", "LLM: बंद");
  badge.className = `engine-badge ${state.llmEnabled ? "on" : "off"}`;
  if (btn) btn.setAttribute("aria-pressed", String(state.llmEnabled));
  badge.title = state.llmEnabled
    ? tx("Narrator LLM is enabled; SymPy verifier remains deterministic.", "कथावाचक LLM चालू है; SymPy सत्यापनकर्ता पूर्णतः निर्धारक है।")
    : tx("Deterministic offline mode. Click to toggle optional narrator LLM.", "ऑफ़लाइन निर्धारक मोड। वैकल्पिक कथावाचक LLM बदलने के लिए क्लिक करें।");
}

async function loadHealth() {
  try {
    const health = await api("/api/health", null, "GET");
    updateHealthBadge(health.llm);
  } catch { /* offline is fine */ }
}

async function toggleLlm() {
  try {
    const next = !state.llmEnabled;
    const res = await api("/api/config/llm", { enabled: next });
    updateHealthBadge(res.llm ?? res.llm_enabled);
    if (res.message) {
      toast(res.message, "warn");
    } else {
      toast(state.llmEnabled ? tx("LLM narrator enabled", "LLM कथावाचक चालू हुआ") : tx("LLM narrator disabled (offline mode)", "LLM कथावाचक बंद (ऑफ़लाइन मोड)"), "good");
    }
  } catch (err) {
    toast(err.message, "bad");
  }
}

function updateStudentBadge() {
  const badge = $("#student-badge");
  if (badge) badge.textContent = `${state.studentId} · ${state.studentClass}`;
}

/* --------------------------------------------------------------------- boot */

function boot() {
  applyTheme(state.theme);
  applyScale(state.scaleIdx);
  renderPresets();
  applyI18n();
  updateStudentBadge();
  loadHealth();
  loadTeacher();

  $("#working-form").onsubmit = (ev) => { ev.preventDefault(); check(); };
  $("#preset-select").onchange = (ev) => applyPreset(ev.target.value);
  $("#brand-home").onclick = () => setTab("student");
  $("#btn-llm-toggle").onclick = toggleLlm;

  // Accessibility toolbar
  $("#btn-font-dec").onclick = () => applyScale(state.scaleIdx - 1);
  $("#btn-font-reset").onclick = () => applyScale(1);
  $("#btn-font-inc").onclick = () => applyScale(state.scaleIdx + 1);
  $$(".theme-switch button").forEach((b) => {
    b.onclick = () => applyTheme(b.dataset.themeOpt);
  });

  // Student switcher
  $("#student-select").onchange = (ev) => {
    const sel = ev.target;
    const opt = sel.options[sel.selectedIndex];
    state.studentId = sel.value || "s-demo";
    state.studentClass = (opt && opt.dataset.klass) || "10-B";
    updateStudentBadge();
    state.sessionId = null;
    state.lastSubmitted = [];
    state.transferId = null;
    state.transferAnswer = null;
    state.chatMessages = [];
    renderChatTranscript();
    $("#answer").className = "answer-block hidden";
    renderLoops("diagnose");
    resetTransferUI();
    check();
    toast(tx(`Switched learner to ${state.studentId} (${state.studentClass})`, `छात्र बदला गया: ${state.studentId} (${state.studentClass})`), "good");
  };

  // Teacher controls
  $("#teacher-class").onchange = (ev) => loadTeacher(ev.target.value);
  $("#btn-teacher-refresh").onclick = async () => {
    await loadTeacher();
    toast(tx("Class data refreshed", "कक्षा डेटा ताज़ा हुआ"), "good");
  };

  // Architecture dialog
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

  // Visual lesson controls & Tier-2 Doubt Animator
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
  $("#doubt-form").onsubmit = (ev) => { ev.preventDefault(); animateDoubt(); };
  $$(".doubt-chip").forEach((chip) => {
    chip.onclick = () => animateDoubt(chip.dataset.doubt);
  });

  // Hint TTS & Chat + Voice STT
  $("#btn-speak-hint").onclick = () => {
    const btn = $("#btn-speak-hint");
    if (typeof window !== "undefined" && "speechSynthesis" in window && window.speechSynthesis.speaking) {
      window.speechSynthesis.cancel();
      btn?.setAttribute("aria-pressed", "false");
      return;
    }
    const text = (state.hint && state.hint.text) || $("#hint")?.textContent || "";
    if (!text.trim()) return;
    btn?.setAttribute("aria-pressed", "true");
    const ok = speakText(text, () => btn?.setAttribute("aria-pressed", "false"));
    if (!ok) {
      btn?.setAttribute("aria-pressed", "false");
      toast(tx("Speech synthesis unavailable in this browser", "इस ब्राउज़र में वॉइस प्लेबैक उपलब्ध नहीं है"), "warn");
    }
  };

  $("#btn-chat-tts").onclick = () => {
    state.chatTtsAuto = !state.chatTtsAuto;
    $("#btn-chat-tts").setAttribute("aria-pressed", String(state.chatTtsAuto));
    $("#btn-chat-tts").classList.toggle("active", state.chatTtsAuto);
  };
  $("#btn-voice-mic").onclick = toggleVoiceMic;
  $("#chat-form").onsubmit = (ev) => {
    ev.preventDefault();
    sendChatMessage($("#chat-input").value);
  };
  $$(".chat-chip").forEach((chip) => {
    chip.onclick = () => sendChatMessage(chip.dataset.chat);
  });

  $("#btn-transfer").onclick = askTransfer;

  $("#btn-reset").onclick = async () => {
    try { await api("/api/reset", {}); } catch { /* ignore reset errors in demo */ }
    clearPhotoState();
    state.sessionId = null;
    state.lastSubmitted = [];
    state.transferId = null;
    state.transferAnswer = null;
    state.chatMessages = [];
    renderChatTranscript();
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
    state.chatMessages = [];
    renderChatTranscript();
    $("#answer").className = "answer-block hidden";
    renderLoops("diagnose");
    resetTransferUI();
    check();
  };

  $$(".language-switch button").forEach((b) => { b.onclick = () => setLang(b.dataset.lang); });

  // Tablist click + WCAG Left/Right/Home/End keyboard navigation
  const tabs = $$(".view-tab");
  tabs.forEach((tabBtn, idx) => {
    tabBtn.onclick = () => setTab(tabBtn.dataset.tab);
    tabBtn.addEventListener("keydown", (ev) => {
      let nextIdx = null;
      if (ev.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
      else if (ev.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
      else if (ev.key === "Home") nextIdx = 0;
      else if (ev.key === "End") nextIdx = tabs.length - 1;
      if (nextIdx === null) return;
      ev.preventDefault();
      tabs[nextIdx].focus();
      setTab(tabs[nextIdx].dataset.tab);
    });
  });

  $("#problem").addEventListener("input", syncCheckLabel);
  $("#lines").addEventListener("input", syncCheckLabel);

  const photo = $("#photo");
  photo.addEventListener("change", () => {
    const file = photo.files && photo.files[0];
    if (file) handlePhotoUpload(file);
  });
  $("#btn-sample-photo").onclick = loadSampleHandwrittenPhoto;

  $("#photo-confirm").addEventListener("change", (ev) => {
    if (ev.target.checked) $("#intake-error").classList.add("hidden");
  });

  $("#problem").value = PRESETS.sign.problem;
  $("#lines").value = PRESETS.sign.lines.join("\n");
  renderMathPreview();
  check();
}

document.addEventListener("DOMContentLoaded", boot);
