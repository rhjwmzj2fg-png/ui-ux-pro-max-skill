// Section states: where the camera is, what the watch is doing and how the background lines lie.
// Every state is a flat object of numbers so two states can be blended key by key.
import { TAU, DEG, clamp01, smoothstep, sstep, smoother, easeInOut as ease } from './util.js';

// pin: the section has a stretch where its content scrubs (hold); the others are a single stop
export const SECTIONS = [
  { id: 'hero', label: 'Submarine' },
  { id: 'light', label: 'Игра света', pin: true },
  { id: 'layers', label: 'Слой за слоем', pin: true },
  { id: 'calibre', label: 'Калибр 6497', pin: true },
  { id: 'dive', label: 'Погружение', pin: true, waveIn: true, waveOut: true }, // waves uncover and cover its copy
  { id: 'time', label: 'Время до секунды', waveIn: true },
];
export const DIVE = 4, TIME = 5, MAX_DEPTH = 300;

// how long a snap through the transition into section i + 1 takes, s (the watch turns over twice
// on the way to the calibre and back, so those get more time)
export const TRANSITION_TIME = [1.4, 1.6, 2.2, 2.6, 2.1];

// Where a flat face of the watch mirrors the camera: azimuth and elevation in degrees. The light rig has a dark hole
// there (studio.js), so the dial rests black and the panels light everything round it.
function mirror(rx, ry, el, back = false) {
  const a = rx * DEG, b = ry * DEG, e = el * DEG, k = back ? -1 : 1;
  const n = [Math.cos(a) * Math.sin(b) * k, -Math.sin(a) * k, Math.cos(a) * Math.cos(b) * k], v = [0, Math.sin(e), Math.cos(e)];
  const d = 2 * (n[0] * v[0] + n[1] * v[1] + n[2] * v[2]), r = n.map((x, i) => d * x - v[i]);
  return [Math.atan2(r[0], r[2]) / DEG, Math.asin(Math.max(-1, Math.min(1, r[1]))) / DEG];
}
const AIM_HERO = mirror(-13, -27, 12), AIM_LIGHT = mirror(-5, -11.5, 3), AIM_DIVE = mirror(-6, -17, 4), AIM_TIME = mirror(-9, -17, 5);

// Lines, in viewport fractions. A runs from A0 to A1 (both may sit past an edge); B and C start at
// (x, y) and end on the point at parameter t on A. B lies below/left of A, C above/right,
// in every layout, so blending two layouts never makes them cross.
const LINES = {
  wide: [
    { A0x: 0, A0y: 0.45, A1x: 0.78, A1y: 1, Bx: 0, By: 1, Bt: 0.372, Cx: 1, Cy: 0.42, Ct: 0.603 },
    { A0x: 0, A0y: 0.86, A1x: 0.66, A1y: 1, Bx: 0.1, By: 1, Bt: 0.3, Cx: 1, Cy: 0.7, Ct: 0.82 },
    { A0x: 0, A0y: 0.875, A1x: 1.04, A1y: 0.79, Bx: 0.12, By: 1, Bt: 0.3, Cx: 1, Cy: 0.3, Ct: 0.72 },
    { A0x: 0, A0y: 0.76, A1x: 0.42, A1y: 1, Bx: 0.13, By: 1, Bt: 0.5, Cx: 1, Cy: 0.89, Ct: 0.9 },
    { A0x: 0, A0y: 0.8, A1x: 0.8, A1y: 1, Bx: 0.12, By: 1, Bt: 0.36, Cx: 1, Cy: 0.74, Ct: 0.8 }, // under the water
    { A0x: 0, A0y: 0.87, A1x: 0.47, A1y: 1, Bx: 0.12, By: 1, Bt: 0.45, Cx: 1, Cy: 0.58, Ct: 0.7 },
  ],
  // portrait: the copy sits at the bottom, so after the hero the lines move up behind the watch.
  // lines.js keeps them inside the band between the header (or the hero's name) and the copy
  tall: [
    { A0x: 0, A0y: 0.44, A1x: 1.04, A1y: 0.83, Bx: 0, By: 0.85, Bt: 0.38, Cx: 1, Cy: 0.4, Ct: 0.57 },
    { A0x: 0, A0y: 0.3, A1x: 1.04, A1y: 0.5, Bx: 0, By: 0.52, Bt: 0.2, Cx: 1, Cy: 0.16, Ct: 0.8 },
    { A0x: -0.04, A0y: 0.3, A1x: 1.04, A1y: 0.36, Bx: 0, By: 0.47, Bt: 0.3, Cx: 1, Cy: 0.12, Ct: 0.72 },
    { A0x: 0, A0y: 0.1, A1x: 1.04, A1y: 0.28, Bx: 0, By: 0.2, Bt: 0.33, Cx: 1, Cy: 0.12, Ct: 0.78 }, // over the label column
    { A0x: 0, A0y: 0.2, A1x: 1, A1y: 0.4, Bx: 0, By: 0.38, Bt: 0.36, Cx: 1, Cy: 0.13, Ct: 0.74 },
    { A0x: 0, A0y: 0.24, A1x: 0.92, A1y: 0.44, Bx: 0, By: 0.46, Bt: 0.4, Cx: 1, Cy: 0.13, Ct: 0.7 },
  ],
  // phones held sideways: the time block fills the left column top to bottom, so A rises from under
  // the bottom edge right of it and the lines gather behind the watch
  short: [{ Cy: 0.37, Ct: 0.22 }, null, null, null, null, // hero: C, flatter, between the name and the specs
    { A0x: 0, A0y: 1.1, A1x: 1.04, A1y: 0.62, Bx: 0.62, By: 1, Bt: 0.7, Cx: 1, Cy: 0.3, Ct: 0.88 },
  ],
};

