/* Cognify — generative UI registry (Tier-1 allow-listed components + Tier-2 Doubt SVG Scene).
 *
 * The server sends { id, props }. This file owns how each id is drawn. There is
 * no eval, no model-authored markup, no remote component. An unknown id falls
 * back to the proof table, so a bad payload is never a blank screen.
 *
 * Every renderer returns a cleanup function. Every animation honours
 * prefers-reduced-motion by rendering the final state immediately.
 */

import { mathHtml } from "./math.js?v=5";

const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const STR = {
  en: {
    root: "root",
    lost: "lost",
    signCross: "it has to cross the equals sign",
    signFlip: "and its sign has to flip as it lands",
    signWrong: "this line crossed without flipping",
    signRight: "same move, sign flipped - now the two sides still agree",
    signWitness: (w) => `x = ${w} satisfies the previous line, not this one`,
    signGeneric: "flip the sign and the solution set is preserved",
    tileFirst: "the factor reaches the first term…",
    tileSecond: "…and must reach every term inside, not just the first",
    tileSignSecond: "…the minus sign flips the sign of every term inside the bracket",
    tileSummary: (e, g) => `expected ${e}   ·   you wrote ${g}`,
    rootsBefore: (n) => `${n} solution${n === 1 ? "" : "s"} on the previous line`,
    rootsDivide: "dividing both sides by x…",
    rootsNone: "no root is lost here",
    rootsAfter: (b, a) => `${b} went in, ${a} came out - dividing by x destroyed the missing root`,
    powerMult: "multiplying powers of the same base",
    powerAdd: (a, b, s) => `${a} + ${b} = ${s}. The exponents add.`,
    powerWrong: (a, b, p) => `you multiplied them: ${a} × ${b} = ${p}. That rule is for a power of a power.`,
    balanceStart: "both sides must weigh the same",
    balanceTip: "the scale tips: one side is heavier",
    balanceFix: "the structure is right, so only a number needs recomputing",
    dialUnit: "m/s → km/h",
    dialNote: "×3.6 - the dial has to turn before the number is right",
    clearVerified: "Verified solution",
    clearSoFar: "Sound so far",
    clearBody: (n) => `${n} line(s), every one equivalent. Your last line states the answer.`,
    clearBodyOpen: (n) => `${n} line(s), every one equivalent. Write x = ... to close it.`,
    kbNonSi: "Given (Non-SI)",
    kbSi: "SI Unit",
    kbRawBar: "Raw number",
    kbSiBar: "SI value",
    kbNote: "Convert measurements to SI units before substituting into the physics law.",
    parabRootsLocked: "Roots locked (r₁, r₂)",
    parabTwoRoots: "2 real roots",
    parabOneRoot: "1 repeated root",
    parabNoRoots: "0 real roots",
    parabReset: "Reset a, b, c",
    fbdMass: "Mass",
    fbdApplied: "Applied F",
    fbdFriction: "Friction f",
    fbdNet: "Net F",
    fbdAccel: "Accel a",
    sysLocked: "Intersection (x*, y*) hidden while Answer Lock is active",
    sysNote: "Two lines meet at one shared solution point.",
    doubtStep: (i) => `Step ${i + 1}`,
    doubtPlay: "Play",
    doubtPause: "Pause",
    status_verified: "holds",
    status_incorrect: "breaks",
    status_answer: "answer",
    status_unverified: "unread",
    status_skipped: "not judged",
    fallback: "component fallback",
  },
  hi: {
    root: "मूल",
    lost: "खो गया",
    signCross: "इसे '=' के पार जाना है",
    signFlip: "और पार जाते ही चिह्न बदलना है",
    signWrong: "यह पंक्ति बिना चिह्न बदले पार कर गई",
    signRight: "वही कदम, चिह्न बदला - अब दोनों पक्ष सहमत हैं",
    signWitness: (w) => `x = ${w} पिछली पंक्ति को संतुष्ट करता है, इस पंक्ति को नहीं`,
    signGeneric: "चिह्न बदलिए और हल-समुच्चय वही रहेगा",
    tileFirst: "गुणक पहले पद तक पहुँचता है…",
    tileSecond: "…और अंदर के हर पद तक, केवल पहले तक नहीं",
    tileSignSecond: "…ऋण चिह्न कोष्ठक के अंदर हर पद का चिह्न बदलता है",
    tileSummary: (e, g) => `अपेक्षित ${e}   ·   आपने लिखा ${g}`,
    rootsBefore: (n) => `पिछली पंक्ति में ${n} हल`,
    rootsDivide: "दोनों पक्षों को x से भाग…",
    rootsNone: "यहाँ कोई मूल नहीं खोया",
    rootsAfter: (b, a) => `${b} थे, ${a} रह गए - x से भाग देने ने मूल मिटा दिया`,
    powerMult: "एक ही आधार की घातों का गुणा",
    powerAdd: (a, b, s) => `${a} + ${b} = ${s}. घातें जुड़ती हैं।`,
    powerWrong: (a, b, p) => `आपने गुणा किया: ${a} × ${b} = ${p}. यह नियम घात पर घात के लिए है।`,
    balanceStart: "दोनों पक्ष बराबर तौलने चाहिए",
    balanceTip: "तराज़ू झुकता है: एक पक्ष भारी है",
    balanceFix: "ढाँचा सही है, केवल एक संख्या दोबारा जोड़नी है",
    dialUnit: "मी/से → किमी/घंटा",
    dialNote: "×3.6 - संख्या सही होने से पहले डायल घूमना चाहिए",
    clearVerified: "सत्यापित हल",
    clearSoFar: "अब तक सही",
    clearBody: (n) => `${n} पंक्तियाँ, सब समतुल्य। आपकी अंतिम पंक्ति उत्तर बताती है।`,
    clearBodyOpen: (n) => `${n} पंक्तियाँ, सब समतुल्य। पूरा करने के लिए x = ... लिखिए।`,
    kbNonSi: "दी गई इकाई (Non-SI)",
    kbSi: "SI इकाई",
    kbRawBar: "कच्चा मान",
    kbSiBar: "SI मान",
    kbNote: "भौतिकी सूत्र में मान रखने से पहले दी गई इकाइयों को SI में बदलें।",
    parabRootsLocked: "मूल छिपे हैं (r₁, r₂)",
    parabTwoRoots: "2 वास्तविक मूल",
    parabOneRoot: "1 समान मूल",
    parabNoRoots: "0 वास्तविक मूल",
    parabReset: "रीसेट करें",
    fbdMass: "द्रव्यमान",
    fbdApplied: "बल F",
    fbdFriction: "घर्षण f",
    fbdNet: "कुल बल",
    fbdAccel: "त्वरण a",
    sysLocked: "उत्तर लॉक सक्रिय है — प्रतिच्छेदन बिंदु (x*, y*) छिपा है",
    sysNote: "दोनों रेखाएँ एक साझा हल बिंदु पर मिलती हैं।",
    doubtStep: (i) => `चरण ${i + 1}`,
    doubtPlay: "चलाएँ",
    doubtPause: "रोकें",
    status_verified: "सही",
    status_incorrect: "गलत",
    status_answer: "उत्तर",
    status_unverified: "अपठित",
    status_skipped: "जाँच नहीं",
    fallback: "घटक विकल्प",
  },
};

