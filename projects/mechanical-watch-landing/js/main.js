// Entry point: loads the model, builds the scene, wires scroll and interface, runs a single loop on the GSAP ticker.
import * as THREE from 'three';
import { TAU, DEG, clamp, clamp01, mix, sstep, smoother, smoothstep, softMin, softMax } from './util.js';
import { loadModels } from './model.js';
import { createStage } from './stage.js';
import { createStudio } from './studio.js';
import { createFinishes } from './finish.js';
import { buildWatch } from './watch.js';
import { createCalibre } from './calibre.js';
import { SECTIONS, TRANSITION_TIME, DIVE, TIME, MAX_DEPTH, sectionState, transitionState } from './config.js';
import { createSea, createGauge, swell, DARK, FRESH } from './dive.js';
import { createTurn } from './turn.js';
import { createDrawing } from './drawing.js';
import { createLines } from './lines.js';
import { createScroll } from './scroll.js';
import { createLabels } from './labels.js';
import { createSound } from './sound.js';
import { preloader, paper, createCopy, hud as createHud, overlays, fullscreen, stopwatch, swatches, clockText, toast } from './ui.js';

const MODELS = [{ url: 'models/submarine.glb', size: 1940872 }, { url: 'models/eta6497.glb', size: 2199748 }];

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
  paper($('grain'));
  pre.set(0.04, 'Модель часов');
  // the model and the fonts load side by side; the fonts have to be in before the text is split into lines
  const loading = loadModels(MODELS, (f) => pre.set(0.06 + 0.66 * f)).catch((err) => err);
  await Promise.race([document.fonts ? document.fonts.ready : null, new Promise((r) => setTimeout(r, 2500))]);

  const canvas = $('gl'), linesEl = $('lines');
  // the picture follows the page through a critically damped spring: it softens a jerky drag and,
  // through a transition, never runs faster than that transition's own pace, however hard the page
  // was flung
  const fol = { y: 0, v: 0 };
  const scroll = createScroll({ ScrollTrigger, Lenis, reduced, veil: $('veil'), onJump: () => { fol.y = scroll.y(); fol.v = 0; } });
  const copy = createCopy(SplitText, reduced);
  const lines = createLines(linesEl);
  const labels = createLabels($('labels'), $('leaders'));
  const sea = createSea($('sea')), gauge = createGauge(MAX_DEPTH);
  const sound = createSound();
  const clock = clockText();
  const glow = $('glow');
  const layerLis = [...document.querySelectorAll('#layer-list li')];
  const layerOn = layerLis.map(() => false);

  // ---------------------------------------------------------------- 3D
  let stage = null, watch = null, cal = null, studio = null, fin = null, drawing = null;
  try {
    stage = createStage(canvas, { mobile });
  } catch (err) {
    console.warn('[3d] WebGL unavailable', err);
  }
  const items = await loading;
  if (stage && items instanceof Map) {
    pre.set(0.74, 'Свет и материалы'); await nextFrame();
    studio = createStudio(); fin = createFinishes(stage.renderer, studio);
    watch = buildWatch(items, fin, studio); cal = createCalibre(items, fin);
    watch.calibreMount.add(cal.root); stage.scene.add(watch.root);
    drawing = createDrawing({ items, watch, fin, scene: stage.scene, gsap, reduced, svg: $('dims'), sheet: $('sheet'), edge: $('sheet-edge'), button: $('btn-draw') });
    $('btn-draw').addEventListener('click', () => { drawn = true; drawing.toggle(); });
  } else {
    if (stage) { console.error('[3d] model not loaded', items); stage = null; }
    document.body.classList.add('no-webgl');
    canvas.hidden = true;
  }
  const debug = /[?&]debug\b/.test(location.search) ? (window.__watch = { THREE, stage, watch, cal, studio, scroll, fol, override: null }) : null;

  // ---------------------------------------------------------------- layout
  const view = { W: 1, H: 1, hdr: 64, hud: 76, pad: 16 };
  // wide: the section name in the HUD fades out while the watch or its floor shadow passes over it
  // (points on the outline of every part and their drop onto the floor, projected every fourth frame)
  const whereEl = $('where'), vp = new THREE.Matrix4();
  let whereBox = null, coverTick = 0, floorY = NaN;
  function whereCovered() {
    const cam = stage.camera, { l, r, t, b } = whereBox;
    const v = vp.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).elements;
    const inBox = (x, y, z, pad) => {
      const w = v[3] * x + v[7] * y + v[11] * z + v[15];
      if (w <= 0) return false;
      const sx = ((v[0] * x + v[4] * y + v[8] * z + v[12]) / w + 1) * 0.5 * view.W;
      const sy = (1 - (v[1] * x + v[5] * y + v[9] * z + v[13]) / w) * 0.5 * view.H;
      return sx > l - pad && sx < r + pad && sy > t - pad && sy < b + pad;
    };
    for (const n in watch.outline) {
      const part = watch.parts[n];
      if (!part.visible || part.userData.fade < 0.12) continue;
      const m = part.matrixWorld.elements;
      for (const p of watch.outline[n]) {
        const wx = m[0] * p.x + m[4] * p.y + m[8] * p.z + m[12];
        const wy = m[1] * p.x + m[5] * p.y + m[9] * p.z + m[13];
        const wz = m[2] * p.x + m[6] * p.y + m[10] * p.z + m[14];
        if (inBox(wx, wy, wz, 0)) return true;
        // the contact shadow reaches up 70 mm, faint above 48; its blur spreads it a little
        if (wy - floorY < 48 && inBox(wx, floorY, wz, 20)) return true;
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
      g.gX0 = r.left / view.W; g.y0 = top / view.H; g.y1 = bottom / view.H;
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
        if (i === DIVE && isTall()) root.style.setProperty('--gauge-h', `${Math.max(180, Math.round(top - view.hdr - 60))}px`); // the depth scale runs down to the copy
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
    lines.resize(view.W, view.H); sea.resize(view.W, view.H);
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
    gauge.resize();
    // the drawing ends over the footer; on a phone held sideways (no footer) over the round button
    if (drawing) drawing.layout(view, guards[TIME], tall, isShort() ? view.H - view.hud + 6 : document.querySelector('.foot').getBoundingClientRect().top || view.H);
  }
  resize();
  addEventListener('resize', resize);

  // ---------------------------------------------------------------- state
  const ctx = { t: 0, tall: isTall(), short: isShort(), motion: !reduced, guards };
  if (debug) { debug.ctx = ctx; debug.stateAt = stateAt; }
  const where = { i: 0, p: 0, u: 0 }, probe = { i: 0, p: 0, u: 0 };
  let current = -1, cur = null, introDone = false, dip = 1;
  let drawn = false, arrived = 0; // the drawing plays once by itself, a moment after the last screen has been reached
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

  // turning the watch by hand (turn.js); the left and right arrow keys do it too
  const turn = createTurn($('pad'), { reduced, onGrab: () => { hud.hint(false); if (drawing && drawing.on) drawing.close(0.8); } });
  addEventListener('keydown', (e) => {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight')) return;
    if (/^(input|textarea|select)$/i.test(e.target.tagName) || !stage) return;
    turn.nudge(e.key === 'ArrowRight' ? 1 : -1);
  });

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
          watch.setBezel(q * STEP);
          const now = performance.now();
          if (now - lastClickAt > 28) { lastClickAt = now; sound.bezelClick(); }
        }
      },
    });
  }
  const chrono = stopwatch({ onStart: () => turnBezel(minuteCW), onReset: () => turnBezel(0) });

  // ---------------------------------------------------------------- colours: the new one spreads from the centre of the dial
  let painting = null;
  swatches((name) => {
    if (!watch) return;
    if (painting) painting.progress(1); // a wipe that is still under way ends at once
    if (name === watch.colour()) return;
    const w = { k: 0 };
    painting = gsap.to(w, { k: 1, duration: reduced ? 0.01 : 1.3, ease: 'power2.inOut', onUpdate: () => watch.paint(name, w.k), onComplete: () => { watch.paint(name, 1); painting = null; } });
  });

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

  // ---------------------------------------------------------------- the water: waves, the copy they uncover, the ink of the header
  const topEl = document.querySelector('.top'), hudEl = document.querySelector('.hud'), underDive = $('under-dive'), underTime = $('under-time');
  const themeMeta = document.querySelector('meta[name="theme-color"]');
  const clips = new Map();
  const setClip = (el, v) => { if (clips.get(el) !== v) { clips.set(el, v); el.style.clipPath = v; el.style.webkitClipPath = v; } };
  // the edge of sheet k as polygon points, left to right
  function edgePoints(k, y, t, A) {
    const n = Math.max(14, Math.round(view.W / 28)), out = [];
    for (let i = 0; i <= n; i++) { const x = (i / n) * (view.W + 40) - 20; out.push(`${x.toFixed(1)}px ${(y + swell(k, x, t, A)).toFixed(1)}px`); }
    return out;
  }
  const lit = { x: 0, y: 0, r: 200, k: 0 }; // where the lume lights the water (last frame's watch)
  function water(s, L, t) {
    lit.k = s.lume;
    const o = sea.update(s.sea, t, s.depth / MAX_DEPTH, lit), { W, H } = view, m = o.A * 1.4;
    if (o.open && ctx.motion) {
      const top = o.dark > -m ? edgePoints(DARK, o.dark, t, o.A) : [`-20px ${-20}px`, `${W + 20}px ${-20}px`];
      const low = o.fresh < H + m ? edgePoints(FRESH, o.fresh, t, o.A) : null;
      setClip(underDive, o.dark <= -m && !low ? 'none' : `polygon(${[...top, ...(low ? low.slice().reverse() : [`${W + 20}px ${H + 20}px`, `-20px ${H + 20}px`])].join()})`);
      setClip(underTime, o.fresh <= -m ? 'none' : low ? `polygon(${[...low, `${W + 20}px ${H + 20}px`, `-20px ${H + 20}px`].join()})` : 'polygon(0 0, 0 0, 0 0)');
    } else { setClip(underDive, 'none'); setClip(underTime, 'none'); }
    const under = (y) => o.open && o.dark < y && !(o.fresh < y);
    const a = under(view.hdr * 0.5), b = under(H - view.hud * 0.5);
    if (topEl.classList.contains('on-dark') !== a) { topEl.classList.toggle('on-dark', a); if (themeMeta) themeMeta.content = a ? '#0C1D1A' : '#E9EDE6'; }
    if (hudEl.classList.contains('on-dark') !== b) hudEl.classList.toggle('on-dark', b);
    topEl.classList.toggle('clear', o.open && s.sea > 0.35);
    // the scale waits until the watch, which comes together in front of it, has moved to its place, and goes before the watch grows
    gauge.update(s.depth, ctx.motion ? (!o.open ? 0 : L.i === DIVE - 1 ? smoothstep(0.82, 0.98, L.u) : 1 - smoothstep(0.03, 0.2, L.u)) : (L.u < 0.5 ? L.i : L.i + 1) === DIVE ? 1 : 0);
    return o;
  }

  // ---------------------------------------------------------------- intro: the dial of the preloader becomes the watch
  // k: 0 seen from the front, small, where the preloader stood .. 1 the pose of the page; lamp: dimmers of the studio;
  // air: light of the room; run: the hands leave twelve for the real time
  const intro = { k: 1, air: 1, run: 1, lamp: new Float32Array(11).fill(1), x: 0.5, y: 0.5, r: 55 };

  // ---------------------------------------------------------------- frame
  const look = new THREE.Vector3(), tmp = new THREE.Vector3(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), eul = new THREE.Euler(0, 0, 0, 'YXZ'), X = new THREE.Vector3(1, 0, 0);
  const pts = Array.from({ length: 6 }, () => ({ x: 0, y: 0, ok: false }));
  const layerParts = ['crystal', 'bezel', 'dial', 'calibre', 'caseback'];
  let lastT = performance.now(), pxNow = 6;
  let labelLow = -1; // bottom of the calibre label column, px
  let linesLow = 0; // portrait: lowest point of the background lines over the label column, px

  let drawGate = 1; // 0..1, the drawing lets go as soon as the page leaves the last screen

  function applyScene(s, T, dt, wet) {
    const { W, H } = view;
    const cam = stage.camera, root = watch.root;

    // ---- pose: the section's, plus the pointer, plus the hand
    turn.update(dt, pxNow);
    const yaw = s.turn < 180 ? s.turn * Math.tanh(turn.yaw / s.turn) : turn.yaw, pitch = turn.pitch * Math.min(1, s.turn / 60);
    const away = smoothstep(0, 105, Math.abs(((((yaw + 180) % 360) + 360) % 360) - 180)); // 1: seen from the side or from behind
    let rx = s.rx + ptr.y * 3, ry = s.ry + ptr.x * 4.5 + yaw, rz = s.rz, tip = pitch;
    let lx = s.lx, ly = s.ly, lz = s.lz, fov = s.fov, elv = s.el, azm = s.az;
    if (away > 0 && s.pivot < 0) { lz = mix(lz, s.pivot, away * 0.9); ly = mix(ly, 0, away); } // the loop turns round its own middle

    // ---- frame: height in mm (fh), offset from the middle of the screen (ox right, oy up)
    let fh = Math.max(s.fh, s.fw / (W / H)) * (1 + 0.1 * away * (s.pivot < 0 ? 1 : 0)), ox = s.ox, oy = s.oy;
    if (!ctx.tall && s.fr > 0.5) {
      // narrow desktop screens: keep the object (radius fr, mm) between the copy and the right edge,
      // the calibre labels or the depth scale; shift it first, shrink it if it still does not fit
      const x0 = s.wX * W + 36, x1 = W - view.pad - (labels.colW + 48) * clamp01(s.lroom) - 92 * clamp01(s.rroom), on = smoothstep(0.5, 16, s.fr);
      let pxmm = H / fh;
      pxmm = Math.max(1e-3, softMin(pxmm, (x1 - x0) / (2 * s.fr), (0.05 + 0.12 * s.soft) * pxmm)); fh = H / pxmm;
      // soft limits: the watch eases into its place instead of stopping dead when it meets one
      const r = s.fr * pxmm, k = 34 + 70 * s.soft;
      ox = mix(ox, softMin(softMax((0.5 + ox) * W, x0 + r, k), Math.max(x0 + r, x1 - r), k) / W - 0.5, on);
    } else if (ctx.tall && s.fy > 0.5) {
      // portrait: fit the object (fy mm above its look point, fyb below, half-width fr) into the
      // free band, shrinking it to fit; the calibre labels take a column on the left; oy is a fine
      // offset. Whatever sticks out past fy/fyb (a bracelet) runs on under the header.
      const y0 = s.bT * H, y1 = Math.max(y0 + 60, s.bB * H);
      const x0 = view.pad + (labels.colW + 22) * clamp01(s.lroom), x1 = W - view.pad * 0.5 - 74 * clamp01(s.rroom);
      const give = 0.04 + 0.12 * s.soft, tallest = (y1 - y0) / (s.fy + s.fyb), widest = (x1 - x0) / (2 * Math.max(s.fr, 0.5));
      const pxmm = Math.max(1e-3, softMin(H / fh, softMin(tallest, widest, 0.12 * s.soft * tallest), give * H / fh)); fh = H / pxmm;
      oy += 0.5 - ((y0 + y1) / 2 + ((s.fy - s.fyb) * pxmm) / 2) / H;
      if (s.fr > 0.5) {
        const r = s.fr * pxmm, k = 12 + 50 * s.soft;
        ox = softMin(softMax((0.5 + ox) * W, x0 + r, k), Math.max(x0 + r, x1 - r), k) / W - 0.5;
      }
    }

    // ---- the intro leads into it
    if (intro.k < 1) {
      const k = intro.k, a = smoother(clamp01((k - 0.06) / 0.94));
      rx *= a; ry *= a; rz *= a; elv *= a; azm *= a; lx *= a; ly *= a; lz *= a;
      fh = Math.exp(mix(Math.log((H * 22) / intro.r), Math.log(fh), sstep(k)));
      ox = mix(intro.x - 0.5, ox, a); oy = mix(0.5 - intro.y, oy, a);
    }

    // ---- the drawing: seen squarely from the front through a long lens
    const kd = drawing ? drawing.D.k * drawGate : 0, live = 1 - kd;
    if (kd > 0) {
      ry -= 360 * Math.round(ry / 360);
      rx *= live; ry *= live; rz *= live; tip *= live; elv *= live; azm *= live; lx *= live; ly *= live; lz *= live;
      fh = Math.exp(mix(Math.log(fh), Math.log(drawing.fit.fh), kd)); ox = mix(ox, drawing.fit.ox, kd); oy = mix(oy, drawing.fit.oy, kd);
      fov = mix(fov, 8, kd);
    }

    eul.set(rx * DEG, ry * DEG, rz * DEG); root.quaternion.setFromEuler(eul);
    if (tip) root.quaternion.premultiply(q0.setFromAxisAngle(X, tip * DEG));
    watch.setExplode(s.e3, s.away, ctx.tall ? 6 : 34); // portrait: the copy lies under the 6 o'clock half
    cal.setExplode(s.e4);
    const hands = watch.setTime(T, intro.run);
    minuteCW = (hands.min / 60) * TAU;
    clock(hands.date);
    cal.update(T);
    root.updateMatrixWorld(true);

    // ---- camera: orbits a look point fixed to the watch; the frame height sets the distance
    look.set(lx, ly, lz).applyMatrix4(root.matrixWorld);
    const dist = fh / 2 / Math.tan((fov * DEG) / 2), el = elv * DEG, az = azm * DEG, pxmm = H / fh;
    pxNow = pxmm;
    cam.fov = fov;
    cam.near = Math.max(1, dist - 170);
    cam.far = dist + 280;
    cam.position.set(look.x + dist * Math.cos(el) * Math.sin(az), look.y + dist * Math.sin(el), look.z + dist * Math.cos(el) * Math.cos(az));
    cam.lookAt(look);
    cam.setViewOffset(W, H, -(ox * W + ptr.x * 16 * live), oy * H - ptr.y * 12 * live, W, H);
    cam.updateMatrixWorld();
    if (drawing) drawing.update(cam, view, stage.size.dpr, drawGate);
    // the movement is only there to be seen once the watch is open, or through the window in its back
    tmp.set(0, 0, -1).applyQuaternion(root.quaternion); q1.copy(root.quaternion);
    const fromBack = tmp.dot(look.copy(cam.position).sub(root.position).normalize()) > -0.12;
    look.set(lx, ly, lz).applyMatrix4(root.matrixWorld);
    watch.parts.calibre.visible = s.e3 > 0.004 || s.away > 0.004 || fromBack;

    // ---- light
    const u = studio.uniforms, dim = studio.dim, dpr = stage.size.dpr;
    for (let i = 0; i < 11; i++) dim[i] = intro.lamp[i] * s.day;
    dim[3] *= s.kKey; dim[4] *= s.kKey; dim[5] *= s.kBank; dim[6] *= s.kWash; dim[7] *= s.kTable;
    studio.glint.pos = s.glintPos; studio.glint.power = s.glintI * 3.2;
    u.uGlow.value = s.lume; u.uWater.value = s.water; u.uTime.value = ctx.motion ? ctx.t : 0;
    // the water line on the watch, while the first dark sheet rises past it
    const line = wet.open && s.sea < 2 && ctx.motion ? smoothstep(0.2, 0.32, s.sea) * (1 - smoothstep(1.06, 1.42, s.sea)) : 0;
    u.uSurf.value.set(H - wet.dark, wet.A, dpr, line);
    studio.update({ aimX: s.aimX * (intro.k < 1 ? smoother(intro.k) : 1), aimY: s.aimY * (intro.k < 1 ? smoother(intro.k) : 1), deep: s.deep, ambient: intro.air });
    fin.shared.key.value.copy(studio.key).applyQuaternion(q1.invert());
    watch.setGlow(s.lume > 0.01);

    // ---- what floats in the water
    const life = stage.life; life.points.visible = s.life > 0.01;
    if (life.points.visible) {
      const l = life.u; l.uC.value.copy(look); l.uTime.value = ctx.motion ? ctx.t : 0; l.uRise.value = s.depth * 0.011;
      l.uPx.value = (H * dpr) / (2 * Math.tan((fov * DEG) / 2)); l.uK.value = s.life * mix(0.35, 0.8, s.deep); l.uB.value = s.life * (1 - 0.75 * smoothstep(0.1, 0.7, s.depth / MAX_DEPTH));
      const g = guards[DIVE]; l.uCopy.value.set(g.gX0 * 2 - 1 - 0.03, 1 - g.y1 * 2 - 0.03, g.gX1 * 2 - 1 + 0.03, 1 - g.y0 * 2 + 0.03); // bubbles leave the text alone
    }

    // ---- floor shadow under the lowest point of the assembled watch
    const sk = s.shadow * smoothstep(0.35, 1, intro.k) * live;
    floorY = NaN;
    if (sk > 0.005) { const y = watch.lowestY(root.matrixWorld) - 0.3; if (sk > 0.04) floorY = y; stage.shadow.update(root.matrixWorld, look.x, y, look.z, sk); }
    else stage.shadow.update(root.matrixWorld, 0, 0, 0, 0);

    // ---- warm glow behind the watch
    tmp.set(0, -2, -9).applyMatrix4(root.matrixWorld).project(cam);
    glow.style.transform = `translate3d(${((tmp.x * 0.5 + 0.5) * W).toFixed(1)}px, ${((-tmp.y * 0.5 + 0.5) * H).toFixed(1)}px, 0) scale(${((92 * pxmm) / 200).toFixed(3)})`;
    glow.style.opacity = (s.glow * 0.85 * intro.k * live).toFixed(3);
    lit.x = (0.5 + ox) * W; lit.y = (0.5 - oy) * H; lit.r = 21 * pxmm;

    // ---- the pad that takes the drag
    turn.place((0.5 + ox) * W + ptr.x * 16 * live, (0.5 - oy) * H + ptr.y * 12 * live, clamp(s.gr * pxmm, 90, Math.max(W, H) * 0.6), introDone && s.gr > 0);

    // ---- calibre labels
    if (s.labels > 0.01) {
      cal.setSide(ctx.tall ? 'left' : 'right');
      for (let i = 0; i < pts.length; i++) {
        cal.anchors[i].getWorldPosition(tmp).project(cam);
        pts[i].x = (tmp.x * 0.5 + 0.5) * W;
        pts[i].y = (-tmp.y * 0.5 + 0.5) * H;
        pts[i].ok = tmp.z < 1;
      }
      // portrait: the column starts under the background lines over it (last frame's lines)
      const top = view.hdr + (ctx.short ? 12 : 20);
      labelLow = labels.update(pts, cal.sep, s.labels * smoothstep(0.55, 0.96, s.lroom + (s.e4 > 0.99 ? 1 : 0)), { tall: ctx.tall, compact: ctx.tall || ctx.short, top: ctx.tall ? Math.max(top, linesLow + 16) : top, bottom: ctx.tall ? Math.min(s.bB, s.cT) * H : H - view.hud - 16, pad: view.pad });
    } else { labels.hide(); labelLow = -1; }

    // ---- layer list follows the parts
    for (let i = 0; i < layerParts.length; i++) {
      const on = current === 2 && watch.partT[layerParts[i]] > 0.5;
      if (on !== layerOn[i]) { layerOn[i] = on; layerLis[i].classList.toggle('on', on); }
    }
  }

  function frame(time) {
    if (debug && debug.pause) { if (!debug.steps) return; debug.steps--; } // ?debug: frame by frame
    const now = performance.now();
    const dt = Math.min(0.1, (now - lastT) / 1000); lastT = now;
    if (scroll.lenis) scroll.lenis.raf(now);
    scroll.tick(now, dt);
    follow(scroll.y(), dt);
    const L = scroll.locate(fol.y, where);
    setCurrent(L.u < 0.5 ? L.i : L.i + 1);
    ctx.t = debug && debug.t !== undefined ? debug.t : time; ctx.tall = isTall(); ctx.short = isShort();
    if (parallax) {
      const k = 1 - Math.exp(-dt * 3.2);
      ptr.x += (ptr.tx - ptr.x) * k; ptr.y += (ptr.ty - ptr.y) * k;
    }
    cur = stateAt(L);
    if (debug && debug.override) cur = Object.assign({}, cur, debug.override);
    copy.update(L, now, ctx.tall || ctx.short);
    if (drawing) {
      const there = L.i === TIME && L.u <= 0;
      drawGate = there ? 1 : L.i === TIME - 1 ? smoothstep(0.62, 0.97, L.u) : 0;
      if (!there && drawing.on) drawing.close(0.7);
      arrived = there && introDone ? arrived + dt : 0;
      if (arrived > 1.5 && !drawn && !reduced && !still && !turn.held && !document.hidden) { drawn = true; drawing.open(true); }
    }
    if (reduced) {
      // reduced motion: transitions are a cut half way, the picture fades through it
      const o = L.u > 0 ? Math.min(1, Math.abs(L.u - 0.5) * 4) : 1;
      if (o !== dip) { dip = o; for (const el of [canvas, linesEl, $('sea')]) el.style.opacity = String(o); }
    }
    const T = (performance.timeOrigin + now) / 1000;
    // the resolution follows the frame rate; changed before drawing, or the canvas would show one empty frame
    if (stage && introDone && !debug) { stage.adapt(now); sea.resize(view.W, view.H, stage.size.dpr); }
    const wet = water(cur, L, ctx.motion ? ctx.t : 0);
    if (stage) {
      applyScene(cur, T, dt, wet);
      if (whereBox && ++coverTick % 4 === 0) whereEl.classList.toggle('hid', whereCovered());
      stage.render();
    } else {
      clock(new Date());
    }
    linesLow = lines.update(cur, ptr.x * 16 * 0.3, ptr.y * 12 * 0.3, ctx.tall ? -1 : labelLow, view.pad + labels.colW + 40, ctx.motion ? dt : -1);
    chrono.paint();
    sound.update((performance.timeOrigin + performance.now()) / 1000, cur.deep);
  }

  // ---------------------------------------------------------------- warm-up
  const still = debug && /[?&]still\b/.test(location.search); // ?debug&still: no intro, for screenshots
  const startIdx = Math.max(0, SECTIONS.findIndex((s) => `#${s.id}` === location.hash));
  ScrollTrigger.refresh();
  if (startIdx > 0) scroll.goTo(startIdx, 0, { immediate: true });
  fol.y = scroll.y();
  { const L = scroll.locate(fol.y, where); setCurrent(L.u < 0.5 ? L.i : L.i + 1); cur = stateAt(L); }

  if (stage) {
    pre.set(0.82, 'Подготовка сцены'); await nextFrame();
    try { await stage.renderer.compileAsync(stage.scene, stage.camera); } catch (err) { console.warn('[3d] compile', err); }
    pre.set(0.94); await nextFrame();
    // one frame with every part in view and half faded, so nothing has to be uploaded later on
    const all = Object.assign({}, cur, { e3: 1, e4: 1, away: 0.24, lume: 0.5, life: 1, shadow: 1, turn: 999 });
    applyScene(all, Date.now() / 1000, 0, { open: false, dark: 1e4, fresh: 1e4, A: 10 });
    drawing.warm(true); stage.render(); drawing.warm(false);
  }
  if (!reduced && stage && !still) {
    const d = pre.dial();
    if (startIdx === 0 && d) { intro.k = 0; intro.run = 0; intro.x = d.x / view.W; intro.y = d.y / view.H; intro.r = d.r; }
    intro.air = 0.3; intro.lamp.fill(0);
  }
  frame(0);
  gsap.ticker.add(frame);
  await pre.done(gsap, reduced);
  document.body.classList.remove('is-loading');

  // ---------------------------------------------------------------- intro
  introDone = true;
  const big = intro.k < 1;
  lines.intro(gsap, reduced, big ? 0.7 : 0);
  if (stage && !reduced && !still) {
    if (big) {
      gsap.to(intro, { k: 1, duration: 2.4, ease: 'sine.inOut' });
      gsap.to(intro, { run: 1, duration: 2.1, ease: 'power3.inOut', delay: 0.25 });
    }
    // the lamps of the studio come on one after another
    gsap.to(intro, { air: 1, duration: 1.8, ease: 'power1.out', delay: 0.15 });
    [[3, 0.1], [9, 0.3], [5, 0.5], [0, 0.72], [1, 0.84], [2, 0.96], [4, 1.1], [8, 1.2], [6, 0.9], [7, 1.3], [10, 0]].forEach(([i, at]) => {
      const o = { v: 0 }; gsap.to(o, { v: 1, duration: 0.95, delay: at, ease: 'power2.out', onUpdate: () => { intro.lamp[i] = o.v; } });
    });
  }
  copy.intro(performance.now() + (big ? 1050 : still ? -5000 : 0));
  if (stage && startIdx === 0) hud.hint(true);
  if (debug) { Object.assign(debug, { intro, turn, sea, view, guards, drawing, ready: true }); Object.defineProperty(debug, 'state', { get: () => cur }); }
}

boot().catch((err) => {
  console.error(err);
  const cap = document.getElementById('pre-cap');
  if (cap) cap.textContent = 'Что-то пошло не так. Обновите страницу.';
});
