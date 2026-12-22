// The watch as a technical drawing. A sheet of tracing paper slides over it: under the sheet the steel turns into paper
// and ink, a second view from the crown's side joins the first, and four dimensions open like the jaws of a caliper.
// The surfaces keep their depth under the sheet, so whatever they cover stays hidden, as on a real drawing.
import * as THREE from 'three';
import { DIM } from './watch.js';
import { TAU, DEG, clamp, clamp01, mix, sstep } from './util.js';

const INK = [0.145, 0.157, 0.145];
const LOOP = { R: 31, zc: 23.386, side: 51.0, centre: 56.4, pitch: 16.35 };
const SIDE_X = -43.4;                                   // the axis z = 0 of the side view, mm left of the front view
const BOX = { x0: -49, x1: 28.4, y0: -39.2, y1: 40.2 }; // what the finished drawing takes up, mm

const LINE_VERT = /* glsl */`
attribute vec3 a, b; uniform vec2 uRes; uniform float uW; varying vec3 vE;
void main() {
  vec4 p = modelViewMatrix * vec4(a, 1.), q = modelViewMatrix * vec4(b, 1.);
  p.z += .22; q.z += .22;                               // a hair in front of the surface it lies on
  vec4 P = projectionMatrix * p, Q = projectionMatrix * q;
  vec2 s = P.xy / P.w * uRes * .5, t = Q.xy / Q.w * uRes * .5, d = t - s; float L = length(d); d = L > 1e-3 ? d / L : vec2(1., 0.);
  float h = uW * .5 + 1.;
  if (length(q.xy - p.xy) < .16 * length(q.xyz - p.xyz)) { gl_Position = vec4(2., 2., 2., 1.); return; }   // an edge that runs at the eye is no line
  vec4 C = mix(P, Q, position.x);
  C.xy += (vec2(-d.y, d.x) * position.y + d * (position.x * 2. - 1.)) * h / uRes * 2. * C.w;
  vE = vec3(position.y * h, position.x < .5 ? -h : L + h, L);
  gl_Position = C;
}`;
const LINE_FRAG = /* glsl */`
uniform vec3 uDraw, uInk; uniform float uW; varying vec3 vE;
void main() {
  float on = clamp(dot(gl_FragCoord.xy, uDraw.xy) + uDraw.z + .5, 0., 1.);
  float d = max(abs(vE.x), max(-vE.y, vE.y - vE.z)) - uW * .5, a = clamp(.5 - d, 0., 1.) * on;
  if (a < .004) discard;
  gl_FragColor = vec4(uInk * a, a);
}`;
const WASH_VERT = /* glsl */`
#ifndef CLEAR
attribute vec4 _vis0;
#endif
varying vec3 vN; varying float vO;
void main() {
  vec3 p = position, n = normal;
  #ifdef CLEAR
  vO = 1.;
  #else
  vec3 b = _vis0.xyz * 3.2 - 1.6; vO = _vis0.w * 2. - .5 + dot(b, n) * .667;
  #endif
  #ifdef USE_INSTANCING
  p = (instanceMatrix * vec4(p, 1.)).xyz; n = mat3(instanceMatrix) * n;
  #endif
  vN = mat3(modelMatrix) * n; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.);
}`;
const WASH_FRAG = /* glsl */`
uniform vec3 uDraw, uWash; varying vec3 vN; varying float vO;
void main() {
  float on = clamp(dot(gl_FragCoord.xy, uDraw.xy) + uDraw.z + .5, 0., 1.); if (on < .01) discard;
  vec3 n = normalize(vN); if (n.z < 0.) n = -n;
  vec3 w = uWash * mix(.84, 1., smoothstep(.1, .95, vO)) * (.93 + .08 * clamp(dot(n, vec3(-.43, .60, .67)), 0., 1.));
  gl_FragColor = vec4(w, 1.) * on;
}`;