// What every state has; a section lists only what differs. aimX, aimY: where the light rig points; kKey, kBank, kWash,
// kTable: dimmers of its big lamps; day: strength of all lamps; deep: studio light 0 .. under water 1; sea: how far the paper waves have risen (dive.js);
// lume: glow of the markers; water: moving light patterns; life: motes and bubbles; depth: metres; lroom, rroom: room kept
// for the calibre labels and the depth scale; turn: how far the hand may turn the watch, degrees; gr: radius of the pad
// that takes the drag, mm; pivot: depth of the middle of the bracelet's loop, the axis of that turn (0: the look point).
const BASE = {
  rx: 0, ry: 0, rz: 0, lx: 0, ly: 0, lz: 0, fh: 104, fw: 0, fov: 26, el: 0, az: 0, ox: 0, oy: 0,
  e3: 0, e4: 0, away: 0, glintPos: -60, glintI: 0, aimX: AIM_HERO[0], aimY: AIM_HERO[1], kKey: 0.6, kBank: 0.6, kWash: 0.5, kTable: 1,
  day: 1, deep: 0, sea: 0, lume: 0, water: 0, life: 0, depth: 0,
  shadow: 0, glow: 0.6, drift: 0, lxp: 0, labels: 0, lroom: 0, rroom: 0, fr: 0, fy: 0,
  turn: 999, gr: 30, pivot: 0, soft: 0,
};

