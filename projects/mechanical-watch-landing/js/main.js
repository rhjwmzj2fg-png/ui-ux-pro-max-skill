// Entry point: builds the scene, wires scroll and interface, runs a single loop on the GSAP ticker.
import * as THREE from 'three';
import { createStage } from './stage.js';
import { createMaterials } from './materials.js';
import { buildWatch, DIM } from './watch.js';
import { createCalibre } from './calibre.js';
import { SECTIONS, TRANSITION_TIME, sectionState, transitionState } from './config.js';
import { clamp01 } from './geom.js';
import { createLines } from './lines.js';
import { createScroll } from './scroll.js';
import { createLabels } from './labels.js';
import { createSound } from './sound.js';
import { preloader, createCopy, hud as createHud, overlays, fullscreen, stopwatch, clockText, toast } from './ui.js';

// Put the converted calibre here (Draco-compressed GLB, one named mesh per part).
const GLB_URL = 'models/eta6497.glb';
const DRACO_PATH = 'https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/libs/draco/gltf/';

const DEG = Math.PI / 180, TAU = Math.PI * 2;
const $ = (id) => document.getElementById(id);
const nextFrame = () => new Promise((r) => requestAnimationFrame(() => r()));

const { gsap, ScrollTrigger, SplitText, Lenis } = window;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
const mobile = !finePointer || Math.min(screen.width, screen.height) < 560;
// the layouts of style.css: portrait/phone, and short (phones in landscape); never both
const tallMQ = matchMedia('(max-width: 760px) and (min-height: 521px), (max-width: 760px) and (max-aspect-ratio: 119/100), (max-aspect-ratio: 4/5)');
const shortMQ = matchMedia('(max-height: 520px) and (min-aspect-ratio: 6/5)');
const isTall = () => tallMQ.matches;
const isShort = () => shortMQ.matches;
const cssPx = (name, fallback) => parseFloat(getComputedStyle(document.documentElement).getPropertyValue(name)) || fallback;

// --vh: 1% of the real viewport height. svh is not reliable inside some in-app web views, and a
// touch browser's toolbar sliding in and out while scrolling must not resize the sections.
let vhW = 0, vhH = 0;
function setVh() {
  const w = innerWidth, h = innerHeight;
  if (!finePointer && w === vhW && Math.abs(h - vhH) < Math.max(120, vhH * 0.2)) return;
  vhW = w; vhH = h;
  document.documentElement.style.setProperty('--vh', `${(h / 100).toFixed(3)}px`);
}
setVh();

// where the glyphs of a one-line text sit inside its element: top, baseline and bottom, px
const measureCtx = document.createElement('canvas').getContext('2d');
function glyphBox(el) {
  const cs = getComputedStyle(el), fs = parseFloat(cs.fontSize) || 100;
  const lh = parseFloat(cs.lineHeight) || fs * 0.8, pad = parseFloat(cs.paddingTop) || 0;
  measureCtx.font = `${cs.fontStyle} ${cs.fontWeight} ${fs}px ${cs.fontFamily}`;
  const m = measureCtx.measureText(el.textContent.trim());
  if (!m.fontBoundingBoxAscent) return { top: pad + 0.015 * fs, base: pad + 0.715 * fs };
  const base = pad + (lh - m.fontBoundingBoxAscent - m.fontBoundingBoxDescent) / 2 + m.fontBoundingBoxAscent;
  return { top: base - m.actualBoundingBoxAscent, base };
}