function L(spec, key, ...args) {
  const lang = typeof spec === "string" ? spec : spec && spec.lang;
  const table = STR[lang] || STR.en;
  const value = table[key] ?? STR.en[key] ?? key;
  return typeof value === "function" ? value(...args) : value;
}

const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text != null) node.textContent = text;
  return node;
};

// Typeset a math string with the vendored KaTeX. Plain text becomes a span.
const mathEl = (cls, raw, tag = "span") => {
  const node = el(tag, cls);
  node.innerHTML = mathHtml(raw ?? "");
  return node;
};

const NS = "http://www.w3.org/2000/svg";
const svgEl = (tag, attrs = {}) => {
  const node = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v !== undefined && v !== null) node.setAttribute(k, String(v));
  }
  return node;
};

function anim(node, frames, options) {
  if (!node || reduced() || typeof node.animate !== "function") return null;
  return node.animate(frames, options);
}

function timeline(frames, total = 6000) {
  if (reduced()) {
    frames.forEach(([, fn]) => fn());
    return () => {};
  }
  let elapsed = 0;
  let last = performance.now();
  let paused = false;
  const fired = new Set();
  const id = setInterval(() => {
    const now = performance.now();
    if (!paused) elapsed += now - last;
    last = now;
    frames.forEach(([at, fn], i) => {
      if (elapsed >= at && !fired.has(i)) {
        fired.add(i);
        fn();
      }
    });
    if (elapsed >= total) clearInterval(id);
  }, 60);
  const cleanup = () => clearInterval(id);
  cleanup.pause = () => { paused = true; };
  cleanup.resume = () => { paused = false; };
  cleanup.toggle = () => { paused = !paused; return paused; };
  cleanup.paused = () => paused;
  cleanup.total = total;
  return cleanup;
}

/* ------------------------------------------------------------- proof table */

function proofTable(spec, mount) {
  const rows = (spec.props && spec.props.rows) || [];
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const table = el("div", "proof-rows");
  rows.forEach((row, i) => {
    const line = el("div", `proof-row ${row.status || ""}`);
    line.appendChild(el("span", "proof-idx", String(i + 1).padStart(2, "0")));
    line.appendChild(mathEl("proof-math", row.line || "—"));
    line.appendChild(el("span", `pill ${row.status || ""}`, L(spec, `status_${row.status}`)));
    line.style.opacity = reduced() ? 1 : 0;
    table.appendChild(line);
  });
  mount.appendChild(table);
  return timeline(rows.map((_, i) => [i * 160, () => {
    anim(table.children[i], [{ opacity: 0, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }],
      { duration: 320, easing: "ease-out", fill: "forwards" });
  }]), rows.length * 160 + 400);
}

/* --------------------------------------------------------------- sign line */

function signLine(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));

  const prev = spec.props.previous || "x^2 - x = 6";
  const curr = spec.props.current || "x^2 = 6 - x";
  const stage = el("div", "gv-stage sign-stage");

  const box = el("div", "sign-eqbox");
  box.appendChild(mathEl("sign-eq", prev));
  const chip = el("span", "sign-chip");
  chip.innerHTML = mathHtml(spec.props.term || "-x");
  box.appendChild(chip);
  stage.appendChild(box);

  const note = el("div", "gv-note", L(spec, "signCross"));
  const wrong = el("code", "gv-wrong", "");
  const right = el("code", "gv-right", "");
  stage.append(note, wrong, right);
  mount.appendChild(stage);

  const rawTerm = spec.props.term || "-x";
  const flippedTerm = rawTerm.startsWith("-") ? rawTerm.replace("-", "+") : (rawTerm.startsWith("+") ? rawTerm.replace("+", "-") : `-${rawTerm}`);

  return timeline([
    [300, () => {
      chip.innerHTML = mathHtml(rawTerm);
      chip.classList.add("armed");
      note.textContent = L(spec, "signCross");
    }],
    [900, () => {
      anim(chip, [
        { transform: "translate(0px, 0px) rotate(0deg)", opacity: 1 },
        { transform: "translate(150px, -10px) rotate(4deg)", opacity: 1 },
      ], { duration: 1000, easing: "cubic-bezier(.4,0,.2,1)", fill: "forwards" });
    }],
    [1950, () => {
      chip.innerHTML = mathHtml(flippedTerm);
      chip.classList.add("flipped");
      note.textContent = L(spec, "signFlip");
    }],
    [2900, () => {
      note.textContent = L(spec, "signWrong");
      wrong.innerHTML = `<span class="gv-mark" aria-hidden="true">✗</span> ${mathHtml(curr)}`;
      anim(wrong, [{ opacity: 0 }, { opacity: 1 }], { duration: 380, fill: "forwards" });
    }],
    [3900, () => {
      note.textContent = L(spec, "signRight");
      right.textContent = spec.props.witness
        ? L(spec, "signWitness", spec.props.witness)
        : L(spec, "signGeneric");
      anim(right, [{ opacity: 0 }, { opacity: 1 }], { duration: 380, fill: "forwards" });
    }],
  ]);
}

/* ------------------------------------------------------------ algebra tiles */

function splitTerms(expr) {
  const clean = String(expr || "").replace(/\s+/g, "");
  if (!clean) return [];
  const parts = clean.split(/(?=[+-])/).filter(Boolean);
  return parts;
}

