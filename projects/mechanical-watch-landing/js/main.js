// Entry point: builds the scene, wires scroll and interface, runs a single loop on the GSAP ticker.
import * as THREE from 'three';
import { createStage } from './stage.js';
import { createMaterials } from './materials.js';
import { buildWatch, DIM } from './watch.js';
import { createCalibre } from './calibre.js';
import { SECTIONS, sectionState, blendState } from './config.js';
import { clamp01 } from './geom.js';
import { createLines } from './lines.js';
import { createScroll } from './scroll.js';
import { createLabels } from './labels.js';
import { createSound } from './sound.js';
import { preloader, createReveal, hud as createHud, overlays, fullscreen, stopwatch, clockText, toast } from './ui.js';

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
const isTall = () => innerWidth <= 760 || innerWidth / innerHeight < 0.8;
const isShort = () => !isTall() && innerHeight <= 520; // phones in landscape
const cssPx = (name, fallback) => parseFloat(getComputedStyle(document.documentElement).getPropertyValue(name)) || fallback;

async function boot() {
  const pre = preloader();
  if (!gsap || !ScrollTrigger || !SplitText) { pre.fail('Не удалось загрузить скрипты страницы'); return; }
  gsap.registerPlugin(ScrollTrigger, SplitText);
  gsap.ticker.lagSmoothing(0);
  pre.set(0.04);

  // fonts first, so lines are split on the final metrics
  await Promise.race([document.fonts ? document.fonts.ready : null, new Promise((r) => setTimeout(r, 2500))]);
  pre.set(0.1);

  const canvas = $('gl');
  const scroll = createScroll({ ScrollTrigger, Lenis, reduced });
  const reveal = createReveal(gsap, SplitText, reduced);
  const lines = createLines($('lines'));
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
    stage.initShadow(M.shadowBlob);
    pre.set(0.24, 'Корпус и браслет'); await nextFrame();
    watch = buildWatch(M);
    watch.root.rotation.order = 'YXZ';
    stage.scene.add(watch.root);
    pre.set(0.3, 'Загрузка калибра'); await nextFrame();
    cal = await createCalibre(M, { url: GLB_URL, dracoPath: DRACO_PATH, onProgress: (f) => pre.set(0.3 + 0.52 * f) });
    watch.calibreMount.add(cal.root);
    watch.root.traverse((o) => { if (o.isMesh && !/Sapphire|Glint/.test(o.name)) o.layers.enable(1); });
    if (cal.source === 'glb') $('credit').textContent = 'Модель калибра 6497-1: Steen Winther, GrabCAD';
  } else {
    document.body.classList.add('no-webgl');
    canvas.hidden = true;
  }
  const debug = /[?&]debug\b/.test(location.search) ? (window.__abysse = { THREE, stage, watch, cal, scroll, override: null }) : null;

  // ---------------------------------------------------------------- layout
  const view = { W: 1, H: 1, hdr: 64, hud: 76, pad: 16 };
  const secs = [...document.querySelectorAll('main > .sec')];
  const guards = secs.map(() => ({ gX0: 0, gX1: 0, gY: 0, bT: 0, bB: 1 }));
  // where each section's copy block sits while that section is on screen (viewport fractions).
  // Portrait screens also get a band (bT..bB) for the 3D: between the header, or a copy block at
  // the top, and the copy block, or the spec row, at the bottom.
  function measureGuards() {
    secs.forEach((sec, i) => {
      const copy = sec.querySelector('.copy');
      if (!copy) return;
      const box = (sec.querySelector('.pin') || sec).getBoundingClientRect(), r = copy.getBoundingClientRect();
      const g = guards[i], top = r.top - box.top, bottom = r.bottom - box.top;
      g.gX0 = (r.left - box.left) / view.W;
      g.gX1 = (r.right - box.left) / view.W;
      g.gY = (bottom + 26) / view.H;
      if (top < view.H * 0.4) {
        const low = sec.querySelector('.specs');
        g.bT = (bottom + 14) / view.H;
        if (i === 0) document.documentElement.style.setProperty('--band-top', `${Math.round(bottom + 14)}px`);
        g.bB = ((low ? low.getBoundingClientRect().top - box.top : view.H - view.hud) - 14) / view.H;
      } else {
        g.bT = (view.hdr + 10) / view.H;
        g.bB = (top - 10) / view.H;
      }
    });
  }
  function resize() {
    const r = canvas.getBoundingClientRect();
    view.W = Math.max(1, Math.round(r.width || innerWidth));
    view.H = Math.max(1, Math.round(r.height || innerHeight));
    const tall = isTall();
    view.hdr = cssPx('--hdr', tall ? 56 : 64); view.hud = cssPx('--hud', tall ? 64 : 76);
    view.pad = Math.min(72, Math.max(16, view.W * 0.044));
    if (stage) stage.setSize(view.W, view.H);
    lines.resize(view.W, view.H);
    labels.measure(view.W, view.H);
    measureGuards();
  }
  resize();
  addEventListener('resize', resize);

  // ---------------------------------------------------------------- state
  const ctx = { t: 0, tall: isTall(), short: isShort(), motion: !reduced, guards };
  const blend = { k: 1 };
  let active = -1, cur = null, from = null, introDone = false;
  const scratch = {};
  const hud = createHud((up) => (up ? scroll.go(0) : scroll.step(1)));

  function setActive(a) {
    if (a === active) return;
    const prev = active;
    active = a;
    if (cur) {
      from = { ...cur };
      blend.k = 0;
      gsap.killTweensOf(blend);
      gsap.to(blend, { k: 1, duration: reduced ? 0 : 1.2, ease: 'power3.inOut' });
    }
    if (introDone) {
      if (prev >= 0) reveal.hide(prev);
      reveal.show(a);
      history.replaceState(null, '', `#${SECTIONS[a].id}`);
    }
    hud.set(a, a === SECTIONS.length - 1);
  }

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

  function applyScene(s, T, dt) {
    const { W, H } = view;
    const cam = stage.camera, root = watch.root;
    root.rotation.set((s.rx + ptr.y * 3) * DEG, (s.ry + ptr.x * 4.5) * DEG, s.rz * DEG);
    watch.setExplode(s.e3, s.away);
    cal.setExplode(s.e4);
    watch.setGlint(s.glintPos, s.glintI);
    const hands = watch.setTime(T);
    minuteCW = (hands.min / 60) * TAU;
    clock(hands.date);
    cal.update(T);
    root.updateMatrixWorld(true);
    stage.scene.environmentRotation.y = s.envRot;

    // camera orbits a look point fixed to the watch; frame height sets the distance
    look.set(s.lx, s.ly, s.lz).applyMatrix4(root.matrixWorld);
    let fh = Math.max(s.fh, s.fw / (W / H)), ox = s.ox, oy = s.oy;
    if (!ctx.tall && s.fr > 0.5) {
      // narrow desktop screens: keep the object (radius fr, mm) between the copy and the right edge,
      // or the calibre labels; shift it first, shrink it if it still does not fit
      const x0 = s.gX1 * W + 36, x1 = W - view.pad - (labels.colW + 48) * clamp01(s.labels * 2 - 1);
      let pxmm = H / fh;
      if (2 * s.fr * pxmm > x1 - x0) { pxmm = Math.max(1e-3, (x1 - x0) / (2 * s.fr)); fh = H / pxmm; }
      const r = s.fr * pxmm, cx = (0.5 + ox) * W;
      if (cx - r < x0) ox = (x0 + r) / W - 0.5;
      else if (cx + r > x1) ox = (x1 - r) / W - 0.5;
    } else if (ctx.tall && s.fy > 0.5) {
      // portrait: centre the object (half-height fy, half-width fr, mm) in the free band, shrinking
      // it to fit; the calibre labels take a column on the left; oy is a fine offset from the centre
      const y0 = s.bT * H, y1 = Math.max(y0 + 60, s.bB * H);
      const x0 = view.pad + (labels.colW + 22) * clamp01(s.labels * 2 - 1), x1 = W - view.pad * 0.5;
      const lim = Math.min((y1 - y0) / (2 * s.fy), s.fr > 0.5 ? (x1 - x0) / (2 * s.fr) : Infinity);
      let pxmm = H / fh;
      if (pxmm > lim) { pxmm = Math.max(1e-3, lim); fh = H / pxmm; }
      oy += 0.5 - (y0 + y1) / (2 * H);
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
      labelLow = labels.update(pts, cal.sep, s.labels, { tall: ctx.tall, compact: ctx.tall || ctx.short, top: view.hdr + (ctx.short ? 12 : 20), bottom: ctx.tall ? s.bB * H : H - view.hud - 16, pad: view.pad });
    } else { labels.hide(); labelLow = -1; }

    // layer list follows the parts
    for (let i = 0; i < layerParts.length; i++) {
      const on = active === 2 && watch.partT[layerParts[i]] > 0.5;
      if (on !== layerOn[i]) { layerOn[i] = on; layerLis[i].classList.toggle('on', on); }
    }
  }

  function frame(time) {
    const now = performance.now();
    const dt = Math.min(0.1, (now - lastT) / 1000); lastT = now;
    if (scroll.lenis) scroll.lenis.raf(now);
    scroll.tick(now);
    setActive(scroll.active);
    ctx.t = time; ctx.tall = isTall(); ctx.short = isShort();
    if (parallax) {
      const k = 1 - Math.exp(-dt * 3.2);
      ptr.x += (ptr.tx - ptr.x) * k; ptr.y += (ptr.ty - ptr.y) * k;
    }
    const target = sectionState(active, scroll.prog[active], ctx);
    cur = blend.k >= 1 ? target : blendState(from, target, blend.k, scratch);
    if (debug && debug.override) cur = Object.assign({}, cur, debug.override);
    const T = (performance.timeOrigin + now) / 1000;
    if (stage) {
      applyScene(cur, T, dt);
      stage.render();
      stage.adapt(now);
    } else {
      clock(new Date());
    }
    lines.update(cur, ptr.x * 16 * 0.3, ptr.y * 12 * 0.3, ctx.tall ? -1 : labelLow);
    chrono.paint();
    sound.update(T);
  }

  // ---------------------------------------------------------------- warm-up
  const startIdx = Math.max(0, SECTIONS.findIndex((s) => `#${s.id}` === location.hash));
  ScrollTrigger.refresh();
  if (startIdx > 0) scroll.goTo(startIdx, 0, { immediate: true });
  scroll.refresh();
  setActive(scroll.active);
  cur = sectionState(active, scroll.prog[active], ctx);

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
  if (active === 0) reveal.intro(); else reveal.show(active);
}

boot().catch((err) => {
  console.error(err);
  const cap = document.getElementById('pre-cap');
  if (cap) cap.textContent = 'Что-то пошло не так. Обновите страницу.';
});