async function boot() {
  const pre = preloader();
  if (!gsap || !ScrollTrigger || !SplitText) { pre.fail('Не удалось загрузить скрипты страницы'); return; }
  gsap.registerPlugin(ScrollTrigger, SplitText);
  gsap.ticker.lagSmoothing(0);
  pre.set(0.04, 'Шрифты');

  // fonts first, so lines are split on the final metrics
  await Promise.race([document.fonts ? document.fonts.ready : null, new Promise((r) => setTimeout(r, 2500))]);
  pre.set(0.1);

  const canvas = $('gl'), linesEl = $('lines');
  // the picture follows the page through a critically damped spring: it softens a jerky drag and,
  // through a transition, never runs faster than that transition's own pace, however hard the page
  // was flung
  const fol = { y: 0, v: 0 };
  const scroll = createScroll({ ScrollTrigger, Lenis, reduced, veil: $('veil'), onJump: () => { fol.y = scroll.y(); fol.v = 0; } });
  const copy = createCopy(SplitText, reduced);
  const lines = createLines(linesEl);
  const labels = createLabels($('labels'), $('leaders'));
  const sound = createSound();
  const clock = clockText();
  const glow = $('glow');
  const layerLis = [...document.querySelectorAll('#layer-list li')];
  const layerOn = layerLis.map(() => false);

  // ---------------------------------------------------------------- 3D
  let stage = null, watch = null, cal = null;
  try {
    stage = createStage(canvas, { mobile });
  } catch (err) {
    console.warn('[3d] WebGL unavailable', err);
  }
  if (stage) {
    pre.set(0.16, 'Материалы'); await nextFrame();
    const M = createMaterials(stage.renderer, { dialRadius: DIM.dialR });
    stage.useDarkEnv([M.ext.dial, M.ext.flange, M.ext.ceramic, M.ext.glass]);
    stage.initShadow(M.shadowBlob);
    pre.set(0.24, 'Корпус и браслет'); await nextFrame();
    watch = buildWatch(M);
    watch.root.rotation.order = 'YXZ';
    stage.scene.add(watch.root);
    pre.set(0.3, 'Загрузка калибра'); await nextFrame();
    cal = await createCalibre(M, { url: GLB_URL, dracoPath: DRACO_PATH, onProgress: (f) => pre.set(0.3 + 0.52 * f) });
    watch.calibreMount.add(cal.root);
    watch.root.traverse((o) => { if (o.isMesh && !/Sapphire|Glint/.test(o.name)) o.layers.enable(1); });
    if (stage.shadow.fading) for (const n of ['crystal', 'bezel', 'dial', 'case', 'caseback', 'braceletTop', 'braceletBottom']) stage.shadow.fading.push(watch.parts[n]);
    if (cal.source === 'glb') $('credit').textContent = 'Модель калибра 6497-1: Steen Winther, GrabCAD';
  } else {
    document.body.classList.add('no-webgl');
    canvas.hidden = true;
  }
  const debug = /[?&]debug\b/.test(location.search) ? (window.__watch = { THREE, stage, watch, cal, scroll, fol, override: null }) : null;

  // ---------------------------------------------------------------- layout
  const view = { W: 1, H: 1, hdr: 64, hud: 76, pad: 16 };
  // wide: the section name in the HUD fades out while the watch or its floor shadow passes over
  // it (points sampled on the case and the bracelet, and their drop onto the floor where they are
  // low enough to cast a shadow there; projected every fourth frame)
  const whereEl = $('where'), coverPts = [], vp = new THREE.Matrix4();
  let whereBox = null, coverTick = 0;
  if (stage) for (const n of ['case', 'bezel', 'braceletTop', 'braceletBottom']) {
    const part = watch.parts[n];
    part.traverse((o) => {
      if (!o.isMesh || o.isInstancedMesh) return;
      const pos = o.geometry.attributes.position, step = Math.max(1, Math.floor(pos.count / 240)), a = [];
      for (let i = 0; i < pos.count; i += step) a.push(pos.getX(i), pos.getY(i), pos.getZ(i));
      coverPts.push({ part, o, a: new Float32Array(a) });
    });
  }
  function whereCovered() {
    const cam = stage.camera, { l, r, t, b } = whereBox;
    const sh = stage.shadow, floor = sh.material.opacity > 0.04 ? sh.group.position.y : NaN;
    const v = vp.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).elements;
    const inBox = (x, y, z, pad) => {
      const w = v[3] * x + v[7] * y + v[11] * z + v[15];
      if (w <= 0) return false;
      const sx = ((v[0] * x + v[4] * y + v[8] * z + v[12]) / w + 1) * 0.5 * view.W;
      const sy = (1 - (v[1] * x + v[5] * y + v[9] * z + v[13]) / w) * 0.5 * view.H;
      return sx > l - pad && sx < r + pad && sy > t - pad && sy < b + pad;
    };
    for (const c of coverPts) {
      if (!c.part.visible || !c.o.visible || c.o.material.opacity < 0.12) continue;
      const m = c.o.matrixWorld.elements, a = c.a;
      for (let i = 0; i < a.length; i += 3) {
        const x = a[i], y = a[i + 1], z = a[i + 2];
        const wx = m[0] * x + m[4] * y + m[8] * z + m[12];
        const wy = m[1] * x + m[5] * y + m[9] * z + m[13];
        const wz = m[2] * x + m[6] * y + m[10] * z + m[14];
        if (inBox(wx, wy, wz, 0)) return true;
        // the contact shadow reaches up 64 mm, faint above 48; its blur spreads it a little
        if (wy - floor < 48 && inBox(wx, floor, wz, 20)) return true;
      }
    }
    return false;
  }
  const secs = [...document.querySelectorAll('main > .sec')];
  const guards = secs.map(() => ({ gX0: 0, gX1: 0, gY: 0, bT: 0, bB: 1, cT: 1, hT: 0, hB: 1 }));
  const giantIn = document.querySelector('.giant-in');
  // where each section's copy block sits on the screen (viewport fractions; every copy block is fixed,
  // the scroll only decides which one shows). Portrait screens also get a band (bT..bB) for the 3D:
  // between the header, or a copy block at the top, and a copy block at the bottom, or the spec row.
  // The picture keeps clear of all text in it, eyebrows included.
  function measureGuards() {
    const root = document.documentElement;
    root.style.removeProperty('--giant-fs');
    secs.forEach((sec, i) => {
      const copy = sec.querySelector('.copy');
      if (!copy) return;
      const r = copy.getBoundingClientRect();
      const g = guards[i], top = r.top, bottom = r.bottom;
      // portrait band for the background lines (lines.js): under the header, over the copy
      g.lh = (view.hdr + 12) / view.H; g.lo = 0; g.hi = 1; g.sT = 0; g.nB = 0;
      g.gX0 = r.left / view.W;
      g.gX1 = r.right / view.W;
      g.gY = (bottom + 26) / view.H;
      if (top - view.hdr < view.H - view.hud - bottom) { // the copy sits nearer the top than the bottom
        const low = sec.querySelector('.specs');
        g.bT = (bottom + 14) / view.H;
        g.bB = ((low ? low.getBoundingClientRect().top : view.H - view.hud) - 14) / view.H;
        if (i === 0) {
          root.style.setProperty('--band-top', `${Math.round(bottom + 14)}px`);
          // the giant name and the band the watch stands in. Portrait: the name under the copy, as
          // wide as the screen allows. Wide: the name beside the copy, flush right with its letters
          // level with the eyebrow, as large as the room there allows. The watch stands under the
          // lowest fifth of its letters, so the name stays readable.
          g.hT = 0; g.hB = 0;
          if (giantIn) {
            let glyphTop, part;
            const fs = parseFloat(getComputedStyle(giantIn).fontSize) || 100, w = giantIn.getBoundingClientRect().width;
            let k;
            if (isTall()) {
              glyphTop = bottom + 10; part = 0.82;
              k = (view.W - 2 * view.pad) / Math.max(1, w - 0.08 * fs);
            } else {
              const rr = document.createRange();
              rr.selectNodeContents(copy);
              const textR = rr.getBoundingClientRect().right;
              glyphTop = top + 2; part = 0.8;
              k = (view.W - view.pad - textR - 36) / Math.max(1, w - 0.06 * fs);
              if (low) { // and above the specs under them (this binds on phones held sideways)
                const gb0 = glyphBox(giantIn);
                k = Math.min(k, (low.getBoundingClientRect().top - 12 - glyphTop) / Math.max(1, gb0.base - gb0.top));
              }
            }
            if (k < 1) root.style.setProperty('--giant-fs', `${(fs * Math.max(0.3, k)).toFixed(1)}px`);
            const gb = glyphBox(giantIn);
            root.style.setProperty('--giant-top', `${Math.round(glyphTop - gb.top)}px`);
            g.hT = (glyphTop + part * (gb.base - gb.top)) / view.H;
            g.hB = (view.H - view.hud - 6) / view.H;
            if (isTall()) g.bT = Math.max(g.bT, g.hT);
            g.lo = (glyphTop + (gb.base - gb.top) + 12) / view.H; // the lines pass under the name
            g.nB = (glyphTop + gb.base - gb.top) / view.H; g.nR = giantIn.getBoundingClientRect().right / view.W;
          } else g.lo = (bottom + 14) / view.H;
          if (low) { // and over the specs
            const sr = low.getBoundingClientRect();
            g.hi = (sr.top - 12) / view.H; g.sT = sr.top / view.H; g.sL = sr.left / view.W; g.sR = sr.right / view.W;
          }
        }
      } else {
        // the copy sits at the bottom: the 3D gets the room between the header and its eyebrow
        g.bT = (view.hdr + 10) / view.H;
        g.bB = (top - 14) / view.H;
        g.cT = (top - 14) / view.H; // the calibre labels too
        g.hi = (top - 12) / view.H; // and the background lines
      }
    });
  }
  function resize() {
    setVh();
    const r = canvas.getBoundingClientRect();
    view.W = Math.max(1, Math.round(r.width || innerWidth));
    view.H = Math.max(1, Math.round(r.height || innerHeight));
    const tall = isTall();
    view.hdr = cssPx('--hdr', tall ? 56 : 64); view.hud = cssPx('--hud', tall ? 64 : 76);
    view.pad = Math.min(72, Math.max(16, view.W * 0.044));
    if (stage) stage.setSize(view.W, view.H);
    lines.resize(view.W, view.H);
    // wide: the lines keep off the HUD counter and the section name (as wide as its longest label)
    const cnt = $('cnt-cur').parentElement.getBoundingClientRect(), wh = $('where').getBoundingClientRect();
    whereBox = stage && !tall && wh.width > 0 ? { l: wh.right - 200, r: wh.right + 16, t: wh.top - 18, b: wh.bottom + 18 } : null;
    if (!whereBox) whereEl.classList.remove('hid');
    lines.setHud(tall ? null : [
      { l: cnt.left - 10, r: cnt.right + 12, t: cnt.top - 8, b: cnt.bottom + 8 },
      ...(wh.width > 0 ? [{ l: wh.right - 200, r: wh.right + 10, t: wh.top - 8, b: wh.bottom + 8 }] : []),
    ]);
    labels.measure(view.W, view.H);
    measureGuards();
  }
  resize();
  addEventListener('resize', resize);

  // ---------------------------------------------------------------- state
  const ctx = { t: 0, tall: isTall(), short: isShort(), motion: !reduced, guards };
  if (debug) { debug.ctx = ctx; debug.stateAt = stateAt; }
  const where = { i: 0, p: 0, u: 0 }, probe = { i: 0, p: 0, u: 0 };
  let current = -1, cur = null, introDone = false, dip = 1;
  const scratch = {};
  const hud = createHud((up) => (up ? scroll.goTo(0) : scroll.step(1)));

  function follow(target, dt) {
    if (reduced || !introDone || !dt) { fol.y = target; fol.v = 0; return; }
    const w = 10, e = fol.y - target, ex = Math.exp(-w * dt), tmp = (fol.v + w * e) * dt;
    const ny = target + (e + tmp) * ex, nv = (fol.v - w * tmp) * ex;
    const l = scroll.locate(fol.y, probe);
    const cap = l.u > 0 ? view.H / (0.8 * TRANSITION_TIME[l.i]) : 2.6 * view.H; // px/s
    const step = ny - fol.y;
    fol.y += step > cap * dt ? cap * dt : step < -cap * dt ? -cap * dt : step;
    fol.v = nv > cap ? cap : nv < -cap ? -cap : nv;
  }

  // the section a state is in: its hold, or a blend across the transition into the next one
  function stateAt(L) {
    if (L.u <= 0) return sectionState(L.i, L.p, ctx);
    return transitionState(L.i, sectionState(L.i, 1, ctx), sectionState(L.i + 1, 0, ctx), L.u, ctx.motion, scratch, ctx.tall);
  }

  function setCurrent(i) {
    if (i === current) return;
    current = i;
    hud.set(i, i === SECTIONS.length - 1);
    if (introDone) history.replaceState(null, '', `#${SECTIONS[i].id}`);
  }

  // keyboard focus landing in a section that is not on screen (the stopwatch) brings it there
  document.addEventListener('focusin', (e) => {
    const sec = e.target.closest && e.target.closest('main > .sec');
    if (sec && introDone && Number(sec.dataset.sec) !== current) scroll.goTo(Number(sec.dataset.sec));
  });

  // pointer parallax: the watch leans and shifts a little, the lines follow at 0.3
  const ptr = { tx: 0, ty: 0, x: 0, y: 0 };
  const parallax = finePointer && !mobile && !reduced;
  if (parallax) {
    addEventListener('pointermove', (e) => {
      ptr.tx = (e.clientX / innerWidth) * 2 - 1;
      ptr.ty = (e.clientY / innerHeight) * 2 - 1;
    }, { passive: true });
    document.documentElement.addEventListener('pointerleave', () => { ptr.tx = 0; ptr.ty = 0; });
  }

  // ---------------------------------------------------------------- bezel and stopwatch
  const bezel = { a: 0 };
  const STEP = 3 * DEG; // 120 clicks per turn, counter-clockwise only
  let lastQ = 0, lastClickAt = 0, minuteCW = 0;
  function turnBezel(markCW) {
    if (!watch) return;
    let d = ((((-markCW - bezel.a) % TAU) + TAU) % TAU);
    d = Math.round(d / STEP) * STEP;
    if (d < STEP / 2) return;
    gsap.killTweensOf(bezel);
    gsap.to(bezel, {
      a: bezel.a + d, duration: reduced ? 0 : 0.35 + (d / TAU) * 1.05, ease: 'power2.inOut',
      onUpdate() {
        const q = Math.round(bezel.a / STEP);
        if (q !== lastQ) {
          lastQ = q;
          watch.bezelSpin.rotation.z = q * STEP;
          const now = performance.now();
          if (now - lastClickAt > 28) { lastClickAt = now; sound.bezelClick(); }
        }
      },
    });
  }
  const chrono = stopwatch({ onStart: () => turnBezel(minuteCW), onReset: () => turnBezel(0) });

  // ---------------------------------------------------------------- header tools
  overlays({ scroll, goSection: (i, p) => scroll.goTo(i, p) });
  fullscreen();
  const soundBtn = $('btn-sound');
  soundBtn.addEventListener('click', async () => {
    const on = soundBtn.getAttribute('aria-pressed') !== 'true';
    try {
      await sound.setEnabled(on);
      soundBtn.setAttribute('aria-pressed', String(on));
      soundBtn.setAttribute('aria-label', on ? 'Выключить звук хода' : 'Звук хода механизма');
    } catch {
      toast('Звук недоступен в этом браузере');
    }
  });

  // ---------------------------------------------------------------- frame
  const look = new THREE.Vector3(), tmp = new THREE.Vector3();
  const pts = Array.from({ length: 6 }, () => ({ x: 0, y: 0, ok: false }));
  const layerParts = ['crystal', 'bezel', 'dial', 'calibre', 'caseback'];
  let lastT = performance.now();
  let labelLow = -1; // bottom of the calibre label column, px
  let linesLow = 0; // portrait: lowest point of the background lines over the label column, px

  function applyScene(s, T, dt) {
    const { W, H } = view;
    const cam = stage.camera, root = watch.root;
    root.rotation.set((s.rx + ptr.y * 3) * DEG, (s.ry + ptr.x * 4.5) * DEG, s.rz * DEG);
    watch.setExplode(s.e3, s.away, ctx.tall ? 6 : 34); // portrait: the copy lies under the 6 o'clock half
    cal.setExplode(s.e4);
    watch.setGlint(s.glintPos, s.glintI);
    const hands = watch.setTime(T);
    minuteCW = (hands.min / 60) * TAU;
    clock(hands.date);
    cal.update(T);
    root.updateMatrixWorld(true);
    stage.setEnvRotation(s.envRot);

    // camera orbits a look point fixed to the watch; frame height sets the distance
    look.set(s.lx, s.ly, s.lz).applyMatrix4(root.matrixWorld);
    let fh = Math.max(s.fh, s.fw / (W / H)), ox = s.ox, oy = s.oy;
    if (!ctx.tall && s.fr > 0.5) {
      // narrow desktop screens: keep the object (radius fr, mm) between the copy and the right edge,
      // or the calibre labels; shift it first, shrink it if it still does not fit
      const x0 = s.gX1 * W + 36, x1 = W - view.pad - (labels.colW + 48) * clamp01(s.lroom);
      let pxmm = H / fh;
      if (2 * s.fr * pxmm > x1 - x0) { pxmm = Math.max(1e-3, (x1 - x0) / (2 * s.fr)); fh = H / pxmm; }
      const r = s.fr * pxmm, cx = (0.5 + ox) * W;
      if (cx - r < x0) ox = (x0 + r) / W - 0.5;
      else if (cx + r > x1) ox = (x1 - r) / W - 0.5;
    } else if (ctx.tall && s.fy > 0.5) {
      // portrait: fit the object (fy mm above its look point, fyb below, half-width fr) into the
      // free band, shrinking it to fit; the calibre labels take a column on the left; oy is a fine
      // offset. Whatever sticks out past fy/fyb (a bracelet) runs on under the header.
      const y0 = s.bT * H, y1 = Math.max(y0 + 60, s.bB * H);
      const x0 = view.pad + (labels.colW + 22) * clamp01(s.lroom), x1 = W - view.pad * 0.5;
      const lim = Math.min((y1 - y0) / (s.fy + s.fyb), s.fr > 0.5 ? (x1 - x0) / (2 * s.fr) : Infinity);
      let pxmm = H / fh;
      if (pxmm > lim) { pxmm = Math.max(1e-3, lim); fh = H / pxmm; }
      oy += 0.5 - ((y0 + y1) / 2 + ((s.fy - s.fyb) * pxmm) / 2) / H;
      if (s.fr > 0.5) {
        const r = s.fr * pxmm, cx = (0.5 + ox) * W;
        if (cx - r < x0) ox = (x0 + r) / W - 0.5;
        else if (cx + r > x1) ox = (x1 - r) / W - 0.5;
      }
    }
    const dist = fh / 2 / Math.tan((s.fov * DEG) / 2);
    const el = s.el * DEG, az = s.az * DEG;
    cam.fov = s.fov;
    cam.near = Math.max(1, dist - 170);
    cam.far = dist + 280;
    cam.position.set(look.x + dist * Math.cos(el) * Math.sin(az), look.y + dist * Math.sin(el), look.z + dist * Math.cos(el) * Math.cos(az));
    cam.lookAt(look);
    cam.setViewOffset(W, H, -(ox * W + ptr.x * 16), oy * H - ptr.y * 12, W, H);
    cam.updateMatrixWorld();

    // floor shadow under the lowest point of the assembled watch
    const sh = stage.shadow;
    sh.material.opacity = s.shadow;
    if (s.shadow > 0.005) sh.group.position.set(look.x, watch.lowestY(root.matrixWorld) - 0.3, look.z);

    // warm glow behind the watch
    tmp.set(0, -2, -9).applyMatrix4(root.matrixWorld).project(cam);
    const pxmm = H / fh;
    glow.style.transform = `translate3d(${((tmp.x * 0.5 + 0.5) * W).toFixed(1)}px, ${((-tmp.y * 0.5 + 0.5) * H).toFixed(1)}px, 0) scale(${((92 * pxmm) / 200).toFixed(3)})`;
    glow.style.opacity = (s.glow * 0.85).toFixed(3);

    // calibre labels
    if (s.labels > 0.01) {
      for (let i = 0; i < pts.length; i++) {
        cal.anchors[i].getWorldPosition(tmp).project(cam);
        pts[i].x = (tmp.x * 0.5 + 0.5) * W;
        pts[i].y = (-tmp.y * 0.5 + 0.5) * H;
        pts[i].ok = tmp.z < 1;
      }
      // portrait: the column starts under the background lines over it (last frame's lines)
      const top = view.hdr + (ctx.short ? 12 : 20);
      labelLow = labels.update(pts, cal.sep, s.labels, { tall: ctx.tall, compact: ctx.tall || ctx.short, top: ctx.tall ? Math.max(top, linesLow + 16) : top, bottom: ctx.tall ? Math.min(s.bB, s.cT) * H : H - view.hud - 16, pad: view.pad });
    } else { labels.hide(); labelLow = -1; }

    // layer list follows the parts
    for (let i = 0; i < layerParts.length; i++) {
      const on = current === 2 && watch.partT[layerParts[i]] > 0.5;
      if (on !== layerOn[i]) { layerOn[i] = on; layerLis[i].classList.toggle('on', on); }
    }
  }

  function frame(time) {
    const now = performance.now();
    const dt = Math.min(0.1, (now - lastT) / 1000); lastT = now;
    if (scroll.lenis) scroll.lenis.raf(now);
    scroll.tick(now, dt);
    follow(scroll.y(), dt);
    const L = scroll.locate(fol.y, where);
    setCurrent(L.u < 0.5 ? L.i : L.i + 1);
    ctx.t = time; ctx.tall = isTall(); ctx.short = isShort();
    if (parallax) {
      const k = 1 - Math.exp(-dt * 3.2);
      ptr.x += (ptr.tx - ptr.x) * k; ptr.y += (ptr.ty - ptr.y) * k;
    }
    cur = stateAt(L);
    if (debug && debug.override) cur = Object.assign({}, cur, debug.override);
    copy.update(L, now);
    if (reduced) {
      // reduced motion: transitions are a cut half way, the picture fades through it
      const o = L.u > 0 ? Math.min(1, Math.abs(L.u - 0.5) * 4) : 1;
      if (o !== dip) { dip = o; canvas.style.opacity = String(o); linesEl.style.opacity = String(o); }
    }
    const T = (performance.timeOrigin + now) / 1000;
    if (stage) {
      applyScene(cur, T, dt);
      if (whereBox && ++coverTick % 4 === 0) whereEl.classList.toggle('hid', whereCovered());
      stage.render();
      stage.adapt(now);
    } else {
      clock(new Date());
    }
    linesLow = lines.update(cur, ptr.x * 16 * 0.3, ptr.y * 12 * 0.3, ctx.tall ? -1 : labelLow, view.pad + labels.colW + 40, ctx.motion ? dt : -1);
    chrono.paint();
    sound.update(T);
  }

  // ---------------------------------------------------------------- warm-up
  const startIdx = Math.max(0, SECTIONS.findIndex((s) => `#${s.id}` === location.hash));
  ScrollTrigger.refresh();
  if (startIdx > 0) scroll.goTo(startIdx, 0, { immediate: true });
  fol.y = scroll.y();
  { const L = scroll.locate(fol.y, where); setCurrent(L.u < 0.5 ? L.i : L.i + 1); cur = stateAt(L); }

  if (stage) {
    pre.set(0.86, 'Подготовка сцены'); await nextFrame();
    for (const g of watch.glints) g.visible = true;
    const ext = watch.exteriorMaterials, keep = ext.map((m) => m.transparent);
    try {
      ext.forEach((m) => { m.transparent = true; m.needsUpdate = true; });
      await stage.renderer.compileAsync(stage.scene, stage.camera);
      pre.set(0.93);
      ext.forEach((m, i) => { m.transparent = keep[i]; m.needsUpdate = true; });
      await stage.renderer.compileAsync(stage.scene, stage.camera);
    } catch (err) {
      ext.forEach((m, i) => { m.transparent = keep[i]; m.needsUpdate = true; });
    }
    const sh = stage.shadow;
    if (sh.fading && sh.fading.length) { // one pass of the shadow's fade, so its program is ready
      const o = sh.fading[0], k = o.userData.fade, op = sh.material.opacity;
      o.userData.fade = 0.5; sh.material.opacity = 1;
      sh.render();
      o.userData.fade = k; sh.material.opacity = op;
    }
    for (const g of watch.glints) g.visible = false;
  }
  frame(0);
  gsap.ticker.add(frame);
  await pre.done(gsap, reduced);
  document.body.classList.remove('is-loading');

  // ---------------------------------------------------------------- intro
  introDone = true;
  lines.intro(gsap, reduced);
  if (stage && !reduced) gsap.from(canvas, { opacity: 0, duration: 1.1, ease: 'power2.out' });
  copy.intro(performance.now());
}

boot().catch((err) => {
  console.error(err);
  const cap = document.getElementById('pre-cap');
  if (cap) cap.textContent = 'Что-то пошло не так. Обновите страницу.';
});
