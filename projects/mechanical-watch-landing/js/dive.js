// The dive: sheets of paper cut into waves rise behind the watch, each darker than the last, until only the lume is
// left; then a fresh light sheet comes up over the water. Drawn on one canvas under the copy (#sea).
import { clamp, clamp01, mix, smoothstep, sstep } from './util.js';

// s: where the page is: 0 dry, 1 at the surface, 2 at full depth, 3 back in daylight (config.js, key "sea").
// from: the sheet's edge leaves the bottom; rest: how much of the screen it covers at s = 1; gone: it has passed the top
const SHEETS = [
  { c: '#CBD5CA', from: 0.05, rest: 0.945, gone: 1.10 },
  { c: '#A9BAAB', from: 0.10, rest: 0.905, gone: 1.13 },
  { c: '#7F9A88', from: 0.15, rest: 0.86, gone: 1.16 },
  { c: '#45695B', from: 0.21, rest: 0.80, gone: 1.20 }, // from here on the page is dark: text over it turns light
  { c: '#2F5145', from: 0.66, rest: 0.40, gone: 1.36 },
  { c: '#1F3C34', from: 1.02, gone: 1.54 },
  { c: '#142B26', from: 1.20, gone: 1.72 },
  { c: '#0C1D1A', from: 1.38, gone: 1.88 },
  { c: '#071311', from: 1.56, gone: 2.0 },
  { c: '#E9EDE6', from: 2.16, gone: 2.84 }, // the fresh sheet
];
export const DARK = 3, FRESH = SHEETS.length - 1;

// the cut of a sheet at x (css px), t seconds: three slow swells. finish.js repeats it for sheet DARK, to draw the
// water line on the watch itself
export const swell = (k, x, t, A) => A * (0.55 * Math.sin(x * 0.0083 + k * 2.1 + t * 0.55) + 0.30 * Math.sin(x * 0.0161 - k * 3.57 - t * 0.8) + 0.35 * Math.sin(x * 0.0037 + k * 1.26 + t * 0.3));
export const SWELL_GLSL = `float swell(float x, float t, float A) { return A * (.55 * sin(x * .0083 + ${(DARK * 2.1).toFixed(2)} + t * .55) + .30 * sin(x * .0161 - ${(DARK * 3.57).toFixed(2)} - t * .8) + .35 * sin(x * .0037 + ${(DARK * 1.26).toFixed(2)} + t * .3)); }`;

// share of the screen sheet k covers
function cover(k, s) {
  const o = SHEETS[k];
  if (s <= o.from) return -0.06;
  if (s >= o.gone) return 1.08;
  if (o.rest === undefined) return mix(-0.06, 1.08, sstep((s - o.from) / (o.gone - o.from)));
  return s < 1 ? mix(-0.06, o.rest, sstep((s - o.from) / (1 - o.from))) : mix(o.rest, 1.08, Math.pow((s - 1) / (o.gone - 1), 1.6));
}