function algebraTiles(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const stage = el("div", "gv-stage tiles-stage");

  const isSignBracket = !!spec.props.isSignBracket;
  const factor = spec.props.factor || (isSignBracket ? "-1" : "3");
  const inner = spec.props.inner && spec.props.inner.length ? spec.props.inner : ["x", isSignBracket ? "-3" : "2"];
  const expected = spec.props.expectedExpr || (isSignBracket ? "-x + 3" : "3x + 6");
  const got = spec.props.got || (isSignBracket ? "2 - x - 3" : "3x + 2");

  const expTerms = splitTerms(expected);
  const gotTerms = splitTerms(got);

  const outside = mathEl("tile outside", factor, "div");
  const bracket = el("div", "tile-group");
  const inside = inner.map((term) => {
    const tile = mathEl("tile", term, "div");
    bracket.appendChild(tile);
    return tile;
  });

  const arrow = el("div", "tile-arrow", "×");
  const result = el("div", "tile-group result");
  const r1Text = (expTerms[0] || expected).replace(/^\+/, "");
  const r2ExpText = (expTerms[1] || expTerms[0] || expected).replace(/^\+/, "+ ");
  const r2GotText = (gotTerms[gotTerms.length - 1] || "?").replace(/^\+/, "");

  const r1 = mathEl("tile filled", r1Text, "div");
  const r2 = mathEl("tile missed", r2GotText, "div");

  result.append(r1, r2);
  stage.append(outside, bracket, arrow, result);
  const note = el("div", "gv-note", "");
  stage.appendChild(note);
  mount.appendChild(stage);

  return timeline([
    [300, () => {
      note.textContent = L(spec, "tileFirst");
      anim(r1, [{ transform: "scale(.9)", opacity: .4 }, { transform: "scale(1)", opacity: 1 }],
        { duration: 600, fill: "forwards" });
    }],
    [1300, () => {
      note.textContent = isSignBracket ? L(spec, "tileSignSecond") : L(spec, "tileSecond");
      r2.classList.remove("missed");
      r2.classList.add("filled");
      r2.innerHTML = mathHtml(r2ExpText);
      anim(r2, [{ transform: "scale(1)" }, { transform: "scale(1.16)" }, { transform: "scale(1)" }],
        { duration: 600, fill: "forwards" });
    }],
    [3000, () => {
      note.textContent = L(spec, "tileSummary", expected, got);
      if (inside.length > 1) inside[1].classList.add("filled");
    }],
  ]);
}

/* ---------------------------------------------------------------- root line */

function rootLine(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const stage = el("div", "gv-stage root-stage");
  const width = 420, height = 104, pad = 40;

  const before = Math.max(1, Number(spec.props.previousCount ?? 2));
  const after = Number(spec.props.currentCount ?? Math.max(1, before - 1));
  const svg = svgEl("svg", { viewBox: `0 0 ${width} ${height}`, class: "gv-svg" });

  svg.appendChild(svgEl("line", {
    x1: pad, y1: 58, x2: width - pad, y2: 58, class: "root-axis",
  }));

  const step = (width - pad * 2) / Math.max(1, before);
  const dots = [];
  for (let i = 0; i < before; i += 1) {
    const cx = pad + step * i + step / 2;
    const g = svgEl("g", {});
    const c = svgEl("circle", { cx, cy: 58, r: 7, class: "root-dot" });
    const t = svgEl("text", {
      x: cx, y: 88, "text-anchor": "middle", class: "root-label",
    });
    t.textContent = L(spec, "root");
    g.append(c, t);
    svg.appendChild(g);
    dots.push({ g, c, t });
  }

  stage.appendChild(svg);
  const note = el("div", "gv-note", L(spec, "rootsBefore", before));
  stage.appendChild(note);
  mount.appendChild(stage);

  const lost = dots.length - Math.max(1, after);
  return timeline([
    [900, () => { note.textContent = L(spec, "rootsDivide"); }],
    [1500, () => {
      const victims = dots.slice(0, Math.max(0, lost));
      victims.forEach((dot) => {
        dot.c.classList.add("root-lost");
        dot.t.classList.add("root-lost-label");
        dot.t.textContent = L(spec, "lost");
      });
    }],
    [2700, () => {
      note.textContent = before === after
        ? L(spec, "rootsNone")
        : L(spec, "rootsAfter", before, after);
    }],
  ]);
}

/* -------------------------------------------------------------- power stack */

function powerStack(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const stage = el("div", "gv-stage power-stage");
  const e1 = Number(spec.props.e1 ?? 3);
  const e2 = Number(spec.props.e2 ?? 2);
  const base = spec.props.base || "x";
  const sum = Number(spec.props.sum ?? e1 + e2);
  const product = Number(spec.props.product ?? e1 * e2);

  const row = el("div", "power-row");
  const baseNode = mathEl("power-base", base);
  const c1 = el("code", "power-chip", String(e1));
  const op = el("code", "power-op", "·");
  const c2 = el("code", "power-chip", String(e2));
  row.append(baseNode, c1, op, c2);
  const out = mathEl("power-out", `${base}^?`);
  const note = el("div", "gv-note", "");
  stage.append(row, out, note);
  mount.appendChild(stage);

  return timeline([
    [600, () => {
      anim(c1, [{ transform: "translateY(0)" }, { transform: "translateY(-14px)" }], { duration: 600, fill: "forwards" });
      anim(c2, [{ transform: "translateY(0)" }, { transform: "translateY(-14px)" }], { duration: 600, fill: "forwards" });
      note.textContent = L(spec, "powerMult");
    }],
    [1500, () => {
      out.innerHTML = mathHtml(`${base}^${sum}`);
      out.classList.add("good");
      note.textContent = L(spec, "powerAdd", e1, e2, sum);
    }],
    [3000, () => {
      out.innerHTML = mathHtml(`${base}^${product}`);
      out.classList.remove("good");
      out.classList.add("bad");
      note.textContent = L(spec, "powerWrong", e1, e2, product);
    }],
  ]);
}

/* ------------------------------------------------------------ balance model */

function balanceModel(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const stage = el("div", "gv-stage balance-stage");
  const beam = el("div", "beam");
  const left = mathEl("pan", spec.props.left || "22", "div");
  const right = mathEl("pan", spec.props.right || "17", "div");
  beam.append(left, el("div", "fulcrum", "▲"), right);
  const note = el("div", "gv-note", L(spec, "balanceStart"));
  stage.append(beam, note);
  mount.appendChild(stage);

  return timeline([
    [600, () => {
      anim(beam, [{ transform: "rotate(0deg)" }, { transform: "rotate(-9deg)" }],
        { duration: 900, easing: "cubic-bezier(.34,1.4,.64,1)", fill: "forwards" });
      note.textContent = L(spec, "balanceTip");
    }],
    [2000, () => { note.textContent = L(spec, "balanceFix"); }],
  ]);
}