// ctx: { t: seconds since start, tall: portrait layout, short: landscape phone, motion: false under reduced motion }
const STATES = [
  // 1. Hero: assembled, 3/4, slowly swaying
  (p, c) => {
    const sw = c.motion ? Math.sin((c.t / 16) * TAU) : 0;
    const sw2 = c.motion ? Math.sin((c.t / 11) * TAU + 1.3) : 0;
    // wide screens: the watch fills the band under the giant name (main.js, measureGuards). The
    // watch reaches 29 mm above the look point and 26 below; the rest is air and the shadow on the floor.
    // Portrait: as wide as the screen allows; the far side of the loop swings out to the right, so the watch gives way
    const g = c.guards && c.guards[0];
    let fh = 104, oy = c.tall ? -0.02 : -0.01;
    if (!c.tall && g && g.hB - g.hT > 0.2) {
      fh = Math.min(170, Math.max(100, 72 / (g.hB - g.hT)));
      oy = 0.5 - (g.hT + g.hB) / 2 - 0.5 / fh;
    }
    return {
      rx: -13 + 2.2 * sw2, ry: -27 + 11 * sw, ly: -1.5, lz: -11, fh, fw: c.tall ? 61.5 : 76, el: 12, oy, ox: c.tall ? -0.008 - 0.038 * (1 - sw) : 0,
      shadow: c.tall ? 0 : 1, glow: 1, drift: sw, fr: c.tall ? 25.6 : c.short ? 30 : 0, fy: c.tall ? 31.5 : 38, fyb: c.tall ? 34 : 37, pivot: -24, gr: 33,
    };
  },
  // 2. Light: macro on the dial; the lamps wander round it with the scroll and a narrow strip passes across the glass
  // (portrait: turned a little, so the bracelet under the head runs off to the right of the title)
  (p, c) => ({
    rx: -5, ry: -15 + 7 * p, rz: c.tall ? 14 : 0,
    lx: c.tall ? 0 : 2.5, ly: c.tall ? 1 : 2.5, lz: 1.5,
    fh: c.tall ? 46 : 50, fw: 44, fov: 22, el: 3, ox: c.tall ? 0 : 0.19, oy: c.tall ? 0 : -0.04,
    aimX: AIM_LIGHT[0] - 13 + 26 * p, aimY: AIM_LIGHT[1] + 3 - 6 * p, glintPos: -46 + 92 * p, glintI: Math.sin(Math.PI * clamp01((p - 0.06) / 0.88)),
    glow: 0.55, fr: c.tall ? 21 : 22, fy: 22, fyb: c.tall ? 38 : 22, turn: 24, gr: 24,
  }),
  // 3. Layers: the watch stands up, parts move apart along its axis, bracelet halves to the sides
  (p, c) => {
    const e = smoother(clamp01((p - 0.04) / 0.9));
    // portrait fit, mm above/below the case centre: the crystal rises first, the case back sinks last. The lower half of
    // the bracelet hangs 59 mm under the case at the start, the case back 40 mm at the end; the frame glides from one to the other
    const up = smoother(clamp01(e / 0.6));
    // wide: while the bracelet is on (watch.js fades its links over e 0.04..0.34) the camera looks
    // at the middle of its round loop, 24.8 mm behind the head, so the whole circle (32 mm either
    // side of that point) stays in the frame; it glides back onto the head as the layers part
    const br = 1 - smoothstep(0.04, 0.34, e);
    return c.tall ? {
      rx: -62, ry: -24, fh: 112 + 18 * e, fw: 70, el: 4, oy: -0.022 * e,
      aimX: -40, aimY: 28, kKey: 0.9, kBank: 0.8, kWash: 0.5, kTable: 0.6,
      e3: e, glow: 0.7, lxp: e, gr: 34, fr: 24, fy: 13 + 28 * up, fyb: 59 - 19 * e,
    } : {
      rx: -4, ry: -76, lz: -24.8 * br, fh: 80 + 8 * e, el: 6, ox: 0.15,
      aimX: 22, aimY: -9, kKey: 1, kBank: 0.7, kWash: 0.2, kTable: 0.4,
      e3: e, shadow: 0.8 * (1 - smoothstep(0, 0.35, e)), glow: 0.7, lxp: e, gr: 36, fr: 26 + 13 * e + 6 * br,
    };
  },
  // 4. Calibre: the movement alone, bridges up, coming apart level by level
  (p, c) => {
    const e = clamp01((p - 0.04) / 0.88);
    const v = smoother(e);
    const top = smoother(clamp01(e / 0.62)); // the balance bridge, first off (see calibre.js setExplode)
    const rx = 52 + 38 * v, el = 14 + 12 * v, m = mirror(56 + 24 * v, -200, 14 + 8 * v, true); // the light follows most of the way
    return {
      rx, ry: -200, lz: -15.9 - 29 * top, // -200 = 160, the short way from the layers
      fh: (c.tall ? 46 : 45) + (c.tall ? 44 : 39) * top, fw: 52, el, ox: c.tall ? 0.1 : 0.02, oy: c.tall ? 0 : 0.05,
      aimX: m[0], aimY: m[1], kKey: 1, kBank: 1, kWash: 1,
      e3: 1, e4: e, away: 1, glow: 0.5, lxp: e, labels: 1, lroom: smoother(clamp01(e / 0.4)), gr: 23 + 16 * top, fr: c.tall ? 20 : 19.5 + 2.5 * e, fy: 20 + 23 * top,
    };
  },
  // 5. Dive: the whole watch sinks from the surface to its rated depth, daylight goes, the lume stays
  (p, c) => {
    const d = clamp01((p - 0.04) / 0.9), q = sstep(d);
    const sw = c.motion ? Math.sin((c.t / 9) * TAU) : 0, sw2 = c.motion ? Math.sin((c.t / 6.5) * TAU + 0.8) : 0;
    return {
      rx: -8 + 1.6 * sw2 + 3 * q, ry: -24 + 12 * q + 3 * sw, rz: 1.8 * sw, lx: 0, ly: -1, lz: -4,
      fh: (c.tall ? 92 : 88) - 22 * q, fw: 60 - 6 * q, fov: 24, el: 5 - 2 * q, ox: c.tall ? 0 : 0.13, oy: c.tall ? 0 : 0.006 * sw2,
      aimX: AIM_DIVE[0], aimY: AIM_DIVE[1],
      day: 1 - 0.66 * smoothstep(0.3, 1, d), deep: smoothstep(-0.25, 0.6, d), sea: 1 + d, lume: smoothstep(0.18, 0.72, d), water: 0.95 * (1 - smoothstep(0.1, 0.75, d)) + 0.1, life: 1, depth: MAX_DEPTH * d,
      glow: 0, rroom: 1, pivot: -24, gr: 34, fr: c.tall ? 25 : 27, fy: 36 - 8 * q, fyb: 36 - 8 * q,
    };
  },
  // 6. Time: back in daylight, showing the visitor's time
  (p, c) => ({
    rx: -9, ry: -17, ly: -1.5, lz: -11, fh: c.tall ? 124 : 106, fw: c.tall ? 63 : 76, el: 5, ox: c.tall ? 0 : 0.2,
    aimX: AIM_TIME[0], aimY: AIM_TIME[1], sea: 3,
    shadow: c.tall ? 0 : 1, glow: 1, pivot: -24, gr: 33, fr: c.tall ? 23 : 25, fy: c.tall ? 32.8 : 31, fyb: 31,
  }),
];

