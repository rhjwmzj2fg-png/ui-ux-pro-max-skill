// Turning the watch by hand. A clear pad lies over it and takes the drag; once let go the watch spins on a little and
// then glides back to the pose of its section. A vertical swipe still scrolls the page (touch-action: pan-y, style.css).
import { clamp, smoothstep, DEG } from './util.js';

export function createTurn(pad, { reduced = false, onGrab } = {}) {
  let yaw = 0, pitch = 0, vy = 0, vp = 0;      // degrees, degrees per second
  let ty = 0, tp = 0;                          // where the hand has it
  let id = null, x = 0, y = 0, t = 0, free = 9, perPx = 0.35, used = false;
  const box = { x: 0, y: 0, r: 0 };

  function down(e) {
    if (id !== null || (e.pointerType === 'mouse' && e.button !== 0)) return;
    id = e.pointerId; x = e.clientX; y = e.clientY; t = e.timeStamp; vy = vp = 0; ty = yaw; tp = pitch;
    try { pad.setPointerCapture(id); } catch { /* the pointer is gone already */ }
    pad.classList.add('held');
  }
  function move(e) {
    if (e.pointerId !== id) return;
    const dx = e.clientX - x, dy = e.clientY - y, dt = Math.max(4, e.timeStamp - t) / 1000;
    x = e.clientX; y = e.clientY; t = e.timeStamp;
    ty += dx * perPx; tp += dy * perPx * 0.8;
    const k = 1 - Math.exp(-dt / 0.045);
    vy += ((dx * perPx) / dt - vy) * k; vp += ((dy * perPx * 0.8) / dt - vp) * k;
    if (!used && Math.abs(ty) + Math.abs(tp) > 6) { used = true; if (onGrab) onGrab(); }
  }
  function up(e) {
    if (e.pointerId !== id) return;
    id = null; free = 0; pad.classList.remove('held');
    if (e.timeStamp - t > 90 || e.type === 'pointercancel') vy = vp = 0; // it was held still before it was let go
    vy = clamp(vy, -900, 900); vp = clamp(vp, -400, 400);
  }
  pad.addEventListener('pointerdown', down);
  pad.addEventListener('pointermove', move);
  pad.addEventListener('pointerup', up);
  pad.addEventListener('pointercancel', up);
  pad.addEventListener('lostpointercapture', up);

  // keys: left and right give it a push
  function nudge(d) { free = 0; vy += d * 150; if (reduced) { yaw += d * 30; vy = 0; } used = true; if (onGrab) onGrab(); }

  // dt: seconds; pxmm: pixels per millimetre (the surface should stay under the finger)
  function update(dt, pxmm) {
    perPx = clamp(1 / (Math.max(1, pxmm) * 24 * DEG), 0.12, 0.9);
    if (id !== null) {
      const k = 1 - Math.exp(-dt * 24);
      yaw += (ty - yaw) * k; pitch += (clampPitch(tp) - pitch) * k;
      return;
    }
    if (!yaw && !pitch && !vy && !vp) return;
    free += dt;
    if (Math.abs(yaw) > 180 && Math.abs(vy) < 90) yaw -= 360 * Math.round(yaw / 360); // home by the short way
    if (reduced) { yaw = pitch = vy = vp = 0; return; }
    // first it runs on against a little friction, then a soft spring takes it home
    const w = 2.3, g = smoothstep(0.35, 1.9, free), c = 1.7 + (2 * w - 1.7) * g;
    for (let n = Math.max(1, Math.ceil(dt / 0.012)), h = dt / n; n > 0; n--) {
      vy += (-w * w * g * yaw - c * vy) * h; yaw += vy * h;
      vp += (-w * w * Math.max(g, 0.35) * pitch - 2 * w * vp) * h; pitch += vp * h;
    }
    if (g === 1 && Math.abs(yaw) < 0.02 && Math.abs(pitch) < 0.02 && Math.abs(vy) + Math.abs(vp) < 0.05) yaw = pitch = vy = vp = 0;
  }
  // the further it is tipped, the harder it gets
  function clampPitch(p) { return 62 * Math.tanh(p / 62); }

  // where the pad lies: centre and radius on the screen, css px
  function place(cx, cy, r, on) {
    if (Math.abs(cx - box.x) + Math.abs(cy - box.y) + Math.abs(r - box.r) > 1.5) {
      box.x = cx; box.y = cy; box.r = r;
      pad.style.transform = `translate3d(${(cx - r).toFixed(0)}px, ${(cy - r).toFixed(0)}px, 0)`;
      pad.style.width = pad.style.height = `${(2 * r).toFixed(0)}px`;
    }
    const v = on ? 'auto' : 'none';
    if (pad.style.pointerEvents !== v) pad.style.pointerEvents = v;
  }
  return { update, place, nudge, get yaw() { return yaw; }, get pitch() { return pitch; }, get held() { return id !== null; }, get used() { return used; } };
}
