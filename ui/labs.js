/* Cognify Interactive Physics & 3D Spatial Labs.
 *
 * Zero-dependency, offline-capable ES module integrating with Astryx CSS tokens
 * and local KaTeX (./math.js). Provides:
 *   1. 2D Rigid-Body Physics Lab (RK4 integrator): Incline & Friction,
 *      Projectile & Target Hoop, 1D Collisions, and Nonlinear Simple Pendulum.
 *   2. 3D Spatial & Optics Lab (perspective Canvas 3D with drag-to-orbit):
 *      Orbital Mechanics, EM Wave & Lorentz Helix, and Thin Convex Lens Bench.
 */

import { mathHtml } from "./math.js";

export const LAB_PRESETS_2D = ["incline", "projectile", "collision", "pendulum"];
export const LAB_MODES_3D = ["orbit", "emwave", "optics"];

const COPY = {
  en: {
    domain2d: "2D Rigid-Body Lab",
    domain3d: "3D Spatial & Optics Lab",
    presets: {
      incline: "Inclined Plane & Friction",
      projectile: "2D Projectile Motion",
      collision: "1D Collisions",
      pendulum: "Simple Pendulum",
    },
    modes3d: {
      orbit: "Orbital Mechanics",
      emwave: "EM Wave & Lorentz",
      optics: "Thin Convex Lens",
    },
    play: "Play",
    pause: "Pause",
    step: "1-Frame Step",
    reset: "Reset",
    resetCam: "Reset Camera",
    practiceBtn: "Practice this in Tutor",
    paramsTitle: "Live Parameters",
    tip2d: "Tip: Drag the moving body (or target hoop) directly on the canvas to reposition or fling it. Keyboard: Space = Play/Pause, Arrows = Nudge, R = Reset.",
    tip3d: "Tip: Drag on the viewport to orbit 3D yaw/pitch, scroll to zoom. Keyboard: Arrow keys = Orbit, +/- = Zoom, Space = Play/Pause, R = Reset Camera.",
    labels: {
      gravity: "Gravity (g)",
      mass: "Mass (m)",
      angle: "Angle (θ)",
      friction: "Friction Coeff (μ)",
      speed: "Launch Speed (u)",
      m1: "Cart 1 Mass (m₁)",
      v1: "Cart 1 Velocity (v₁)",
      m2: "Cart 2 Mass (m₂)",
      v2: "Cart 2 Velocity (v₂)",
      restitution: "Restitution (e)",
      length: "Cord Length (L)",
      theta0: "Release Angle (θ₀)",
      orbitRadius: "Orbit Radius (r)",
      muScale: "Central Gravity (μ = GM)",
      waveFreq: "Wave Frequency (f)",
      fieldAmp: "Field Amplitude (E₀ / B₀)",
      chargeSign: "Charge Sign (q)",
      focalLen: "Focal Length (f)",
      objDist: "Object Distance (|u|)",
    },
    metrics: {
      willSlide: "Will Slide?",
      yes: "YES",
      no: "NO",
      range: "Range",
      hMax: "H_max",
      period: "Period T",
      vMax: "v_max",
      keInit: "KE_init",
      keFinal: "KE_final",
      keLost: "KE_lost",
      radius: "Radius r",
      speed: "Speed v",
      ac: "a_c",
      freq: "Freq f",
      amp: "Amp E₀",
      rCyc: "r_cyc",
      focal: "Focal f",
      imgV: "Image v",
      imgType: "Image Type",
      realInv: "Real / Inverted",
      virtualUp: "Virtual / Upright",
      atInf: "At ∞ (Parallel)",
    },
    hoopHit: "HOOP HIT!",
    peakTag: "Peak: vy = 0",
    staticHold: "Static friction holds",
    slidingDown: "Sliding",
  },
  hi: {
    domain2d: "2D दृढ़-पिंड प्रयोगशाला",
    domain3d: "3D त्रिविम व प्रकाशिकी प्रयोगशाला",
    presets: {
      incline: "आनत तल व घर्षण",
      projectile: "2D प्रक्षेप्य गति",
      collision: "1D प्रत्यास्थ/अप्रत्यास्थ टक्कर",
      pendulum: "सरल लोलक",
    },
    modes3d: {
      orbit: "कक्षीय यांत्रिकी",
      emwave: "विद्युत-चुंबकीय तरंग व लॉरेंत्ज़",
      optics: "उत्तल लेंस प्रकाशिकी",
    },
    play: "चलाएँ",
    pause: "रोकें",
    step: "1-फ्रेम कदम",
    reset: "रीसेट",
    resetCam: "कैमरा रीसेट",
    practiceBtn: "ट्यूटर में अभ्यास करें",
    paramsTitle: "लाइव पैरामीटर",
    tip2d: "सुझाव: कैनवास पर पिंड (या लक्ष्य रिंग) को खींचकर स्थानांतरित करें या फेंकें। कुंजीपटल: Space = चलाएँ/रोकें, तीर = धक्का, R = रीसेट।",
    tip3d: "सुझाव: 3D घुमाने के लिए कैनवास पर खींचें, ज़ूम के लिए स्क्रॉल करें। कुंजीपटल: तीर = कक्षा घुमाएँ, +/- = ज़ूम, Space = चलाएँ/रोकें, R = कैमरा रीसेट।",
    labels: {
      gravity: "गुरुत्वाकर्षण (g)",
      mass: "द्रव्यमान (m)",
      angle: "कोण (θ)",
      friction: "घर्षण गुणांक (μ)",
      speed: "प्रारंभिक चाल (u)",
      m1: "गाड़ी 1 द्रव्यमान (m₁)",
      v1: "गाड़ी 1 वेग (v₁)",
      m2: "गाड़ी 2 द्रव्यमान (m₂)",
      v2: "गाड़ी 2 वेग (v₂)",
      restitution: "प्रत्यास्थता (e)",
      length: "डोरी की लंबाई (L)",
      theta0: "प्रारंभिक कोण (θ₀)",
      orbitRadius: "कक्षीय त्रिज्या (r)",
      muScale: "केंद्रीय गुरुत्व (μ = GM)",
      waveFreq: "तरंग आवृत्ति (f)",
      fieldAmp: "क्षेत्र आयाम (E₀ / B₀)",
      chargeSign: "आवेश चिह्न (q)",
      focalLen: "फोकस दूरी (f)",
      objDist: "वस्तु दूरी (|u|)",
    },
    metrics: {
      willSlide: "फिसलेगा?",
      yes: "हाँ",
      no: "नहीं",
      range: "परास (R)",
      hMax: "अधिकतम ऊँचाई",
      period: "आवर्तकाल T",
      vMax: "अधिकतम चाल",
      keInit: "प्रारंभिक KE",
      keFinal: "अंतिम KE",
      keLost: "ऊर्जा हानि",
      radius: "त्रिज्या r",
      speed: "चाल v",
      ac: "त्वरण a_c",
      freq: "आवृत्ति f",
      amp: "आयाम E₀",
      rCyc: "त्रिज्या r_cyc",
      focal: "फोकस f",
      imgV: "प्रतिबिंब v",
      imgType: "प्रकार",
      realInv: "वास्तविक / उल्टा",
      virtualUp: "आभासी / सीधा",
      atInf: "अनंत पर",
    },
    hoopHit: "लक्ष्य भेद!",
    peakTag: "शीर्ष: vy = 0",
    staticHold: "स्थैतिक घर्षण ने रोका",
    slidingDown: "फिसलन",
  },
};

/* ---------------------------------------------------------- Pure Physics Math */

export function computeInclineState({ massKg, angleDeg, gravity, mu }) {
  const rad = (angleDeg * Math.PI) / 180;
  const mg = massKg * gravity;
  const normalForceN = mg * Math.cos(rad);
  const parallelForceN = mg * Math.sin(rad);
  const maxFrictionN = mu * normalForceN;
  const willSlide = parallelForceN > maxFrictionN + 1e-9;
  const netForceN = willSlide ? parallelForceN - maxFrictionN : 0;
  const accelerationMs2 = netForceN / Math.max(massKg, 0.01);
  return { normalForceN, parallelForceN, maxFrictionN, willSlide, netForceN, accelerationMs2 };
}

export function computeProjectileState({ speedMs, angleDeg, gravity }) {
  const rad = (angleDeg * Math.PI) / 180;
  const g = Math.max(gravity, 0.1);
  const vx = speedMs * Math.cos(rad);
  const vy0 = speedMs * Math.sin(rad);
  const timeOfFlightS = (2 * vy0) / g;
  const maxHeightM = (vy0 * vy0) / (2 * g);
  const rangeM = vx * timeOfFlightS;
  return { vx, vy0, timeOfFlightS, maxHeightM, rangeM };
}

export function computeCollisionResult({ m1, v1, m2, v2, restitution }) {
  const M1 = Math.max(m1, 0.1);
  const M2 = Math.max(m2, 0.1);
  const e = Math.min(1, Math.max(0, restitution));
  const totalM = M1 + M2;
  const v1Final = (M1 * v1 + M2 * v2 - M2 * e * (v1 - v2)) / totalM;
  const v2Final = (M1 * v1 + M2 * v2 + M1 * e * (v1 - v2)) / totalM;
  const keInitial = 0.5 * M1 * v1 * v1 + 0.5 * M2 * v2 * v2;
  const keFinal = 0.5 * M1 * v1Final * v1Final + 0.5 * M2 * v2Final * v2Final;
  return {
    v1Final,
    v2Final,
    keInitial,
    keFinal,
    keLost: Math.max(0, keInitial - keFinal),
    momentum: M1 * v1 + M2 * v2,
  };
}

export function computePendulumMetrics(lengthM, gravity, angleDeg) {
  const L = Math.max(lengthM, 0.2);
  const g = Math.max(gravity, 0.5);
  const periodS = 2 * Math.PI * Math.sqrt(L / g);
  const omega = Math.sqrt(g / L);
  const rad = (angleDeg * Math.PI) / 180;
  const maxHeightRiseM = L * (1 - Math.cos(rad));
  const maxSpeedMs = Math.sqrt(2 * g * maxHeightRiseM);
  return { periodS, omega, maxHeightRiseM, maxSpeedMs };
}

export function computeOrbitalMetrics(muScale, radiusUnits) {
  const r = Math.max(radiusUnits, 1.4);
  const mu = Math.max(muScale, 1);
  const angularSpeed = Math.sqrt(mu / Math.pow(r, 3));
  const orbitalSpeed = Math.sqrt(mu / r);
  const periodS = (2 * Math.PI) / angularSpeed;
  const centripetalAccel = mu / (r * r);
  return { orbitalSpeed, angularSpeed, periodS, centripetalAccel };
}

export function computeLorentzState(chargeSign, speedMs, bFieldT, freqHz) {
  const B = Math.max(bFieldT, 0.1);
  const v = Math.max(speedMs, 0.5);
  const q = Math.abs(chargeSign) || 1;
  const lorentzForceN = q * v * B;
  const cyclotronRadius = v / (q * B);
  const angularFreq = 2 * Math.PI * freqHz;
  return { lorentzForceN, cyclotronRadius, angularFreq };
}

