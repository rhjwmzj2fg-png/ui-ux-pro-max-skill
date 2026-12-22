// The background: three lines that are the cut edges of paper sheets lying on each other. Geometry
// comes from the blended section state, so a layout change morphs together with the camera;
// explode, drift and parallax are applied on top. While the watch comes apart the sheets lift off
// each other: the shadows grow longer and softer and the two junctions glide apart along A, but
// the lines stay closed.
//   The sheet above A (top left) lies on top of everything. Under A lie the two lower sheets, which
//   B divides; the one left of B lies on the one right of it. The wedge between C and A is a sheet
//   under the top one. Every upper sheet casts a soft shadow on the one below (a tight contact
//   shadow, a long fall-off, and the lower sheets of A are a shade darker overall) and catches a thin
//   highlight along its edge. B and C run in under A: A's shadow falls across their ends.
// Paint order (index.html): B's shadow, B, A's and C's shadows, highlights, A and C.
const M = 72; // how far line ends run past the viewport edge, px
const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const f1 = (v) => Math.round(v * 10) / 10;
// soft clamp of y into [l, h]: a softplus knee about K px wide, so a line eases onto a limit
const K = 8;
const sp = (z) => (z > 20 * K ? z : z < -20 * K ? 0 : K * Math.log1p(Math.exp(z / K)));
const clampS = (y, l, h) => {
  if (h <= l) return (l + h) / 2;
  const v = l + sp(y - l);
  return h - sp(h - v);
};

// error function (Abramowitz-Stegun 7.1.26), for the blurred edge of a contact shadow
function erf(x) {
  const s = Math.sign(x); x = Math.abs(x);
  const t = 1 / (1 + 0.3275911 * x);
  const y = 1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
  return s * y;
}
// shadow strength against the distance from the edge (px): a contact shadow under the edge, blurred
// over sigma px, a long fall-off over a fraction of the gradient's length, and a tint that stays
const PROFILE = {
  l: { contact: 0.3, sigma: 4.5, amb: 0.17, fall: 0.2, base: 0.055 }, // A: the main fold
  r: { contact: 0.25, sigma: 4, amb: 0.12, fall: 0.24, base: 0 }, // C onto the wedge
  b: { contact: 0.2, sigma: 3.5, amb: 0.1, fall: 0.26, base: 0 }, // B: the left lower sheet onto the right one
};
const SHADE = '#56634F'; // a deep shade of the page green
const DIST = [0, 1, 2.5, 4.5, 7, 10.5, 15, 21, 29, 40, 55, 75, 100, 135, 180, 240, 320, 420];

