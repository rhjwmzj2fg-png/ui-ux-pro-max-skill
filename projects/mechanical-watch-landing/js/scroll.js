// Smooth scrolling (Lenis), section progress (ScrollTrigger) and a snap controller.
// Pinned zones scrub freely; the stretches between them always come to rest on a section.
// Under reduced motion Lenis is off and CSS scroll-snap (proximity) takes over.
import { SECTIONS } from './config.js';

const easeInOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

export function createScroll({ ScrollTrigger, Lenis, reduced }) {
  const els = SECTIONS.map((s) => document.getElementById(s.id));
  const n = els.length;
  const prog = new Float32Array(n);

  let lenis = null;
  if (!reduced && typeof Lenis === 'function') {
    lenis = new Lenis({ autoRaf: false, smoothWheel: true, syncTouch: false, lerp: 0.09, wheelMultiplier: 0.95 });
    lenis.on('scroll', ScrollTrigger.update);
  }

  const triggers = els.map((el, i) => ScrollTrigger.create({
    trigger: el, start: 'top top', end: 'bottom bottom',
    onUpdate: (self) => { prog[i] = self.progress; },
  }));
  const startOf = (i) => triggers[i].start;
  const endOf = (i) => Math.max(triggers[i].start, triggers[i].end);
  const y = () => (lenis ? lenis.scroll : window.scrollY);
  const vh = () => window.innerHeight;

  function points() {
    const out = [];
    for (let i = 0; i < n; i++) {
      out.push(startOf(i));
      if (endOf(i) - startOf(i) > 2) out.push(endOf(i));
    }
    return out;
  }

  // active section, with hysteresis so a section switches at 60 % in view and back at 40 %
  let active = 0, dir = 1, lastY = 0;
  function computeActive() {
    const cur = y(), h = vh();
    if (Math.abs(cur - lastY) > 0.5) dir = cur > lastY ? 1 : -1;
    lastY = cur;
    let a = active;
    while (a < n - 1 && cur >= startOf(a + 1) - 0.4 * h) a++;
    while (a > 0 && cur < startOf(a) - 0.6 * h) a--;
    active = a;
  }

  // where to rest from a given position and direction
  function targetFor(cur, d) {
    const h = vh();
    for (let i = 0; i < n; i++) {
      const s = startOf(i), e = endOf(i);
      if (cur >= s - 1 && cur <= e + 1) {
        if (e - s < 2) return Math.abs(cur - s) > 1 ? s : null;
        if (cur - s > 1 && cur - s < 0.05 * h) return s;
        if (e - cur > 1 && e - cur < 0.05 * h) return e;
        return null;
      }
      if (i < n - 1 && cur > e && cur < startOf(i + 1)) {
        const ns = startOf(i + 1);
        if (d >= 0) return cur - e > 0.08 * h ? ns : e;
        return ns - cur > 0.08 * h ? e : ns;
      }
    }
    return null;
  }

  let lastScrollAt = 0, lastInputAt = 0, snapping = false, goal = null, locked = false;
  if (lenis) lenis.on('scroll', () => { lastScrollAt = performance.now(); });
  for (const ev of ['wheel', 'touchstart', 'touchmove', 'pointerdown']) {
    addEventListener(ev, () => { lastInputAt = performance.now(); snapping = false; goal = null; }, { passive: true, capture: true });
  }

  function go(target, { immediate = false } = {}) {
    target = Math.max(0, Math.round(target));
    if (!lenis) { window.scrollTo({ top: target, behavior: 'auto' }); return; }
    const dist = Math.abs(target - lenis.scroll);
    snapping = true; goal = target;
    lenis.scrollTo(target, {
      immediate, force: true,
      duration: Math.min(1.7, 0.9 + dist / (vh() * 4)), easing: easeInOut,
      onComplete: () => { snapping = false; goal = null; lastScrollAt = performance.now(); },
    });
  }

  function goTo(i, p = 0, opts) {
    go(startOf(i) + (endOf(i) - startOf(i)) * p, opts);
  }

  function step(d) {
    const pts = points();
    const cur = goal ?? y();
    const t = d > 0 ? pts.find((p) => p > cur + 2) : pts.slice().reverse().find((p) => p < cur - 2);
    if (t !== undefined) go(t);
  }

  addEventListener('keydown', (e) => {
    if (!lenis || locked || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    const t = e.target;
    if (t && (t.isContentEditable || /^(input|textarea|select)$/i.test(t.tagName))) return;
    const k = e.key;
    if (k === ' ' && t && /^(button|a)$/i.test(t.tagName)) return;
    let d = 0;
    if (k === 'ArrowDown' || k === 'PageDown' || (k === ' ' && !e.shiftKey)) d = 1;
    else if (k === 'ArrowUp' || k === 'PageUp' || (k === ' ' && e.shiftKey)) d = -1;
    else if (k === 'Home') { e.preventDefault(); go(0); return; }
    else if (k === 'End') { e.preventDefault(); go(points().at(-1)); return; }
    if (!d) return;
    e.preventDefault();
    lastInputAt = performance.now();
    step(d);
  });

  function tick(now) {
    computeActive();
    if (!lenis || locked || snapping || lenis.isTouching) return;
    if (now - lastScrollAt < 150 || now - lastInputAt < 150) return;
    if (lenis.isScrolling === 'smooth') return;
    const cur = lenis.scroll;
    const t = targetFor(cur, dir);
    if (t !== null && Math.abs(t - cur) > 1) go(t);
  }

  function lock() {
    locked = true;
    if (lenis) lenis.stop(); else document.documentElement.style.overflow = 'hidden';
  }
  function unlock() {
    locked = false;
    if (lenis) lenis.start(); else document.documentElement.style.overflow = '';
  }

  return {
    lenis, prog, tick, go, goTo, step, points, lock, unlock,
    get active() { return active; },
    get atEnd() { return y() >= startOf(n - 1) - 2; },
    refresh() { computeActive(); },
  };
}