/* ----------------------------------------------------------------- unit dial */

function unitDial(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const stage = el("div", "gv-stage dial-stage");
  const svg = svgEl("svg", { viewBox: "0 0 160 160", class: "gv-svg dial" });
  svg.appendChild(svgEl("circle", { cx: 80, cy: 80, r: 62, class: "dial-track" }));
  const needle = svgEl("line", { x1: 80, y1: 80, x2: 80, y2: 30, class: "dial-needle" });
  svg.appendChild(needle);
  svg.appendChild(svgEl("circle", { cx: 80, cy: 80, r: 5, class: "dial-hub" }));
  stage.appendChild(svg);
  const note = el("div", "gv-note", L(spec, "dialUnit"));
  stage.appendChild(note);
  mount.appendChild(stage);

  return timeline([
    [600, () => {
      anim(needle, [{ transform: "rotate(0deg)" }, { transform: "rotate(216deg)" }],
        { duration: 1100, easing: "cubic-bezier(.4,0,.2,1)", fill: "forwards", transformOrigin: "80px 80px" });
      note.textContent = L(spec, "dialNote");
    }],
  ]);
}

/* --------------------------------------------------------- kinematics bridge */

function kinematicsBridge(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const p = spec.props || {};
  const rawVal = Number(p.rawValue ?? p.rawSpeed ?? 72);
  const rawUnit = p.rawUnit || "km/h";
  const siVal = Number(p.siValue ?? p.siSpeed ?? 20);
  const siUnit = p.siUnit || "m/s";
  const ratio = Number(p.unitRatio ?? 3.6);

  let opText = `÷ ${ratio}`;
  if (rawUnit === "km/h") opText = "× 5/18 (÷ 3.6)";
  else if (rawUnit === "g" || rawUnit === "mA") opText = "÷ 1000";

  const stage = el("div", "gv-stage kb-stage");
  const pipe = el("div", "kb-pipeline");

  const rawNode = el("div", "kb-node raw");
  rawNode.append(el("span", "kb-node-tag", L(spec, "kbNonSi")), el("span", "kb-node-val", `${rawVal} ${rawUnit}`));

  const opPill = el("div", "kb-op", opText);

  const siNode = el("div", "kb-node si");
  siNode.append(el("span", "kb-node-tag", L(spec, "kbSi")), el("span", "kb-node-val", `${siVal} ${siUnit}`));

  pipe.append(rawNode, opPill, siNode);

  const vecWrap = el("div", "kb-vector-wrap");
  const maxRef = Math.max(rawVal, siVal, 1);
  const rawPct = Math.max(12, Math.min(100, (rawVal / maxRef) * 100));
  const siPct = Math.max(12, Math.min(100, (siVal / maxRef) * 100));

  const row1 = el("div", "kb-vector-row");
  const track1 = el("div", "kb-bar-track");
  const fill1 = el("div", "kb-bar-fill raw");
  fill1.style.width = reduced() ? `${rawPct}%` : "0%";
  track1.appendChild(fill1);
  row1.append(el("span", "", `${L(spec, "kbRawBar")}`), track1);

  const row2 = el("div", "kb-vector-row");
  const track2 = el("div", "kb-bar-track");
  const fill2 = el("div", "kb-bar-fill si");
  fill2.style.width = reduced() ? `${siPct}%` : "0%";
  track2.appendChild(fill2);
  row2.append(el("span", "", `${L(spec, "kbSiBar")}`), track2);

  vecWrap.append(row1, row2);
  const note = el("div", "gv-note", L(spec, "kbNote"));
  stage.append(pipe, vecWrap, note);
  mount.appendChild(stage);

  return timeline([
    [250, () => {
      fill1.style.width = `${rawPct}%`;
      anim(opPill, [{ transform: "scale(0.85)", opacity: 0.4 }, { transform: "scale(1)", opacity: 1 }], { duration: 400, fill: "forwards" });
    }],
    [950, () => {
      fill2.style.width = `${siPct}%`;
      anim(siNode, [{ transform: "scale(0.92)" }, { transform: "scale(1.05)" }, { transform: "scale(1)" }], { duration: 500, fill: "forwards" });
    }],
  ], 2400);
}

/* ------------------------------------------------------- quadratic parabola */

