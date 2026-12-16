/* Cognify Visual Chalkboard Explainer Lessons.
 *
 * Zero-dependency, offline-capable ES module integrating with Astryx CSS tokens
 * and local KaTeX (./math.js). Includes all 5 bilingual EN/HI lessons, 16:9
 * Canvas 2D chalkboard animations synced to beats, Web Speech API voiceover
 * (en-IN / hi-IN), WebVTT / ManimCE / Remotion export drawer, and cross-links
 * to the Physics Lab and Tutor.
 */

import { mathHtml } from "./math.js";

export const LESSON_CATALOG = [
  {
    id: "quadratic-sign-move",
    subject: "math",
    misconception_code: "SIGN_MOVE",
    labPreset: "2d",
    title_en: "Sign Transposition & Quadratic Roots",
    title_hi: "चिह्न पक्षांतरण और द्विघात मूल",
    subtitle_en: 'Why moving a term across "=" is additive inverse, never magic.',
    subtitle_hi: '"=" के पार पद ले जाना वास्तव में दोनों पक्षों में समान संक्रिया है।',
    durationSec: 24,
    sceneKind: "quadratic_sign",
    tutorProblem: "x^2 - x - 6 = 0",
    tutorSteps: ["x^2 - x = 6", "x^2 = 6 - x", "x^2 + x - 6 = 0"],
    beats: [
      {
        id: "q1",
        startSec: 0,
        endSec: 6,
        title_en: "1. Factorized Product Setup",
        title_hi: "1. गुणनखंड रूप",
        katex: "x^2 - x - 6 = 0 \\implies (x - 3)(x + 2) = 0",
        caption_en: "Start from the factored quadratic: either factor can equal zero.",
        caption_hi: "गुणनखंड से शुरू करें: कोई भी एक गुणनखंड शून्य हो सकता है।",
        narration_en: "We factor x squared minus x minus 6 into x minus 3 times x plus 2 equals zero.",
        narration_hi: "हम x वर्ग घटा x घटा 6 को (x घटा 3) गुणा (x जमा 2) बराबर शून्य लिखते हैं।",
        highlight_tag: "factor",
      },
      {
        id: "q2",
        startSec: 6,
        endSec: 12,
        title_en: "2. The Additive Inverse Rule",
        title_hi: "2. योज्य प्रतिलोम नियम",
        katex: "x - 3 = 0 \\quad \\xrightarrow{+3\\text{ both sides}} \\quad x - 3 + 3 = 0 + 3",
        caption_en: "To isolate x, add +3 to BOTH sides—do not copy the minus sign.",
        caption_hi: "x को अलग करने के लिए दोनों पक्षों में +3 जोड़ें, ऋण चिह्न न दोहराएँ।",
        narration_en: "To clear minus 3, add positive 3 to both sides of the balance scale.",
        narration_hi: "घटा 3 को हटाने के लिए तराजू के दोनों पक्षों में जमा 3 जोड़ें।",
        highlight_tag: "balance",
      },
      {
        id: "q3",
        startSec: 12,
        endSec: 18,
        title_en: "3. Verify Roots on the Parabola",
        title_hi: "3. परवलय पर मूलों की जाँच",
        katex: "x = 3 \\quad \\text{and} \\quad x = -2",
        caption_en: "Both roots cross the x-axis: substituting x = 3 gives 9 - 3 - 6 = 0.",
        caption_hi: "दोनों मूल x-अक्ष को काटते हैं: x = 3 रखने पर 9 - 3 - 6 = 0 मिलता है।",
        narration_en: "Notice how the parabola cuts the x axis at positive 3 and negative 2.",
        narration_hi: "ध्यान दें कि परवलय x-अक्ष को धनात्मक 3 और ऋणात्मक 2 पर काटता है।",
        highlight_tag: "parabola",
      },
      {
        id: "q4",
        startSec: 18,
        endSec: 24,
        title_en: "4. Quick Spot-Check Habit",
        title_hi: "4. त्वरित जाँच की आदत",
        katex: "f(3) = 3^2 - 3 - 6 = 0 \\quad \\checkmark",
        caption_en: "Always plug your root back into the original equation before moving on.",
        caption_hi: "हमेशा अपने उत्तर को मूल समीकरण में रखकर सत्यापित करें।",
        narration_en: "Always plug your candidate root back in to catch sign flips immediately.",
        narration_hi: "चिह्न की गलती तुरंत पकड़ने के लिए उत्तर को मूल समीकरण में वापस रखें।",
        highlight_tag: "check",
      },
    ],
  },
  {
    id: "bracket-area-model",
    subject: "math",
    misconception_code: "BRACKET_EXPAND",
    labPreset: "2d",
    title_en: "Distributive Law & Sign Brackets",
    title_hi: "वितरण नियम और ऋण कोष्ठक",
    subtitle_en: "Geometric area tiles explain why 2(x + 3) = 2x + 6 and -(x - 4) = -x + 4.",
    subtitle_hi: "क्षेत्रफल टाइल्स से समझें कि कोष्ठक के बाहर की संख्या हर पद से गुणा होती है।",
    durationSec: 20,
    sceneKind: "bracket_area",
    tutorProblem: "3(x + 2) = 15",
    tutorSteps: ["3(x + 2) = 15", "3x + 2 = 15"],
    beats: [
      {
        id: "b1",
        startSec: 0,
        endSec: 5,
        title_en: "1. Rectangle Area Partition",
        title_hi: "1. आयत क्षेत्रफल विभाजन",
        katex: "2(x + 3) = 2 \\cdot x + 2 \\cdot 3",
        caption_en: "A rectangle of height 2 and width (x + 3) splits into two full sub-areas.",
        caption_hi: "ऊँचाई 2 और चौड़ाई (x + 3) वाला आयत दो पूरे भागों में बँटता है।",
        narration_en: "Think of 2 times x plus 3 as a rectangle split into width x and width 3.",
        narration_hi: "2 गुना (x जमा 3) को ऊँचाई 2 और चौड़ाई x तथा 3 वाले दो आयतों की तरह देखें।",
        highlight_tag: "tiles",
      },
      {
        id: "b2",
        startSec: 5,
        endSec: 10,
        title_en: "2. Why 2x + 3 Drops Half the Area",
        title_hi: "2. 2x + 3 लिखने पर आधा क्षेत्र क्यों छूटता है",
        katex: "2(x + 3) \\neq 2x + 3 \\quad (\\text{missing } +3)",
        caption_en: "Forgetting to multiply the constant 3 leaves half of the right tile uncounted.",
        caption_hi: "यदि 3 को 2 से गुणा न करें तो दाहिने भाग का क्षेत्रफल छूट जाता है।",
        narration_en: "If you write 2x plus 3, the second tile only got multiplied by 1 instead of 2.",
        narration_hi: "यदि आप 2x जमा 3 लिखते हैं, तो दूसरी टाइल का क्षेत्रफल आधा रह जाता है।",
        highlight_tag: "missing",
      },
      {
        id: "b3",
        startSec: 10,
        endSec: 15,
        title_en: "3. Minus Outside a Bracket",
        title_hi: "3. कोष्ठक के बाहर ऋण चिह्न",
        katex: "-(x - 4) = (-1)\\cdot x + (-1)\\cdot(-4) = -x + 4",
        caption_en: "A leading minus is -1 multiplying every term inside—flipping -4 to +4.",
        caption_hi: "बाहर का ऋण वास्तव में -1 है, जो अंदर के -4 को +4 में बदल देता है।",
        narration_en: "When a minus sits outside brackets, treat it as negative one times every term.",
        narration_hi: "जब कोष्ठक के बाहर ऋण चिह्न हो, तो उसे -1 मानकर हर पद से गुणा करें।",
        highlight_tag: "sign_bracket",
      },
      {
        id: "b4",
        startSec: 15,
        endSec: 20,
        title_en: "4. Complete Distributed Form",
        title_hi: "4. पूर्ण वितरित रूप",
        katex: "2(x + 3) - (x - 4) = 2x + 6 - x + 4 = x + 10",
        caption_en: "Combine like terms only after every bracket is cleanly distributed.",
        caption_hi: "हर कोष्ठक का विस्तार करने के बाद ही समान पदों को जोड़ें।",
        narration_en: "Combine like terms only after distributing every sign across the bracket.",
        narration_hi: "हर चिह्न का विस्तार करने के बाद ही समान पदों को मिलाएँ।",
        highlight_tag: "combine",
      },
    ],
  },
  {
    id: "kinematics-unit-bridge",
    subject: "physics",
    misconception_code: "UNIT_CONVERSION",
    labPreset: "collision",
    title_en: "1D Kinematics & km/h to m/s Proof",
    title_hi: "एकविमीय गतिकी और km/h से m/s रूपांतरण",
    subtitle_en: "Deriving the 5/18 factor and reading displacement from a v-t graph.",
    subtitle_hi: "5/18 गुणक की व्युत्पत्ति और वेग-समय ग्राफ से विस्थापन की गणना।",
    durationSec: 24,
    sceneKind: "kinematics_bridge",
    tutorProblem: "Car accelerates from u = 72 km/h at a = 2 m/s^2 for t = 5 s. Find final velocity v.",
    tutorSteps: ["v = 72 + 2 * 5", "v = 82 m/s"],
    beats: [
      {
        id: "k1",
        startSec: 0,
        endSec: 6,
        title_en: "1. Why Mixed Units Break Kinematics",
        title_hi: "1. मिश्रित इकाइयाँ समीकरण क्यों बिगाड़ती हैं",
        katex: "u = 72\\text{ km/h}, \\quad a = 2\\text{ m/s}^2 \\implies \\text{convert } u \\text{ first!}",
        caption_en: "You cannot add km/h to (m/s^2) * s—units must match SI meters and seconds.",
        caption_hi: "km/h को m/s से सीधे नहीं जोड़ा जा सकता—पहले SI इकाई m/s में बदलें।",
        narration_en: "Never plug 72 kilometers per hour directly alongside meters per second squared.",
        narration_hi: "72 किलोमीटर प्रति घंटे को सीधे मीटर प्रति सेकंड वर्ग के साथ न जोड़ें।",
        highlight_tag: "mismatch",
      },
      {
        id: "k2",
        startSec: 6,
        endSec: 12,
        title_en: "2. Deriving the 5/18 Bridge",
        title_hi: "2. 5/18 गुणक की व्युत्पत्ति",
        katex: "1\\,\\frac{\\text{km}}{\\text{h}} = \\frac{1000\\text{ m}}{3600\\text{ s}} = \\frac{5}{18}\\,\\text{m/s}",
        caption_en: "1000 meters divided by 3600 seconds reduces cleanly to 5/18.",
        caption_hi: "1000 मीटर बटा 3600 सेकंड सरल होकर ठीक 5/18 बनता है।",
        narration_en: "One thousand meters over three thousand six hundred seconds simplifies to 5 over 18.",
        narration_hi: "एक हजार मीटर बटा तीन हजार छह सौ सेकंड सरल होकर 5 बटा 18 होता है।",
        highlight_tag: "bridge",
      },
      {
        id: "k3",
        startSec: 12,
        endSec: 18,
        title_en: "3. Apply v = u + at in SI",
        title_hi: "3. SI इकाइयों में v = u + at लागू करें",
        katex: "u = 72 \\times \\frac{5}{18} = 20\\text{ m/s} \\implies v = 20 + 2(5) = 30\\text{ m/s}",
        caption_en: "With u = 20 m/s, acceleration adds 2 m/s every second for 5 seconds.",
        caption_hi: "u = 20 m/s के साथ, 5 सेकंड तक हर सेकंड वेग 2 m/s बढ़ता है।",
        narration_en: "Seventy two times 5 over 18 equals 20 meters per second, giving v equals 30.",
        narration_hi: "72 गुणा 5 बटा 18 बराबर 20 मीटर प्रति सेकंड होता है, जिससे v = 30 मिलता है।",
        highlight_tag: "velocity_line",
      },
      {
        id: "k4",
        startSec: 18,
        endSec: 24,
        title_en: "4. Area Under v-t Graph = Displacement",
        title_hi: "4. v-t ग्राफ का क्षेत्रफल = विस्थापन",
        katex: "s = \\frac{u + v}{2}\\,t = \\frac{20 + 30}{2}\\times 5 = 125\\text{ m}",
        caption_en: "The trapezoid under the velocity line gives total displacement directly.",
        caption_hi: "वेग रेखा के नीचे बने समलंब का क्षेत्रफल कुल विस्थापन देता है।",
        narration_en: "The shaded trapezoid area under the velocity curve gives 125 meters.",
        narration_hi: "वेग वक्र के नीचे का छायांकित समलंब क्षेत्रफल 125 मीटर विस्थापन देता है।",
        highlight_tag: "area",
      },
    ],
  },
  {
    id: "projectile-parabola",
    subject: "physics",
    misconception_code: "UNCLASSIFIED",
    labPreset: "projectile",
    title_en: "Projectile Vector Decomposition",
    title_hi: "प्रक्षेप्य गति का सदिश विभाजन",
    subtitle_en: "Independent horizontal inertia and vertical gravitational acceleration.",
    subtitle_hi: "क्षैतिज जड़त्व और ऊर्ध्वाधर गुरुत्वीय त्वरण की स्वतंत्र गति।",
    durationSec: 20,
    sceneKind: "projectile_vectors",
    tutorProblem: "A ball is launched at u = 20 m/s at θ = 30° (g = 10 m/s^2). Find speed at peak and horizontal range R.",
    tutorSteps: ["v_peak = 0", "R = (20^2 * sin(60)) / 10"],
    beats: [
      {
        id: "p1",
        startSec: 0,
        endSec: 5,
        title_en: "1. Resolve Launch Velocity",
        title_hi: "1. प्रक्षेपण वेग का वियोजन",
        katex: "u_x = u\\cos\\theta, \\qquad u_y = u\\sin\\theta",
        caption_en: "Split launch vector u into perpendicular x and y components.",
        caption_hi: "प्रारंभिक वेग u को क्षैतिज (x) और ऊर्ध्वाधर (y) घटकों में बाँटें।",
        narration_en: "Decompose initial velocity into horizontal u cos theta and vertical u sin theta.",
        narration_hi: "प्रारंभिक वेग को क्षैतिज u cos थीटा और ऊर्ध्वाधर u sin थीटा में विभाजित करें।",
        highlight_tag: "components",
      },
      {
        id: "p2",
        startSec: 5,
        endSec: 10,
        title_en: "2. Horizontal Velocity Never Changes",
        title_hi: "2. क्षैतिज वेग अपरिवर्तित रहता है",
        katex: "a_x = 0 \\implies v_x(t) = u\\cos\\theta \\text{ (constant)}",
        caption_en: "With no horizontal force, the x-arrow keeps the exact same length everywhere.",
        caption_hi: "क्षैतिज दिशा में कोई बल न होने से v_x हर बिंदु पर समान रहता है।",
        narration_en: "Gravity only pulls downward, so horizontal velocity stays constant in flight.",
        narration_hi: "गुरुत्वाकर्षण केवल नीचे खींचता है, इसलिए क्षैतिज वेग हमेशा स्थिर रहता है।",
        highlight_tag: "vx_const",
      },
      {
        id: "p3",
        startSec: 10,
        endSec: 15,
        title_en: "3. At Peak: v_y = 0, Speed ≠ 0",
        title_hi: "3. शीर्ष बिंदु पर v_y = 0, परंतु चाल ≠ 0",
        katex: "t_{\\text{peak}} = \\frac{u\\sin\\theta}{g}, \\quad v_y = 0, \\quad |\\vec{v}| = u\\cos\\theta",
        caption_en: "At the highest point vertical velocity vanishes, while horizontal speed continues.",
        caption_hi: "उच्चतम बिंदु पर केवल ऊर्ध्वाधर वेग शून्य होता है, क्षैतिज गति जारी रहती है।",
        narration_en: "At the peak, vertical velocity hits zero, but total speed is still u cos theta.",
        narration_hi: "शीर्ष बिंदु पर ऊर्ध्वाधर वेग शून्य होता है, लेकिन कुल चाल u cos थीटा बनी रहती है।",
        highlight_tag: "peak",
      },
      {
        id: "p4",
        startSec: 15,
        endSec: 20,
        title_en: "4. Maximum Range Formula",
        title_hi: "4. क्षैतिज परास का सूत्र",
        katex: "R = u_x \\cdot T = \\frac{u^2 \\sin(2\\theta)}{g}",
        caption_en: "Range peaks at 45 degrees where horizontal drift and flight time balance.",
        caption_hi: "45 डिग्री कोण पर उड़ान समय और क्षैतिज चाल के संतुलन से अधिकतम परास मिलता है।",
        narration_en: "Total range equals u squared sin 2 theta over g, peaking at 45 degrees.",
        narration_hi: "कुल परास u वर्ग sin 2 थीटा बटा g होता है, जो 45 डिग्री पर अधिकतम होता है।",
        highlight_tag: "range",
      },
    ],
  },
  {
    id: "incline-fbd-newton",
    subject: "physics",
    misconception_code: "UNCLASSIFIED",
    labPreset: "incline",
    title_en: "Inclined Plane FBD & Friction",
    title_hi: "आनत तल मुक्त-पिंड आरेख और घर्षण",
    subtitle_en: "Why Normal force is mg cosθ (not mg) on a tilted ramp.",
    subtitle_hi: "झुके हुए तल पर अभिलंब बल mg cosθ क्यों होता है, mg नहीं।",
    durationSec: 20,
    sceneKind: "incline_fbd",
    tutorProblem: "A 5 kg block rests on a 30° rough incline (μ = 0.2, g = 10 m/s^2). Find Normal force N and acceleration a.",
    tutorSteps: ["N = 5 * 10 = 50", "f_max = 0.2 * 50 = 10"],
    beats: [
      {
        id: "i1",
        startSec: 0,
        endSec: 5,
        title_en: "1. Tilt the Coordinate Axes",
        title_hi: "1. निर्देशांक अक्षों को तल के समानांतर घुमाएँ",
        katex: "x\\text{-axis along ramp}, \\quad y\\text{-axis } \\perp \\text{ ramp}",
        caption_en: "Align axes with the ramp so acceleration has only an x-component.",
        caption_hi: "अक्षों को तल के अनुदिश रखें ताकि त्वरण केवल x-दिशा में हो।",
        narration_en: "Rotate your axes along and perpendicular to the incline before resolving weight.",
        narration_hi: "भार को वियोजित करने से पहले अक्षों को आनत तल के अनुदिश घुमाएँ।",
        highlight_tag: "axes",
      },
      {
        id: "i2",
        startSec: 5,
        endSec: 10,
        title_en: "2. Resolve Weight mg into Ramp Components",
        title_hi: "2. भार mg को दो घटकों में बाँटें",
        katex: "W_{\\parallel} = mg\\sin\\theta, \\qquad W_{\\perp} = mg\\cos\\theta",
        caption_en: "The angle between vertical mg and the ramp normal is exactly θ.",
        caption_hi: "ऊर्ध्वाधर mg और तल के अभिलंब के बीच का कोण ठीक θ होता है।",
        narration_en: "Weight splits into mg sin theta down the slope and mg cos theta into the ramp.",
        narration_hi: "भार ढलान के नीचे mg sin थीटा और तल पर लंबवत mg cos थीटा में बँटता है।",
        highlight_tag: "weight_split",
      },
      {
        id: "i3",
        startSec: 10,
        endSec: 15,
        title_en: "3. Normal Force & Static Friction Limit",
        title_hi: "3. अभिलंब प्रतिक्रिया और स्थैतिक घर्षण सीमा",
        katex: "N = mg\\cos\\theta \\implies f_{\\max} = \\mu_s N = \\mu_s mg\\cos\\theta",
        caption_en: "No motion perpendicular to the ramp means N balances mg cosθ.",
        caption_hi: "तल के लंबवत कोई गति न होने से N का मान mg cosθ के बराबर होता है।",
        narration_en: "Since the block stays on the surface, normal force equals mg cos theta.",
        narration_hi: "सतह पर कोई लंबवत गति न होने से अभिलंब बल N = mg cos थीटा होता है।",
        highlight_tag: "normal",
      },
      {
        id: "i4",
        startSec: 15,
        endSec: 20,
        title_en: "4. Slip Condition & Net Acceleration",
        title_hi: "4. फिसलने की शर्त और शुद्ध त्वरण",
        katex: "\\tan\\theta > \\mu_s \\implies a = g(\\sin\\theta - \\mu_k\\cos\\theta)",
        caption_en: "The block accelerates only when gravity parallel to the ramp beats friction.",
        caption_hi: "गुटका तभी फिसलता है जब ढलान के अनुदिश भार घर्षण बल से अधिक हो।",
        narration_en: "The block slides whenever tangent theta exceeds the coefficient of friction.",
        narration_hi: "जब tan थीटा घर्षण गुणांक से अधिक होता है, तभी गुटका नीचे फिसलता है।",
        highlight_tag: "slide",
      },
    ],
  },
];