const NO_GUARD = { gX0: 0, gX1: 0, gY: 0, bT: 0, bB: 1, cT: 1, lh: 0, lo: 0, hi: 1 };

// ctx.guards[i]: the copy block of section i in viewport fractions. Wide layout: line A keeps below
// it and the camera keeps the object to its right. Portrait: the object is fitted into the free
// band bT..bB (fy, fr: its half-height and half-width in mm, oy a fine offset from the centre).
export function sectionState(i, p, ctx) {
  p = clamp01(p);
  const s = Object.assign({}, BASE, STATES[i](p, ctx));
  if (s.fyb === undefined) s.fyb = s.fy; // extent below the look point (portrait fit), mm
  Object.assign(s, LINES[ctx.tall ? 'tall' : 'wide'][i], (!ctx.tall && ctx.short && LINES.short[i]) || null);
  if (SECTIONS[i].pin && ctx.motion) {
    // paper layers drift at their own depth while a section scrubs: the upper sheet (A, C) rises
    // faster than the lower one (B), and the junctions glide along A in opposite directions
    const k = p - 0.5;
    s.A0y -= 0.035 * k; s.A1y -= 0.035 * k;
    s.Cy -= 0.022 * k; s.Ct -= 0.016 * k;
    s.By -= 0.008 * k; s.Bt += 0.014 * k;
  }
  const g = (ctx.guards && ctx.guards[i]) || NO_GUARD;
  s.gX0 = ctx.tall ? 0 : g.gX0; s.gX1 = ctx.tall ? 0 : g.gX1; s.gY = ctx.tall ? 0 : g.gY; s.wX = s.gX1;
  s.bT = g.bT; s.bB = g.bB; s.cT = g.cT === undefined ? 1 : g.cT;
  // portrait: the band the lines keep to (lines.js): under the header (lh), under the hero's name
  // (lo) and over the copy or the specs at the bottom (hi)
  s.lh = ctx.tall ? g.lh || 0 : 0; s.lo = ctx.tall ? g.lo || 0 : 0; s.hi = ctx.tall && g.hi !== undefined ? g.hi : 1;
  // wide hero: C passes over the specs (sT: their top, sL: their left edge)
  s.sT = !ctx.tall && g.sT ? g.sT : 1; s.sL = g.sL || 1; s.sR = g.sR || 1;
  s.nB = !ctx.tall && g.nB ? g.nB : 0; s.nR = g.nR || 1; // and under the giant name (nB: its baseline)
  return s;
}