function quadraticParabola(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const p = spec.props || {};
  const initA = Number(p.a ?? 1) || 1;
  const initB = Number(p.b ?? -1);
  const initC = Number(p.c ?? -6);
  const revealRoots = !!p.revealRoots;

  let curB = initB;
  let curC = initC;

  const stage = el("div", "gv-stage parab-stage");
  const eqReadout = el("div", "genui-readout-row");
  const eqNode = el("span", "mono");
  const discBadge = el("span", "pill neutral");
  eqReadout.append(eqNode, discBadge);

  const controls = el("div", "genui-controls-row");
  const bWrap = el("div", "genui-slider");
  const bLbl = el("label", "", "");
  const bVal = el("span", "", String(curB));
  bLbl.append(el("span", "", "b"), bVal);
  const bRange = el("input", "");
  Object.assign(bRange, { type: "range", min: "-10", max: "10", step: "0.5", value: String(curB) });
  bRange.setAttribute("aria-label", "Coefficient b");
  bWrap.append(bLbl, bRange);

  const cWrap = el("div", "genui-slider");
  const cLbl = el("label", "", "");
  const cVal = el("span", "", String(curC));
  cLbl.append(el("span", "", "c"), cVal);
  const cRange = el("input", "");
  Object.assign(cRange, { type: "range", min: "-12", max: "12", step: "0.5", value: String(curC) });
  cRange.setAttribute("aria-label", "Coefficient c");
  cWrap.append(cLbl, cRange);

  const resetBtn = el("button", "ghost small", L(spec, "parabReset"));
  resetBtn.type = "button";
  controls.append(bWrap, cWrap, resetBtn);

  const svgBox = el("div", "genui-svg-box");
  const W = 420, H = 230;
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Quadratic parabola plot" });
  svgBox.appendChild(svg);

  stage.append(eqReadout, svgBox, controls);
  mount.appendChild(stage);

  function draw() {
    svg.innerHTML = "";
    const a = initA;
    const b = curB;
    const c = curC;
    const disc = b * b - 4 * a * c;

    const bSign = b >= 0 ? `+ ${b}` : `- ${Math.abs(b)}`;
    const cSign = c >= 0 ? `+ ${c}` : `- ${Math.abs(c)}`;
    eqNode.innerHTML = mathHtml(`y = ${a === 1 ? "" : a}x^2 ${bSign}x ${cSign}`);

    if (disc > 1e-6) {
      discBadge.className = "pill holds";
      discBadge.textContent = `Δ = ${disc.toFixed(1)} · ${L(spec, "parabTwoRoots")}`;
    } else if (Math.abs(disc) <= 1e-6) {
      discBadge.className = "pill answer";
      discBadge.textContent = `Δ = 0 · ${L(spec, "parabOneRoot")}`;
    } else {
      discBadge.className = "pill breaks";
      discBadge.textContent = `Δ = ${disc.toFixed(1)} · ${L(spec, "parabNoRoots")}`;
    }

    const xMin = -8, xMax = 8;
    const yMin = -12, yMax = 14;
    const mapX = (x) => ((x - xMin) / (xMax - xMin)) * W;
    const mapY = (y) => H - ((y - yMin) / (yMax - yMin)) * H;

    // Axes
    const xAxisY = mapY(0);
    const yAxisX = mapX(0);
    svg.appendChild(svgEl("line", { x1: 0, y1: xAxisY, x2: W, y2: xAxisY, stroke: "var(--color-rule-strong)", "stroke-width": 1.2 }));
    svg.appendChild(svgEl("line", { x1: yAxisX, y1: 0, x2: yAxisX, y2: H, stroke: "var(--color-rule-strong)", "stroke-width": 1.2 }));

    // Parabola curve
    let d = "";
    for (let i = 0; i <= 80; i++) {
      const x = xMin + (i / 80) * (xMax - xMin);
      const y = a * x * x + b * x + c;
      const px = mapX(x).toFixed(1);
      const py = Math.max(-20, Math.min(H + 20, mapY(y))).toFixed(1);
      d += i === 0 ? `M ${px} ${py}` : ` L ${px} ${py}`;
    }
    svg.appendChild(svgEl("path", { d, fill: "none", stroke: "var(--color-accent)", "stroke-width": 2.5 }));

    // Vertex dot
    const vx = -b / (2 * a);
    const vy = a * vx * vx + b * vx + c;
    if (vx >= xMin && vx <= xMax && vy >= yMin && vy <= yMax) {
      svg.appendChild(svgEl("circle", { cx: mapX(vx), cy: mapY(vy), r: 4.5, fill: "var(--color-info)" }));
    }

    // Roots on x-axis (Answer Lock safe!)
    if (disc >= 0) {
      const sq = Math.sqrt(disc);
      const roots = disc === 0 ? [-b / (2 * a)] : [(-b - sq) / (2 * a), (-b + sq) / (2 * a)];
      roots.forEach((r, idx) => {
        if (r < xMin || r > xMax) return;
        const cx = mapX(r);
        svg.appendChild(svgEl("circle", { cx, cy: xAxisY, r: 5.5, fill: "var(--color-success)" }));
        const lbl = svgEl("text", {
          x: cx, y: xAxisY - 10, "text-anchor": "middle",
          fill: "var(--color-ink)", "font-size": 11, "font-family": "var(--font-math)",
        });
        lbl.textContent = revealRoots ? r.toFixed(2).replace(/\.00$/, "") : (roots.length === 1 ? "r₁" : `r${idx + 1}`);
        svg.appendChild(lbl);
      });
    }
  }

  bRange.addEventListener("input", () => {
    curB = Number(bRange.value);
    bVal.textContent = String(curB);
    draw();
  });
  cRange.addEventListener("input", () => {
    curC = Number(cRange.value);
    cVal.textContent = String(curC);
    draw();
  });
  resetBtn.addEventListener("click", () => {
    curB = initB;
    curC = initC;
    bRange.value = String(curB);
    cRange.value = String(curC);
    bVal.textContent = String(curB);
    cVal.textContent = String(curC);
    draw();
  });

  draw();
  return () => {};
}

/* -------------------------------------------------------- free body diagram */