const UI_COPY = {
  en: {
    play: "Play",
    pause: "Pause",
    replay: "Replay",
    captions: "Captions (VTT)",
    voiceover: "Voiceover",
    exportBtn: "Export Manim / VTT",
    download: "Download",
    copy: "Copy",
    copied: "Copied",
    close: "Close",
    testInLab: "Test in Physics Lab",
    practiceInTutor: "Practice in Tutor",
    mathTag: "Math",
    physicsTag: "Physics",
  },
  hi: {
    play: "चलाएँ",
    pause: "रोकें",
    replay: "पुनः",
    captions: "उपशीर्षक (VTT)",
    voiceover: "स्वर वर्णन",
    exportBtn: "Manim / VTT निर्यात",
    download: "डाउनलोड",
    copy: "कॉपी",
    copied: "कॉपी हो गया",
    close: "बंद करें",
    testInLab: "भौतिकी लैब में आज़माएँ",
    practiceInTutor: "ट्यूटर में अभ्यास करें",
    mathTag: "गणित",
    physicsTag: "भौतिकी",
  },
};

/* ----------------------------------------------------- Pure Export Helpers */

export function findBeatAtTime(lesson, tSec) {
  const clamped = Math.max(0, Math.min(lesson.durationSec, tSec));
  const idx = lesson.beats.findIndex((b, i) =>
    i === lesson.beats.length - 1 ? clamped >= b.startSec : clamped >= b.startSec && clamped < b.endSec,
  );
  const safeIdx = idx >= 0 ? idx : 0;
  return { beat: lesson.beats[safeIdx], beatIndex: safeIdx };
}