export function computeThinLensImage(focalLengthCm, objectDistanceCm) {
  const f = focalLengthCm;
  const u = -Math.abs(objectDistanceCm);
  const invV = 1 / f + 1 / u;
  if (Math.abs(invV) < 1e-4) {
    return { imageDistanceCm: null, magnification: null, isReal: false, isInverted: false, isAtInfinity: true };
  }
  const v = 1 / invV;
  const magnification = v / u;
  return {
    imageDistanceCm: v,
    magnification,
    isReal: v > 0,
    isInverted: magnification < 0,
    isAtInfinity: false,
  };
}

/* --------------------------------------------------------- Scoped Astryx CSS */

function ensureLabsStyles() {
  if (typeof document === "undefined") return;
  if (document.getElementById("cognify-labs-styles")) return;
  const style = document.createElement("style");
  style.id = "cognify-labs-styles";
  style.textContent = `
    :where(.labs-shell) {
      display: flex;
      flex-direction: column;
      gap: var(--space-md, 16px);
      color: var(--color-ink, #f4f4f5);
    }
    :where(.labs-topbar) {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm, 12px);
    }
    :where(.labs-segmented) {
      display: inline-flex;
      flex-wrap: wrap;
      gap: 2px;
      padding: 3px;
      border-radius: var(--radius-control, 8px);
      background: var(--color-canvas, #121316);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.12));
    }
    :where(.labs-seg-btn) {
      padding: 6px 12px;
      border: 0;
      border-radius: calc(var(--radius-control, 8px) - 3px);
      background: transparent;
      color: var(--color-ink-2, #a1a1aa);
      font: inherit;
      font-size: var(--text-xs, 12px);
      font-weight: 500;
      cursor: pointer;
      transition: background-color 140ms ease, color 140ms ease;
    }
    :where(.labs-seg-btn:hover) { color: var(--color-ink, #fff); }
    :where(.labs-seg-btn.active) {
      background: var(--color-paper, #1b1d22);
      color: var(--color-ink, #fff);
      box-shadow: inset 0 0 0 1px var(--color-rule-strong, rgba(255,255,255,0.2));
    }
    :where(.labs-seg-btn.accent.active) {
      background: color-mix(in oklab, var(--color-accent, #b8ef65) 16%, var(--color-paper, #1b1d22));
      color: var(--color-accent, #b8ef65);
      box-shadow: inset 0 0 0 1px color-mix(in oklab, var(--color-accent, #b8ef65) 45%, transparent);
    }
    :where(.labs-transport) {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs, 8px);
    }
    :where(.labs-btn) {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 12px;
      border-radius: var(--radius-control, 8px);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.14));
      background: var(--color-paper, #1b1d22);
      color: var(--color-ink, #f4f4f5);
      font: inherit;
      font-size: var(--text-xs, 12px);
      font-weight: 500;
      cursor: pointer;
    }
    :where(.labs-btn:hover) { border-color: var(--color-rule-strong, rgba(255,255,255,0.28)); }
    :where(.labs-btn.primary) {
      background: var(--color-ink, #f4f4f5);
      color: var(--color-canvas, #121316);
      border-color: transparent;
      font-weight: 600;
    }
    :where(.labs-btn.tutor) {
      width: 100%;
      justify-content: center;
      padding: 9px 14px;
      background: color-mix(in oklab, var(--color-accent, #b8ef65) 14%, var(--color-paper, #1b1d22));
      border-color: color-mix(in oklab, var(--color-accent, #b8ef65) 45%, transparent);
      color: var(--color-accent, #b8ef65);
      font-weight: 600;
    }
    :where(.labs-btn.tutor:hover) {
      background: color-mix(in oklab, var(--color-accent, #b8ef65) 22%, var(--color-paper, #1b1d22));
    }
    :where(.labs-grid) {
      display: grid;
      grid-template-columns: minmax(0, 1.65fr) minmax(270px, 1fr);
      gap: var(--space-md, 16px);
      align-items: start;
    }
    @media (max-width: 960px) {
      :where(.labs-grid) { grid-template-columns: 1fr; }
    }
    :where(.labs-stage-col) {
      display: flex;
      flex-direction: column;
      gap: var(--space-sm, 12px);
    }
    :where(.lab-canvas-wrap) {
      position: relative;
      border-radius: var(--radius-card, 12px);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.12));
      background: #0b1120;
      overflow: hidden;
    }
    :where(.lab-canvas) {
      display: block;
      width: 100%;
      height: auto;
      aspect-ratio: 760 / 420;
      cursor: grab;
      touch-action: none;
      outline: none;
    }
    :where(.lab-canvas:active) { cursor: grabbing; }
    :where(.lab-canvas:focus-visible) {
      box-shadow: inset 0 0 0 2px var(--color-accent, #b8ef65);
    }
    :where(.lab-readout-bar) {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm, 12px);
      padding: 12px 14px;
      border-radius: var(--radius-card, 12px);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.12));
      background: var(--color-paper, #1b1d22);
    }
    :where(.lab-katex) {
      font-size: var(--text-sm, 14px);
      color: var(--color-ink, #f4f4f5);
      overflow-x: auto;
    }
    :where(.lab-telemetry) {
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      font-family: var(--font-math, monospace);
      font-size: var(--text-xs, 12px);
      font-variant-numeric: tabular-nums;
      color: var(--color-ink-2, #a1a1aa);
    }
    :where(.lab-telemetry strong) {
      color: var(--color-accent, #b8ef65);
      font-weight: 600;
    }
    :where(.lab-controls-panel) {
      display: flex;
      flex-direction: column;
      gap: var(--space-sm, 12px);
      padding: var(--space-md, 16px);
      border-radius: var(--radius-card, 12px);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.12));
      background: var(--color-paper, #1b1d22);
    }
    :where(.lab-panel-title) {
      margin: 0;
      font-size: var(--text-sm, 14px);
      font-weight: 600;
      color: var(--color-ink, #f4f4f5);
    }
    :where(.lab-sliders) {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    :where(.lab-slider-row) {
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: var(--text-xs, 12px);
    }
    :where(.lab-slider-head) {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 8px;
      color: var(--color-ink-2, #a1a1aa);
    }
    :where(.lab-slider-val) {
      font-family: var(--font-math, monospace);
      font-variant-numeric: tabular-nums;
      color: var(--color-ink, #f4f4f5);
      font-weight: 500;
    }
    :where(.lab-slider-row input[type="range"]) {
      width: 100%;
      accent-color: var(--color-accent, #b8ef65);
      cursor: pointer;
    }
    :where(.lab-metrics-grid) {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 8px;
      padding-top: 10px;
      border-top: 1px solid var(--color-rule, rgba(255,255,255,0.1));
    }
    :where(.lab-metric-card) {
      padding: 8px 6px;
      border-radius: var(--radius-control, 8px);
      border: 1px solid var(--color-rule, rgba(255,255,255,0.1));
      background: var(--color-canvas, #121316);
      text-align: center;
    }
    :where(.lab-metric-label) {
      font-size: 11px;
      color: var(--color-ink-2, #a1a1aa);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    :where(.lab-metric-val) {
      margin-top: 2px;
      font-family: var(--font-math, monospace);
      font-size: var(--text-xs, 12px);
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      color: var(--color-ink, #f4f4f5);
    }
    :where(.lab-tip) {
      margin: 0;
      font-size: 11px;
      line-height: 1.45;
      color: var(--color-ink-2, #a1a1aa);
    }
    :where(.lab-toggle-row) {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: var(--text-xs, 12px);
      color: var(--color-ink-2, #a1a1aa);
    }
    @media (prefers-reduced-motion: reduce) {
      :where(.labs-seg-btn), :where(.labs-btn) { transition: none; }
    }
  `;
  document.head.appendChild(style);
}

/* ----------------------------------------------------------- Canvas Helpers */

const LOGICAL_W = 760;
const LOGICAL_H = 420;

function drawArrow2D(ctx, x1, y1, x2, y2, color, label, lineWidth = 2.4) {
  const dx = x2 - x1;
  const dy = y2 - y1;
  const len = Math.hypot(dx, dy);
  if (len < 3) return;
  const ang = Math.atan2(dy, dx);
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = lineWidth;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();

  const head = Math.min(9, Math.max(5, len * 0.28));
  ctx.beginPath();
  ctx.moveTo(x2, y2);
  ctx.lineTo(x2 - head * Math.cos(ang - Math.PI / 6), y2 - head * Math.sin(ang - Math.PI / 6));
  ctx.lineTo(x2 - head * Math.cos(ang + Math.PI / 6), y2 - head * Math.sin(ang + Math.PI / 6));
  ctx.closePath();
  ctx.fill();

  if (label) {
    ctx.font = '600 11px ui-monospace, "SFMono-Regular", Menlo, monospace';
    const ox = Math.cos(ang) * 7;
    const oy = Math.sin(ang) * 7 - 4;
    ctx.fillText(label, x2 + ox, y2 + oy);
  }
  ctx.restore();
}

function drawGridBackground(ctx, w, h) {
  const grad = ctx.createLinearGradient(0, 0, 0, h);
  grad.addColorStop(0, "#0b1120");
  grad.addColorStop(1, "#0f172a");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, w, h);

  ctx.strokeStyle = "rgba(148, 163, 184, 0.08)";
  ctx.lineWidth = 1;
  for (let x = 0; x <= w; x += 38) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
  for (let y = 0; y <= h; y += 38) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
    ctx.stroke();
  }
}

/* ----------------------------------------------------------- RK4 Integrator */

function rk4Step(state, derivFn, dt) {
  const k1 = derivFn(state);
  const s2 = state.map((v, i) => v + 0.5 * dt * k1[i]);
  const k2 = derivFn(s2);
  const s3 = state.map((v, i) => v + 0.5 * dt * k2[i]);
  const k3 = derivFn(s3);
  const s4 = state.map((v, i) => v + dt * k3[i]);
  const k4 = derivFn(s4);
  return state.map((v, i) => v + (dt / 6) * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]));
}

/* -------------------------------------------------------- 2D Physics Engine */