function freeBodyDiagram(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const p = spec.props || {};
  const massKg = Math.max(0.1, Number(p.massKg ?? 5));
  let appliedF = Number(p.appliedForceN ?? 20);
  let frictionF = Number(p.frictionN ?? 0);

  const stage = el("div", "gv-stage fbd-stage");
  const readout = el("div", "genui-readout-row");
  const massPill = el("span", "pill neutral", `${L(spec, "fbdMass")}: ${massKg} kg`);
  const netPill = el("span", "pill holds", "");
  const accPill = el("span", "pill answer", "");
  readout.append(massPill, netPill, accPill);

  const svgBox = el("div", "genui-svg-box");
  const W = 420, H = 220;
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Free body force diagram" });
  svgBox.appendChild(svg);

  const controls = el("div", "genui-controls-row");
  const fWrap = el("div", "genui-slider");
  const fLbl = el("label", "", "");
  const fVal = el("span", "", `${appliedF} N`);
  fLbl.append(el("span", "", L(spec, "fbdApplied")), fVal);
  const fRange = el("input", "");
  Object.assign(fRange, { type: "range", min: "0", max: "100", step: "1", value: String(appliedF) });
  fWrap.append(fLbl, fRange);

  const frWrap = el("div", "genui-slider");
  const frLbl = el("label", "", "");
  const frVal = el("span", "", `${frictionF} N`);
  frLbl.append(el("span", "", L(spec, "fbdFriction")), frVal);
  const frRange = el("input", "");
  Object.assign(frRange, { type: "range", min: "0", max: "60", step: "1", value: String(frictionF) });
  frWrap.append(frLbl, frRange);

  controls.append(fWrap, frWrap);
  stage.append(readout, svgBox, controls);
  mount.appendChild(stage);

  function drawArrow(x1, y1, x2, y2, color, label, lx, ly) {
    svg.appendChild(svgEl("line", { x1, y1, x2, y2, stroke: color, "stroke-width": 3, "stroke-linecap": "round" }));
    const ang = Math.atan2(y2 - y1, x2 - x1);
    const hl = 8;
    const p1x = x2 - hl * Math.cos(ang - 0.45);
    const p1y = y2 - hl * Math.sin(ang - 0.45);
    const p2x = x2 - hl * Math.cos(ang + 0.45);
    const p2y = y2 - hl * Math.sin(ang + 0.45);
    svg.appendChild(svgEl("polygon", { points: `${x2},${y2} ${p1x},${p1y} ${p2x},${p2y}`, fill: color }));
    if (label) {
      const t = svgEl("text", { x: lx, y: ly, fill: color, "font-size": 11, "font-family": "var(--font-math)", "font-weight": 600, "text-anchor": "middle" });
      t.textContent = label;
      svg.appendChild(t);
    }
  }

  function draw() {
    svg.innerHTML = "";
    const fNet = appliedF - frictionF;
    const accel = fNet / massKg;
    const weight = massKg * 9.8;
    netPill.textContent = `${L(spec, "fbdNet")}: ${fNet.toFixed(1)} N`;
    accPill.textContent = `${L(spec, "fbdAccel")}: ${accel.toFixed(2)} m/s²`;

    const cx = 210, cy = 122;
    // Ground
    svg.appendChild(svgEl("line", { x1: 40, y1: 152, x2: 380, y2: 152, stroke: "var(--color-rule-strong)", "stroke-width": 2 }));
    // Block
    svg.appendChild(svgEl("rect", {
      x: cx - 34, y: cy - 28, width: 68, height: 56, rx: 6,
      fill: "var(--color-info-soft)", stroke: "var(--color-info)", "stroke-width": 2,
    }));
    const mTxt = svgEl("text", { x: cx, y: cy + 4, "text-anchor": "middle", fill: "var(--color-ink)", "font-size": 12, "font-family": "var(--font-math)", "font-weight": 600 });
    mTxt.textContent = `${massKg} kg`;
    svg.appendChild(mTxt);

    // Normal & Weight
    drawArrow(cx, cy - 28, cx, cy - 78, "var(--color-success)", `N = ${weight.toFixed(0)} N`, cx, cy - 86);
    drawArrow(cx, cy + 28, cx, cy + 78, "var(--color-danger)", `mg = ${weight.toFixed(0)} N`, cx, cy + 92);

    // Applied force & Friction
    if (appliedF > 0) {
      const len = 24 + Math.min(110, appliedF * 1.1);
      drawArrow(cx + 34, cy, cx + 34 + len, cy, "var(--color-accent)", `F = ${appliedF} N`, cx + 34 + len / 2, cy - 10);
    }
    if (frictionF > 0) {
      const len = 20 + Math.min(95, frictionF * 1.4);
      drawArrow(cx - 34, cy, cx - 34 - len, cy, "var(--color-text-yellow)", `f = ${frictionF} N`, cx - 34 - len / 2, cy - 10);
    }
  }

  fRange.addEventListener("input", () => { appliedF = Number(fRange.value); fVal.textContent = `${appliedF} N`; draw(); });
  frRange.addEventListener("input", () => { frictionF = Number(frRange.value); frVal.textContent = `${frictionF} N`; draw(); });
  draw();
  return () => {};
}

/* ------------------------------------------------------- linear system plot */

function parseLinear2Var(eqStr) {
  const parts = String(eqStr || "").split("=");
  if (parts.length !== 2) return null;
  function sideCoeffs(expr) {
    const clean = expr.replace(/\s+/g, "").replace(/-/g, "+-");
    const terms = clean.split("+").filter(Boolean);
    let a = 0, b = 0, c = 0;
    for (const term of terms) {
      if (term.endsWith("x")) {
        const num = term.slice(0, -1);
        a += num === "" || num === "+" ? 1 : num === "-" ? -1 : Number(num);
      } else if (term.endsWith("y")) {
        const num = term.slice(0, -1);
        b += num === "" || num === "+" ? 1 : num === "-" ? -1 : Number(num);
      } else {
        c += Number(term);
      }
    }
    return { a, b, c };
  }
  const Lf = sideCoeffs(parts[0]);
  const Rf = sideCoeffs(parts[1]);
  const a = Lf.a - Rf.a;
  const b = Lf.b - Rf.b;
  const c = Rf.c - Lf.c;
  if ([a, b, c].some((n) => !Number.isFinite(n))) return null;
  return { a, b, c }; // a*x + b*y = c
}

function linearSystemPlot(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const p = spec.props || {};
  const eq1Text = p.eq1 || "2x + y = 7";
  const eq2Text = p.eq2 || "x - y = 2";
  const reveal = !!p.revealIntersection;

  const l1 = parseLinear2Var(eq1Text) || { a: 2, b: 1, c: 7 };
  const l2 = parseLinear2Var(eq2Text) || { a: 1, b: -1, c: 2 };
  const det = l1.a * l2.b - l2.a * l1.b;
  const hasInter = Math.abs(det) > 1e-6;
  const ix = hasInter ? (l1.c * l2.b - l2.c * l1.b) / det : 0;
  const iy = hasInter ? (l1.a * l2.c - l2.a * l1.c) / det : 0;

  const span = Math.max(7, Math.ceil(Math.max(Math.abs(ix), Math.abs(iy)) + 3));
  const W = 420, H = 230;
  const mapX = (x) => ((x + span) / (2 * span)) * W;
  const mapY = (y) => H - ((y + span) / (2 * span)) * H;

  const stage = el("div", "gv-stage sys-stage");
  const legend = el("div", "genui-readout-row");
  legend.append(mathEl("pill answer", eq1Text), mathEl("pill holds", eq2Text));

  const svgBox = el("div", "genui-svg-box");
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "2-variable linear system plot" });

  // Axes
  svg.appendChild(svgEl("line", { x1: 0, y1: mapY(0), x2: W, y2: mapY(0), stroke: "var(--color-rule-strong)", "stroke-width": 1.2 }));
  svg.appendChild(svgEl("line", { x1: mapX(0), y1: 0, x2: mapX(0), y2: H, stroke: "var(--color-rule-strong)", "stroke-width": 1.2 }));

  function drawLine(ln, color) {
    let x1 = -span, y1 = 0, x2 = span, y2 = 0;
    if (Math.abs(ln.b) > 1e-6) {
      y1 = (ln.c - ln.a * x1) / ln.b;
      y2 = (ln.c - ln.a * x2) / ln.b;
    } else if (Math.abs(ln.a) > 1e-6) {
      x1 = x2 = ln.c / ln.a;
      y1 = -span;
      y2 = span;
    }
    svg.appendChild(svgEl("line", {
      x1: mapX(x1), y1: mapY(y1), x2: mapX(x2), y2: mapY(y2),
      stroke: color, "stroke-width": 2.4,
    }));
  }

  drawLine(l1, "var(--color-info)");
  drawLine(l2, "var(--color-accent)");

  if (hasInter) {
    const px = mapX(ix), py = mapY(iy);
    svg.appendChild(svgEl("circle", { cx: px, cy: py, r: 6, fill: "var(--color-success)", stroke: "var(--color-paper)", "stroke-width": 1.5 }));
    const lbl = svgEl("text", {
      x: Math.min(W - 45, Math.max(45, px)),
      y: Math.max(18, py - 10),
      "text-anchor": "middle", fill: "var(--color-ink)", "font-size": 11, "font-family": "var(--font-math)",
    });
    lbl.textContent = reveal ? `(${ix.toFixed(2).replace(/\.00$/, "")}, ${iy.toFixed(2).replace(/\.00$/, "")})` : "(x*, y*)";
    svg.appendChild(lbl);
  }

  svgBox.appendChild(svg);
  const note = el("div", "gv-note", reveal ? L(spec, "sysNote") : L(spec, "sysLocked"));
  stage.append(legend, svgBox, note);
  mount.appendChild(stage);
  return () => {};
}

