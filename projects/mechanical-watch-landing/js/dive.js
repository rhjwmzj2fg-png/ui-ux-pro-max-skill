// The dive: sheets of paper cut into waves rise behind the watch, each darker than the last, until only the lume is
// left; then a fresh light sheet comes up over the water. One full-screen shader on a canvas under the copy (#sea):
// smooth paper shadows, shafts of daylight, the glow of the dial.
import { clamp, clamp01, mix, smoothstep, sstep } from './util.js';

// s: where the page is: 0 dry, 1 at the surface, 2 at full depth, 3 back in daylight (config.js, key "sea").
// from: the sheet's edge leaves the bottom; rest: how much of the screen it covers at s = 1; gone: it has passed the top
const SHEETS = [
  { c: '#CBD5CA', from: 0.05, rest: 0.945, gone: 1.10 },
  { c: '#A9BAAB', from: 0.10, rest: 0.905, gone: 1.13 },
  { c: '#7F9A88', from: 0.15, rest: 0.86, gone: 1.16 },
  { c: '#3E6254', from: 0.21, rest: 0.80, gone: 1.20 }, // from here on the page is dark: text over it turns light
  { c: '#2C4D41', from: 0.66, rest: 0.40, gone: 1.36 },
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

const N = SHEETS.length, rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
const FRAG = `precision highp float;
#define N ${N}
#define DARK ${DARK}
#define FRESH ${FRESH}
uniform vec2 uSize;                    // css px
uniform float uDpr, uT, uA, uFirst, uDay, uDeep;
uniform float uY[N];                   // height of every edge from the top, css px
uniform vec3 uC[N], uPs[N], uPc[N];    // colour; sine and cosine of the phases of its three swells
uniform vec4 uLume;                    // the light of the dial in the water: centre, radius (css px), strength
float ray(float u, float f, float p) { return pow(.5 + .5 * sin(u * f + p + uT * .11 + 1.5 * sin(u * f * .37 - uT * .17 + p * 2.)), 5.); }
void main() {
  vec2 q = vec2(gl_FragCoord.x, uSize.y * uDpr - gl_FragCoord.y) / uDpr;
  vec3 a = vec3(q.x * .0083 + uT * .55, q.x * .0161 - uT * .8, q.x * .0037 + uT * .3), s = sin(a), c = cos(a);
  vec4 o = vec4(0.); float wet = 0., sky = 0.;
  for (int i = 0; i < N; i++) {
    if (float(i) < uFirst) continue;
    float d = q.y - uY[i] - uA * dot(vec3(.55, .30, .35), s * uPc[i] + c * uPs[i]);      // px under the edge of this sheet
    bool deep = i > DARK && i != FRESH;
    float m = max(-d, 0.), sh = (.20 * exp(-m / 5.) + .17 * exp(-m / 22.) + .12 * exp(-m / 74.)) * (deep ? 1.25 : 1.) * step(d, 0.);
    o = o * (1. - sh) + vec4((deep ? vec3(.004, .035, .029) : vec3(.11, .19, .155)) * sh, sh);
    float on = clamp(d * uDpr + .5, 0., 1.);
    vec3 col = uC[i] * (1. + (i == FRESH ? .0 : .10) * exp(-max(d, 0.) / 90.) - (deep ? .16 : 0.) * smoothstep(0., uSize.y, d));
    o = mix(o, vec4(col, 1.), on);
    float line = exp(-(d - .9) * (d - .9) / .75) * (i == FRESH ? .95 : i < DARK ? .62 : .36 - .035 * float(i - DARK));
    o = mix(o, vec4(.945, .97, .95, 1.), line);                                            // the cut edge catches a hairline of light
    wet = mix(wet, i >= DARK && i != FRESH ? 1. : 0., on);
    if (i == DARK) sky = d;
  }
  if (wet > .001) {
    if (uDay > .002) {
      // shafts of daylight that lean and wander, and a net of light under the surface
      float u = q.x - q.y * .19, h = max(sky, 0.);
      float r = ray(u, .0062, .4) * .9 + ray(u, .0127, 2.1) * .55 + ray(u, .0241, 4.4) * .28;
      o.rgb += vec3(.60, .86, .74) * r * uDay * .125 * exp(-h / (uSize.y * .62)) * smoothstep(0., 90., h) * wet;
      vec2 k = q * .0135 + vec2(uT * .10, uT * .04), z = sin(k * 1.7 + sin(k.yx * 1.9 + uT * .35) * 1.3), z2 = sin(k * 3.1 + sin(k.yx * 2.7 - uT * .5) * 1.1);
      float net = pow(1. - .5 * abs(z.x + z.y), 7.) + .6 * pow(1. - .5 * abs(z2.x - z2.y), 7.);
      o.rgb += vec3(.52, .78, .66) * net * uDay * .085 * exp(-h / 120.) * smoothstep(-4., 26., h) * wet;
    }
    vec2 g = (q - uLume.xy) / uLume.z; float gg = dot(g, g);
    o.rgb += vec3(.045, .245, .18) * uLume.w * (.55 * exp(-gg * 1.1) + .45 * exp(-gg * .32)) * wet;
    vec2 v = (q / uSize - vec2(.5, .42)) * vec2(1.1, 1.); o.rgb *= 1. - .42 * uDeep * smoothstep(.10, .62, dot(v, v)) * wet;
  }
  float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5;   // no banding in the dark
  o.rgb += n * (1.5 / 255.) * o.a;
  gl_FragColor = o;
}`;

function painter(canvas) {
  const gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' });
  if (!gl) return null;
  let U = null;
  function init() {
    const sh = (type, src) => { const o = gl.createShader(type); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error('[sea]', gl.getShaderInfoLog(o)); return o; };
    const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }')); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FRAG)); gl.linkProgram(p); gl.useProgram(p);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const at = gl.getAttribLocation(p, 'p'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
    U = {}; for (const n of ['uSize', 'uDpr', 'uT', 'uA', 'uFirst', 'uDay', 'uDeep', 'uY', 'uC', 'uPs', 'uPc', 'uLume']) U[n] = gl.getUniformLocation(p, n);
    const ph = SHEETS.map((_, k) => [k * 2.1, -k * 3.57, k * 1.26]);
    gl.uniform3fv(U.uC, SHEETS.flatMap((o) => rgb(o.c))); gl.uniform3fv(U.uPs, ph.flat().map(Math.sin)); gl.uniform3fv(U.uPc, ph.flat().map(Math.cos));
  }
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); U = null; });
  canvas.addEventListener('webglcontextrestored', init);
  init();
  return {
    clear() { gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); },
    draw(o) {
      if (!U) return;
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform2f(U.uSize, o.W, o.H); gl.uniform1f(U.uDpr, o.dpr); gl.uniform1f(U.uT, o.t); gl.uniform1f(U.uA, o.A); gl.uniform1f(U.uFirst, o.first);
      gl.uniform1f(U.uDay, o.day); gl.uniform1f(U.uDeep, o.deep); gl.uniform1fv(U.uY, o.y); gl.uniform4f(U.uLume, o.lume.x, o.lume.y, o.lume.r, o.lume.k);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
  };
}
// without WebGL the sheets are plain shapes
function plainPainter(canvas) {
  const g = canvas.getContext('2d');
  return {
    clear() { g.clearRect(0, 0, canvas.width, canvas.height); },
    draw(o) {
      g.setTransform(o.dpr, 0, 0, o.dpr, 0, 0); g.clearRect(0, 0, o.W, o.H);
      for (let k = o.first; k < N; k++) {
        if (o.y[k] > o.H + o.A * 1.3) continue;
        g.beginPath(); g.moveTo(-20, o.H + 20);
        for (let x = -20; x <= o.W + 20; x += 14) g.lineTo(x, o.y[k] + swell(k, x, o.t, o.A));
        g.lineTo(o.W + 20, o.H + 20); g.closePath(); g.fillStyle = SHEETS[k].c; g.fill();
      }
    },
  };
}