function formatVttTime(seconds) {
  const msTotal = Math.max(0, Math.round(seconds * 1000));
  const hrs = Math.floor(msTotal / 3_600_000);
  const mins = Math.floor((msTotal % 3_600_000) / 60_000);
  const secs = Math.floor((msTotal % 60_000) / 1000);
  const ms = msTotal % 1000;
  return `${String(hrs).padStart(2, "0")}:${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}.${String(ms).padStart(3, "0")}`;
}

export function generateWebVTT(lesson, locale = "en") {
  const lines = ["WEBVTT", ""];
  lesson.beats.forEach((beat, idx) => {
    const caption = locale === "hi" ? beat.caption_hi : beat.caption_en;
    lines.push(String(idx + 1));
    lines.push(`${formatVttTime(beat.startSec)} --> ${formatVttTime(beat.endSec)}`);
    lines.push(caption);
    lines.push("");
  });
  return lines.join("\n");
}

export function generateManimScript(lesson) {
  const className = lesson.id
    .split("-")
    .map((p) => p.charAt(0).toUpperCase() + p.slice(1))
    .join("");
  const stepBlocks = lesson.beats
    .map((b, idx) => {
      const waitSec = Math.max(1, b.endSec - b.startSec - 1.2).toFixed(1);
      const texSafe = b.katex.replace(/\\/g, "\\\\");
      return [
        `        # Beat ${idx + 1}: ${b.title_en}`,
        `        caption_${idx} = Text("${b.caption_en.replace(/"/g, '\\"')}", font_size=22).to_edge(DOWN)`,
        `        eq_${idx} = MathTex(r"${texSafe}").scale(0.95)`,
        idx === 0
          ? `        self.play(Write(eq_${idx}), FadeIn(caption_${idx}), run_time=1.2)`
          : `        self.play(TransformMatchingTex(eq_${idx - 1}, eq_${idx}), ReplacementTransform(caption_${idx - 1}, caption_${idx}), run_time=1.2)`,
        `        self.wait(${waitSec})`,
      ].join("\n");
    })
    .join("\n\n");

  return `from manim import *

# Auto-exported Cognify Explainer Scene (${lesson.misconception_code})
# Render: manim -pql ${lesson.id}.py ${className}Scene

class ${className}Scene(Scene):
    def construct(self):
        title = Text("${lesson.title_en.replace(/"/g, '\\"')}", font_size=30).to_edge(UP)
        self.play(FadeIn(title), run_time=0.8)

${stepBlocks}
`;
}

