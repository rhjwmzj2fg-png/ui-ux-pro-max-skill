// Section states: where the camera is, what the watch is doing and how the background lines lie.
// Every state is a flat object of numbers so two states can be blended key by key.
import { clamp01, smoothstep } from './geom.js';

export const SECTIONS = [
  { id: 'hero', label: 'Abysse' },
  { id: 'light', label: 'Игра света' },
  { id: 'layers', label: 'Слой за слоем' },
  { id: 'calibre', label: 'Калибр 6497' },
  { id: 'time', label: 'Время до секунды' },
];

const TAU = Math.PI * 2;
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

// Lines, in viewport fractions. A runs from A0 to A1 (both may sit past an edge); B and C start at
// (x, y) and end on the point at parameter t on A. B lies below/left of A, C above/right,
// in every layout, so blending two layouts never makes them cross.
const LINES = {
  wide: [
    { A0x: 0, A0y: 0.45, A1x: 0.78, A1y: 1, Bx: 0, By: 1, Bt: 0.372, Cx: 1, Cy: 0.42, Ct: 0.603 },
    { A0x: 0, A0y: 0.86, A1x: 0.66, A1y: 1, Bx: 0.1, By: 1, Bt: 0.3, Cx: 1, Cy: 0.7, Ct: 0.82 },
    { A0x: 0, A0y: 0.875, A1x: 1.04, A1y: 0.79, Bx: 0.12, By: 1, Bt: 0.3, Cx: 1, Cy: 0.3, Ct: 0.72 },
    { A0x: 0, A0y: 0.76, A1x: 0.42, A1y: 1, Bx: 0.13, By: 1, Bt: 0.5, Cx: 1, Cy: 0.89, Ct: 0.9 },
    { A0x: 0, A0y: 0.87, A1x: 0.47, A1y: 1, Bx: 0.12, By: 1, Bt: 0.45, Cx: 1, Cy: 0.58, Ct: 0.7 },
  ],
  // portrait: the copy sits at the bottom, so after the hero the lines move up behind the watch
  tall: [
    { A0x: 0, A0y: 0.44, A1x: 1.04, A1y: 0.83, Bx: 0, By: 0.85, Bt: 0.38, Cx: 1, Cy: 0.4, Ct: 0.57 },
    { A0x: 0, A0y: 0.3, A1x: 1.04, A1y: 0.5, Bx: 0, By: 0.52, Bt: 0.2, Cx: 1, Cy: 0.16, Ct: 0.8 },
    { A0x: -0.04, A0y: 0.3, A1x: 1.04, A1y: 0.36, Bx: 0, By: 0.47, Bt: 0.3, Cx: 1, Cy: 0.12, Ct: 0.72 },
    { A0x: 0, A0y: 0.8, A1x: 1.04, A1y: 0.3, Bx: 0, By: 1, Bt: 0.3, Cx: 1, Cy: 0.22, Ct: 0.75 },
    { A0x: 0, A0y: 0.24, A1x: 0.92, A1y: 0.44, Bx: 0, By: 0.46, Bt: 0.4, Cx: 1, Cy: 0.13, Ct: 0.7 },
  ],
};