const SVG = 'http://www.w3.org/2000/svg';
const el = (name, at = {}, parent) => { const e = document.createElementNS(SVG, name); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };

export function createDrawing({ items, watch, fin, scene, gsap, reduced, svg, sheet, edge, button }) {
  const D = { k: 0, s: 0, axes: 0, dims: [0, 0, 0, 0] };  // the pose, the sheet, the centre lines, the dimensions: 0..1
  let on = false, tl = null, hold = null;

  // ---------------------------------------------------------------- ink
  const res = { value: new THREE.Vector2(4096, 4096) }, lineMats = [];
  const quad = new Float32Array([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0]);
  const ink = (w, a) => {
    const m = new THREE.ShaderMaterial({ name: 'Ink', vertexShader: LINE_VERT, fragmentShader: LINE_FRAG, transparent: true, depthWrite: false, premultipliedAlpha: true,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, side: THREE.DoubleSide,
      uniforms: { uRes: res, uDraw: fin.shared.draw, uInk: { value: new THREE.Vector3() }, uW: { value: 1 } } });
    m.userData = { w, a }; lineMats.push(m); return m;
  };
  const heavy = ink(1.25, 0.95), fine = ink(0.9, 0.8), hair = ink(0.8, 0.6);
  const front = [], side = new THREE.Group(); side.visible = false; side.rotation.y = -Math.PI / 2; side.position.x = SIDE_X; scene.add(side);

  // pairs of points of an item, moved by fn
  const M = new THREE.Matrix4(), V = new THREE.Vector3();
  function pairs(name, poses = [null], flip = false) {
    const src = items.get(name).lines, out = new Float32Array(src.length * poses.length); let o = 0;
    for (const q of poses) for (let i = 0; i < src.length; i += 3) {
      V.set(flip ? -src[i] : src[i], src[i + 1], src[i + 2]); if (q) V.applyMatrix4(q);
      out[o++] = V.x; out[o++] = V.y; out[o++] = V.z;
    }
    return out;
  }
  const taper = (ph) => { const u = clamp01((Math.abs(ph) - 0.9425) / 1.6755); return 1 - 0.11825 * u * u * (3 - 2 * u) - 0.09675 * u; };
  // links are flat pieces bent along the loop; long straight edges are cut up so that they follow it
  function bent(name, angles, flip = false) {
    const src = items.get(name).lines, out = [];
    const put = (x, y, z, ph0) => { const ph = ph0 + y / LOOP.R, r = LOOP.R + z; out.push((flip ? -x : x) * taper(ph), r * Math.sin(ph), r * Math.cos(ph) - LOOP.zc); };
    for (const ph0 of angles) for (let i = 0; i < src.length; i += 6) {
      const n = Math.max(1, Math.ceil(Math.abs(src[i + 4] - src[i + 1]) / 1.3));
      for (let j = 0; j < n; j++) for (const t of [j / n, (j + 1) / n]) put(mix(src[i], src[i + 3], t), mix(src[i + 1], src[i + 4], t), mix(src[i + 2], src[i + 5], t), ph0);
    }
    return new Float32Array(out);
  }
  function lines(parent, mat, arrays, list) {
    const n = arrays.reduce((s, a) => s + a.length, 0), all = new Float32Array(n); let o = 0; for (const a of arrays) { all.set(a, o); o += a.length; }
    const g = new THREE.InstancedBufferGeometry(), b = new THREE.InstancedInterleavedBuffer(all, 6);
    g.setAttribute('position', new THREE.BufferAttribute(quad, 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('a', new THREE.InterleavedBufferAttribute(b, 3, 0)); g.setAttribute('b', new THREE.InterleavedBufferAttribute(b, 3, 3)); g.instanceCount = n / 6;
    const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = 6; m.name = 'ink'; m.visible = false; parent.add(m); if (list) list.push(m); return m;
  }
  const rz = (a) => new THREE.Matrix4().makeRotationZ(a), hour = (h) => rz(-h * 30 * DEG);
  const flutes = Array.from({ length: 60 }, (_, i) => rz(i * TAU / 60));
  const P = watch.parts;
  lines(P.case, heavy, [pairs('case')], front); lines(P.case, fine, [pairs('crown')], front);
  lines(watch.bezelSpin, fine, [pairs('contour:flute', flutes), pairs('pearl')], front); lines(watch.bezelSpin, fine, [pairs('insert')], front);
  lines(P.crystal, fine, [pairs('crystal')], front); lines(P.dial, hair, [pairs('rehaut')], front);
  lines(P.dial, fine, [pairs('mark12'), pairs('bar', [3, 6, 9].map(hour)), pairs('dot', [1, 2, 4, 5, 7, 8, 10, 11].map(hour))], front);
  for (const h of ['hour', 'minute', 'second']) lines(watch.hands[h], fine, [pairs(h)], front);
  for (const [part, sg] of [['braceletTop', 1], ['braceletBottom', -1]]) {
    const row = (from) => [0, 1, 2].map((i) => sg * (from + LOOP.pitch * (i + 0.5)) * DEG);
    lines(P[part], heavy, [bent('linkR', row(LOOP.side)), bent('linkR', row(LOOP.side), true), bent('linkC', row(LOOP.centre)), pairs('end', [sg < 0 ? rz(Math.PI) : null])], front);
  }
  lines(P.case, heavy, [pairs('contour:front')], front);

  // ---------------------------------------------------------------- the view from the crown's side: the head alone
  const washes = {};
  const wash = (mat) => {
    const c = mat === 'ceramic' ? 0.80 : mat === 'glass' ? 0.985 : mat === 'lume' ? 1 : 0.955, key = `${c}${mat === 'glass'}`;
    return washes[key] || (washes[key] = new THREE.ShaderMaterial({ name: 'Wash', vertexShader: WASH_VERT, fragmentShader: WASH_FRAG, premultipliedAlpha: true, transparent: false, blending: THREE.NoBlending,
      defines: mat === 'glass' ? { CLEAR: 1 } : {}, uniforms: { uDraw: fin.shared.draw, uWash: { value: new THREE.Vector3(c * 0.99, c, c * 0.975) } } }));
  };
  for (const [name, poses] of [['case'], ['crown'], ['flute', flutes], ['insert'], ['pearl'], ['crystal'], ['back']]) {
    for (const p of items.get(name).prims) {
      const m = poses ? new THREE.InstancedMesh(p.geo, wash(p.mat), poses.length) : new THREE.Mesh(p.geo, wash(p.mat));
      if (poses) poses.forEach((q, i) => m.setMatrixAt(i, q));
      m.frustumCulled = false; side.add(m);
    }
  }
  lines(side, heavy, [pairs('case'), pairs('contour:side')]).visible = true;
  lines(side, fine, [pairs('crown'), pairs('flute', flutes), pairs('crystal'), pairs('back'), pairs('pearl')]).visible = true;

  // ---------------------------------------------------------------- dimensions: jaws slide out from the middle until they
  // touch the part, and the figure follows them. c: middle, h: half of the size, at: where the jaws reach from .. to
  const DIMS = [
    { axis: 'x', c: 0, h: DIM.bezel / 2, z: 1.9, line: 36.6, from: 7, pre: 'Ø ', size: DIM.bezel, dec: 0 },
    { axis: 'y', c: 0, h: DIM.lugs / 2, z: -3, line: -29.6, from: -13.4, pre: '', size: DIM.lugs, dec: 0, off: 9.5 }, // its figure stands clear of the centre line
    { axis: 'x', c: 0, h: DIM.lug / 2, z: -3, line: -36.4, from: -26.4, pre: '', size: DIM.lug, dec: 0 },
    { axis: 'x', c: SIDE_X - (DIM.top + DIM.back) / 2, h: DIM.height / 2, z: 0, line: -30.4, from: -8, pre: '', size: DIM.height, dec: 1, below: true },
  ];
  const axes = el('path', { class: 'dim-c' }, svg);
  for (const d of DIMS) {
    d.g = el('g', { class: 'dim' }, svg); d.jaw = el('path', { class: 'dim-j' }, d.g); d.ln = el('path', { class: 'dim-l' }, d.g); d.tip = el('path', { class: 'dim-a' }, d.g);
    d.tx = el('text', { class: 'dim-t', 'text-anchor': 'middle' }, d.g); d.shown = '';
  }
  const label = (d, v) => `${d.pre}${v.toFixed(d.dec).replace('.', ',')} мм`;

  // ---------------------------------------------------------------- where it goes on the screen
  // the finished drawing fills the room next to the copy (wide) or above it (portrait)
  const fit = { fh: 80, ox: 0, oy: 0, edge: 0, tall: false, px: 8 };
  function layout(view, g, tall, footTop) {
    const { W, H } = view;
    const x0 = tall ? view.pad * 0.6 : g.gX1 * W + 40, x1 = W - (tall ? view.pad * 0.6 : view.pad * 0.8);
    const y0 = view.hdr + (tall ? 6 : 12), y1 = tall ? g.bB * H + 2 : Math.min(H - 14, footTop - 6);
    const k = Math.min((x1 - x0) / (BOX.x1 - BOX.x0), (y1 - y0) / (BOX.y1 - BOX.y0));
    fit.fh = H / k; fit.px = k; fit.tall = tall;
    fit.ox = ((x0 + x1) / 2 - ((BOX.x0 + BOX.x1) / 2) * k) / W - 0.5; fit.oy = 0.5 - ((y0 + y1) / 2 + ((BOX.y0 + BOX.y1) / 2) * k) / H;
    fit.edge = tall ? g.bB * H + 6 : Math.max(g.gX1 * W + 20, (x0 + x1) / 2 - ((BOX.x1 - BOX.x0) / 2) * k - 34);
  }

  const pv = new THREE.Matrix4();
  let shown = false, sheetAt = NaN, view = { W: 1, H: 1 };
  const X = (x, y, z) => { const e = pv.elements, w = e[3] * x + e[7] * y + e[11] * z + e[15]; return ((e[0] * x + e[4] * y + e[8] * z + e[12]) / w * 0.5 + 0.5) * view.W; };
  const Y = (x, y, z) => { const e = pv.elements, w = e[3] * x + e[7] * y + e[11] * z + e[15]; return (0.5 - (e[1] * x + e[5] * y + e[9] * z + e[13]) / w * 0.5) * view.H; };
  const f1 = (v) => v.toFixed(1);

  // gate: 0 while the page is on its way to or from this section, 1 when it stands
  function update(cam, v, dpr, gate) {
    view = v; const { W, H } = v, s = Math.min(D.s, gate), vis = s > 0.0005;
    if (vis !== shown) { shown = vis; side.visible = vis; for (const m of front) m.visible = vis; const o = vis ? 'visible' : 'hidden'; svg.style.visibility = sheet.style.visibility = edge.style.visibility = o; if (!vis) { fin.shared.draw.value.set(1, 0, -1e9); sheetAt = NaN; } }
    if (!vis) return;
    // the sheet comes in from the right (wide) or down from the header (portrait)
    const at = fit.tall ? mix(-46, fit.edge, s) : mix(W + 46, fit.edge, s);
    if (fit.tall) fin.shared.draw.value.set(0, 1, -(H - at) * dpr); else fin.shared.draw.value.set(1, 0, -at * dpr);
    if (at !== sheetAt) {
      sheetAt = at;
      sheet.style.transform = fit.tall ? `translate3d(0, ${f1(at - H)}px, 0)` : `translate3d(${f1(at)}px, 0, 0)`;
      edge.style.transform = fit.tall ? `translate3d(0, ${f1(at)}px, 0)` : `translate3d(${f1(at)}px, 0, 0)`;
      sheet.classList.toggle('tall', fit.tall); edge.classList.toggle('tall', fit.tall);
    }
    res.value.set(W * dpr, H * dpr);
    const small = clamp01((fit.px - 3.4) / 4.6);
    for (const m of lineMats) { m.uniforms.uW.value = Math.max(1, m.userData.w * mix(0.86, 1.05, small) * dpr); const a = m.userData.a * (m === heavy ? 1 : mix(0.68, 1, small)); m.uniforms.uInk.value.set(...INK.map((c) => mix(0.86, c, a))); } // a lighter ink rather than a thinner one: strokes that overlap leave no dots

    // ---- figures
    pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    const fs = clamp(fit.px * 2.75, 15, 27), ar = clamp(fit.px * 0.95, 5.5, 9), over = clamp(fit.px * 0.7, 4, 7);
    const qa = Math.min(D.axes, gate);
    if (qa > 0.001) {
      const e = sstep(qa), l = (x, y, x2, y2, z = 0) => `M${f1(X(x, y, z))} ${f1(Y(x, y, z))}L${f1(X(x2, y2, z))} ${f1(Y(x2, y2, z))}`;
      axes.setAttribute('d', l(0, 34.2 * e, 0, -34.2 * e, 2) + l(mix(-10, BOX.x0 + 0.6, e), 0, mix(-10, BOX.x1, e), 0, 2)); axes.style.opacity = Math.min(1, qa * 3).toFixed(2);
    } else axes.style.opacity = '0';
    DIMS.forEach((d, i) => {
      const p = Math.min(D.dims[i], gate), hx = d.axis === 'x';
      if (p <= 0.001) { if (d.g.style.opacity !== '0') d.g.style.opacity = '0'; return; }
      if (d.fs !== fs) { d.fs = fs; d.tx.style.fontSize = `${f1(fs)}px`; d.tx.textContent = label(d, d.size); d.tw = d.tx.getComputedTextLength() + fs * 0.55; d.shown = ''; }
      // the jaws part from the edges of the figure, or from each other when it stands under the line
      const h = mix(d.below ? 0 : Math.min(d.h, (d.tw / 2 + ar * 1.2) / fit.px), d.h, p), m = d.c + (d.off || 0) * p, mid = [X(hx ? m : d.line, hx ? d.line : m, d.z), Y(hx ? m : d.line, hx ? d.line : m, d.z)];
      let jaw = '', tips = ''; const ends = [];
      for (const sg of [-1, 1]) {
        const q = d.c + sg * h, a = hx ? [X(q, d.from, d.z), Y(q, d.from, d.z)] : [X(d.from, q, d.z), Y(d.from, q, d.z)], b = hx ? [X(q, d.line, d.z), Y(q, d.line, d.z)] : [X(d.line, q, d.z), Y(d.line, q, d.z)];
        const ux = Math.sign(b[0] - a[0]) * (hx ? 0 : 1), uy = Math.sign(b[1] - a[1]) * (hx ? 1 : 0);
        jaw += `M${f1(a[0])} ${f1(a[1])}L${f1(b[0] + ux * over)} ${f1(b[1] + uy * over)}`;
        const dx = Math.sign(b[0] - mid[0]) * (hx ? 1 : 0), dy = Math.sign(b[1] - mid[1]) * (hx ? 0 : 1), w = ar * 0.17;
        tips += `M${f1(b[0])} ${f1(b[1])}L${f1(b[0] - dx * ar - dy * w)} ${f1(b[1] - dy * ar - dx * w)}L${f1(b[0] - dx * ar + dy * w)} ${f1(b[1] - dy * ar + dx * w)}Z`;
        ends.push(b);
      }
      const t = label(d, d.size * h / d.h); if (t !== d.shown) { d.shown = t; d.tx.textContent = t; }
      // the line leaves room for the figure when that stands on it
      const gap = d.below ? 0 : Math.min(d.tw / 2, ...ends.map((b) => Math.hypot(b[0] - mid[0], b[1] - mid[1])));
      let ln = '';
      for (const b of ends) { const dx = Math.sign(b[0] - mid[0]) * (hx ? 1 : 0), dy = Math.sign(b[1] - mid[1]) * (hx ? 0 : 1); ln += `M${f1(mid[0] + dx * gap)} ${f1(mid[1] + dy * gap)}L${f1(b[0])} ${f1(b[1])}`; }
      const ty = d.below ? mid[1] + fs * 1.12 : mid[1] + fs * 0.31;
      d.tx.setAttribute('transform', hx ? `translate(${f1(mid[0])} ${f1(ty)})` : `translate(${f1(mid[0] + fs * 0.31)} ${f1(mid[1])}) rotate(-90)`);
      d.jaw.setAttribute('d', jaw); d.ln.setAttribute('d', ln); d.tip.setAttribute('d', tips); d.g.style.opacity = clamp01(p * 4).toFixed(2);
    });
  }

  // ---------------------------------------------------------------- on and off
  const press = () => { if (button) button.setAttribute('aria-pressed', String(on)); };
  function set(v) { D.k = D.s = D.axes = v; D.dims.fill(v); }
  function open(auto = false) {
    on = true; press(); if (tl) tl.kill(); if (hold) hold.kill();
    if (reduced) { set(1); return; }
    const q = 1 - D.s; tl = gsap.timeline();
    tl.to(D, { k: 1, duration: 0.35 + 0.95 * (1 - D.k), ease: 'sine.inOut' }, 0)
      .to(D, { s: 1, duration: 0.3 + 1.25 * q, ease: 'sine.inOut' }, 0.7 * (1 - D.k))
      .to(D, { axes: 1, duration: 0.9, ease: 'power2.inOut' }, 0.7 * (1 - D.k) + 0.95 * q);
    DIMS.forEach((d, i) => { const o = { v: D.dims[i] }; tl.to(o, { v: 1, duration: 1.15, ease: 'power3.inOut', onUpdate: () => { D.dims[i] = o.v; } }, 0.7 * (1 - D.k) + 1.05 * q + i * 0.17); });
    if (auto) hold = gsap.delayedCall(tl.duration() + 2.6, () => { if (on) close(); });
  }
  function close(fast = 1) {
    if (!on && D.k === 0) return;
    on = false; press(); if (tl) tl.kill(); if (hold) { hold.kill(); hold = null; }
    if (reduced) { set(0); return; }
    tl = gsap.timeline({ defaults: { overwrite: false } });
    DIMS.forEach((d, i) => { const o = { v: D.dims[i] }; tl.to(o, { v: 0, duration: 0.6 * fast, ease: 'power2.inOut', onUpdate: () => { D.dims[i] = o.v; } }, i * 0.05 * fast); });
    tl.to(D, { axes: 0, duration: 0.5 * fast, ease: 'power2.inOut' }, 0.05)
      .to(D, { s: 0, duration: 1.2 * fast, ease: 'sine.inOut' }, 0.3 * fast)
      .to(D, { k: 0, duration: 1.25 * fast, ease: 'sine.inOut' }, 0.75 * fast);
  }
  return { D, fit, layout, update, open, close, toggle: () => (on ? close() : open()), get on() { return on; }, get busy() { return on || D.k > 0; },
    // one frame before the page opens, so that nothing has to be compiled or uploaded later: the strokes are drawn a pixel wide
    warm(v) { side.visible = v; for (const m of front) m.visible = v; res.value.set(4096, 4096); fin.shared.draw.value.set(1, 0, v ? 0 : -1e9); } };
}