export function generateRemotionSpec(lesson, locale = "en") {
  return JSON.stringify(
    {
      compositionId: `cognify-${lesson.id}`,
      fps: 30,
      width: 1280,
      height: 720,
      durationInFrames: lesson.durationSec * 30,
      locale,
      title: locale === "hi" ? lesson.title_hi : lesson.title_en,
      chapters: lesson.beats.map((b) => ({
        id: b.id,
        fromFrame: b.startSec * 30,
        durationInFrames: (b.endSec - b.startSec) * 30,
        title: locale === "hi" ? b.title_hi : b.title_en,
        katex: b.katex,
        caption: locale === "hi" ? b.caption_hi : b.caption_en,
        narration: locale === "hi" ? b.narration_hi : b.narration_en,
      })),
    },
    null,
    2,
  );
}

/* --------------------------------------------------------- Scoped Astryx CSS */

function ensureLessonsStyles() {
  if (typeof document === "undefined") return;
  if (document.getElementById("cognify-lessons-styles")) return;
  const style = document.createElement("style");
  style.id = "cognify-lessons-styles";
  style.textContent = `
    :where(.lessons-shell) {
      display: flex;
      flex-direction: column;
      gap: var(--space-md, 16px);
      color: var(--color-ink, #f4f4f5);
    }
    :where(.lessons-selector) {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    :where(.lesson-pill) {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 7px 12px;
      border-radius: var(--radius-control, 8px);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.12));
      background: var(--color-paper, #1b1d22);
      color: var(--color-ink-2, #a1a1aa);
      font: inherit;
      font-size: var(--text-xs, 12px);
      font-weight: 500;
      cursor: pointer;
      transition: border-color 140ms ease, color 140ms ease, background-color 140ms ease;
    }
    :where(.lesson-pill:hover) { color: var(--color-ink, #f4f4f5); border-color: var(--color-rule-strong, rgba(255,255,255,0.25)); }
    :where(.lesson-pill.active) {
      color: var(--color-ink, #f4f4f5);
      border-color: color-mix(in oklab, var(--color-accent, #b8ef65) 55%, transparent);
      background: color-mix(in oklab, var(--color-accent, #b8ef65) 12%, var(--color-paper, #1b1d22));
    }
    :where(.lesson-pill-tag) {
      padding: 1px 6px;
      border-radius: 4px;
      font-size: 10px;
      font-family: var(--font-math, monospace);
      background: var(--color-canvas, #121316);
      color: var(--color-accent, #b8ef65);
    }
    :where(.lesson-player-card) {
      border-radius: var(--radius-card, 12px);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.12));
      background: var(--color-paper, #1b1d22);
      overflow: hidden;
    }
    :where(.lesson-stage) {
      position: relative;
      aspect-ratio: 16 / 9;
      width: 100%;
      background: #0b1120;
      user-select: none;
    }
    :where(.lesson-canvas) {
      display: block;
      width: 100%;
      height: 100%;
    }
    :where(.lesson-hud-top) {
      position: absolute;
      top: 12px;
      left: 12px;
      right: 12px;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
      pointer-events: none;
    }
    :where(.lesson-hud-box) {
      border-radius: 8px;
      background: rgba(11, 17, 32, 0.86);
      border: 1px solid rgba(148, 163, 184, 0.28);
      padding: 7px 11px;
      color: #f8fafc;
    }
    :where(.lesson-hud-beat) {
      font-family: var(--font-math, monospace);
      font-size: 11px;
      color: var(--color-accent, #b8ef65);
    }
    :where(.lesson-hud-title) {
      font-size: 12px;
      color: #cbd5e1;
      margin-top: 2px;
    }
    :where(.lesson-hud-clock) {
      font-family: var(--font-math, monospace);
      font-size: 11px;
      font-variant-numeric: tabular-nums;
      color: #cbd5e1;
    }
    :where(.lesson-katex-banner-wrap) {
      position: absolute;
      top: 66px;
      left: 16px;
      right: 16px;
      display: flex;
      justify-content: center;
      pointer-events: none;
    }
    :where(.lesson-katex-banner) {
      border-radius: 8px;
      background: rgba(11, 17, 32, 0.92);
      border: 1px solid color-mix(in oklab, var(--color-accent, #b8ef65) 45%, transparent);
      padding: 8px 16px;
      color: #f8fafc;
      font-size: 15px;
      max-width: 100%;
      overflow-x: auto;
      box-shadow: 0 8px 24px rgba(0,0,0,0.4);
      transition: opacity 220ms ease, transform 220ms ease;
    }
    :where(.lesson-katex-banner.enter) {
      opacity: 0;
      transform: translateY(6px);
    }
    :where(.lesson-subtitles) {
      position: absolute;
      bottom: 12px;
      left: 16px;
      right: 16px;
      display: flex;
      justify-content: center;
      pointer-events: none;
    }
    :where(.lesson-subtitles-pill) {
      border-radius: 6px;
      background: rgba(0, 0, 0, 0.85);
      padding: 6px 14px;
      color: #f1f5f9;
      font-size: 13px;
      line-height: 1.4;
      text-align: center;
      max-width: 68ch;
    }
    :where(.lesson-controls-area) {
      display: flex;
      flex-direction: column;
      gap: 12px;
      padding: var(--space-md, 16px);
      border-top: 1px solid var(--color-rule, rgba(255,255,255,0.12));
    }
    :where(.lesson-beats-grid) {
      display: grid;
      gap: 6px;
    }
    @media (max-width: 720px) {
      :where(.lesson-beats-grid) { grid-template-columns: 1fr 1fr !important; }
    }
    :where(.lesson-beat-pill) {
      text-align: left;
      padding: 7px 10px;
      border-radius: 6px;
      border: 1px solid var(--color-rule, rgba(255,255,255,0.12));
      background: var(--color-canvas, #121316);
      color: var(--color-ink-2, #a1a1aa);
      font: inherit;
      font-size: 11px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      cursor: pointer;
    }
    :where(.lesson-beat-pill.active) {
      border-color: color-mix(in oklab, var(--color-accent, #b8ef65) 55%, transparent);
      background: color-mix(in oklab, var(--color-accent, #b8ef65) 14%, var(--color-canvas, #121316));
      color: var(--color-ink, #f4f4f5);
      font-weight: 600;
    }
    :where(.lesson-scrubber-row) {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    :where(.lesson-scrubber-row input[type="range"]) {
      flex: 1;
      accent-color: var(--color-accent, #b8ef65);
      cursor: pointer;
    }
    :where(.lesson-time-mono) {
      font-family: var(--font-math, monospace);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--color-ink-2, #a1a1aa);
    }
    :where(.lesson-toolbar) {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }
    :where(.lesson-btn-group) {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
    }
    :where(.lesson-btn) {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 6px 11px;
      border-radius: var(--radius-control, 8px);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.14));
      background: var(--color-canvas, #121316);
      color: var(--color-ink, #f4f4f5);
      font: inherit;
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
    }
    :where(.lesson-btn:hover) { border-color: var(--color-rule-strong, rgba(255,255,255,0.3)); }
    :where(.lesson-btn.primary) {
      background: var(--color-ink, #f4f4f5);
      color: var(--color-canvas, #121316);
      border-color: transparent;
      font-weight: 600;
    }
    :where(.lesson-btn.on) {
      border-color: color-mix(in oklab, var(--color-accent, #b8ef65) 50%, transparent);
      color: var(--color-accent, #b8ef65);
      background: color-mix(in oklab, var(--color-accent, #b8ef65) 12%, var(--color-canvas, #121316));
    }
    :where(.lesson-speed-group) {
      display: inline-flex;
      padding: 2px;
      gap: 2px;
      border-radius: var(--radius-control, 8px);
      background: var(--color-canvas, #121316);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.12));
    }
    :where(.lesson-speed-btn) {
      padding: 4px 8px;
      border: 0;
      border-radius: 5px;
      background: transparent;
      color: var(--color-ink-2, #a1a1aa);
      font-family: var(--font-math, monospace);
      font-size: 11px;
      cursor: pointer;
    }
    :where(.lesson-speed-btn.active) {
      background: var(--color-paper, #1b1d22);
      color: var(--color-ink, #f4f4f5);
      font-weight: 600;
    }
    :where(.lesson-crosslinks) {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--color-rule, rgba(255,255,255,0.08));
    }
    :where(.lesson-export-drawer) {
      display: flex;
      flex-direction: column;
      gap: 10px;
      padding: 12px;
      border-radius: var(--radius-control, 8px);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.12));
      background: var(--color-canvas, #121316);
    }
    :where(.lesson-export-head) {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }
    :where(.lesson-export-code) {
      margin: 0;
      max-height: 210px;
      overflow: auto;
      padding: 12px;
      border-radius: 6px;
      background: #090d16;
      color: #e2e8f0;
      font-family: var(--font-math, monospace);
      font-size: 11px;
      line-height: 1.5;
      white-space: pre;
    }
    @media (prefers-reduced-motion: reduce) {
      :where(.lesson-katex-banner), :where(.lesson-pill) { transition: none; }
    }
  `;
  document.head.appendChild(style);
}