// Transition from section i (state a, at its end) to i + 1 (state b, at its start), u 0..1 along
// the scroll. Each key moves over its own part of the transition, so the watch does one thing at
// a time; keys not listed move over all of it.
const CHOREO = [
  { shadow: [0, 0.45] }, // hero -> light: a dolly onto the dial; the floor shadow goes first
  { lz: [0, 0.8], glintI: [0, 0.3] }, // light -> layers: the watch turns side-on
  // layers -> calibre: the case parts leave, the watch turns its back to the camera and tips it up
  // (lroom: the room the frame keeps for the label column, ready before the labels come in)
  { away: [0, 0.55], e4: [0.6, 1], ry: [0.1, 0.92], rx: [0.28, 1], el: [0.28, 1], lz: [0.2, 0.9], fh: [0.15, 1], labels: [0.3, 1], lroom: [0.05, 0.4] },
  // calibre -> dive: the labels go, the levels close up, the movement stands up showing its bridges, the case comes
  // back round it and the whole watch turns to its dial while the water rises behind it. The frame gives the label
  // column's room back only once the labels have all but gone
  {
    labels: [0, 0.18], lroom: [0.12, 0.5], rroom: [0.5, 1], e4: [0, 0.47], rx: [0.1, 0.56], el: [0.1, 0.6], lz: [0.05, 0.6], away: [0.24, 0.72], ry: [0.34, 1], e3: [0.5, 0.96], fh: [0.1, 0.9],
    sea: [0.02, 0.86], deep: [0.45, 1], water: [0.4, 0.9], life: [0.4, 0.8], glow: [0, 0.3],
  },
  // dive -> time: a fresh sheet of paper comes up over the water, daylight returns, the lume dies away last
  { sea: [0.02, 0.84], deep: [0.18, 0.8], day: [0.18, 0.8], lume: [0.3, 1], water: [0, 0.6], life: [0, 0.4], rroom: [0, 0.4], shadow: [0.7, 1], glow: [0.6, 1] },
];
// the turn keys ease more gently (smoothstep), the rest settle softer still (smootherstep). The two explodes run
// evenly: every part has an ease of its own (setExplode), and one ease on top of another makes it dart
const TURN = { rx: 1, ry: 1, rz: 1, sea: 1 }, EVEN = { e3: 1, e4: 1 };
// background lines: the lower sheet (B) trails the upper one (A, C), so the layers slide past each other.
// Portrait: the copy comes in across the bottom of the screen, so the lines are up and out of its way
// before it does (u 0.5)
const LINE_WIN = {
  A0x: [0, 0.86], A0y: [0, 0.86], A1x: [0, 0.86], A1y: [0, 0.86],
  Cx: [0.04, 0.92], Cy: [0.04, 0.92], Ct: [0.04, 0.92],
  Bx: [0.14, 1], By: [0.14, 1], Bt: [0.14, 1],
};
const LINE_WIN_TALL = {
  A0x: [0, 0.54], A0y: [0, 0.54], A1x: [0, 0.54], A1y: [0, 0.54],
  Cx: [0.03, 0.58], Cy: [0.03, 0.58], Ct: [0.03, 0.58],
  Bx: [0.08, 0.62], By: [0.08, 0.62], Bt: [0.08, 0.62],
};

