/* Cognify — generative UI registry.
 *
 * The server sends { id, props }. This file owns how each id is drawn. There is
 * no eval, no model-authored markup, no remote component. An unknown id falls
 * back to the proof table, so a bad payload is never a blank screen.
 *
 * Every renderer returns a cleanup function. Every animation honours
 * prefers-reduced-motion by rendering the final state immediately.
 */

import { mathHtml } from "./math.js?v=4";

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
    status_verified: "सही",
    status_incorrect: "गलत",
    status_answer: "उत्तर",
    status_unverified: "अपठित",
    status_skipped: "जाँच नहीं",
    fallback: "घटक विकल्प",
  },
};

function L(spec, key, ...args) {
  const table = STR[spec && spec.lang] || STR.en;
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
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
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

  return timeline([
    [300, () => {
      chip.innerHTML = mathHtml(spec.props.term || "-x");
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
      chip.innerHTML = mathHtml(spec.props.term ? spec.props.term.replace("-", "+") : "+x");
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

function algebraTiles(spec, mount) {
  mount.appendChild(el("div", "gv-caption", spec.caption));
  const stage = el("div", "gv-stage tiles-stage");

  const factor = spec.props.factor || "3";
  const inner = spec.props.inner && spec.props.inner.length ? spec.props.inner : ["x", "2"];
  const expected = spec.props.expectedExpr || "3x + 6";
  const got = spec.props.got || "3x + 2";

  const outside = mathEl("tile outside", factor, "div");
  const bracket = el("div", "tile-group");
  const inside = inner.map((term) => {
    const tile = mathEl("tile", term, "div");
    bracket.appendChild(tile);
    return tile;
  });

  const arrow = el("div", "tile-arrow", "×");
  const result = el("div", "tile-group result");
  const r1 = mathEl("tile filled", expected.split("+")[0].trim(), "div");
  const r2 = mathEl("tile missed", (got.split("+")[1] || "").trim() || "?", "div");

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
      note.textContent = L(spec, "tileSecond");
      r2.classList.remove("missed");
      r2.classList.add("filled");
      r2.innerHTML = mathHtml((expected.split("+")[1] || expected).trim());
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
  // No values are drawn: a root's value belongs to the answer, a count is the lesson.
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

/* ------------------------------------------------------------------ registry */

const REGISTRY = {
  ProofTable: proofTable,
  SignLine: signLine,
  AlgebraTiles: algebraTiles,
  RootLine: rootLine,
  PowerStack: powerStack,
  BalanceModel: balanceModel,
  UnitDial: unitDial,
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