/* ----------------------------------------------------- Chalkboard Renderer */

const STAGE_W = 960;
const STAGE_H = 540;

function formatClock(sec) {
  const s = Math.max(0, Math.floor(sec));
  const m = Math.floor(s / 60);
  const rem = s % 60;
  return `${String(m).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
}

function drawArrow(ctx, x1, y1, x2, y2, color, width = 2.5) {
  const dx = x2 - x1;
  const dy = y2 - y1;
  const len = Math.hypot(dx, dy);
  if (len < 2) return;
  const angle = Math.atan2(dy, dx);
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = width;
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();

  const head = 9;
  ctx.beginPath();
  ctx.moveTo(x2, y2);
  ctx.lineTo(x2 - head * Math.cos(angle - Math.PI / 6), y2 - head * Math.sin(angle - Math.PI / 6));
  ctx.lineTo(x2 - head * Math.cos(angle + Math.PI / 6), y2 - head * Math.sin(angle + Math.PI / 6));
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

function drawLessonFrame(ctx, lesson, tSec, beatIndex, beatProgress) {
  ctx.clearRect(0, 0, STAGE_W, STAGE_H);

  // Chalkboard gradient
  const grad = ctx.createLinearGradient(0, 0, 0, STAGE_H);
  grad.addColorStop(0, "#0b1120");
  grad.addColorStop(1, "#111827");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, STAGE_W, STAGE_H);

  // Manim-style grid
  ctx.strokeStyle = "rgba(148, 163, 184, 0.08)";
  ctx.lineWidth = 1;
  for (let x = 0; x <= STAGE_W; x += 40) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, STAGE_H);
    ctx.stroke();
  }
  for (let y = 0; y <= STAGE_H; y += 40) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(STAGE_W, y);
    ctx.stroke();
  }

  const cx = STAGE_W * 0.5;
  const cy = STAGE_H * 0.62;

  if (lesson.sceneKind === "quadratic_sign") {
    drawArrow(ctx, cx - 220, cy + 40, cx + 220, cy + 40, "#64748b", 1.5);
    drawArrow(ctx, cx, cy + 120, cx, cy - 140, "#64748b", 1.5);

    const drawLimit = beatIndex === 0 ? beatProgress : 1;
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 3;
    ctx.beginPath();
    const minX = -3.2;
    const maxX = 4.2;
    const steps = 80;
    const maxSteps = Math.max(2, Math.floor(steps * drawLimit));
    for (let i = 0; i <= maxSteps; i++) {
      const xVal = minX + ((maxX - minX) * i) / steps;
      const yVal = xVal * xVal - xVal - 6;
      const px = cx + xVal * 42;
      const py = cy + 40 - yVal * 15;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.stroke();

    if (beatIndex >= 1) {
      const moveP = beatIndex === 1 ? Math.min(1, beatProgress * 1.25) : 1;
      const termX = cx - 90 + moveP * 180;
      const termY = cy - 95 - Math.sin(moveP * Math.PI) * 32;
      ctx.fillStyle = moveP > 0.5 ? "#10b981" : "#f59e0b";
      ctx.beginPath();
      ctx.roundRect(termX - 28, termY - 18, 56, 36, 8);
      ctx.fill();
      ctx.fillStyle = "#0b1120";
      ctx.font = '700 18px ui-monospace, monospace';
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(moveP > 0.5 ? "+3" : "-3", termX, termY);
      ctx.fillStyle = "#94a3b8";
      ctx.font = '600 14px ui-monospace, monospace';
      ctx.fillText("=", cx, cy - 95);
    }

    if (beatIndex >= 2) {
      [
        { x: -2, label: "(-2, 0)" },
        { x: 3, label: "(3, 0)" },
      ].forEach((r) => {
        const px = cx + r.x * 42;
        const py = cy + 40;
        ctx.fillStyle = "#34d399";
        ctx.beginPath();
        ctx.arc(px, py, 6, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#e2e8f0";
        ctx.font = '600 12px ui-monospace, monospace';
        ctx.textAlign = "center";
        ctx.fillText(r.label, px, py + 20);
      });
    }
  } else if (lesson.sceneKind === "bracket_area") {
    const leftW = 165;
    const rightW = 115;
    const boxH = 112;
    const x0 = cx - (leftW + rightW) / 2;
    const y0 = cy - boxH / 2 + 12;
    const splitGap = beatIndex >= 1 ? Math.min(24, beatProgress * 24) : 0;

    ctx.fillStyle = "rgba(56, 189, 248, 0.22)";
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 2;
    ctx.fillRect(x0 - splitGap / 2, y0, leftW, boxH);
    ctx.strokeRect(x0 - splitGap / 2, y0, leftW, boxH);

    const missedWarning = beatIndex === 1;
    ctx.fillStyle = missedWarning ? "rgba(245, 158, 11, 0.22)" : "rgba(16, 185, 129, 0.24)";
    ctx.strokeStyle = missedWarning ? "#f59e0b" : "#10b981";
    ctx.fillRect(x0 + leftW + splitGap / 2, y0, rightW, boxH);
    ctx.strokeRect(x0 + leftW + splitGap / 2, y0, rightW, boxH);

    ctx.fillStyle = "#e2e8f0";
    ctx.font = '700 17px ui-monospace, monospace';
    ctx.textAlign = "center";
    ctx.fillText("2x", x0 - splitGap / 2 + leftW / 2, y0 + boxH / 2 + 6);
    ctx.fillText(missedWarning ? "2·3=6 (not 3)" : "6", x0 + leftW + splitGap / 2 + rightW / 2, y0 + boxH / 2 + 6);

    ctx.fillStyle = "#94a3b8";
    ctx.font = '600 14px ui-monospace, monospace';
    ctx.fillText("2", x0 - splitGap / 2 - 20, y0 + boxH / 2 + 4);
    ctx.fillText("x", x0 - splitGap / 2 + leftW / 2, y0 - 14);
    ctx.fillText("+3", x0 + leftW + splitGap / 2 + rightW / 2, y0 - 14);

    if (beatIndex >= 2) {
      ctx.fillStyle = "#fbbf24";
      ctx.font = '600 15px ui-monospace, monospace';
      ctx.fillText("-(x - 4)  =  (-1)(x) + (-1)(-4)  =  -x + 4", cx, y0 + boxH + 44);
    }
  } else if (lesson.sceneKind === "kinematics_bridge") {
    const gx0 = cx - 200;
    const gy0 = cy + 85;
    const gw = 380;
    const gh = 175;
    drawArrow(ctx, gx0, gy0, gx0 + gw, gy0, "#94a3b8", 1.8);
    drawArrow(ctx, gx0, gy0, gx0, gy0 - gh, "#94a3b8", 1.8);

    ctx.fillStyle = "#94a3b8";
    ctx.font = '600 12px ui-monospace, monospace';
    ctx.textAlign = "left";
    ctx.fillText("v (m/s)", gx0 + 10, gy0 - gh + 12);
    ctx.textAlign = "right";
    ctx.fillText("t (s)", gx0 + gw - 6, gy0 + 20);

    const uY = gy0 - 80;
    const vY = gy0 - 135;
    const endX = gx0 + 290;
    const lineProgress = beatIndex === 0 ? 0.25 : beatIndex === 1 ? 0.55 : 1;
    const curX = gx0 + (endX - gx0) * lineProgress;
    const curY = uY + (vY - uY) * lineProgress;

    if (beatIndex >= 3) {
      const shadeP = Math.min(1, beatProgress * 1.2);
      const sx = gx0 + (endX - gx0) * shadeP;
      const sy = uY + (vY - uY) * shadeP;
      ctx.fillStyle = "rgba(56, 189, 248, 0.22)";
      ctx.beginPath();
      ctx.moveTo(gx0, gy0);
      ctx.lineTo(gx0, uY);
      ctx.lineTo(sx, sy);
      ctx.lineTo(sx, gy0);
      ctx.closePath();
      ctx.fill();
    }

    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(gx0, uY);
    ctx.lineTo(curX, curY);
    ctx.stroke();

    ctx.fillStyle = "#f8fafc";
    ctx.font = '600 13px ui-monospace, monospace';
    ctx.textAlign = "right";
    ctx.fillText(beatIndex === 0 ? "72 km/h ?" : "u = 20 m/s", gx0 - 10, uY + 4);
    if (beatIndex >= 2) {
      ctx.textAlign = "left";
      ctx.fillStyle = "#34d399";
      ctx.fillText("v = 30 m/s", endX + 8, vY + 4);
    }
    if (beatIndex >= 3) {
      ctx.textAlign = "center";
      ctx.fillStyle = "#bae6fd";
      ctx.fillText("Area = 125 m", gx0 + 145, gy0 - 38);
    }
  } else if (lesson.sceneKind === "projectile_vectors") {
    const ox = cx - 210;
    const oy = cy + 90;
    const rangePx = 420;
    const peakPx = 155;

    drawArrow(ctx, ox - 20, oy, ox + rangePx + 30, oy, "#64748b", 1.5);
    drawArrow(ctx, ox, oy + 20, ox, oy - peakPx - 35, "#64748b", 1.5);

    const progress =
      beatIndex === 0
        ? 0.15
        : beatIndex === 1
          ? 0.35 + beatProgress * 0.25
          : beatIndex === 2
            ? 0.5
            : 0.2 + ((tSec * 0.18) % 0.8);

    ctx.save();
    ctx.strokeStyle = "rgba(56, 189, 248, 0.45)";
    ctx.setLineDash([6, 5]);
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (let i = 0; i <= 50; i++) {
      const s = i / 50;
      const px = ox + s * rangePx;
      const py = oy - 4 * peakPx * s * (1 - s);
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.stroke();
    ctx.restore();

    const bx = ox + progress * rangePx;
    const by = oy - 4 * peakPx * progress * (1 - progress);
    const vyFactor = 1 - 2 * progress;

    ctx.fillStyle = "#f8fafc";
    ctx.beginPath();
    ctx.arc(bx, by, 8, 0, Math.PI * 2);
    ctx.fill();

    drawArrow(ctx, bx, by, bx + 58, by, "#10b981", 2.5);
    drawArrow(ctx, bx, by, bx, by - vyFactor * 64, "#f59e0b", 2.5);

    ctx.font = '600 12px ui-monospace, monospace';
    ctx.fillStyle = "#34d399";
    ctx.textAlign = "left";
    ctx.fillText("vx = const", bx + 62, by + 4);
    ctx.fillStyle = "#fbbf24";
    ctx.fillText(Math.abs(vyFactor) < 0.08 ? "vy = 0" : "vy", bx + 8, by - vyFactor * 64);
  } else {
    const baseLeftX = cx - 170;
    const baseY = cy + 95;
    const rampW = 320;
    const rampH = 165;

    ctx.fillStyle = "rgba(51, 65, 85, 0.7)";
    ctx.strokeStyle = "#94a3b8";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(baseLeftX, baseY);
    ctx.lineTo(baseLeftX + rampW, baseY);
    ctx.lineTo(baseLeftX, baseY - rampH);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    const angle = Math.atan2(rampH, rampW);
    const slideDist = beatIndex === 3 ? beatProgress * 45 : 0;
    const distFromTop = 145 + slideDist;
    const bx = baseLeftX + Math.cos(angle) * distFromTop;
    const by = baseY - rampH + Math.sin(angle) * distFromTop;

    ctx.save();
    ctx.translate(bx, by);
    ctx.rotate(angle);
    ctx.fillStyle = "#38bdf8";
    ctx.fillRect(-22, -32, 44, 32);
    ctx.strokeStyle = "#e0f2fe";
    ctx.strokeRect(-22, -32, 44, 32);

    if (beatIndex >= 2) {
      drawArrow(ctx, 0, -16, 0, -92, "#34d399", 2.5);
      ctx.fillStyle = "#34d399";
      ctx.font = '600 12px ui-monospace, monospace';
      ctx.fillText("N = mg cosθ", 8, -82);
      drawArrow(ctx, 0, -16, -54, -16, "#f59e0b", 2.5);
    }
    if (beatIndex >= 1) {
      drawArrow(ctx, 0, -16, 68, -16, "#f472b6", 2.5);
    }
    ctx.restore();

    drawArrow(ctx, bx, by - 16, bx, by + 76, "#e2e8f0", 2.5);
    ctx.fillStyle = "#e2e8f0";
    ctx.font = '600 12px ui-monospace, monospace';
    ctx.fillText("mg", bx + 8, by + 70);
  }
}

/* ----------------------------------------------------------- Mount Function */

export function mountLessons(
  container,
  { getLang = () => "en", onOpenLab = () => {}, onPracticeProblem = () => {} } = {},
) {
  if (!container) throw new Error("mountLessons requires a container element.");
  ensureLessonsStyles();

  const prefersReduced =
    typeof window !== "undefined" &&
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const state = {
    lang: getLang() === "hi" ? "hi" : "en",
    lessonId: LESSON_CATALOG[0].id,
    currentTime: 0,
    playing: false,
    speed: 1,
    captionsOn: true,
    voiceOn: false,
    exportTab: "none",
    lastBeatId: null,
    lastSpokenBeatId: null,
    copyTimer: 0,
  };

  container.innerHTML = "";
  const root = document.createElement("div");
  root.className = "lessons-shell";
  root.innerHTML = `
    <div class="lessons-selector" role="tablist" data-role="lesson-list"></div>
    <div class="lesson-player-card">
      <div class="lesson-stage">
        <canvas class="lesson-canvas" data-testid="explainer-canvas"></canvas>
        <div class="lesson-hud-top">
          <div class="lesson-hud-box">
            <div class="lesson-hud-beat" data-role="hud-beat"></div>
            <div class="lesson-hud-title" data-role="hud-title"></div>
          </div>
          <div class="lesson-hud-box lesson-hud-clock" data-role="hud-clock"></div>
        </div>
        <div class="lesson-katex-banner-wrap">
          <div class="lesson-katex-banner" data-role="katex-banner"></div>
        </div>
        <div class="lesson-subtitles" data-role="subtitles">
          <div class="lesson-subtitles-pill" data-role="subtitle-text"></div>
        </div>
      </div>
      <div class="lesson-controls-area">
        <div class="lesson-beats-grid" data-role="beat-pills"></div>
        <div class="lesson-scrubber-row">
          <span class="lesson-time-mono" data-role="time-cur">0.0s</span>
          <input type="range" min="0" step="0.1" data-role="scrubber" aria-label="Lesson timeline scrubber" />
          <span class="lesson-time-mono" data-role="time-dur">24s</span>
        </div>
        <div class="lesson-toolbar">
          <div class="lesson-btn-group">
            <button type="button" class="lesson-btn primary" data-act="play"></button>
            <button type="button" class="lesson-btn" data-act="replay"></button>
            <div class="lesson-speed-group" data-role="speed-group"></div>
          </div>
          <div class="lesson-btn-group">
            <button type="button" class="lesson-btn" data-act="captions"></button>
            <button type="button" class="lesson-btn" data-act="voice"></button>
            <button type="button" class="lesson-btn" data-act="export"></button>
          </div>
        </div>
        <div class="lesson-crosslinks">
          <button type="button" class="lesson-btn on" data-act="open-lab"></button>
          <button type="button" class="lesson-btn" data-act="practice-tutor"></button>
        </div>
        <div class="lesson-export-drawer" data-role="export-drawer" hidden></div>
      </div>
    </div>
  `;
  container.appendChild(root);

  const listEl = root.querySelector('[data-role="lesson-list"]');
  const canvas = root.querySelector('[data-testid="explainer-canvas"]');
  const hudBeatEl = root.querySelector('[data-role="hud-beat"]');
  const hudTitleEl = root.querySelector('[data-role="hud-title"]');
  const hudClockEl = root.querySelector('[data-role="hud-clock"]');
  const katexBannerEl = root.querySelector('[data-role="katex-banner"]');
  const subtitlesWrapEl = root.querySelector('[data-role="subtitles"]');
  const subtitleTextEl = root.querySelector('[data-role="subtitle-text"]');
  const beatPillsEl = root.querySelector('[data-role="beat-pills"]');
  const timeCurEl = root.querySelector('[data-role="time-cur"]');
  const timeDurEl = root.querySelector('[data-role="time-dur"]');
  const scrubberEl = root.querySelector('[data-role="scrubber"]');
  const speedGroupEl = root.querySelector('[data-role="speed-group"]');
  const exportDrawerEl = root.querySelector('[data-role="export-drawer"]');
  const playBtn = root.querySelector('[data-act="play"]');
  const replayBtn = root.querySelector('[data-act="replay"]');
  const captionsBtn = root.querySelector('[data-act="captions"]');
  const voiceBtn = root.querySelector('[data-act="voice"]');
  const exportBtn = root.querySelector('[data-act="export"]');
  const openLabBtn = root.querySelector('[data-act="open-lab"]');
  const practiceTutorBtn = root.querySelector('[data-act="practice-tutor"]');
  const ctx = canvas.getContext("2d");

  let dpr = Math.min(window.devicePixelRatio || 1, 2);
  function syncCanvas() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    const tw = Math.round(STAGE_W * dpr);
    const th = Math.round(STAGE_H * dpr);
    if (canvas.width !== tw || canvas.height !== th) {
      canvas.width = tw;
      canvas.height = th;
    }
  }
  syncCanvas();

  function getLesson() {
    return LESSON_CATALOG.find((l) => l.id === state.lessonId) || LESSON_CATALOG[0];
  }

  function getCopy() {
    return UI_COPY[state.lang] || UI_COPY.en;
  }

  function cancelSpeech() {
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      try {
        window.speechSynthesis.cancel();
      } catch {
        // ignore headless errors
      }
    }
  }

  function maybeSpeakBeat(beat) {
    if (!state.voiceOn || !state.playing) return;
    if (state.lastSpokenBeatId === beat.id) return;
    state.lastSpokenBeatId = beat.id;
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    try {
      window.speechSynthesis.cancel();
      const text = state.lang === "hi" ? beat.narration_hi : beat.narration_en;
      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = state.lang === "hi" ? "hi-IN" : "en-IN";
      utter.rate = Math.min(1.5, Math.max(0.75, state.speed));
      window.speechSynthesis.speak(utter);
    } catch {
      // graceful fallback
    }
  }

  function renderLessonSelector() {
    const copy = getCopy();
    listEl.innerHTML = LESSON_CATALOG.map((l) => {
      const active = l.id === state.lessonId;
      const tag = l.subject === "math" ? copy.mathTag : copy.physicsTag;
      const title = state.lang === "hi" ? l.title_hi : l.title_en;
      return `
        <button type="button" role="tab" aria-selected="${active}" class="lesson-pill ${active ? "active" : ""}" data-lesson-id="${l.id}">
          <span class="lesson-pill-tag">${tag}</span>
          <span>${title}</span>
        </button>`;
    }).join("");
  }

  function renderControlsStatic() {
    const copy = getCopy();
    const lesson = getLesson();
    scrubberEl.max = String(lesson.durationSec);
    timeDurEl.textContent = `${lesson.durationSec}s`;

    playBtn.textContent = state.playing ? copy.pause : copy.play;
    replayBtn.textContent = copy.replay;
    captionsBtn.textContent = copy.captions;
    captionsBtn.classList.toggle("on", state.captionsOn);
    captionsBtn.setAttribute("aria-pressed", String(state.captionsOn));

    voiceBtn.textContent = copy.voiceover;
    voiceBtn.classList.toggle("on", state.voiceOn);
    voiceBtn.setAttribute("aria-pressed", String(state.voiceOn));

    exportBtn.textContent = copy.exportBtn;
    exportBtn.classList.toggle("on", state.exportTab !== "none");

    openLabBtn.textContent = copy.testInLab;
    practiceTutorBtn.textContent = copy.practiceInTutor;

    speedGroupEl.innerHTML = [0.75, 1, 1.25, 1.5]
      .map(
        (r) =>
          `<button type="button" class="lesson-speed-btn ${state.speed === r ? "active" : ""}" data-speed="${r}">${r}x</button>`,
      )
      .join("");
  }

  function renderExportDrawer() {
    if (state.exportTab === "none") {
      exportDrawerEl.hidden = true;
      exportDrawerEl.innerHTML = "";
      return;
    }
    exportDrawerEl.hidden = false;
    const lesson = getLesson();
    const copy = getCopy();
    const content =
      state.exportTab === "vtt"
        ? generateWebVTT(lesson, state.lang)
        : state.exportTab === "manim"
          ? generateManimScript(lesson)
          : generateRemotionSpec(lesson, state.lang);
    const ext = state.exportTab === "vtt" ? ".vtt" : state.exportTab === "manim" ? ".py" : ".json";

    exportDrawerEl.innerHTML = `
      <div class="lesson-export-head">
        <div class="lesson-btn-group">
          <button type="button" class="lesson-btn ${state.exportTab === "manim" ? "on" : ""}" data-export-tab="manim">ManimCE (.py)</button>
          <button type="button" class="lesson-btn ${state.exportTab === "vtt" ? "on" : ""}" data-export-tab="vtt">WebVTT (.vtt)</button>
          <button type="button" class="lesson-btn ${state.exportTab === "remotion" ? "on" : ""}" data-export-tab="remotion">Remotion (.json)</button>
        </div>
        <div class="lesson-btn-group">
          <button type="button" class="lesson-btn" data-export-act="download">${copy.download} (${ext})</button>
          <button type="button" class="lesson-btn" data-export-act="copy">${copy.copy}</button>
          <button type="button" class="lesson-btn" data-export-act="close">${copy.close}</button>
        </div>
      </div>
      <pre class="lesson-export-code"></pre>
    `;
    exportDrawerEl.querySelector("pre").textContent = content;
  }

  function renderBeatAndStage() {
    const lesson = getLesson();
    const { beat, beatIndex } = findBeatAtTime(lesson, state.currentTime);
    const span = Math.max(0.1, beat.endSec - beat.startSec);
    const beatProgress = Math.min(1, Math.max(0, (state.currentTime - beat.startSec) / span));

    hudBeatEl.textContent = state.lang === "hi" ? beat.title_hi : beat.title_en;
    hudTitleEl.textContent = state.lang === "hi" ? lesson.title_hi : lesson.title_en;
    hudClockEl.textContent = `${formatClock(state.currentTime)} / ${formatClock(lesson.durationSec)}`;

    timeCurEl.textContent = `${state.currentTime.toFixed(1)}s`;
    scrubberEl.value = String(state.currentTime);

    subtitlesWrapEl.hidden = !state.captionsOn;
    subtitleTextEl.textContent = state.lang === "hi" ? beat.caption_hi : beat.caption_en;

    if (state.lastBeatId !== `${lesson.id}:${beat.id}`) {
      state.lastBeatId = `${lesson.id}:${beat.id}`;
      katexBannerEl.innerHTML = mathHtml(beat.katex);
      if (!prefersReduced) {
        katexBannerEl.classList.add("enter");
        requestAnimationFrame(() => katexBannerEl.classList.remove("enter"));
      }
      beatPillsEl.style.gridTemplateColumns = `repeat(${lesson.beats.length}, minmax(0, 1fr))`;
      beatPillsEl.innerHTML = lesson.beats
        .map((b, i) => {
          const label = state.lang === "hi" ? b.title_hi : b.title_en;
          return `<button type="button" class="lesson-beat-pill ${i === beatIndex ? "active" : ""}" data-beat-start="${b.startSec}">${label}</button>`;
        })
        .join("");
    }

    maybeSpeakBeat(beat);

    if (ctx) {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      drawLessonFrame(ctx, lesson, state.currentTime, beatIndex, beatProgress);
    }
  }

  function fullRefresh() {
    state.lastBeatId = null;
    renderLessonSelector();
    renderControlsStatic();
    renderBeatAndStage();
    renderExportDrawer();
  }

  function switchLesson(id) {
    if (!LESSON_CATALOG.some((l) => l.id === id)) return;
    state.lessonId = id;
    state.playing = false;
    state.currentTime = 0;
    state.lastSpokenBeatId = null;
    cancelSpeech();
    fullRefresh();
  }

  /* ---------------------------------------------------------- Event Handlers */

  root.addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;

    if (btn.dataset.lessonId) {
      switchLesson(btn.dataset.lessonId);
      return;
    }
    if (btn.dataset.beatStart !== undefined) {
      state.lastSpokenBeatId = null;
      state.currentTime = Number(btn.dataset.beatStart) + 0.01;
      cancelSpeech();
      renderBeatAndStage();
      return;
    }
    if (btn.dataset.speed) {
      state.speed = Number(btn.dataset.speed);
      renderControlsStatic();
      return;
    }
    if (btn.dataset.exportTab) {
      state.exportTab = btn.dataset.exportTab;
      renderControlsStatic();
      renderExportDrawer();
      return;
    }
    if (btn.dataset.exportAct) {
      const lesson = getLesson();
      const act = btn.dataset.exportAct;
      if (act === "close") {
        state.exportTab = "none";
        renderControlsStatic();
        renderExportDrawer();
      } else if (act === "download") {
        const isVtt = state.exportTab === "vtt";
        const isManim = state.exportTab === "manim";
        const text = isVtt
          ? generateWebVTT(lesson, state.lang)
          : isManim
            ? generateManimScript(lesson)
            : generateRemotionSpec(lesson, state.lang);
        const mime = isVtt ? "text/vtt;charset=utf-8" : isManim ? "text/x-python;charset=utf-8" : "application/json;charset=utf-8";
        const filename = isVtt
          ? `${lesson.id}.${state.lang}.vtt`
          : isManim
            ? `${lesson.id}.py`
            : `${lesson.id}.${state.lang}.remotion.json`;
        const blob = new Blob([text], { type: mime });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = filename;
        a.click();
        URL.revokeObjectURL(url);
      } else if (act === "copy") {
        const text = exportDrawerEl.querySelector("pre")?.textContent || "";
        navigator.clipboard?.writeText(text).then(() => {
          btn.textContent = getCopy().copied;
          window.clearTimeout(state.copyTimer);
          state.copyTimer = window.setTimeout(() => {
            btn.textContent = getCopy().copy;
          }, 1500);
        }).catch(() => {});
      }
      return;
    }

    const act = btn.dataset.act;
    if (act === "play") {
      const lesson = getLesson();
      if (!state.playing && state.currentTime >= lesson.durationSec - 0.05) {
        state.currentTime = 0;
        state.lastSpokenBeatId = null;
      }
      state.playing = !state.playing;
      if (!state.playing) {
        state.lastSpokenBeatId = null;
        cancelSpeech();
      }
      renderControlsStatic();
      renderBeatAndStage();
    } else if (act === "replay") {
      state.lastSpokenBeatId = null;
      state.currentTime = 0;
      state.playing = true;
      cancelSpeech();
      renderControlsStatic();
      renderBeatAndStage();
    } else if (act === "captions") {
      state.captionsOn = !state.captionsOn;
      renderControlsStatic();
      renderBeatAndStage();
    } else if (act === "voice") {
      state.voiceOn = !state.voiceOn;
      state.lastSpokenBeatId = null;
      if (!state.voiceOn) cancelSpeech();
      renderControlsStatic();
      renderBeatAndStage();
    } else if (act === "export") {
      state.exportTab = state.exportTab === "none" ? "manim" : "none";
      renderControlsStatic();
      renderExportDrawer();
    } else if (act === "open-lab") {
      onOpenLab(getLesson().labPreset);
    } else if (act === "practice-tutor") {
      const l = getLesson();
      onPracticeProblem(l.subject, l.tutorProblem, l.tutorSteps);
    }
  });

  scrubberEl.addEventListener("input", () => {
    state.lastSpokenBeatId = null;
    state.currentTime = Number(scrubberEl.value);
    cancelSpeech();
    renderBeatAndStage();
  });

  const onKeyDown = (e) => {
    if (!root.contains(document.activeElement)) return;
    if (document.activeElement && document.activeElement.tagName === "INPUT") return;
    if (e.code === "Space" && document.activeElement?.tagName !== "BUTTON") {
      e.preventDefault();
      playBtn.click();
    } else if (e.key === "ArrowLeft") {
      e.preventDefault();
      state.currentTime = Math.max(0, state.currentTime - 2);
      state.lastSpokenBeatId = null;
      cancelSpeech();
      renderBeatAndStage();
    } else if (e.key === "ArrowRight") {
      e.preventDefault();
      const lesson = getLesson();
      state.currentTime = Math.min(lesson.durationSec, state.currentTime + 2);
      state.lastSpokenBeatId = null;
      cancelSpeech();
      renderBeatAndStage();
    }
  };
  root.addEventListener("keydown", onKeyDown);

  let ro = null;
  if (typeof ResizeObserver !== "undefined") {
    ro = new ResizeObserver(() => {
      syncCanvas();
      renderBeatAndStage();
    });
    ro.observe(canvas);
  }

  let rafId = 0;
  let lastNow = performance.now();
  let destroyed = false;

  function tick(now) {
    if (destroyed) return;
    const dt = Math.min(0.1, Math.max(0, (now - lastNow) / 1000)) * state.speed;
    lastNow = now;
    if (state.playing) {
      const lesson = getLesson();
      state.currentTime += dt;
      if (state.currentTime >= lesson.durationSec) {
        state.currentTime = lesson.durationSec;
        state.playing = false;
        state.lastSpokenBeatId = null;
        renderControlsStatic();
      }
      renderBeatAndStage();
    }
    rafId = window.requestAnimationFrame(tick);
  }

  fullRefresh();
  rafId = window.requestAnimationFrame(tick);

  return {
    updateLang(nextLang) {
      const resolved = nextLang || getLang();
      state.lang = resolved === "hi" ? "hi" : "en";
      state.lastSpokenBeatId = null;
      cancelSpeech();
      fullRefresh();
    },
    selectLesson(id) {
      switchLesson(id);
    },
    destroy() {
      destroyed = true;
      window.cancelAnimationFrame(rafId);
      window.clearTimeout(state.copyTimer);
      cancelSpeech();
      if (ro) ro.disconnect();
      root.removeEventListener("keydown", onKeyDown);
      container.innerHTML = "";
    },
  };
}