function create2DSim(stateRef) {
  const FLOOR_Y = 382;
  const RAMP_LEN_M = 10.5;
  const RAMP_PX_M = 34;

  function getRampGeom(angleDeg) {
    const rad = (angleDeg * Math.PI) / 180;
    const lenPx = RAMP_LEN_M * RAMP_PX_M;
    const cx = 365;
    const dx = lenPx * Math.cos(rad);
    const dy = lenPx * Math.sin(rad);
    const xTop = cx - dx * 0.5;
    const yTop = FLOOR_Y - dy;
    const xBot = cx + dx * 0.5;
    const yBot = FLOOR_Y;
    return { rad, lenPx, xTop, yTop, xBot, yBot };
  }

  function getProjectileScale(p) {
    const res = computeProjectileState({ speedMs: p.speed, angleDeg: p.angle, gravity: p.gravity });
    const maxR = Math.max(res.rangeM, 18);
    const maxH = Math.max(res.maxHeightM, 8);
    const pxPerM = Math.min(20, Math.max(5.5, Math.min(600 / maxR, 265 / maxH)));
    return { ox: 72, oy: FLOOR_Y, pxPerM, res };
  }

  function initPresetState() {
    const p = stateRef.params;
    stateRef.simTime = 0;
    stateRef.trail = [];
    stateRef.hoopHitTimer = 0;
    stateRef.collisionFlash = 0;

    if (stateRef.preset2d === "incline") {
      stateRef.phys2d = {
        mode: "incline",
        s: 1.5, // meters along ramp from top
        vs: 0,
        onRamp: true,
        floorX: 0,
        vx: 0,
      };
    } else if (stateRef.preset2d === "projectile") {
      const rad = (p.angle * Math.PI) / 180;
      const { res } = getProjectileScale(p);
      stateRef.phys2d = {
        mode: "projectile",
        x: 0,
        y: 0.05,
        vx: p.speed * Math.cos(rad),
        vy: p.speed * Math.sin(rad),
        landed: false,
        peakMarked: false,
        peakPoint: null,
        hoopX: stateRef.customHoop ? stateRef.customHoop.x : Math.max(6, res.rangeM * 0.72),
        hoopY: stateRef.customHoop ? stateRef.customHoop.y : Math.max(2, res.maxHeightM * 0.58),
      };
    } else if (stateRef.preset2d === "collision") {
      stateRef.phys2d = {
        mode: "collision",
        x1: 3.4,
        v1: p.v1,
        x2: 13.8,
        v2: p.v2,
        collided: false,
      };
    } else {
      const rad0 = (p.theta0 * Math.PI) / 180;
      stateRef.phys2d = {
        mode: "pendulum",
        theta: rad0,
        omega: 0,
      };
    }
  }

  function step(dt) {
    const p = stateRef.params;
    const sim = stateRef.phys2d;
    if (!sim) return;
    if (stateRef.dragging) return;

    stateRef.simTime += dt;
    if (stateRef.hoopHitTimer > 0) stateRef.hoopHitTimer = Math.max(0, stateRef.hoopHitTimer - dt);
    if (stateRef.collisionFlash > 0) stateRef.collisionFlash = Math.max(0, stateRef.collisionFlash - dt);

    if (sim.mode === "incline") {
      const rad = (p.angle * Math.PI) / 180;
      const inc = computeInclineState({
        massKg: p.mass,
        angleDeg: p.angle,
        gravity: p.gravity,
        mu: p.friction,
      });
      if (sim.onRamp) {
        const aGrav = p.gravity * Math.sin(rad);
        const aFric = p.friction * p.gravity * Math.cos(rad);
        if (Math.abs(sim.vs) < 1e-3 && !inc.willSlide) {
          sim.vs = 0;
        } else {
          const [ns, nvs] = rk4Step(
            [sim.s, sim.vs],
            ([, v]) => {
              const dir = Math.abs(v) > 1e-4 ? Math.sign(v) : 1;
              const accel = aGrav - dir * aFric;
              return [v, accel];
            },
            dt,
          );
          if (sim.vs * nvs <= 0 && !inc.willSlide) {
            sim.s = Math.max(0.4, ns);
            sim.vs = 0;
          } else {
            sim.s = Math.max(0.4, ns);
            sim.vs = nvs;
          }
          if (sim.s >= RAMP_LEN_M) {
            const g = getRampGeom(p.angle);
            sim.onRamp = false;
            sim.floorX = (g.xBot - 0) / RAMP_PX_M + (sim.s - RAMP_LEN_M);
            sim.vx = Math.max(0, sim.vs * Math.cos(rad));
            sim.vs = 0;
          }
        }
      } else {
        const decel = p.friction * p.gravity;
        if (Math.abs(sim.vx) > 0.02) {
          const sign = Math.sign(sim.vx);
          sim.vx -= sign * decel * dt;
          if (sim.vx * sign < 0) sim.vx = 0;
          sim.floorX += sim.vx * dt;
          const maxFloorM = (LOGICAL_W - 44) / RAMP_PX_M;
          if (sim.floorX > maxFloorM) {
            sim.floorX = maxFloorM;
            sim.vx = -sim.vx * 0.4;
          }
        } else {
          sim.vx = 0;
        }
      }
    } else if (sim.mode === "projectile") {
      if (!sim.landed) {
        const prevVy = sim.vy;
        const [nx, ny, nvx, nvy] = rk4Step(
          [sim.x, sim.y, sim.vx, sim.vy],
          ([, , vx, vy]) => [vx, vy, 0, -p.gravity],
          dt,
        );
        sim.x = nx;
        sim.y = ny;
        sim.vx = nvx;
        sim.vy = nvy;

        if (prevVy > 0 && sim.vy <= 0 && !sim.peakMarked) {
          sim.peakMarked = true;
          sim.peakPoint = { x: sim.x, y: sim.y };
        }

        // Check target hoop collision
        const dHoop = Math.hypot(sim.x - sim.hoopX, sim.y - sim.hoopY);
        if (dHoop < 1.35) {
          stateRef.hoopHitTimer = 1.6;
        }

        if (sim.y <= 0 && sim.vy < 0) {
          sim.y = 0;
          if (Math.abs(sim.vy) > 1.8) {
            sim.vy = -sim.vy * 0.52;
            sim.vx *= 0.86;
          } else {
            sim.vy = 0;
            sim.vx = 0;
            sim.landed = true;
          }
        }
        stateRef.trail.push({ x: sim.x, y: sim.y });
        if (stateRef.trail.length > 140) stateRef.trail.shift();
      }
    } else if (sim.mode === "collision") {
      const PX_M = 40;
      const halfW1 = (26 + Math.min(14, p.m1 * 1.1)) / PX_M;
      const halfW2 = (26 + Math.min(14, p.m2 * 1.1)) / PX_M;
      sim.x1 += sim.v1 * dt;
      sim.x2 += sim.v2 * dt;

      // Wall bumpers
      if (sim.x1 - halfW1 < 0.7) {
        sim.x1 = 0.7 + halfW1;
        sim.v1 = Math.abs(sim.v1);
      }
      if (sim.x2 + halfW2 > 18.3) {
        sim.x2 = 18.3 - halfW2;
        sim.v2 = -Math.abs(sim.v2);
      }
      // Cart-cart collision
      const minDist = halfW1 + halfW2;
      if (sim.x2 - sim.x1 <= minDist) {
        const overlap = minDist - (sim.x2 - sim.x1);
        sim.x1 -= overlap * 0.5;
        sim.x2 += overlap * 0.5;
        if (sim.v1 - sim.v2 > 0) {
          const res = computeCollisionResult({
            m1: p.m1,
            v1: sim.v1,
            m2: p.m2,
            v2: sim.v2,
            restitution: p.restitution,
          });
          sim.v1 = res.v1Final;
          sim.v2 = res.v2Final;
          sim.collided = true;
          stateRef.collisionFlash = 0.7;
        }
      }
    } else if (sim.mode === "pendulum") {
      const L = p.length;
      const [nt, no] = rk4Step(
        [sim.theta, sim.omega],
        ([th, om]) => [om, -(p.gravity / L) * Math.sin(th)],
        dt,
      );
      sim.theta = nt;
      sim.omega = no;
      const px = 380 + Math.sin(sim.theta) * (L * 68);
      const py = 62 + Math.cos(sim.theta) * (L * 68);
      stateRef.trail.push({ x: px, y: py });
      if (stateRef.trail.length > 75) stateRef.trail.shift();
    }
  }

  function getTelemetry() {
    const p = stateRef.params;
    const sim = stateRef.phys2d;
    if (!sim) return { speed: 0, ke: 0, extra: "" };
    if (sim.mode === "incline") {
      const speed = sim.onRamp ? Math.abs(sim.vs) : Math.abs(sim.vx);
      return { speed, ke: 0.5 * p.mass * speed * speed, extra: "" };
    }
    if (sim.mode === "projectile") {
      const speed = Math.hypot(sim.vx, sim.vy);
      return { speed, ke: 0.5 * 2 * speed * speed, extra: "" };
    }
    if (sim.mode === "collision") {
      const ke = 0.5 * p.m1 * sim.v1 * sim.v1 + 0.5 * p.m2 * sim.v2 * sim.v2;
      const mom = p.m1 * sim.v1 + p.m2 * sim.v2;
      return { speed: Math.abs(sim.v1), ke, extra: `p = ${mom.toFixed(1)} kg·m/s` };
    }
    const speed = p.length * Math.abs(sim.omega);
    return { speed, ke: 0.5 * 2 * speed * speed, extra: `θ = ${((sim.theta * 180) / Math.PI).toFixed(1)}°` };
  }

  function draw(ctx, copy) {
    drawGridBackground(ctx, LOGICAL_W, LOGICAL_H);
    const p = stateRef.params;
    const sim = stateRef.phys2d;
    if (!sim) return;

    // Ground line
    ctx.fillStyle = "#1e293b";
    ctx.fillRect(0, FLOOR_Y, LOGICAL_W, LOGICAL_H - FLOOR_Y);
    ctx.strokeStyle = "#475569";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(0, FLOOR_Y);
    ctx.lineTo(LOGICAL_W, FLOOR_Y);
    ctx.stroke();

    if (sim.mode === "incline") {
      const g = getRampGeom(p.angle);
      // Ramp triangle
      ctx.fillStyle = "rgba(51, 65, 85, 0.72)";
      ctx.strokeStyle = "#94a3b8";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(g.xTop, g.yBot);
      ctx.lineTo(g.xBot, g.yBot);
      ctx.lineTo(g.xTop, g.yTop);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Angle arc
      ctx.strokeStyle = "#b8ef65";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(g.xBot, g.yBot, 38, Math.PI, Math.PI + g.rad, false);
      ctx.stroke();
      ctx.fillStyle = "#b8ef65";
      ctx.font = '600 12px ui-monospace, monospace';
      ctx.fillText(`θ=${p.angle}°`, g.xBot - 80, g.yBot - 10);

      // Block position
      const blockW = 46;
      const blockH = 34;
      let cx, cy, rot;
      if (sim.onRamp) {
        const distPx = sim.s * RAMP_PX_M;
        cx = g.xTop + Math.cos(g.rad) * distPx + Math.sin(g.rad) * (blockH * 0.5);
        cy = g.yTop + Math.sin(g.rad) * distPx - Math.cos(g.rad) * (blockH * 0.5);
        rot = g.rad;
      } else {
        cx = sim.floorX * RAMP_PX_M;
        cy = FLOOR_Y - blockH * 0.5;
        rot = 0;
      }

      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(rot);
      ctx.fillStyle = "#38bdf8";
      ctx.strokeStyle = "#e0f2fe";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(-blockW / 2, -blockH / 2, blockW, blockH, 5);
      ctx.fill();
      ctx.stroke();

      // Normal N, Friction f, Velocity v arrows in ramp frame
      const inc = computeInclineState({ massKg: p.mass, angleDeg: p.angle, gravity: p.gravity, mu: p.friction });
      const fScale = 1.15;
      if (sim.onRamp) {
        const nLen = Math.min(82, Math.max(20, inc.normalForceN * fScale));
        drawArrow2D(ctx, 0, 0, 0, -nLen, "#34d399", "N");
        const fMag = Math.abs(sim.vs) > 1e-3 ? inc.maxFrictionN : Math.min(inc.parallelForceN, inc.maxFrictionN);
        const fDir = Math.abs(sim.vs) > 1e-3 ? -Math.sign(sim.vs) : -1;
        const fLen = Math.min(72, fMag * fScale);
        if (fLen > 4) drawArrow2D(ctx, 0, 0, fDir * fLen, 0, "#fbbf24", "f");
        if (Math.abs(sim.vs) > 0.05) {
          drawArrow2D(ctx, 0, 0, Math.max(-75, Math.min(75, sim.vs * 11)), 0, "#38bdf8", "v");
        }
      } else if (Math.abs(sim.vx) > 0.05) {
        drawArrow2D(ctx, 0, 0, Math.max(-75, Math.min(75, sim.vx * 11)), 0, "#38bdf8", "v");
      }
      ctx.restore();

      // Gravity mg downward in world frame
      const mgLen = Math.min(86, Math.max(22, p.mass * p.gravity * fScale));
      drawArrow2D(ctx, cx, cy, cx, cy + mgLen, "#f87171", "mg");

      // Status pill
      ctx.fillStyle = inc.willSlide ? "#34d399" : "#fbbf24";
      ctx.font = '600 12px ui-monospace, monospace';
      ctx.fillText(inc.willSlide ? copy.slidingDown : copy.staticHold, 18, 28);
    } else if (sim.mode === "projectile") {
      const { ox, oy, pxPerM, res } = getProjectileScale(p);
      const toX = (xm) => ox + xm * pxPerM;
      const toY = (ym) => oy - ym * pxPerM;

      // Meter axis ticks
      ctx.fillStyle = "rgba(148,163,184,0.65)";
      ctx.font = '500 10px ui-monospace, monospace';
      const stepM = res.rangeM > 45 ? 10 : 5;
      for (let m = stepM; m <= 120; m += stepM) {
        const tx = toX(m);
        if (tx > LOGICAL_W - 20) break;
        ctx.fillRect(tx, FLOOR_Y - 4, 1, 8);
        ctx.fillText(`${m}m`, tx - 10, FLOOR_Y + 18);
      }

      // Dashed theoretical trajectory
      ctx.save();
      ctx.strokeStyle = "rgba(184, 239, 101, 0.25)";
      ctx.setLineDash([5, 5]);
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      for (let i = 0; i <= 60; i++) {
        const t = (i / 60) * res.timeOfFlightS;
        const px = toX(res.vx * t);
        const py = toY(Math.max(0, res.vy0 * t - 0.5 * p.gravity * t * t));
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.restore();

      // Live trail
      if (stateRef.trail.length > 1) {
        ctx.strokeStyle = "rgba(56, 189, 248, 0.72)";
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        stateRef.trail.forEach((pt, idx) => {
          const px = toX(pt.x);
          const py = toY(pt.y);
          if (idx === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        });
        ctx.stroke();
      }

      // Target hoop
      const hx = toX(sim.hoopX);
      const hy = toY(sim.hoopY);
      const hitActive = stateRef.hoopHitTimer > 0;
      ctx.save();
      ctx.strokeStyle = hitActive ? "#b8ef65" : "#f59e0b";
      ctx.lineWidth = hitActive ? 4 : 3;
      ctx.beginPath();
      ctx.ellipse(hx, hy, 18, 24, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.strokeStyle = "#64748b";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(hx, hy + 24);
      ctx.lineTo(hx, FLOOR_Y);
      ctx.stroke();
      if (hitActive) {
        ctx.fillStyle = "#b8ef65";
        ctx.font = '700 13px ui-monospace, monospace';
        ctx.fillText(copy.hoopHit, hx - 30, hy - 34);
      }
      ctx.restore();

      // Peak marker
      if (sim.peakPoint) {
        const pkx = toX(sim.peakPoint.x);
        const pky = toY(sim.peakPoint.y);
        ctx.fillStyle = "#fbbf24";
        ctx.beginPath();
        ctx.arc(pkx, pky, 4, 0, Math.PI * 2);
        ctx.fill();
        ctx.font = '600 11px ui-monospace, monospace';
        ctx.fillText(copy.peakTag, pkx - 36, pky - 12);
      }

      // Projectile ball
      const bx = toX(sim.x);
      const by = toY(sim.y);
      ctx.fillStyle = "#38bdf8";
      ctx.strokeStyle = "#e0f2fe";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(bx, by, 11, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Live vx (constant) and vy vectors
      const vScale = 4.2;
      drawArrow2D(ctx, bx, by, bx + sim.vx * vScale, by, "#34d399", "vx");
      if (Math.abs(sim.vy) > 0.25) {
        drawArrow2D(ctx, bx, by, bx, by - sim.vy * vScale, "#fbbf24", "vy");
      }
      drawArrow2D(ctx, bx, by, bx, by + 34, "#f87171", "mg");
    } else if (sim.mode === "collision") {
      const PX_M = 40;
      const w1 = 52 + Math.min(28, p.m1 * 2.2);
      const w2 = 52 + Math.min(28, p.m2 * 2.2);
      const h1 = 38;
      const h2 = 38;
      const cx1 = sim.x1 * PX_M;
      const cx2 = sim.x2 * PX_M;
      const cy = FLOOR_Y - h1 * 0.5 - 6;

      // Track bumpers
      ctx.fillStyle = "#334155";
      ctx.fillRect(14, FLOOR_Y - 56, 14, 56);
      ctx.fillRect(LOGICAL_W - 28, FLOOR_Y - 56, 14, 56);

      // Wheels
      [cx1 - w1 * 0.28, cx1 + w1 * 0.28, cx2 - w2 * 0.28, cx2 + w2 * 0.28].forEach((wx) => {
        ctx.fillStyle = "#94a3b8";
        ctx.beginPath();
        ctx.arc(wx, FLOOR_Y - 5, 5, 0, Math.PI * 2);
        ctx.fill();
      });

      // Cart 1
      ctx.fillStyle = "#38bdf8";
      ctx.strokeStyle = "#e0f2fe";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(cx1 - w1 / 2, cy - h1 / 2, w1, h1, 6);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#0b1120";
      ctx.font = '700 12px ui-monospace, monospace';
      ctx.textAlign = "center";
      ctx.fillText(`${p.m1.toFixed(1)}kg`, cx1, cy + 4);

      // Cart 2
      ctx.fillStyle = "#10b981";
      ctx.strokeStyle = "#d1fae5";
      ctx.beginPath();
      ctx.roundRect(cx2 - w2 / 2, cy - h2 / 2, w2, h2, 6);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#0b1120";
      ctx.fillText(`${p.m2.toFixed(1)}kg`, cx2, cy + 4);
      ctx.textAlign = "left";

      // Collision flash
      if (stateRef.collisionFlash > 0) {
        ctx.save();
        ctx.strokeStyle = `rgba(184, 239, 101, ${stateRef.collisionFlash})`;
        ctx.lineWidth = 3;
        const midX = (cx1 + cx2) * 0.5;
        ctx.beginPath();
        ctx.arc(midX, cy, 34 * (1.2 - stateRef.collisionFlash * 0.4), 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }

      // Velocity arrows
      drawArrow2D(ctx, cx1, cy - 28, cx1 + sim.v1 * 9, cy - 28, "#38bdf8", `v₁=${sim.v1.toFixed(1)}`);
      drawArrow2D(ctx, cx2, cy - 28, cx2 + sim.v2 * 9, cy - 28, "#34d399", `v₂=${sim.v2.toFixed(1)}`);

      const mom = p.m1 * sim.v1 + p.m2 * sim.v2;
      ctx.fillStyle = "#cbd5e1";
      ctx.font = '600 12px ui-monospace, monospace';
      ctx.fillText(`Σp = ${mom.toFixed(2)} kg·m/s`, 22, 28);
    } else if (sim.mode === "pendulum") {
      const ax = 380;
      const ay = 62;
      const lenPx = p.length * 68;
      const bx = ax + Math.sin(sim.theta) * lenPx;
      const by = ay + Math.cos(sim.theta) * lenPx;

      // Vertical reference line
      ctx.save();
      ctx.strokeStyle = "rgba(148, 163, 184, 0.3)";
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(ax, ay);
      ctx.lineTo(ax, ay + lenPx + 24);
      ctx.stroke();
      ctx.restore();

      // Arc trail
      if (stateRef.trail.length > 1) {
        ctx.strokeStyle = "rgba(56, 189, 248, 0.5)";
        ctx.lineWidth = 2;
        ctx.beginPath();
        stateRef.trail.forEach((pt, idx) => {
          if (idx === 0) ctx.moveTo(pt.x, pt.y);
          else ctx.lineTo(pt.x, pt.y);
        });
        ctx.stroke();
      }

      // Rod + Pivot
      ctx.strokeStyle = "#cbd5e1";
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.moveTo(ax, ay);
      ctx.lineTo(bx, by);
      ctx.stroke();

      ctx.fillStyle = "#f8fafc";
      ctx.beginPath();
      ctx.arc(ax, ay, 6, 0, Math.PI * 2);
      ctx.fill();

      // Bob
      ctx.fillStyle = "#38bdf8";
      ctx.strokeStyle = "#e0f2fe";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(bx, by, 17, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Tangent velocity arrow
      const vTang = p.length * sim.omega;
      const tx = Math.cos(sim.theta);
      const ty = -Math.sin(sim.theta);
      drawArrow2D(ctx, bx, by, bx + tx * vTang * 16, by + ty * vTang * 16, "#34d399", "v");

      // Tension along rod toward pivot
      const ux = (ax - bx) / lenPx;
      const uy = (ay - by) / lenPx;
      drawArrow2D(ctx, bx, by, bx + ux * 52, by + uy * 52, "#38bdf8", "T");

      // Gravity downward
      drawArrow2D(ctx, bx, by, bx, by + 48, "#f87171", "mg");
    }
  }

  function handlePointerDown(cx, cy) {
    const p = stateRef.params;
    const sim = stateRef.phys2d;
    if (!sim) return false;

    if (sim.mode === "incline") {
      const g = getRampGeom(p.angle);
      const bx = sim.onRamp
        ? g.xTop + Math.cos(g.rad) * (sim.s * RAMP_PX_M) + Math.sin(g.rad) * 17
        : sim.floorX * RAMP_PX_M;
      const by = sim.onRamp
        ? g.yTop + Math.sin(g.rad) * (sim.s * RAMP_PX_M) - Math.cos(g.rad) * 17
        : FLOOR_Y - 17;
      if (Math.hypot(cx - bx, cy - by) < 38) {
        stateRef.dragging = { target: "inclineBlock", lastX: cx, lastY: cy, vx: 0, vy: 0 };
        return true;
      }
    } else if (sim.mode === "projectile") {
      const { ox, oy, pxPerM } = getProjectileScale(p);
      const hx = ox + sim.hoopX * pxPerM;
      const hy = oy - sim.hoopY * pxPerM;
      if (Math.hypot(cx - hx, cy - hy) < 30) {
        stateRef.dragging = { target: "hoop", lastX: cx, lastY: cy };
        return true;
      }
      const bx = ox + sim.x * pxPerM;
      const by = oy - sim.y * pxPerM;
      if (Math.hypot(cx - bx, cy - by) < 32) {
        stateRef.dragging = { target: "projBall", lastX: cx, lastY: cy, vx: 0, vy: 0 };
        return true;
      }
    } else if (sim.mode === "collision") {
      const PX_M = 40;
      const cyCart = FLOOR_Y - 25;
      if (Math.hypot(cx - sim.x1 * PX_M, cy - cyCart) < 36) {
        stateRef.dragging = { target: "cart1", lastX: cx, vx: 0 };
        return true;
      }
      if (Math.hypot(cx - sim.x2 * PX_M, cy - cyCart) < 36) {
        stateRef.dragging = { target: "cart2", lastX: cx, vx: 0 };
        return true;
      }
    } else if (sim.mode === "pendulum") {
      const lenPx = p.length * 68;
      const bx = 380 + Math.sin(sim.theta) * lenPx;
      const by = 62 + Math.cos(sim.theta) * lenPx;
      if (Math.hypot(cx - bx, cy - by) < 38) {
        stateRef.dragging = { target: "bob", lastX: cx, lastY: cy };
        return true;
      }
    }
    return false;
  }

  function handlePointerMove(cx, cy, dt) {
    const drag = stateRef.dragging;
    const p = stateRef.params;
    const sim = stateRef.phys2d;
    if (!drag || !sim) return;
    const safeDt = Math.max(dt, 0.008);

    if (drag.target === "inclineBlock") {
      const g = getRampGeom(p.angle);
      const proj = ((cx - g.xTop) * Math.cos(g.rad) + (cy - g.yTop) * Math.sin(g.rad)) / RAMP_PX_M;
      sim.onRamp = true;
      sim.s = Math.max(0.5, Math.min(RAMP_LEN_M - 0.5, proj));
      const dv = ((cx - drag.lastX) * Math.cos(g.rad) + (cy - drag.lastY) * Math.sin(g.rad)) / (RAMP_PX_M * safeDt);
      drag.vs = Math.max(-12, Math.min(12, dv * 0.45));
      sim.vs = 0;
    } else if (drag.target === "hoop") {
      const { ox, oy, pxPerM } = getProjectileScale(p);
      sim.hoopX = Math.max(3, (cx - ox) / pxPerM);
      sim.hoopY = Math.max(1.2, (oy - cy) / pxPerM);
      stateRef.customHoop = { x: sim.hoopX, y: sim.hoopY };
    } else if (drag.target === "projBall") {
      const { ox, oy, pxPerM } = getProjectileScale(p);
      sim.x = Math.max(0, (cx - ox) / pxPerM);
      sim.y = Math.max(0.1, (oy - cy) / pxPerM);
      sim.landed = false;
      sim.peakMarked = false;
      sim.peakPoint = null;
      drag.vx = ((cx - drag.lastX) / (pxPerM * safeDt)) * 0.4;
      drag.vy = ((drag.lastY - cy) / (pxPerM * safeDt)) * 0.4;
      sim.vx = 0;
      sim.vy = 0;
      stateRef.trail = [];
    } else if (drag.target === "cart1") {
      sim.x1 = Math.max(1.2, Math.min(sim.x2 - 1.8, cx / 40));
      drag.vx = ((cx - drag.lastX) / (40 * safeDt)) * 0.45;
      sim.v1 = 0;
    } else if (drag.target === "cart2") {
      sim.x2 = Math.min(17.5, Math.max(sim.x1 + 1.8, cx / 40));
      drag.vx = ((cx - drag.lastX) / (40 * safeDt)) * 0.45;
      sim.v2 = 0;
    } else if (drag.target === "bob") {
      const dx = cx - 380;
      const dy = Math.max(12, cy - 62);
      sim.theta = Math.max(-1.35, Math.min(1.35, Math.atan2(dx, dy)));
      sim.omega = 0;
      stateRef.trail = [];
    }
    drag.lastX = cx;
    drag.lastY = cy;
  }

  function handlePointerUp() {
    const drag = stateRef.dragging;
    const sim = stateRef.phys2d;
    if (!drag || !sim) {
      stateRef.dragging = null;
      return;
    }
    if (drag.target === "inclineBlock") sim.vs = drag.vs || 0;
    if (drag.target === "projBall") {
      sim.vx = drag.vx || 6;
      sim.vy = drag.vy || 8;
    }
    if (drag.target === "cart1") sim.v1 = drag.vx || 0;
    if (drag.target === "cart2") sim.v2 = drag.vx || 0;
    stateRef.dragging = null;
  }

  return { initPresetState, step, draw, getTelemetry, handlePointerDown, handlePointerMove, handlePointerUp };
}

/* ----------------------------------------------------- 3D Perspective Engine */

function create3DRenderer(stateRef) {
  function project(x, y, z, cam) {
    const cosY = Math.cos(cam.yaw);
    const sinY = Math.sin(cam.yaw);
    const x1 = x * cosY - z * sinY;
    const z1 = x * sinY + z * cosY;

    const cosP = Math.cos(cam.pitch);
    const sinP = Math.sin(cam.pitch);
    const y2 = y * cosP - z1 * sinP;
    const z2 = y * sinP + z1 * cosP;

    const cz = z2 + cam.distance;
    if (cz <= 0.35) return null;
    const fov = LOGICAL_H * 1.12;
    return {
      x: LOGICAL_W * 0.5 + (x1 / cz) * fov,
      y: LOGICAL_H * 0.52 - (y2 / cz) * fov,
      depth: cz,
      scale: fov / cz,
    };
  }

  function drawScene(ctx, copy) {
    drawGridBackground(ctx, LOGICAL_W, LOGICAL_H);
    const cam = stateRef.cam3d;
    const p = stateRef.params;
    const phase = stateRef.phase3d;
    const mode = stateRef.mode3d;

    const queue = [];
    const pushLine = (a, b, color, width = 1.5, dashed = false) => {
      const pa = project(a[0], a[1], a[2], cam);
      const pb = project(b[0], b[1], b[2], cam);
      if (!pa || !pb) return;
      queue.push({
        depth: (pa.depth + pb.depth) * 0.5,
        draw: () => {
          ctx.save();
          ctx.strokeStyle = color;
          ctx.lineWidth = width;
          if (dashed) ctx.setLineDash([5, 5]);
          ctx.beginPath();
          ctx.moveTo(pa.x, pa.y);
          ctx.lineTo(pb.x, pb.y);
          ctx.stroke();
          ctx.restore();
        },
      });
    };

    const pushArrow = (a, b, color, label, width = 2.4) => {
      const pa = project(a[0], a[1], a[2], cam);
      const pb = project(b[0], b[1], b[2], cam);
      if (!pa || !pb) return;
      queue.push({
        depth: (pa.depth + pb.depth) * 0.5 - 0.05,
        draw: () => drawArrow2D(ctx, pa.x, pa.y, pb.x, pb.y, color, label, width),
      });
    };

    const pushSphere = (pos, radiusWorld, fill, rim, label) => {
      const pt = project(pos[0], pos[1], pos[2], cam);
      if (!pt) return;
      const rPx = Math.max(3, radiusWorld * pt.scale);
      queue.push({
        depth: pt.depth,
        draw: () => {
          ctx.save();
          const grad = ctx.createRadialGradient(pt.x - rPx * 0.3, pt.y - rPx * 0.3, rPx * 0.1, pt.x, pt.y, rPx);
          grad.addColorStop(0, rim);
          grad.addColorStop(1, fill);
          ctx.fillStyle = grad;
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, rPx, 0, Math.PI * 2);
          ctx.fill();
          if (label) {
            ctx.fillStyle = "#e2e8f0";
            ctx.font = '600 11px ui-monospace, monospace';
            ctx.fillText(label, pt.x + rPx + 4, pt.y + 3);
          }
          ctx.restore();
        },
      });
    };

    // Subtle 3D floor grid at y = -1.6
    for (let g = -4; g <= 4; g += 1) {
      pushLine([g, -1.6, -4], [g, -1.6, 4], "rgba(148, 163, 184, 0.12)", 1);
      pushLine([-4, -1.6, g], [4, -1.6, g], "rgba(148, 163, 184, 0.12)", 1);
    }

    if (mode === "orbit") {
      const m = computeOrbitalMetrics(p.muScale, p.orbitRadius);
      const r = p.orbitRadius;
      const theta = phase * m.angularSpeed * 1.15;

      // Glowing orbital ring
      const segs = 48;
      for (let i = 0; i < segs; i++) {
        const a1 = (i / segs) * Math.PI * 2;
        const a2 = ((i + 1) / segs) * Math.PI * 2;
        pushLine([Math.cos(a1) * r, 0, Math.sin(a1) * r], [Math.cos(a2) * r, 0, Math.sin(a2) * r], "rgba(56, 189, 248, 0.55)", 1.8);
      }

      // Planet + tilted equatorial ring
      pushSphere([0, 0, 0], 0.88, "#0369a1", "#7dd3fc", "M");
      for (let i = 0; i < 32; i++) {
        const a1 = (i / 32) * Math.PI * 2;
        const a2 = ((i + 1) / 32) * Math.PI * 2;
        const tilt = 0.28;
        pushLine(
          [Math.cos(a1) * 1.35, Math.sin(a1) * Math.sin(tilt) * 1.35, Math.sin(a1) * Math.cos(tilt) * 1.35],
          [Math.cos(a2) * 1.35, Math.sin(a2) * Math.sin(tilt) * 1.35, Math.sin(a2) * Math.cos(tilt) * 1.35],
          "rgba(184, 239, 101, 0.45)",
          1.4,
        );
      }

      // Satellite & solar wings
      const sx = Math.cos(theta) * r;
      const sz = Math.sin(theta) * r;
      const vx = -Math.sin(theta);
      const vz = Math.cos(theta);
      const ax = -Math.cos(theta);
      const az = -Math.sin(theta);

      pushLine([sx - ax * 0.45, 0, sz - az * 0.45], [sx + ax * 0.45, 0, sz + az * 0.45], "#3b82f6", 4);
      pushSphere([sx, 0, sz], 0.2, "#d97706", "#fde68a");

      const vLen = Math.min(1.9, Math.max(0.75, m.orbitalSpeed * 0.36));
      const aLen = Math.min(1.8, Math.max(0.65, m.centripetalAccel * 0.26));
      pushArrow([sx, 0, sz], [sx + vx * vLen, 0, sz + vz * vLen], "#34d399", "v");
      pushArrow([sx, 0, sz], [sx + ax * aLen, 0, sz + az * aLen], "#fbbf24", "ac");
    } else if (mode === "emwave") {
      // Propagation axis c
      pushArrow([-3.4, 0, 0], [3.6, 0, 0], "#94a3b8", "c", 1.8);
      const omega = 2 * Math.PI * p.waveFreq;
      const count = 24;
      let prevE = null;
      let prevB = null;
      for (let i = 0; i < count; i++) {
        const x = -3.0 + (i / (count - 1)) * 6.0;
        const val = Math.sin(x * 1.7 - phase * omega) * p.fieldAmp;
        const ePt = [x, val, 0];
        const bPt = [x, 0, val];
        if (i % 2 === 0) {
          pushArrow([x, 0, 0], ePt, "#38bdf8", i === 12 ? "E" : undefined, 1.8);
          pushArrow([x, 0, 0], bPt, "#f59e0b", i === 12 ? "B" : undefined, 1.8);
        }
        if (prevE) pushLine(prevE, ePt, "rgba(56, 189, 248, 0.7)", 1.6);
        if (prevB) pushLine(prevB, bPt, "rgba(245, 158, 11, 0.7)", 1.6);
        prevE = ePt;
        prevB = bPt;
      }

      // Helical Lorentz trajectory for charged particle
      const qSign = p.chargeSign >= 0 ? 1 : -1;
      const helixSteps = 44;
      let prevH = null;
      for (let i = 0; i <= helixSteps; i++) {
        const u = i / helixSteps;
        const hx = -2.6 + u * 5.2;
        const ang = u * 10 * qSign - phase * omega * 0.6;
        const rad = 0.52 * p.fieldAmp;
        const pt = [hx, Math.cos(ang) * rad, Math.sin(ang) * rad];
        if (prevH) pushLine(prevH, pt, "rgba(52, 211, 153, 0.55)", 1.6);
        prevH = pt;
      }
      const pProg = (phase * 0.45) % 1;
      const cx = -2.6 + pProg * 5.2;
      const cAng = pProg * 10 * qSign - phase * omega * 0.6;
      const cRad = 0.52 * p.fieldAmp;
      pushSphere([cx, Math.cos(cAng) * cRad, Math.sin(cAng) * cRad], 0.17, "#059669", "#a7f3d0", qSign > 0 ? "+q" : "-q");
    } else {
      // Thin Convex Lens Optical Bench
      const f = p.focalLen;
      const uMag = p.objDist;
      const lens = computeThinLensImage(f, uMag);

      // Principal axis & lens ring
      pushLine([-4.4, 0, 0], [4.4, 0, 0], "#64748b", 1.8);
      pushLine([0, -1.5, 0], [0, 1.5, 0], "#7dd3fc", 2.2);
      for (let i = 0; i < 24; i++) {
        const a1 = (i / 24) * Math.PI * 2;
        const a2 = ((i + 1) / 24) * Math.PI * 2;
        pushLine([0, Math.cos(a1) * 1.2, Math.sin(a1) * 1.2], [0, Math.cos(a2) * 1.2, Math.sin(a2) * 1.2], "rgba(125, 211, 252, 0.7)", 2);
      }

      // Focal markers F1, F2, 2F1, 2F2
      pushSphere([-f, 0, 0], 0.08, "#0284c7", "#bae6fd", "F₁");
      pushSphere([f, 0, 0], 0.08, "#0284c7", "#bae6fd", "F₂");
      if (2 * f <= 4.3) {
        pushSphere([-2 * f, 0, 0], 0.06, "#475569", "#cbd5e1", "2F₁");
        pushSphere([2 * f, 0, 0], 0.06, "#475569", "#cbd5e1", "2F₂");
      }

      const objX = -uMag;
      const objH = 0.85;
      pushArrow([objX, 0, 0], [objX, objH, 0], "#34d399", "Obj", 3);

      if (lens.isAtInfinity || lens.imageDistanceCm === null || lens.magnification === null) {
        pushLine([objX, objH, 0], [0, objH, 0], "#fef08a", 1.8);
        pushLine([0, objH, 0], [4.0, objH - (objH / f) * 4.0, 0], "#fef08a", 1.8);
        pushLine([objX, objH, 0], [4.0, -(objH / uMag) * 4.0, 0], "#fde047", 1.8);
      } else {
        const vX = Math.max(-4.3, Math.min(4.3, lens.imageDistanceCm));
        const imgH = Math.max(-1.8, Math.min(1.8, lens.magnification * objH));
        pushArrow([vX, 0, 0], [vX, imgH, 0], "#f59e0b", lens.isReal ? "Img" : "Virtual", 3);

        // 1. Principal parallel ray -> through F2
        pushLine([objX, objH, 0], [0, objH, 0], "#fef08a", 1.8);
        if (lens.isReal) {
          pushLine([0, objH, 0], [vX, imgH, 0], "#fef08a", 1.8);
        } else {
          pushLine([0, objH, 0], [3.2, objH - (objH / f) * 3.2, 0], "#fef08a", 1.6);
          pushLine([0, objH, 0], [vX, imgH, 0], "rgba(254, 240, 138, 0.55)", 1.5, true);
        }

        // 2. Central ray through optical center (0,0,0)
        if (lens.isReal) {
          pushLine([objX, objH, 0], [vX, imgH, 0], "#fde047", 1.8);
        } else {
          pushLine([objX, objH, 0], [3.2, -(objH / uMag) * 3.2, 0], "#fde047", 1.6);
          pushLine([objX, objH, 0], [vX, imgH, 0], "rgba(253, 224, 71, 0.55)", 1.5, true);
        }

        // 3. Focal ray through F1 -> parallel to axis
        const yAtLens = Math.max(-1.25, Math.min(1.25, objH * (-f / (objX + f || -0.001)) + objH));
        // Exact ray from (objX, objH) through (-f, 0) hits lens x=0 at y = objH * f / (f - uMag)
        const yHit = objH * (f / (f - uMag || 0.001));
        if (Math.abs(yHit) < 1.6) {
          pushLine([objX, objH, 0], [0, yHit, 0], "#bae6fd", 1.6);
          if (lens.isReal) {
            pushLine([0, yHit, 0], [vX, imgH, 0], "#bae6fd", 1.6);
          } else {
            pushLine([0, yHit, 0], [3.2, yHit, 0], "#bae6fd", 1.6);
            pushLine([0, yHit, 0], [vX, imgH, 0], "rgba(186, 230, 253, 0.55)", 1.5, true);
          }
        } else {
          void yAtLens;
        }
      }

      // Lens status tag
      ctx.fillStyle = lens.isAtInfinity ? "#fbbf24" : lens.isReal ? "#34d399" : "#38bdf8";
      ctx.font = '600 12px ui-monospace, monospace';
      const tag = lens.isAtInfinity
        ? copy.metrics.atInf
        : lens.isReal
          ? copy.metrics.realInv
          : copy.metrics.virtualUp;
      ctx.fillText(tag, 18, 28);
    }

    queue.sort((a, b) => b.depth - a.depth);
    for (let i = 0; i < queue.length; i++) queue[i].draw();
  }

  return { drawScene };
}

/* ----------------------------------------------------------- Analytical UI */

function buildAnalyticalReadout(stateRef, copy) {
  const p = stateRef.params;
  if (stateRef.domain === "2d") {
    const mode = stateRef.preset2d;
    if (mode === "incline") {
      const inc = computeInclineState({ massKg: p.mass, angleDeg: p.angle, gravity: p.gravity, mu: p.friction });
      return {
        formula: `N = mg\\cos\\theta = ${inc.normalForceN.toFixed(1)}\\text{ N}, \\quad a = ${inc.accelerationMs2.toFixed(2)}\\text{ m/s}^2`,
        metrics: [
          { label: "mg sinθ", val: `${inc.parallelForceN.toFixed(1)} N` },
          { label: "f_max", val: `${inc.maxFrictionN.toFixed(1)} N` },
          { label: copy.metrics.willSlide, val: inc.willSlide ? copy.metrics.yes : copy.metrics.no },
        ],
      };
    }
    if (mode === "projectile") {
      const pr = computeProjectileState({ speedMs: p.speed, angleDeg: p.angle, gravity: p.gravity });
      return {
        formula: `R = \\frac{u^2\\sin(2\\theta)}{g} = ${pr.rangeM.toFixed(1)}\\text{ m}, \\quad H_{\\max} = ${pr.maxHeightM.toFixed(1)}\\text{ m}`,
        metrics: [
          { label: "u_x", val: `${pr.vx.toFixed(1)} m/s` },
          { label: copy.metrics.hMax, val: `${pr.maxHeightM.toFixed(1)} m` },
          { label: copy.metrics.range, val: `${pr.rangeM.toFixed(1)} m` },
        ],
      };
    }
    if (mode === "collision") {
      const col = computeCollisionResult({
        m1: p.m1,
        v1: p.v1,
        m2: p.m2,
        v2: p.v2,
        restitution: p.restitution,
      });
      return {
        formula: `e = ${p.restitution.toFixed(2)}, \\quad v_1' = ${col.v1Final.toFixed(2)}\\text{ m/s}, \\quad v_2' = ${col.v2Final.toFixed(2)}\\text{ m/s}`,
        metrics: [
          { label: copy.metrics.keInit, val: `${col.keInitial.toFixed(1)} J` },
          { label: copy.metrics.keFinal, val: `${col.keFinal.toFixed(1)} J` },
          { label: copy.metrics.keLost, val: `${col.keLost.toFixed(1)} J` },
        ],
      };
    }
    const pend = computePendulumMetrics(p.length, p.gravity, p.theta0);
    return {
      formula: `T = 2\\pi\\sqrt{\\frac{L}{g}} = ${pend.periodS.toFixed(2)}\\text{ s}, \\quad v_{\\max} = ${pend.maxSpeedMs.toFixed(2)}\\text{ m/s}`,
      metrics: [
        { label: copy.metrics.period, val: `${pend.periodS.toFixed(2)} s` },
        { label: "ω", val: `${pend.omega.toFixed(2)} rad/s` },
        { label: copy.metrics.vMax, val: `${pend.maxSpeedMs.toFixed(2)} m/s` },
      ],
    };
  }

  // 3D analytical readouts
  if (stateRef.mode3d === "orbit") {
    const m = computeOrbitalMetrics(p.muScale, p.orbitRadius);
    return {
      formula: `v = \\sqrt{\\frac{\\mu}{r}} = ${m.orbitalSpeed.toFixed(2)}\\text{ u/s}, \\quad T = ${m.periodS.toFixed(2)}\\text{ s}`,
      metrics: [
        { label: copy.metrics.radius, val: `${p.orbitRadius.toFixed(1)} u` },
        { label: copy.metrics.speed, val: `${m.orbitalSpeed.toFixed(2)} u/s` },
        { label: copy.metrics.ac, val: `${m.centripetalAccel.toFixed(2)} u/s²` },
      ],
    };
  }
  if (stateRef.mode3d === "emwave") {
    const l = computeLorentzState(p.chargeSign, 3.0, p.fieldAmp, p.waveFreq);
    return {
      formula: `\\vec{E} \\perp \\vec{B} \\perp \\vec{c}, \\quad |F_L| = qvB = ${l.lorentzForceN.toFixed(2)}\\text{ N}`,
      metrics: [
        { label: copy.metrics.freq, val: `${p.waveFreq.toFixed(1)} Hz` },
        { label: copy.metrics.amp, val: `${p.fieldAmp.toFixed(1)} N/C` },
        { label: copy.metrics.rCyc, val: `${l.cyclotronRadius.toFixed(2)} m` },
      ],
    };
  }
  const lens = computeThinLensImage(p.focalLen, p.objDist);
  return {
    formula: lens.isAtInfinity
      ? `u = f = ${p.focalLen.toFixed(1)}\\text{ m} \\implies \\text{Image at } \\infty`
      : `\\frac{1}{v} - \\frac{1}{u} = \\frac{1}{f} \\implies v = ${lens.imageDistanceCm.toFixed(2)}\\text{ m}, \\; m = ${lens.magnification.toFixed(2)}`,
    metrics: [
      { label: copy.metrics.focal, val: `${p.focalLen.toFixed(1)} m` },
      { label: copy.metrics.imgV, val: lens.imageDistanceCm !== null ? `${lens.imageDistanceCm.toFixed(2)} m` : "∞" },
      {
        label: copy.metrics.imgType,
        val: lens.isAtInfinity ? copy.metrics.atInf : lens.isReal ? copy.metrics.realInv : copy.metrics.virtualUp,
      },
    ],
  };
}

function buildTutorPayload(stateRef) {
  const p = stateRef.params;
  if (stateRef.domain === "2d") {
    if (stateRef.preset2d === "incline") {
      const inc = computeInclineState({ massKg: p.mass, angleDeg: p.angle, gravity: p.gravity, mu: p.friction });
      return {
        subject: "physics",
        problem: `Block of mass m = ${p.mass} kg on a ${p.angle}° incline (μ = ${p.friction}, g = ${p.gravity} m/s²). Find acceleration a.`,
        steps: [
          `N = m * g = ${(p.mass * p.gravity).toFixed(1)}`,
          `F_parallel = ${(p.mass * p.gravity).toFixed(1)} * sin(${p.angle}) = ${inc.parallelForceN.toFixed(1)}`,
        ],
      };
    }
    if (stateRef.preset2d === "projectile") {
      const pr = computeProjectileState({ speedMs: p.speed, angleDeg: p.angle, gravity: p.gravity });
      return {
        subject: "physics",
        problem: `Projectile launched at u = ${p.speed} m/s at θ = ${p.angle}° (g = ${p.gravity} m/s²). Find range R.`,
        steps: [
          `u_x = ${pr.vx.toFixed(1)}, u_y = ${pr.vy0.toFixed(1)}`,
          `R = (${p.speed}^2 * sin(${2 * p.angle})) / ${p.gravity}`,
        ],
      };
    }
    if (stateRef.preset2d === "collision") {
      return {
        subject: "physics",
        problem: `1D collision: m1 = ${p.m1} kg at v1 = ${p.v1} m/s hits m2 = ${p.m2} kg at v2 = ${p.v2} m/s (e = ${p.restitution}). Find v1' and v2'.`,
        steps: [
          `p_init = ${p.m1} * ${p.v1} + ${p.m2} * ${p.v2}`,
          `v2' - v1' = -${p.restitution} * (${p.v2} - ${p.v1})`,
        ],
      };
    }
    const pend = computePendulumMetrics(p.length, p.gravity, p.theta0);
    return {
      subject: "physics",
      problem: `Simple pendulum of length L = ${p.length} m (g = ${p.gravity} m/s²). Find time period T.`,
      steps: [
        `T = 2 * pi * sqrt(${p.length} / ${p.gravity})`,
        `T = ${pend.periodS.toFixed(2)} s`,
      ],
    };
  }
  if (stateRef.mode3d === "orbit") {
    const m = computeOrbitalMetrics(p.muScale, p.orbitRadius);
    return {
      subject: "physics",
      problem: `Satellite in circular orbit of radius r = ${p.orbitRadius} u with μ = GM = ${p.muScale}. Find orbital speed v.`,
      steps: [
        `v^2 / r = mu / r^2`,
        `v = sqrt(${p.muScale} / ${p.orbitRadius}) = ${m.orbitalSpeed.toFixed(2)}`,
      ],
    };
  }
  if (stateRef.mode3d === "emwave") {
    return {
      subject: "physics",
      problem: `Charge q = ${p.chargeSign} C moves at v = 3 m/s perpendicular to B = ${p.fieldAmp} T. Find Lorentz force |F_L|.`,
      steps: [
        `F = q * v * B`,
        `F = 1 * 3 * ${p.fieldAmp}`,
      ],
    };
  }
  return {
    subject: "physics",
    problem: `Thin convex lens with f = ${p.focalLen} m and object at |u| = ${p.objDist} m. Find image distance v.`,
    steps: [
      `1/v - 1/(-${p.objDist}) = 1/${p.focalLen}`,
      `1/v = 1/${p.focalLen} + 1/${p.objDist}`,
    ],
  };
}

/* ----------------------------------------------------------- Mount Function */

export function mountLabs(container, { getLang = () => "en", onPracticeProblem = () => {} } = {}) {
  if (!container) throw new Error("mountLabs requires a container element.");
  ensureLabsStyles();

  const prefersReduced =
    typeof window !== "undefined" &&
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const state = {
    lang: getLang() === "hi" ? "hi" : "en",
    domain: "2d",
    preset2d: "incline",
    mode3d: "orbit",
    running: !prefersReduced,
    simTime: 0,
    phase3d: 0,
    trail: [],
    hoopHitTimer: 0,
    collisionFlash: 0,
    customHoop: null,
    dragging: null,
    orbitDrag: null,
    phys2d: null,
    cam3d: { yaw: 0.65, pitch: 0.42, distance: 8.6 },
    params: {
      gravity: 9.8,
      mass: 5,
      angle: 28,
      friction: 0.18,
      speed: 18,
      m1: 5,
      v1: 8,
      m2: 4,
      v2: -3,
      restitution: 0.85,
      length: 2.4,
      theta0: 32,
      orbitRadius: 3.2,
      muScale: 28,
      waveFreq: 1.2,
      fieldAmp: 1.1,
      chargeSign: 1,
      focalLen: 1.6,
      objDist: 3.2,
    },
  };

  const sim2d = create2DSim(state);
  const sim3d = create3DRenderer(state);
  sim2d.initPresetState();

  // Build persistent DOM skeleton
  container.innerHTML = "";
  const root = document.createElement("div");
  root.className = "labs-shell";
  root.innerHTML = `
    <div class="labs-topbar">
      <div class="labs-segmented" role="tablist" data-role="domain-tabs"></div>
      <div class="labs-segmented" role="tablist" data-role="preset-tabs"></div>
      <div class="labs-transport" data-role="transport"></div>
    </div>
    <div class="labs-grid">
      <div class="labs-stage-col">
        <div class="lab-canvas-wrap">
          <canvas class="lab-canvas" tabindex="0" data-testid="lab-canvas"></canvas>
        </div>
        <div class="lab-readout-bar">
          <div class="lab-katex" data-role="katex"></div>
          <div class="lab-telemetry" data-role="telemetry"></div>
        </div>
      </div>
      <aside class="lab-controls-panel">
        <h3 class="lab-panel-title" data-role="panel-title"></h3>
        <div class="lab-sliders" data-role="sliders"></div>
        <div class="lab-metrics-grid" data-role="metrics"></div>
        <button type="button" class="labs-btn tutor" data-role="practice-btn"></button>
        <p class="lab-tip" data-role="tip"></p>
      </aside>
    </div>
  `;
  container.appendChild(root);

  const domainTabsEl = root.querySelector('[data-role="domain-tabs"]');
  const presetTabsEl = root.querySelector('[data-role="preset-tabs"]');
  const transportEl = root.querySelector('[data-role="transport"]');
  const canvas = root.querySelector('[data-testid="lab-canvas"]');
  const katexEl = root.querySelector('[data-role="katex"]');
  const telemetryEl = root.querySelector('[data-role="telemetry"]');
  const panelTitleEl = root.querySelector('[data-role="panel-title"]');
  const slidersEl = root.querySelector('[data-role="sliders"]');
  const metricsEl = root.querySelector('[data-role="metrics"]');
  const practiceBtn = root.querySelector('[data-role="practice-btn"]');
  const tipEl = root.querySelector('[data-role="tip"]');
  const ctx = canvas.getContext("2d");

  let dpr = Math.min(window.devicePixelRatio || 1, 2);
  function syncCanvasResolution() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    const targetW = Math.round(LOGICAL_W * dpr);
    const targetH = Math.round(LOGICAL_H * dpr);
    if (canvas.width !== targetW || canvas.height !== targetH) {
      canvas.width = targetW;
      canvas.height = targetH;
    }
  }
  syncCanvasResolution();

  function getCopy() {
    return COPY[state.lang] || COPY.en;
  }

  function renderTabsAndTransport() {
    const copy = getCopy();
    domainTabsEl.innerHTML = [
      { id: "2d", label: copy.domain2d },
      { id: "3d", label: copy.domain3d },
    ]
      .map(
        (d) =>
          `<button type="button" role="tab" aria-selected="${state.domain === d.id}" class="labs-seg-btn accent ${state.domain === d.id ? "active" : ""}" data-domain="${d.id}">${d.label}</button>`,
      )
      .join("");

    if (state.domain === "2d") {
      presetTabsEl.innerHTML = LAB_PRESETS_2D.map(
        (id) =>
          `<button type="button" role="tab" aria-selected="${state.preset2d === id}" class="labs-seg-btn ${state.preset2d === id ? "active" : ""}" data-preset2d="${id}">${copy.presets[id]}</button>`,
      ).join("");
      transportEl.innerHTML = `
        <button type="button" class="labs-btn primary" data-act="toggle">${state.running ? copy.pause : copy.play}</button>
        <button type="button" class="labs-btn" data-act="step">${copy.step}</button>
        <button type="button" class="labs-btn" data-act="reset">${copy.reset}</button>
      `;
    } else {
      presetTabsEl.innerHTML = LAB_MODES_3D.map(
        (id) =>
          `<button type="button" role="tab" aria-selected="${state.mode3d === id}" class="labs-seg-btn ${state.mode3d === id ? "active" : ""}" data-mode3d="${id}">${copy.modes3d[id]}</button>`,
      ).join("");
      transportEl.innerHTML = `
        <button type="button" class="labs-btn primary" data-act="toggle">${state.running ? copy.pause : copy.play}</button>
        <button type="button" class="labs-btn" data-act="resetCam">${copy.resetCam}</button>
      `;
    }

    canvas.setAttribute(
      "aria-label",
      state.domain === "2d" ? copy.presets[state.preset2d] : copy.modes3d[state.mode3d],
    );
    panelTitleEl.textContent = copy.paramsTitle;
    practiceBtn.textContent = copy.practiceBtn;
    tipEl.textContent = state.domain === "2d" ? copy.tip2d : copy.tip3d;
  }

  function sliderRow(key, label, min, max, step, unit, digits = 1) {
    const val = state.params[key];
    return `
      <label class="lab-slider-row">
        <div class="lab-slider-head">
          <span>${label}</span>
          <span class="lab-slider-val" data-val-for="${key}">${val.toFixed(digits)} ${unit}</span>
        </div>
        <input type="range" min="${min}" max="${max}" step="${step}" value="${val}" data-param="${key}" data-unit="${unit}" data-digits="${digits}" />
      </label>
    `;
  }

  function renderSliders() {
    const copy = getCopy();
    const L = copy.labels;
    if (state.domain === "2d") {
      if (state.preset2d === "incline") {
        slidersEl.innerHTML =
          sliderRow("mass", L.mass, 1, 15, 0.5, "kg", 1) +
          sliderRow("angle", L.angle, 10, 70, 1, "°", 0) +
          sliderRow("friction", L.friction, 0, 0.65, 0.02, "", 2) +
          sliderRow("gravity", L.gravity, 1.6, 20, 0.2, "m/s²", 1);
      } else if (state.preset2d === "projectile") {
        slidersEl.innerHTML =
          sliderRow("speed", L.speed, 8, 30, 0.5, "m/s", 1) +
          sliderRow("angle", L.angle, 10, 75, 1, "°", 0) +
          sliderRow("gravity", L.gravity, 1.6, 20, 0.2, "m/s²", 1);
      } else if (state.preset2d === "collision") {
        slidersEl.innerHTML =
          sliderRow("m1", L.m1, 1, 15, 0.5, "kg", 1) +
          sliderRow("v1", L.v1, 1, 16, 0.5, "m/s", 1) +
          sliderRow("m2", L.m2, 1, 15, 0.5, "kg", 1) +
          sliderRow("v2", L.v2, -12, 12, 0.5, "m/s", 1) +
          sliderRow("restitution", L.restitution, 0, 1, 0.05, "", 2);
      } else {
        slidersEl.innerHTML =
          sliderRow("length", L.length, 1.0, 4.0, 0.1, "m", 1) +
          sliderRow("theta0", L.theta0, 5, 70, 1, "°", 0) +
          sliderRow("gravity", L.gravity, 1.6, 20, 0.2, "m/s²", 1);
      }
    } else if (state.mode3d === "orbit") {
      slidersEl.innerHTML =
        sliderRow("orbitRadius", L.orbitRadius, 2.0, 4.6, 0.1, "u", 1) +
        sliderRow("muScale", L.muScale, 10, 65, 1, "u³/s²", 0);
    } else if (state.mode3d === "emwave") {
      slidersEl.innerHTML =
        sliderRow("waveFreq", L.waveFreq, 0.5, 2.6, 0.1, "Hz", 1) +
        sliderRow("fieldAmp", L.fieldAmp, 0.5, 1.8, 0.1, "N/C", 1) +
        `<div class="lab-toggle-row">
          <span>${L.chargeSign}</span>
          <button type="button" class="labs-btn" data-act="flipCharge">${state.params.chargeSign > 0 ? "+q (+1 C)" : "-q (-1 C)"}</button>
        </div>`;
    } else {
      slidersEl.innerHTML =
        sliderRow("focalLen", L.focalLen, 0.9, 2.4, 0.1, "m", 1) +
        sliderRow("objDist", L.objDist, 0.8, 3.8, 0.1, "m", 1);
    }
  }

  function renderReadouts() {
    const copy = getCopy();
    const { formula, metrics } = buildAnalyticalReadout(state, copy);
    katexEl.innerHTML = mathHtml(formula);
    metricsEl.innerHTML = metrics
      .map(
        (m) => `
        <div class="lab-metric-card">
          <div class="lab-metric-label">${m.label}</div>
          <div class="lab-metric-val">${m.val}</div>
        </div>`,
      )
      .join("");
  }

  function updateTelemetryDom() {
    if (state.domain === "2d") {
      const t = sim2d.getTelemetry();
      telemetryEl.innerHTML = `
        <span>|v| = <strong>${t.speed.toFixed(1)}</strong> m/s</span>
        <span>KE = <strong>${t.ke.toFixed(1)}</strong> J</span>
        <span>t = <strong>${state.simTime.toFixed(1)}</strong> s</span>
        ${t.extra ? `<span>${t.extra}</span>` : ""}
      `;
    } else {
      telemetryEl.innerHTML = `
        <span>yaw = <strong>${((state.cam3d.yaw * 180) / Math.PI).toFixed(0)}°</strong></span>
        <span>pitch = <strong>${((state.cam3d.pitch * 180) / Math.PI).toFixed(0)}°</strong></span>
        <span>t = <strong>${state.phase3d.toFixed(1)}</strong> s</span>
      `;
    }
  }

  function drawFrame() {
    if (!ctx) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (state.domain === "2d") {
      sim2d.draw(ctx, getCopy());
    } else {
      sim3d.drawScene(ctx, getCopy());
    }
    updateTelemetryDom();
  }

  function fullRefresh() {
    renderTabsAndTransport();
    renderSliders();
    renderReadouts();
    drawFrame();
  }

  /* ---------------------------------------------------------- Event Handlers */

  root.addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;

    if (btn.dataset.domain) {
      state.domain = btn.dataset.domain;
      fullRefresh();
      return;
    }
    if (btn.dataset.preset2d) {
      state.preset2d = btn.dataset.preset2d;
      state.customHoop = null;
      sim2d.initPresetState();
      fullRefresh();
      return;
    }
    if (btn.dataset.mode3d) {
      state.mode3d = btn.dataset.mode3d;
      fullRefresh();
      return;
    }
    if (btn.dataset.act === "toggle") {
      state.running = !state.running;
      renderTabsAndTransport();
      return;
    }
    if (btn.dataset.act === "step") {
      state.running = false;
      if (state.domain === "2d") sim2d.step(1 / 60);
      else state.phase3d += 1 / 60;
      renderTabsAndTransport();
      drawFrame();
      return;
    }
    if (btn.dataset.act === "reset") {
      sim2d.initPresetState();
      drawFrame();
      return;
    }
    if (btn.dataset.act === "resetCam") {
      state.cam3d = { yaw: 0.65, pitch: 0.42, distance: 8.6 };
      drawFrame();
      return;
    }
    if (btn.dataset.act === "flipCharge") {
      state.params.chargeSign = state.params.chargeSign > 0 ? -1 : 1;
      btn.textContent = state.params.chargeSign > 0 ? "+q (+1 C)" : "-q (-1 C)";
      renderReadouts();
      drawFrame();
      return;
    }
    if (btn.dataset.role === "practice-btn") {
      const payload = buildTutorPayload(state);
      onPracticeProblem(payload.subject, payload.problem, payload.steps);
    }
  });

  slidersEl.addEventListener("input", (e) => {
    const input = e.target;
    if (!input || !input.dataset.param) return;
    const key = input.dataset.param;
    const val = Number(input.value);
    state.params[key] = val;
    const digits = Number(input.dataset.digits || 1);
    const unit = input.dataset.unit || "";
    const labelSpan = slidersEl.querySelector(`[data-val-for="${key}"]`);
    if (labelSpan) labelSpan.textContent = `${val.toFixed(digits)} ${unit}`.trim();

    if (state.domain === "2d") {
      if (key === "speed" || key === "angle" || key === "length" || key === "theta0" || key === "v1" || key === "v2") {
        sim2d.initPresetState();
      }
    }
    renderReadouts();
    drawFrame();
  });

  // Canvas pointer interactions (2D drag/fling, 3D drag-to-orbit)
  function canvasCoords(e) {
    const rect = canvas.getBoundingClientRect();
    return {
      x: ((e.clientX - rect.left) / Math.max(rect.width, 1)) * LOGICAL_W,
      y: ((e.clientY - rect.top) / Math.max(rect.height, 1)) * LOGICAL_H,
    };
  }

  let lastPtrTime = performance.now();
  canvas.addEventListener("pointerdown", (e) => {
    canvas.setPointerCapture(e.pointerId);
    lastPtrTime = performance.now();
    const { x, y } = canvasCoords(e);
    if (state.domain === "2d") {
      sim2d.handlePointerDown(x, y);
    } else {
      state.orbitDrag = { lastX: e.clientX, lastY: e.clientY };
    }
  });

  canvas.addEventListener("pointermove", (e) => {
    const now = performance.now();
    const dt = (now - lastPtrTime) / 1000;
    lastPtrTime = now;
    if (state.domain === "2d" && state.dragging) {
      const { x, y } = canvasCoords(e);
      sim2d.handlePointerMove(x, y, dt);
      drawFrame();
    } else if (state.domain === "3d" && state.orbitDrag) {
      const dx = e.clientX - state.orbitDrag.lastX;
      const dy = e.clientY - state.orbitDrag.lastY;
      state.cam3d.yaw += dx * 0.009;
      state.cam3d.pitch = Math.max(-1.25, Math.min(1.25, state.cam3d.pitch + dy * 0.009));
      state.orbitDrag.lastX = e.clientX;
      state.orbitDrag.lastY = e.clientY;
      drawFrame();
    }
  });

  const endPointer = () => {
    if (state.domain === "2d" && state.dragging) sim2d.handlePointerUp();
    state.orbitDrag = null;
  };
  canvas.addEventListener("pointerup", endPointer);
  canvas.addEventListener("pointercancel", endPointer);

  canvas.addEventListener(
    "wheel",
    (e) => {
      if (state.domain !== "3d") return;
      e.preventDefault();
      state.cam3d.distance = Math.max(4.5, Math.min(15, state.cam3d.distance + e.deltaY * 0.006));
      drawFrame();
    },
    { passive: false },
  );

  canvas.addEventListener("keydown", (e) => {
    if (e.code === "Space") {
      e.preventDefault();
      state.running = !state.running;
      renderTabsAndTransport();
    } else if (e.key === "r" || e.key === "R") {
      if (state.domain === "2d") sim2d.initPresetState();
      else state.cam3d = { yaw: 0.65, pitch: 0.42, distance: 8.6 };
      drawFrame();
    } else if (state.domain === "3d") {
      if (e.key === "ArrowLeft") state.cam3d.yaw -= 0.1;
      else if (e.key === "ArrowRight") state.cam3d.yaw += 0.1;
      else if (e.key === "ArrowUp") state.cam3d.pitch = Math.min(1.25, state.cam3d.pitch + 0.08);
      else if (e.key === "ArrowDown") state.cam3d.pitch = Math.max(-1.25, state.cam3d.pitch - 0.08);
      else if (e.key === "+" || e.key === "=") state.cam3d.distance = Math.max(4.5, state.cam3d.distance - 0.5);
      else if (e.key === "-") state.cam3d.distance = Math.min(15, state.cam3d.distance + 0.5);
      else return;
      e.preventDefault();
      drawFrame();
    } else if (state.domain === "2d" && state.phys2d) {
      if (e.key === "ArrowRight") {
        if (state.phys2d.mode === "incline") state.phys2d.vs += 2;
        else if (state.phys2d.mode === "collision") state.phys2d.v1 += 2;
        else if (state.phys2d.mode === "pendulum") state.phys2d.omega += 0.6;
        else if (state.phys2d.mode === "projectile") {
          state.phys2d.hoopX = Math.min(60, state.phys2d.hoopX + 1.5);
          state.customHoop = { x: state.phys2d.hoopX, y: state.phys2d.hoopY };
        }
      } else if (e.key === "ArrowLeft") {
        if (state.phys2d.mode === "incline") state.phys2d.vs -= 2;
        else if (state.phys2d.mode === "collision") state.phys2d.v1 -= 2;
        else if (state.phys2d.mode === "pendulum") state.phys2d.omega -= 0.6;
        else if (state.phys2d.mode === "projectile") {
          state.phys2d.hoopX = Math.max(3, state.phys2d.hoopX - 1.5);
          state.customHoop = { x: state.phys2d.hoopX, y: state.phys2d.hoopY };
        }
      } else return;
      e.preventDefault();
      drawFrame();
    }
  });

  // ResizeObserver & Simulation RAF loop
  let ro = null;
  if (typeof ResizeObserver !== "undefined") {
    ro = new ResizeObserver(() => {
      syncCanvasResolution();
      drawFrame();
    });
    ro.observe(canvas);
  }

  let rafId = 0;
  let lastFrame = performance.now();
  let destroyed = false;

  function loop(now) {
    if (destroyed) return;
    const rawDt = Math.min(0.05, Math.max(0.001, (now - lastFrame) / 1000));
    lastFrame = now;

    if (state.running) {
      if (state.domain === "2d") {
        // Sub-step RK4 twice per frame for stiff accuracy
        const sub = rawDt * 0.5;
        sim2d.step(sub);
        sim2d.step(sub);
      } else {
        state.phase3d += rawDt;
      }
      drawFrame();
    }
    rafId = window.requestAnimationFrame(loop);
  }

  fullRefresh();
  rafId = window.requestAnimationFrame(loop);

  return {
    updateLang(nextLang) {
      const resolved = nextLang || getLang();
      state.lang = resolved === "hi" ? "hi" : "en";
      fullRefresh();
    },
    setPreset(id) {
      if (id === "2d" || id === "3d") {
        state.domain = id;
      } else if (LAB_PRESETS_2D.includes(id)) {
        state.domain = "2d";
        state.preset2d = id;
        state.customHoop = null;
        sim2d.initPresetState();
      } else if (LAB_MODES_3D.includes(id)) {
        state.domain = "3d";
        state.mode3d = id;
      }
      fullRefresh();
    },
    destroy() {
      destroyed = true;
      window.cancelAnimationFrame(rafId);
      if (ro) ro.disconnect();
      container.innerHTML = "";
    },
  };
}