export function transitionState(i, a, b, u, motion, out = {}, tall = false) {
  if (!motion) { // reduced motion: a cut half way (main.js fades the picture through it)
    const src = u < 0.5 ? a : b;
    for (const key in b) out[key] = src[key];
    return out;
  }
  const ch = CHOREO[i] || {}, lw = tall ? LINE_WIN_TALL : LINE_WIN;
  const w0 = smoother(u);
  for (const key in b) {
    const win = ch[key] || lw[key];
    let w = w0;
    if (win) { const t = clamp01((u - win[0]) / (win[1] - win[0])); w = EVEN[key] ? t : TURN[key] ? sstep(t) : smoother(t); }
    else if (TURN[key]) w = sstep(u);
    out[key] = a[key] + (b[key] - a[key]) * w;
  }
  // the 3D keeps clear of both copy blocks: its band narrows to what both allow before the new copy
  // comes in, and widens again only after the old one has gone
  for (const key of ['bT', 'bB', 'cT', 'wX']) {
    const m = key === 'bT' || key === 'wX' ? Math.max(a[key], b[key]) : Math.min(a[key], b[key]);
    out[key] = u < 0.5 ? a[key] + (m - a[key]) * sstep(clamp01(u / 0.4)) : m + (b[key] - m) * sstep(clamp01((u - 0.6) / 0.4));
  }
  // portrait hero -> light: the copy moves from the top of the screen to the bottom, so the watch simply rises past the
  // fading name instead of shrinking into what both leave free
  if (tall && i === 0) { out.bT = a.bT + (b.bT - a.bT) * sstep(clamp01((u - 0.16) / 0.42)); out.bB = a.bB + (b.bB - a.bB) * sstep(clamp01((u - 0.08) / 0.42)); }
  // the lines keep clear of a copy block while it is on screen: the old one lets go as its last
  // lines leave (u 0.12..0.4), the new one takes hold just before its first line comes in (u 0.5),
  // so the lines are never squeezed between both
  // on the way into the dive the parts close up along their axis, side-on to the camera: the frame makes room for that
  if (i === 3) { const k = smoothstep(0.45, 0.62, u) * (1 - smoothstep(0.78, 0.98, u)); out.fr += (tall ? 11 : 16) * k; out.lz += 9 * k; }
  out.soft = smoothstep(0, 0.3, u) * (1 - smoothstep(0.7, 1, u)); // the limits of the frame give more while everything moves (main.js)
  const pa = 1 - sstep(clamp01((u - 0.12) / 0.28)), pb = sstep(clamp01((u - 0.36) / 0.14));
  out.lo = Math.max(a.lo * pa, b.lo * pb);
  out.hi = 1 - Math.max((1 - a.hi) * pa, (1 - b.hi) * pb);
  // wide: A is held under the old copy block until its last lines have gone (u 0.26..0.4), then
  // under the new one before its first line comes in (u 0.4..0.52); gw weighs the hold
  const g = u < 0.4 ? a : b;
  out.gX0 = g.gX0; out.gX1 = g.gX1; out.gY = g.gY;
  out.gw = u < 0.4 ? 1 - sstep(clamp01((u - 0.26) / 0.14)) : sstep(clamp01((u - 0.4) / 0.12));
  out.sT = g.sT; out.sL = g.sL; out.sR = g.sR; out.nB = g.nB; out.nR = g.nR; out.sw = out.gw;
  return out;
}

// search index: [title, where, keywords, section, progress inside the section]
export const SEARCH = [
  ['Submarine', 'Главный экран', 'дайвер модель часы 44 мм сабмарин', 0, 0],
  ['Водозащита 300 м', 'Характеристики', 'вода погружение 1000 ft', 0, 0],
  ['Игра света', 'Отделка', 'блик свет отражение', 1, 0],
  ['Сапфировое стекло', 'Игра света', 'сапфир стекло антиблик', 1, 0.45],
  ['Керамический безель', 'Игра света', 'безель керамика шкала 0-60', 1, 0.8],
  ['Сталь 316L', 'Игра света', 'полировка сатин корпус', 1, 0.2],
  ['Слой за слоем', 'Разборка часов', 'разборка exploded слои', 2, 0],
  ['Циферблат и стрелки', 'Слой за слоем', 'циферблат стрелки метки люминесцент', 2, 0.55],
  ['Задняя крышка', 'Слой за слоем', 'крышка окно сапфир', 2, 1],
  ['Браслет', 'Слой за слоем', 'браслет звенья застёжка трёхзвенный', 2, 0.8],
  ['Калибр 6497', 'Механизм', 'калибр механизм ручной завод', 3, 0],
  ['Баланс', 'Калибр 6497 · мост баланса', 'баланс волосок спираль 2,5 гц', 3, 0.56],
  ['Анкер', 'Калибр 6497 · спуск', 'анкер вилка спуск', 3, 0.64],
  ['Мосты', 'Калибр 6497 · женевские полосы', 'мост женевские полосы синие винты', 3, 0.71],
  ['Колёса', 'Калибр 6497 · передача', 'колесо латунь передача анкерное', 3, 0.78],
  ['Барабан', 'Калибр 6497 · заводная пружина', 'барабан пружина запас хода', 3, 0.86],
  ['Платина', 'Калибр 6497 · перляж', 'платина перляж основа', 3, 1],
  ['Погружение до 300 м', 'Водозащита', 'глубина вода давление бар дайвинг погружение', DIVE, 1],
  ['Люминофор', 'Погружение', 'люминофор свечение метки в темноте люм', DIVE, 0.8],
  ['Секундомер', 'Время до секунды', 'секундомер старт сброс', TIME, 0],
  ['Текущее время', 'Время до секунды', 'время часы минуты', TIME, 0],
  ['Чертёж с размерами', 'Время до секунды', 'чертеж размеры диаметр высота ширина браслета мм', TIME, 0],
  ['Цвет циферблата', 'Игра света', 'цвет черный шалфейный зеленый синий выбрать', 1, 0],
];
