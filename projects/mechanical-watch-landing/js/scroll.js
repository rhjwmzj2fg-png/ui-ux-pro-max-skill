// Smooth scrolling (Lenis), where the page is, and a snap controller.
// The page is a timeline. A section with `pin` has a hold, a stretch where its content scrubs; the
// others are a single stop. Between two holds lies a transition one viewport long, which is never
// left half done: a wheel turn or a key press inside one plays it to the end at once (the rest of
// that gesture is swallowed, a turn the other way sends it back), and a touch that lets go inside
// one finishes it as soon as the page is still. A jump past the next section fades through a veil
// instead of rushing through everything in between.
// Under reduced motion Lenis is off and CSS scroll-snap (proximity) takes over.
import { SECTIONS, TRANSITION_TIME } from './config.js';

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
// cubic Hermite from 0 to 1 that leaves with slope m0 (the speed the page already has) and comes to rest
const hermite = (m0) => (s) => (s * s * s - 2 * s * s + s) * m0 + s * s * (3 - 2 * s);

export function createScroll({ ScrollTrigger, Lenis, reduced, veil, onJump }) {
  const els = SECTIONS.map((s) => document.getElementById(s.id));
  const n = els.length;

  let snapping = false, snapDir = 0, goal = null, swallowAt = 0, locked = false;
  let lenis = null;
  if (!reduced && typeof Lenis === 'function') {
    lenis = new Lenis({
      autoRaf: false, smoothWheel: true, syncTouch: false, lerp: 0.085, wheelMultiplier: 0.9,
      virtualScroll: ({ deltaY, event }) => {
        if (!event.type.includes('wheel')) return true;
        lastWheelAt = performance.now();
        if (!snapping && lastWheelAt - swallowAt > 220) return true;
        // a snap is playing, or its gesture is still coming in (a trackpad's inertia)
        if (event.cancelable) event.preventDefault();
        const d = Math.sign(deltaY);
        if (snapping && d && d !== snapDir && !jumping) reverse();
        else swallowAt = lastWheelAt;
        return false;
      },
    });
    lenis.on('scroll', ScrollTrigger.update);
  }

  const triggers = els.map((el) => ScrollTrigger.create({ trigger: el, start: 'top top', end: 'bottom bottom' }));
  const startOf = (i) => triggers[i].start;
  const endOf = (i) => Math.max(triggers[i].start, triggers[i].end);
  const y = () => (lenis ? lenis.animatedScroll : window.scrollY);
  const vh = () => window.innerHeight;
  const maxY = () => Math.max(0, document.documentElement.scrollHeight - vh());

  // where a scroll position falls: section i at progress p of its hold (u = 0), or u of the way
  // through the transition from section i to i + 1
  const loc = { i: 0, p: 0, u: 0 };
  function locate(pos, out = loc) {
    for (let i = 0; i < n; i++) {
      const s = startOf(i), e = endOf(i);
      if (pos <= e || i === n - 1) {
        if (pos >= s - 0.5 || i === 0) { out.i = i; out.p = e - s > 1 ? clamp((pos - s) / (e - s), 0, 1) : 0; out.u = 0; return out; }
        const pe = endOf(i - 1);
        out.i = i - 1; out.p = 1; out.u = clamp((pos - pe) / Math.max(1, s - pe), 0, 1);
        return out;
      }
    }
    return out;
  }
  // a segment index: the hold of section i is 2i, the transition after it 2i + 1
  const seg = (pos) => { const l = locate(pos, {}); return 2 * l.i + (l.u > 0 ? 1 : 0); };

  function points() {
    const out = [];
    for (let i = 0; i < n; i++) {
      out.push(startOf(i));
      if (endOf(i) - startOf(i) > 2) out.push(endOf(i));
    }
    return out;
  }

  // ---------------------------------------------------------------- input
  let lastScrollAt = 0, lastInputAt = 0, lastWheelAt = 0, lastKeyAt = 0, touching = false;
  if (lenis) lenis.on('scroll', () => { lastScrollAt = performance.now(); });
  else addEventListener('scroll', () => { lastScrollAt = performance.now(); }, { passive: true });
  addEventListener('touchstart', () => { touching = true; lastInputAt = performance.now(); cancel(); }, { passive: true, capture: true });
  const untouch = () => { touching = false; lastInputAt = performance.now(); };
  addEventListener('touchend', untouch, { passive: true, capture: true });
  addEventListener('touchcancel', untouch, { passive: true, capture: true });
  addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse') { lastInputAt = performance.now(); if (!jumping) cancel(); } }, { passive: true, capture: true });

  function cancel() {
    if (jumping) return;
    snapping = false; goal = null; snapDir = 0;
  }

  // speed of the page, px/s
  let vel = 0, lastY = 0, dir = 1;
  function track(dt) {
    const cur = y();
    if (dt > 0) vel += ((cur - lastY) / dt - vel) * 0.5;
    if (Math.abs(cur - lastY) > 0.5) dir = cur > lastY ? 1 : -1;
    lastY = cur;
  }

  // ---------------------------------------------------------------- moving
  // the time a move takes: a transition gets its own (TRANSITION_TIME), a move inside a hold one
  // that grows with the distance
  function durationFor(from, to) {
    const a = locate(from, {}), b = locate(to, {});
    const dist = Math.abs(to - from);
    let d = clamp(0.8 + (dist / vh()) * 0.45, 0.9, 1.7);
    if (Math.abs(seg(from) - seg(to)) <= 2 && (a.u > 0 || b.u > 0 || a.i !== b.i)) {
      // through (part of) the transition after section t: its own time, for the part covered
      const t = Math.min(a.i, b.i), len = Math.max(1, startOf(t + 1) - endOf(t));
      const covered = Math.min(1, Math.abs(clamp(to, endOf(t), startOf(t + 1)) - clamp(from, endOf(t), startOf(t + 1))) / len);
      d = Math.max(d, (TRANSITION_TIME[t] || d) * (0.4 + 0.6 * covered));
    }
    return d;
  }

  function go(target, { v0 = 0, immediate = false } = {}) {
    target = clamp(Math.round(target), 0, maxY());
    if (!lenis) { window.scrollTo({ top: target, behavior: 'auto' }); return; }
    const from = lenis.animatedScroll, dist = target - from;
    if (Math.abs(dist) < 1) { snapping = false; goal = null; return; }
    snapping = true; goal = target; snapDir = Math.sign(dist);
    const D = durationFor(from, target);
    const m0 = clamp((v0 * D) / dist, -1.2, 2.6);
    lenis.scrollTo(target, {
      immediate, force: true, duration: D, easing: hermite(m0),
      onComplete: () => {
        if (goal !== target) return;
        snapping = false; goal = null; snapDir = 0;
        swallowAt = lastScrollAt = performance.now();
      },
    });
  }

  // a wheel turn against a playing snap: back to where it came from, from the speed it has
  function reverse() {
    const cur = y(), l = locate(cur, {});
    let t = null;
    if (l.u > 0) t = snapDir > 0 ? endOf(l.i) : startOf(l.i + 1);
    else t = snapDir > 0 ? (l.p > 0 ? startOf(l.i) : endOf(Math.max(0, l.i - 1))) : endOf(l.i);
    swallowAt = performance.now();
    go(t, { v0: vel });
  }

  // far moves fade the page out, move at once and fade it back in
  let jumping = false;
  async function jump(target) {
    if (!lenis || !veil || !veil.animate) { go(target, { immediate: true }); if (onJump) onJump(); return; }
    jumping = true; snapping = true; goal = target;
    const fade = (to, ms) => veil.animate([{ opacity: getComputedStyle(veil).opacity }, { opacity: to }],
      { duration: ms, easing: 'cubic-bezier(.4, 0, .2, 1)', fill: 'forwards' }).finished.catch(() => {});
    await fade(1, 320);
    lenis.scrollTo(clamp(Math.round(target), 0, maxY()), { immediate: true, force: true });
    if (onJump) onJump();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    await fade(0, 620);
    jumping = false; snapping = false; goal = null;
    swallowAt = lastScrollAt = performance.now();
  }

  function goTo(i, p = 0, opts = {}) {
    const target = startOf(i) + (endOf(i) - startOf(i)) * p;
    if (opts.immediate) { go(target, { immediate: true }); return; }
    if (Math.abs(seg(goal ?? y()) - seg(target)) > 2) jump(target);
    else go(target, { v0: vel });
  }

  function step(d) {
    const pts = points();
    const cur = goal ?? y();
    const t = d > 0 ? pts.find((p) => p > cur + 2) : pts.slice().reverse().find((p) => p < cur - 2);
    if (t !== undefined) go(t, { v0: goal === null ? vel : 0 });
  }

  addEventListener('keydown', (e) => {
    if (!lenis || locked || jumping || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    const t = e.target;
    if (t && (t.isContentEditable || /^(input|textarea|select)$/i.test(t.tagName))) return;
    const k = e.key;
    if (k === ' ' && t && /^(button|a)$/i.test(t.tagName)) return;
    let d = 0;
    if (k === 'ArrowDown' || k === 'PageDown' || (k === ' ' && !e.shiftKey)) d = 1;
    else if (k === 'ArrowUp' || k === 'PageUp' || (k === ' ' && e.shiftKey)) d = -1;
    else if (k === 'Home') { e.preventDefault(); goTo(0); return; }
    else if (k === 'End') { e.preventDefault(); goTo(n - 1); return; }
    if (!d) return;
    e.preventDefault();
    lastKeyAt = lastInputAt = performance.now();
    step(d);
  });

  // ---------------------------------------------------------------- snapping
  let frozen = false; // ?debug: no snapping, to look at a transition half way
  function tick(now, dt) {
    track(dt);
    if (!lenis || locked || snapping || touching || frozen) return;
    const cur = y(), l = locate(cur, {});
    if (l.u > 0) {
      const s = endOf(l.i), e = startOf(l.i + 1);
      if (cur <= s + 1 || cur >= e - 1) return;
      // a wheel or a key took the page in: play the transition through, from the speed it has
      if (now - lastWheelAt < 400 || now - lastKeyAt < 400) { go(dir > 0 ? e : s, { v0: vel }); return; }
      // a touch let go inside it: once the page is still, finish it the way it was going
      if (now - lastScrollAt < 90) return;
      const f = l.u;
      go(dir >= 0 ? (f > 0.08 ? e : s) : (f < 0.92 ? s : e));
      return;
    }
    // just inside a hold: settle onto its end once the page has stopped
    if (now - lastScrollAt < 160 || now - lastInputAt < 160 || lenis.isScrolling === 'smooth') return;
    const s = startOf(l.i), e = endOf(l.i), h = vh();
    if (e - s < 2) { if (Math.abs(cur - s) > 1) go(s); return; }
    if (cur - s > 1 && cur - s < 0.05 * h) go(s);
    else if (e - cur > 1 && e - cur < 0.05 * h) go(e);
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
    lenis, tick, go, goTo, step, points, locate, lock, unlock, y,
    get atEnd() { return y() >= startOf(n - 1) - 2; },
    get busy() { return jumping; },
    freeze(v) { frozen = !!v; },
  };
}