export function createSea(canvas) {
  const g = canvas.getContext('2d');
  let W = 1, H = 1, dpr = 1, A = 12, shown = false, last = '';
  const out = { dark: Infinity, fresh: Infinity, A: 12, open: false };

  function resize(w, h) {
    W = w; H = h; dpr = Math.min(window.devicePixelRatio || 1, 2); last = '';
    A = out.A = clamp(H * 0.02, 9, 20);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function edge(k, y, t) {
    const step = Math.max(10, W / 90);
    g.beginPath(); g.moveTo(-60, y + swell(k, -60, t, A));
    for (let x = -60 + step; x < W + 60 + step; x += step) g.lineTo(x, y + swell(k, x, t, A));
  }

  // rays of daylight from the surface, gone by 100 m
  function rays(k, t) {
    if (k < 0.01) return;
    g.save(); g.globalCompositeOperation = 'lighter';
    const R = [[0.30, 0.10, 0.16, 0.9, 0.0], [0.47, 0.17, 0.10, 1.0, 1.7], [0.62, 0.08, 0.22, 0.7, 3.1], [0.80, 0.14, 0.13, 0.9, 4.4], [0.12, 0.09, 0.12, 0.6, 5.2]];
    for (const [x, w, lean, p, f] of R) {
      const a = k * p * (0.055 + 0.03 * Math.sin(t * 0.5 + f)), x0 = (x + 0.012 * Math.sin(t * 0.23 + f)) * W, ww = w * Math.max(W, 700), L = H * 1.05, dx = lean * L;
      // across the beam: soft shoulders; along it: it dies away with depth
      const n = Math.hypot(dx, L), nx = L / n, ny = -dx / n;
      const gr = g.createLinearGradient(x0 - nx * ww * 0.5, -ny * ww * 0.5, x0 + nx * ww * 0.5, ny * ww * 0.5);
      gr.addColorStop(0, 'rgba(190,225,205,0)'); gr.addColorStop(0.35, `rgba(190,225,205,${(a * 0.7).toFixed(3)})`); gr.addColorStop(0.5, `rgba(205,235,218,${a.toFixed(3)})`); gr.addColorStop(0.66, `rgba(190,225,205,${(a * 0.6).toFixed(3)})`); gr.addColorStop(1, 'rgba(190,225,205,0)');
      g.fillStyle = gr; g.beginPath(); g.moveTo(x0 - ww * 0.32, -30); g.lineTo(x0 + ww * 0.32, -30); g.lineTo(x0 + ww * 0.75 + dx, L); g.lineTo(x0 - ww * 0.55 + dx, L); g.closePath(); g.fill();
    }
    g.restore();
  }

  // s: position; t: seconds; d: 0..1 depth; lift: parallax, css px
  function update(s, t, d, lift = 0) {
    const on = s > 0.03 && s < 2.995;
    if (on !== shown) { shown = on; canvas.style.visibility = on ? 'visible' : 'hidden'; if (!on) { g.clearRect(0, 0, W, H); last = ''; } }
    out.open = on;
    if (!on) { out.dark = s >= 2.9 ? -99 : H + 99; out.fresh = s >= 2.9 ? -99 : H + 99; return out; }
    const yOf = (k) => H * (1 - cover(k, s)) + lift * (0.4 + k * 0.12);
    out.dark = yOf(DARK); out.fresh = yOf(FRESH);
    canvas.style.opacity = (1 - smoothstep(2.86, 2.99, s)).toFixed(3);
    const id = `${s.toFixed(4)}|${t.toFixed(3)}|${lift.toFixed(1)}`;
    if (id === last) return out;
    last = id;
    let first = 0;
    for (let k = 0; k < SHEETS.length; k++) if (yOf(k) < -A * 1.3) first = k; // everything under it is covered
    g.clearRect(0, 0, W, H);
    for (let k = first; k < SHEETS.length; k++) {
      const y = yOf(k);
      if (y > H + A * 1.3 + 40) continue;
      if (y < -A * 1.3) { g.fillStyle = SHEETS[k].c; g.fillRect(0, 0, W, H); }
      else {
        // soft shadow on the sheet behind
        const deep = k > DARK && k !== FRESH;
        for (const [w, a] of [[64, 0.030], [38, 0.040], [20, 0.050], [9, 0.060]]) { edge(k, y - 1, t); g.lineWidth = w; g.strokeStyle = `rgba(${deep ? '2,12,10' : '30,52,42'},${deep ? a * 1.9 : a * 1.25})`; g.stroke(); }
        edge(k, y, t); g.lineTo(W + 80, H + 80); g.lineTo(-80, H + 80); g.closePath(); g.fillStyle = SHEETS[k].c; g.fill();
        // the cut edge catches a hairline of light
        edge(k, y + 0.8, t); g.lineWidth = 1.3; g.strokeStyle = k === FRESH ? 'rgba(251,252,249,.95)' : `rgba(233,243,236,${(k < DARK ? 0.55 : 0.30 - 0.03 * (k - DARK)).toFixed(3)})`; g.stroke();
      }
      if (k === DARK + 1 || (k === DARK && first === DARK)) rays((1 - smoothstep(0.08, 0.42, d)) * smoothstep(0.55, 0.95, s) * (s < 2 ? 1 : 0), t);
    }
    return out;
  }
  return { resize, update };
}

// ---------------------------------------------------------------- depth: counter, pressure, scale
// absolute pressure in sea water, bar: 1.013 at the surface and rho g h below it
export const pressure = (m) => 1.013 + (1025 * 9.81 * m) / 1e5;

export function createGauge(maxDepth) {
  const $ = (id) => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
  const box = $('gauge'), svg = $('gauge-scale'), ptr = $('gauge-ptr'), num = $('depth'), bar = $('bar'), notes = [...document.querySelectorAll('#dive-notes > span')];
  const at = notes.map((n) => Number(n.dataset.at));
  let h = 1, shown = -1, note = -1, lastA = -1;

  function resize() {
    h = box.clientHeight || 1;
    svg.setAttribute('viewBox', `0 0 72 ${h}`); svg.setAttribute('width', 72); svg.setAttribute('height', h); svg.textContent = '';
    const step = h < 260 ? 20 : 10;
    for (let m = 0; m <= maxDepth; m += step) {
      const big = m % 50 === 0 && (h >= 260 || m % 100 === 0), y = (m / maxDepth) * h, l = document.createElementNS(NS, 'line');
      l.setAttribute('x1', 26); l.setAttribute('x2', big ? 42 : 34); l.setAttribute('y1', y); l.setAttribute('y2', y); if (big) l.setAttribute('class', 'big'); svg.appendChild(l);
      if (big) { const t = document.createElementNS(NS, 'text'); t.setAttribute('x', 49); t.setAttribute('y', y + 4); t.textContent = m; svg.appendChild(t); }
    }
  }
  // depth in metres, alpha: visibility of the scale
  function update(depth, alpha) {
    if (Math.abs(alpha - lastA) > 0.003) { lastA = alpha; box.style.opacity = alpha.toFixed(3); }
    if (alpha < 0.01 && shown === Math.round(depth)) return;
    ptr.style.transform = `translate3d(0, ${((depth / maxDepth) * h).toFixed(1)}px, 0)`;
    const m = Math.round(depth);
    if (m !== shown) { shown = m; num.textContent = m; bar.textContent = pressure(m).toFixed(1).replace('.', ','); }
    let k = 0; for (let i = 0; i < at.length; i++) if (depth >= at[i] - 0.5) k = i;
    if (k !== note) { note = k; notes.forEach((n, i) => n.classList.toggle('on', i === k)); }
  }
  return { resize, update };
}