export function createLines(svg) {
  const q = (id) => svg.querySelector('#' + id);
  const A = q('ln-a'), B = q('ln-b'), C = q('ln-c');
  const HA = q('hl-a'), HB = q('hl-b'), HC = q('hl-c');
  const SL = q('sh-l'), SR = q('sh-r'), SB = q('sh-b');
  const GL = q('sg-l'), GR = q('sg-r'), GB = q('sg-b');
  const shades = [...svg.querySelectorAll('.shades')];
  let W = 1, H = 1;
  let hud = null; // wide layouts: the HUD counter's and section name's boxes with a margin, px
  let hudD = 0; // A's shift off them, eased over time (the side it passes them on can flip)
  const len = { l: 300, r: 220, b: 180 };
  const last = new Float32Array(24).fill(NaN);
  const memo = {};

  // gradient stops for a profile over a gradient `length` px long
  function stops(grad, p, length) {
    if (!grad) return;
    while (grad.firstChild) grad.firstChild.remove();
    const NS = 'http://www.w3.org/2000/svg';
    const ds = DIST.filter((d) => d < length).concat([length]);
    for (const d of ds) {
      const t = d / length;
      const contact = p.contact * 0.5 * (1 + erf((2 - d) / (p.sigma * Math.SQRT2)));
      const amb = p.amb * Math.exp(-d / (p.fall * length)) * (1 - t * t);
      const st = document.createElementNS(NS, 'stop');
      st.setAttribute('offset', t.toFixed(4));
      st.setAttribute('stop-color', SHADE);
      st.setAttribute('stop-opacity', Math.min(0.6, contact + amb + p.base).toFixed(3));
      grad.appendChild(st);
    }
  }

  function resize(w, h) {
    W = w; H = h;
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
    len.l = Math.round(Math.min(0.44 * H, 0.34 * (W + H)));
    len.r = Math.round(Math.min(0.3 * H, 0.24 * (W + H)));
    len.b = Math.round(Math.min(0.24 * H, 0.19 * (W + H)));
    stops(GL, PROFILE.l, len.l); stops(GR, PROFILE.r, len.r); stops(GB, PROFILE.b, len.b);
  }

  function put(el, i, x1, y1, x2, y2) {
    if (!el) return;
    const v = [x1, y1, x2, y2];
    for (let k = 0; k < 4; k++) {
      const r = f1(v[k]);
      if (r !== last[i + k]) {
        last[i + k] = r;
        el.setAttribute(['x1', 'y1', 'x2', 'y2'][k], r);
      }
    }
  }
  // attribute writes only when the rounded value changed
  function attr(el, key, name, value) {
    if (!el || memo[key] === value) return;
    memo[key] = value;
    el.setAttribute(name, value);
  }
  function poly(el, key, pts) {
    if (!el) return;
    attr(el, key, 'd', pts.length < 3 ? 'M0 0Z' : 'M' + pts.map((p) => `${f1(p[0])} ${f1(p[1])}`).join('L') + 'Z');
  }
  function grad(el, key, x1, y1, x2, y2) {
    if (!el) return;
    attr(el, key + 'x1', 'x1', f1(x1)); attr(el, key + 'y1', 'y1', f1(y1));
    attr(el, key + 'x2', 'x2', f1(x2)); attr(el, key + 'y2', 'y2', f1(y2));
  }
  // the part of a convex polygon on the side n points to of the line through (qx, qy)
  function clipHalf(pts, qx, qy, nx, ny) {
    const out = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length];
      const da = (a[0] - qx) * nx + (a[1] - qy) * ny, db = (b[0] - qx) * nx + (b[1] - qy) * ny;
      if (da >= 0) out.push(a);
      if ((da >= 0) !== (db >= 0)) { const t = da / (da - db); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
    }
    return out;
  }

  // how far a point runs along (dx, dy) before it leaves the viewport, px (below zero: it is outside already)
  const beyond = (x, y, dx, dy) => Math.min(dx > 0 ? (W - x) / dx : dx < 0 ? x / -dx : Infinity, dy > 0 ? (H - y) / dy : dy < 0 ? y / -dy : Infinity);

  // s: blended state; px, py: parallax shift in px (already scaled to 0.3 of the watch); the start
  // of B, on the lower sheets, follows at 0.6 of that, so the layers shift against each other.
  // below: bottom of the calibre label column (px, -1 if none), C starts under it.
  // colR: right edge of the portrait label column (px). dt: seconds since the last frame (-1: no
  // easing). Returns the lowest point of the lines over x 0..colR, the portrait label column
  // starts under it.
  function update(s, px = 0, py = 0, below = -1, colR = 0, dt = -1) {
    const a0x = s.A0x * W, a1x = s.A1x * W;
    let a0y = s.A0y * H, a1y = s.A1y * H;
    const yAt = (x) => a0y + ((a1y - a0y) * (x - a0x)) / (a1x - a0x || 1);
    // wide: keep A under the copy block: move it down, parallel, but never past the start of B.
    // In a transition gw weighs the hold (config.js)
    let floorA = -Infinity; // how high A may come back up under the copy block
    const gw = s.gw === undefined ? 1 : s.gw;
    if (s.gY > 0 && gw > 0) {
      const free = Math.min(yAt(s.gX0 * W), yAt(s.gX1 * W));
      const lift = (s.gY * H - free) * gw;
      floorA = free + Math.max(0, lift) - 17; // 9 px under it (main.js gives gY 26)
      if (lift > 0) {
        const d = Math.min(lift, Math.max(0, s.By * H - 14 - yAt(s.Bx * W)));
        a0y += d; a1y += d;
      }
    }
    // and clear of the HUD counter in the bottom left corner, over it or under it, whichever is the
    // smaller shift that the copy block above and B's start below allow. B rising from the bottom
    // edge starts right of the counter. The side can flip as the layouts blend, so the shift eases
    // over a few frames instead of jumping (the line glides across the counter, briefly).
    let bSx = s.Bx * W;
    const wideHud = hud && !(s.lh > 0);
    if (wideHud && s.By * H > hud[0].t) bSx = Math.max(bSx, hud[0].r + 6);
    let want = 0;
    if (wideHud) {
      const y0 = a0y, y1 = a1y;
      for (const bx of hud) { // the counter, then the section name on the right
        const yl = yAt(bx.l), yr = yAt(bx.r);
        const up = Math.max(yl, yr) - bx.t, down = bx.b - Math.min(yl, yr);
        if (up > 0 && down > 0) {
          const roomUp = floorA > -Infinity ? Math.max(0, Math.min(yAt(s.gX0 * W), yAt(s.gX1 * W)) - floorA) : Infinity;
          const roomDown = Math.max(0, s.By * H - 14 - yAt(bSx));
          const d = up <= roomUp && (up <= down || down > roomDown) ? -up : down <= roomDown ? down : 0;
          a0y += d; a1y += d; want += d;
        }
      }
      a0y = y0; a1y = y1;
    }
    hudD = dt < 0 ? want : hudD + (want - hudD) * (1 - Math.exp(-dt * 9));
    a0y += hudD; a1y += hudD;
    // portrait: the copy runs across the screen, so all three lines keep to the band between the
    // header (or the hero's name) and the copy (or the hero's specs). A is straight, so holding its
    // ends at the screen edges inside the band holds all of it; B starts under A on the left edge
    // and C over it on the right edge, each with room to spare. Soft clamps, so a line that meets
    // the band eases onto it instead of stopping dead.
    const lo = Math.max(s.lh || 0, s.lo || 0) * H, hi = (s.hi === undefined ? 1 : s.hi) * H;
    const band = lo > 0 || hi < H;
    const gapB = Math.max(18, 0.03 * H), gapC = gapB, edge = 6, lx0 = Math.max(0, s.lxp || 0);
    let bSy = s.By * H, cSy = s.Cy * H;
    if (band) {
      const bL = s.Bx * W < 2, cR = s.Cx * W > W - 2;
      const yL = clampS(yAt(0), lo + edge, hi - edge - (bL ? gapB : 0));
      const yR = clampS(yAt(W), lo + edge + (cR ? gapC : 0), hi - edge);
      a0y = yL + ((yR - yL) * a0x) / W; a1y = yL + ((yR - yL) * a1x) / W;
      // the explode pushes the starts up to 18 px off A
      bSy = clampS(bSy, yAt(s.Bx * W) + gapB, hi - edge - 18 * lx0);
      cSy = clampS(cSy, lo + edge + 18 * lx0, yAt(s.Cx * W) - gapC);
    }
    // wide hero: C runs between the giant name and the specs block under it while they are on
    // screen (sw weighs them in a transition): over both ends of the specs, under the right end of
    // the name (C falls to the left, so that is where it comes nearest). The specs win if both
    // cannot be had. C is straight, from its start on the right edge to its tip on A.
    if (s.sT < 1 && !(s.lh > 0)) {
      const cap = s.sT * H - 10, cx = s.Cx * W;
      const tx = a0x + (a1x - a0x) * s.Ct, ty = yAt(tx);
      // the start that puts C at height y over x
      const at = (x, y) => {
        const f = (cx - x) / Math.max(1, cx - tx);
        return f >= 0 && f < 0.95 ? (y - ty * f) / (1 - f) : NaN;
      };
      const hiS = Math.min(at(s.sL * W, cap), at(s.sR * W, cap)) || Infinity;
      const loS = s.nB > 0 ? at(s.nR * W, s.nB * H + 10) || -Infinity : -Infinity;
      const want = cSy > hiS ? hiS : cSy < loS ? Math.min(loS, hiS) : cSy;
      cSy += (want - cSy) * (s.sw === undefined ? 1 : s.sw);
    }
    let dx = a1x - a0x, dy = a1y - a0y;
    const L = Math.hypot(dx, dy) || 1;
    dx /= L; dy /= L;
    const nx = -dy, ny = dx;
    const drift = s.drift || 0, lx = Math.max(0, s.lxp || 0);

    // A slides along itself in time with the hero sway. Its ends lie on the viewport's edges in every
    // section; between two sections they cut the corner, so each end runs on until it is off screen
    const sa = 16 * drift;
    const p0x = a0x - dx * (M - sa) + px, p0y = a0y - dy * (M - sa) + py;
    const run = Math.max(M, beyond(a1x, a1y, dx, dy) + 40) + sa;
    const p1x = a1x + dx * run + px, p1y = a1y + dy * run + py;
    put(A, 0, p0x, p0y, p1x, p1y);

    // B and C end on A. Their junctions glide along A in opposite directions: with the sway, and
    // away from each other while the watch comes apart (part, px).
    // minY: lowest the start may sit after the explode spread (C keeps under the calibre labels)
    const side = (sx, sy, t, phase, el, i, depth, part, minY = -Infinity) => {
      const slide = 10 * phase + part * lx;
      const tx = a0x + (a1x - a0x) * t + dx * slide, ty = a0y + (a1y - a0y) * t + dy * slide;
      const sgn = Math.sign((sx - a0x) * nx + (sy - a0y) * ny) || 1;
      const spread = 18 * lx * sgn;
      sy = Math.max(sy, minY - ny * spread);
      const ex = tx + px, ey = ty + py;
      // the start always runs off screen, however far the spread moved it: walk back from it to
      // the first viewport edge the line meets
      const ox = sx + nx * spread + px * depth, oy = sy + ny * spread + py * depth;
      let vx = ex - ox, vy = ey - oy;
      const lv = Math.hypot(vx, vy) || 1;
      vx /= lv; vy /= lv;
      const tX = vx > 0 ? (ox + 4) / vx : vx < 0 ? (W + 4 - ox) / -vx : Infinity;
      const tY = vy > 0 ? (oy + 4) / vy : vy < 0 ? (H + 4 - oy) / -vy : Infinity;
      const ext = Math.max(M, Math.min(tX, tY) + 2);
      const bx = ox - vx * ext, by = oy - vy * ext;
      put(el, i, bx, by, ex, ey);
      // across the line, towards A's far end: the side of the sheet that lies lower
      let kx = -vy, ky = vx;
      if (kx * dx + ky * dy < 0) { kx = -kx; ky = -ky; }
      return { bx, by, ex, ey, kx, ky, sgn };
    };
    const glide = 0.06 * L;
    const b = side(bSx, bSy, s.Bt, drift, B, 4, 0.6, -glide);
    let minY = -Infinity;
    if (below > 0) {
      // under the label column, but still on its side of A
      const yA = a0y + ((a1y - a0y) * (s.Cx * W - a0x)) / (a1x - a0x || 1);
      minY = Math.min(s.Cy * H + Math.max(0, below + 22 - s.Cy * H) * clamp01(s.labels || 0), yA - 24);
    }
    const c = side(s.Cx * W, cSy, s.Ct, -drift, C, 8, 1, glide, minY);

    // the highlights: a hairline along each upper sheet's edge
    const lnx = nx * b.sgn, lny = ny * b.sgn; // from A into the lower sheets
    const h = 1.6;
    put(HA, 12, p0x - lnx * h, p0y - lny * h, p1x - lnx * h, p1y - lny * h);
    put(HB, 16, b.bx - b.kx * h, b.by - b.ky * h, b.ex - b.kx * h, b.ey - b.ky * h);
    put(HC, 20, c.bx - c.kx * h, c.by - c.ky * h, c.ex - c.kx * h, c.ey - c.ky * h);

    const D = 3 * (W + H);
    const qx = p0x, qy = p0y; // a point of A as drawn
    const lift = 1 + 0.55 * lx, fl = len.l * lift, fr = len.r * lift, fb = len.b * lift; // the reach of the shadows

    // A: everything on B's side of A, the lower sheets
    poly(SL, 'l', [
      [qx - dx * D, qy - dy * D], [qx + dx * D, qy + dy * D],
      [qx + dx * D + lnx * D, qy + dy * D + lny * D], [qx - dx * D + lnx * D, qy - dy * D + lny * D],
    ]);
    grad(GL, 'gl', qx, qy, qx + lnx * fl, qy + lny * fl);

    // C and B: a strip along the line, w px wide, on the lower sheet's side. Its end runs from the
    // tip parallel to A, so it closes on A with no wedge of bare page
    const strip = (o, w) => {
      let ex = dx, ey = dy;
      if (ex * o.kx + ey * o.ky < 0) { ex = -ex; ey = -ey; }
      const t = Math.min(4 * w, w / Math.max(0.25, ex * o.kx + ey * o.ky));
      return [[o.bx, o.by], [o.ex, o.ey], [o.ex + ex * t, o.ey + ey * t], [o.bx + o.kx * w, o.by + o.ky * w]];
    };
    // C: into the wedge, kept above A
    poly(SR, 'r', clipHalf(strip(c, fr), qx, qy, -lnx, -lny));
    grad(GR, 'gr', c.ex, c.ey, c.ex + c.kx * fr, c.ey + c.ky * fr);
    // B: onto the right lower sheet, kept under A
    poly(SB, 'b', clipHalf(strip(b, fb), qx, qy, lnx, lny));
    grad(GB, 'gb', b.ex, b.ey, b.ex + b.kx * fb, b.ey + b.ky * fb);

    // lowest point of the lines over x 0..colR
    let low = 0;
    if (colR > 0) {
      const over = (x1, y1, x2, y2) => {
        if (x1 > x2) [x1, y1, x2, y2] = [x2, y2, x1, y1];
        if (x2 < 0 || x1 > colR) return;
        const at = (x) => (x2 - x1 < 1e-6 ? Math.max(y1, y2) : y1 + ((y2 - y1) * (x - x1)) / (x2 - x1));
        low = Math.max(low, at(Math.max(0, x1)), at(Math.min(colR, x2)));
      };
      over(p0x, p0y, p1x, p1y); over(b.bx, b.by, b.ex, b.ey); over(c.bx, c.by, c.ex, c.ey);
    }
    return low;
  }

  function intro(gsap, reduced, wait = 0) {
    const pairs = [[A, HA], [B, HB], [C, HC]].map((p) => p.filter(Boolean));
    if (reduced) {
      gsap.set(pairs.flat(), { strokeDashoffset: 0 });
      gsap.set(shades, { opacity: 1 });
      return;
    }
    pairs.forEach((p, k) => gsap.fromTo(p, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.2, ease: 'power2.inOut', delay: wait + k * 0.6 }));
    // the sheets settle once A and B are down
    gsap.fromTo(shades, { opacity: 0 }, { opacity: 1, duration: 1.6, delay: wait + 1.1, ease: 'power1.out' });
  }

  return { resize, update, intro, setHud(box) { hud = box; } };
}