export function createSea(canvas) {
  const paint = painter(canvas) || plainPainter(canvas);
  let W = 1, H = 1, dpr = 1, A = 12, shown = false, last = '';
  const y = new Float32Array(N), out = { dark: Infinity, fresh: Infinity, A: 12, open: false };

  function resize(w, h, ratio = Math.min(window.devicePixelRatio || 1, 2)) {
    if (w === W && h === H && ratio === dpr) return;
    W = w; H = h; dpr = ratio; last = '';
    A = out.A = clamp(H * 0.02, 9, 20);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
  }

  // s: position; t: seconds; d: 0..1 depth; lume: { x, y, r, k } the glow of the dial, css px
  function update(s, t, d, lume) {
    const on = s > 0.03 && s < 2.995;
    if (on !== shown) { shown = on; canvas.style.visibility = on ? 'visible' : 'hidden'; if (!on) { paint.clear(); last = ''; } }
    out.open = on;
    if (!on) { out.dark = s >= 2.9 ? -99 : H + 99; out.fresh = s >= 2.9 ? -99 : H + 99; return out; }
    let first = 0;
    for (let k = 0; k < N; k++) { y[k] = H * (1 - cover(k, s)); if (y[k] < -A * 1.3) first = k; } // everything under it is covered
    out.dark = y[DARK]; out.fresh = y[FRESH];
    canvas.style.opacity = (1 - smoothstep(2.86, 2.99, s)).toFixed(3);
    const id = `${s.toFixed(4)}|${t.toFixed(3)}|${lume.x.toFixed(0)}|${lume.y.toFixed(0)}|${lume.k.toFixed(3)}`;
    if (id === last) return out;
    last = id;
    paint.draw({ W, H, dpr, t, A, first, y, lume, day: (1 - smoothstep(0.1, 0.46, d)) * smoothstep(0.55, 0.95, s) * (s < 2 ? 1 : 0), deep: smoothstep(0.3, 1, d) });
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