/* ---------------------------------------------------------------- all clear */

function allClear(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const stage = el("div", "gv-stage clear-stage");
  const seal = el("div", "clear-seal", "✓");
  const title = el("div", "clear-title",
    spec.props.concluded ? L(spec, "clearVerified") : L(spec, "clearSoFar"));
  const body = el("div", "gv-note",
    spec.props.concluded
      ? L(spec, "clearBody", spec.props.lines)
      : L(spec, "clearBodyOpen", spec.props.lines));
  stage.append(seal, title, body);
  mount.appendChild(stage);

  return timeline([
    [200, () => {
      anim(seal, [{ transform: "scale(.6)", opacity: 0 }, { transform: "scale(1)", opacity: 1 }],
        { duration: 500, easing: "cubic-bezier(.34,1.4,.64,1)", fill: "forwards" });
    }],
  ], 1200);
}

/* ---------------------------------------------------- Tier-2 Doubt Animator */

function drawDoubtFrameSvg(svg, frame) {
  svg.innerHTML = "";
  const defs = svgEl("defs");
  const pat = svgEl("pattern", { id: "doubt-grid", width: 20, height: 20, patternUnits: "userSpaceOnUse" });
  pat.appendChild(svgEl("circle", { cx: 1, cy: 1, r: 0.8, fill: "#cbd5e1" }));
  defs.appendChild(pat);
  svg.appendChild(defs);
  svg.appendChild(svgEl("rect", { x: 0, y: 0, width: 520, height: 280, fill: "url(#doubt-grid)" }));

  const drawArrowHead = (x1, y1, x2, y2, color) => {
    const ang = Math.atan2(y2 - y1, x2 - x1);
    const hl = 8;
    const p1x = x2 - hl * Math.cos(ang - 0.45);
    const p1y = y2 - hl * Math.sin(ang - 0.45);
    const p2x = x2 - hl * Math.cos(ang + 0.45);
    const p2y = y2 - hl * Math.sin(ang + 0.45);
    svg.appendChild(svgEl("polygon", { points: `${x2},${y2} ${p1x},${p1y} ${p2x},${p2y}`, fill: color }));
  };

  for (const item of frame.elements || []) {
    if (item.kind === "axes") {
      const { x, y, width, height, x_label, y_label } = item;
      const y0 = y + height;
      svg.appendChild(svgEl("line", { x1: x, y1: y0, x2: x + width, y2: y0, stroke: "#475569", "stroke-width": 1.6 }));
      svg.appendChild(svgEl("line", { x1: x, y1: y0, x2: x, y2: y, stroke: "#475569", "stroke-width": 1.6 }));
      drawArrowHead(x, y0, x + width, y0, "#475569");
      drawArrowHead(x, y0, x, y, "#475569");
      if (x_label) {
        const xl = svgEl("text", { x: x + width - 6, y: y0 + 16, "text-anchor": "end", fill: "#334155", "font-size": 11, "font-family": "var(--font-math)" });
        xl.textContent = x_label;
        svg.appendChild(xl);
      }
      if (y_label) {
        const yl = svgEl("text", { x: x + 8, y: y + 12, fill: "#334155", "font-size": 11, "font-family": "var(--font-math)" });
        yl.textContent = y_label;
        svg.appendChild(yl);
      }
    } else if (item.kind === "curve") {
      const path = svgEl("path", {
        d: item.d, fill: "none", stroke: item.color || "#0284C7", "stroke-width": 2.5,
      });
      if (item.dashed) path.setAttribute("stroke-dasharray", "6 5");
      svg.appendChild(path);
    } else if (item.kind === "rect") {
      svg.appendChild(svgEl("rect", {
        x: item.x, y: item.y, width: item.width, height: item.height, rx: 6,
        fill: item.fill || "none", stroke: item.color || "#0284C7", "stroke-width": 2,
      }));
      if (item.label) {
        const txt = svgEl("text", {
          x: item.x + item.width / 2, y: item.y + item.height / 2 + 4,
          "text-anchor": "middle", fill: "#0f172a", "font-size": 12, "font-family": "var(--font-math)", "font-weight": 600,
        });
        txt.textContent = item.label;
        svg.appendChild(txt);
      }
    } else if (item.kind === "bar") {
      svg.appendChild(svgEl("rect", {
        x: item.x, y: item.y, width: item.width, height: item.height, rx: 4,
        fill: item.color || "#0284C7", "fill-opacity": "0.22", stroke: item.color || "#0284C7", "stroke-width": 2,
      }));
      if (item.label) {
        const txt = svgEl("text", {
          x: item.x + item.width / 2, y: item.y + item.height / 2 + 4,
          "text-anchor": "middle", fill: "#0f172a", "font-size": 12, "font-family": "var(--font-math)", "font-weight": 600,
        });
        txt.textContent = item.label;
        svg.appendChild(txt);
      }
    } else if (item.kind === "circle") {
      svg.appendChild(svgEl("circle", {
        cx: item.cx, cy: item.cy, r: item.r,
        fill: item.fill || "none", stroke: item.color || "#0284C7", "stroke-width": 2,
      }));
      if (item.label) {
        const txt = svgEl("text", {
          x: item.cx, y: item.cy - item.r - 6,
          "text-anchor": "middle", fill: "#0f172a", "font-size": 11, "font-family": "var(--font-math)", "font-weight": 600,
        });
        txt.textContent = item.label;
        svg.appendChild(txt);
      }
    } else if (item.kind === "arrow") {
      const col = item.color || "#0284C7";
      svg.appendChild(svgEl("line", {
        x1: item.x1, y1: item.y1, x2: item.x2, y2: item.y2,
        stroke: col, "stroke-width": 2.6, "stroke-linecap": "round",
      }));
      drawArrowHead(item.x1, item.y1, item.x2, item.y2, col);
      if (item.label) {
        const mx = (item.x1 + item.x2) / 2;
        const my = (item.y1 + item.y2) / 2 - 8;
        const txt = svgEl("text", {
          x: mx, y: my, "text-anchor": "middle", fill: col, "font-size": 11, "font-family": "var(--font-math)", "font-weight": 700,
        });
        txt.textContent = item.label;
        svg.appendChild(txt);
      }
    } else if (item.kind === "arc_arrow") {
      const col = item.color || "#0284C7";
      svg.appendChild(svgEl("path", {
        d: `M ${item.x1} ${item.y1} Q ${item.cx} ${item.cy} ${item.x2} ${item.y2}`,
        fill: "none", stroke: col, "stroke-width": 2.4,
      }));
      drawArrowHead(item.cx, item.cy, item.x2, item.y2, col);
      if (item.label) {
        const txt = svgEl("text", {
          x: item.cx, y: item.cy - 6, "text-anchor": "middle", fill: col, "font-size": 11, "font-family": "var(--font-math)", "font-weight": 700,
        });
        txt.textContent = item.label;
        svg.appendChild(txt);
      }
    } else if (item.kind === "badge") {
      const text = item.text || "";
      const w = Math.max(44, text.length * 7.6 + 18);
      svg.appendChild(svgEl("rect", {
        x: item.x, y: item.y, width: w, height: 24, rx: 6,
        fill: item.bg || "#E2E8F0", stroke: item.color || "#0284C7", "stroke-width": 1.5,
      }));
      const txt = svgEl("text", {
        x: item.x + w / 2, y: item.y + 16, "text-anchor": "middle",
        fill: item.color || "#0f172a", "font-size": 12, "font-family": "var(--font-math)", "font-weight": 700,
      });
      txt.textContent = text;
      svg.appendChild(txt);
    }
  }
}