// ctx: { t: seconds since start, tall: portrait layout, short: landscape phone, motion: false under reduced motion }
const STATES = [
  // 1. Hero: assembled, 3/4, slowly swaying
  (p, c) => {
    const sw = c.motion ? Math.sin((c.t / 16) * TAU) : 0;
    const sw2 = c.motion ? Math.sin((c.t / 11) * TAU + 1.3) : 0;
    // wide screens: the watch (over its sway up to 38 mm above the look point and 37 below, with
    // the bracelet) fills the band under the giant name (main.js, measureGuards)
    const g = c.guards && c.guards[0];
    let fh = 104, oy = c.tall ? -0.02 : -0.01;
    if (!c.tall && g && g.hB - g.hT > 0.2) {
      fh = Math.min(170, Math.max(104, 75 / (g.hB - g.hT)));
      oy = 0.5 - (g.hT + g.hB) / 2 - 0.5 / fh;
    }
    return {
      rx: -13 + 2.2 * sw2, ry: -27 + 13 * sw, rz: 0,
      lx: 0, ly: -1.5, lz: -11,
      fh, fw: 76, fov: 26, el: 12, az: 0, ox: 0, oy,
      e3: 0, e4: 0, away: 0, glintPos: -30, glintI: 0, envRot: 0,
      shadow: 0.62, glow: 1, drift: sw, lxp: 0, labels: 0, fr: c.tall ? 27 : c.short ? 30 : 0, fy: 38, fyb: 37,
    };
  },
  // 2. Light: macro on the dial, a highlight slides over the crystal and bezel with the scroll
  // (portrait: turned a little, so the bracelet under the head runs off to the right of the title)
  (p, c) => ({
    rx: -5, ry: -15 + 7 * p, rz: c.tall ? 14 : 0,
    lx: c.tall ? 0 : 2.5, ly: c.tall ? 1 : 2.5, lz: 1.5,
    fh: c.tall ? 46 : 50, fw: 44, fov: 22, el: 3, az: 0, ox: c.tall ? 0 : 0.19, oy: c.tall ? 0 : -0.04,
    e3: 0, e4: 0, away: 0, glintPos: -27 + 54 * p, glintI: 1, envRot: 0.55 * p,
    shadow: 0, glow: 0.55, drift: 0, lxp: 0, labels: 0, fr: c.tall ? 21 : 22, fy: 22, fyb: c.tall ? 38 : 22,
  }),
  // 3. Layers: the watch stands up, parts move apart along its axis, bracelet halves to the sides
  (p, c) => {
    const e = ease(clamp01((p - 0.05) / 0.85));
    // portrait fit, mm above/below the case centre: the crystal rises first, the case back sinks
    // last, and until the bracelet halves leave (watch.js) the lower one hangs under the case
    const up = ease(clamp01(e / 0.6)), down = ease(clamp01((e - 0.4) / 0.6)), gone = ease(clamp01(e / 0.45));
    return c.tall ? {
      rx: -62, ry: -24, rz: 0, lx: 0, ly: 0, lz: 0,
      fh: 112 + 18 * e, fw: 70, fov: 26, el: 4, az: 0, ox: 0, oy: -0.022 * e,
      e3: e, e4: 0, away: 0, glintPos: -30, glintI: 0, envRot: 0.55,
      shadow: 0, glow: 0.7, drift: 0, lxp: e, labels: 0, fr: 24,
      fy: 13 + 28 * up, fyb: Math.max(16 + 24 * down, 48 * (1 - gone)),
    } : {
      rx: -4, ry: -76, rz: 0, lx: 0, ly: 0, lz: 0,
      fh: 80 + 8 * e, fw: 0, fov: 26, el: 6, az: 0, ox: 0.15, oy: 0,
      e3: e, e4: 0, away: 0, glintPos: -30, glintI: 0, envRot: 0.55,
      shadow: 0.5 * (1 - smoothstep(0, 0.35, e)), glow: 0.7, drift: 0, lxp: e, labels: 0, fr: 26 + 13 * e, fy: 0,
    };
  },
  // 4. Calibre: the movement alone, coming apart level by level
  (p, c) => {
    const e = clamp01((p - 0.04) / 0.88);
    const v = ease(e);
    const top = ease(clamp01(e / 0.58)); // the balance bridge, first off (see calibre.js setExplode)
    return {
      rx: 52 + 38 * v, ry: 160, rz: 0, lx: 0, ly: 0, lz: -15.9 - 27.5 * top,
      fh: (c.tall ? 58 : 52) + 30 * top, fw: 52, fov: 26, el: 14 + 12 * v, az: 0, ox: c.tall ? 0.1 : 0.02, oy: c.tall ? 0 : 0.05,
      e3: 1, e4: e, away: 1, glintPos: -30, glintI: 0, envRot: 0.9,
      shadow: 0, glow: 0.5, drift: 0, lxp: e, labels: 1, fr: c.tall ? 20 : 19 + 3 * e, fy: 22 + 20 * top,
    };
  },
  // 5. Time: reassembled, showing the visitor's time
  (p, c) => ({
    rx: -9, ry: -17, rz: 0, lx: 0, ly: -1.5, lz: -11,
    fh: c.tall ? 150 : 106, fw: 76, fov: 26, el: 5, az: 0, ox: c.tall ? 0 : 0.2, oy: 0,
    e3: 0, e4: 0, away: 0, glintPos: -30, glintI: 0, envRot: 0.2,
    shadow: 0.62, glow: 1, drift: 0, lxp: 0, labels: 0, fr: c.tall ? 23 : 25, fy: 31,
  }),
];

const NO_GUARD = { gX0: 0, gX1: 0, gY: 0, bT: 0, bB: 1, cT: 1 };

// ctx.guards[i]: the copy block of section i in viewport fractions. Wide layout: line A keeps below
// it and the camera keeps the object to its right. Portrait: the object is fitted into the free
// band bT..bB (fy, fr: its half-height and half-width in mm, oy a fine offset from the centre).
export function sectionState(i, p, ctx) {
  const s = STATES[i](clamp01(p), ctx);
  if (s.fyb === undefined) s.fyb = s.fy; // extent below the look point (portrait fit), mm
  Object.assign(s, LINES[ctx.tall ? 'tall' : 'wide'][i]);
  const g = (ctx.guards && ctx.guards[i]) || NO_GUARD;
  s.gX0 = ctx.tall ? 0 : g.gX0; s.gX1 = ctx.tall ? 0 : g.gX1; s.gY = ctx.tall ? 0 : g.gY;
  s.bT = g.bT; s.bB = g.bB; s.cT = g.cT === undefined ? 1 : g.cT;
  return s;
}

export function blendState(a, b, k, out = {}) {
  for (const key in b) out[key] = a[key] + (b[key] - a[key]) * k;
  return out;
}

// search index: [title, where, keywords, section, progress inside the section]
export const SEARCH = [
  ['Abysse', 'Главный экран', 'дайвер модель часы 44 мм', 0, 0],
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
  ['Секундомер', 'Время до секунды', 'секундомер старт сброс', 4, 0],
  ['Текущее время', 'Время до секунды', 'время часы минуты', 4, 0],
];