export function renderDoubtScene(payload, mount, lang = "en") {
  mount.innerHTML = "";
  const scene = payload && payload.scene;
  if (!scene || !Array.isArray(scene.frames) || !scene.frames.length) {
    mount.classList.add("hidden");
    return () => {};
  }
  mount.classList.remove("hidden");

  let stepIdx = 0;
  let playing = !reduced();
  let timer = null;

  const head = el("div", "doubt-stage-head");
  const titleText = lang === "hi" ? (scene.title_hi || payload.title) : (scene.title_en || payload.title);
  head.appendChild(el("strong", "", titleText));
  const srcPill = el("span", "pill neutral", payload.source === "model" ? "LLM + Zod" : (scene.subject_tag || "svg"));
  head.appendChild(srcPill);

  const svgWrap = el("div", "doubt-svg-wrap");
  const svg = svgEl("svg", { viewBox: "0 0 520 280", role: "img", "aria-label": titleText });
  svgWrap.appendChild(svg);

  const caption = el("p", "doubt-caption", "");

  const controls = el("div", "doubt-controls");
  const stepsWrap = el("div", "doubt-steps");
  const stepBtns = scene.frames.map((frame, i) => {
    const b = el("button", `doubt-step-btn${i === 0 ? " active" : ""}`, L(lang, "doubtStep", i));
    b.type = "button";
    b.onclick = () => {
      playing = false;
      syncPlayBtn();
      showStep(i);
    };
    stepsWrap.appendChild(b);
    return b;
  });

  const playBtn = el("button", "ghost small", "");
  playBtn.type = "button";
  const syncPlayBtn = () => {
    playBtn.textContent = playing ? L(lang, "doubtPause") : L(lang, "doubtPlay");
    playBtn.setAttribute("aria-pressed", String(playing));
  };
  playBtn.onclick = () => {
    playing = !playing;
    syncPlayBtn();
  };

  controls.append(stepsWrap, playBtn);
  mount.append(head, svgWrap, caption, controls);

  function showStep(i) {
    stepIdx = Math.max(0, Math.min(scene.frames.length - 1, i));
    const frame = scene.frames[stepIdx];
    drawDoubtFrameSvg(svg, frame);
    caption.textContent = lang === "hi" ? frame.caption_hi : frame.caption_en;
    stepBtns.forEach((btn, idx) => btn.classList.toggle("active", idx === stepIdx));
  }

  showStep(0);
  syncPlayBtn();

  if (!reduced() && scene.frames.length > 1) {
    timer = setInterval(() => {
      if (!playing) return;
      showStep((stepIdx + 1) % scene.frames.length);
    }, 2400);
  }

  return () => {
    if (timer) clearInterval(timer);
  };
}

/* ------------------------------------------------------------------ registry */

const REGISTRY = {
  ProofTable: proofTable,
  SignLine: signLine,
  AlgebraTiles: algebraTiles,
  RootLine: rootLine,
  PowerStack: powerStack,
  BalanceModel: balanceModel,
  UnitDial: unitDial,
  KinematicsBridge: kinematicsBridge,
  QuadraticParabola: quadraticParabola,
  FreeBodyDiagram: freeBodyDiagram,
  LinearSystemPlot: linearSystemPlot,
  AllClear: allClear,
};

export function renderVisual(spec, mount) {
  mount.innerHTML = "";
  if (!spec) return () => {};
  const renderer = REGISTRY[spec.id] || REGISTRY[spec.fallback] || REGISTRY.ProofTable;
  try {
    return renderer(spec, mount) || (() => {});
  } catch (err) {
    mount.innerHTML = "";
    mount.appendChild(el("div", "gv-caption", L(spec, "fallback")));
    mount.appendChild(mathEl("proof-math", (spec.props && spec.props.previous) || "—"));
    console.warn("visual fallback", err);
    return () => {};
  }
}

export const COMPONENTS = Object.keys(REGISTRY);
