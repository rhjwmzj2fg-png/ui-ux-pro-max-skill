// The three background lines and the two tone-on-tone shadows they fold the page into. Geometry
// comes from the blended section state, so a layout change morphs together with the camera;
// explode, drift and parallax are applied on top.
//   shadow L: the whole side of A that B lies on, darkest along A and fading away from it;
//   shadow R: the wedge between C and A (towards A's far end), darkest along C.
const M = 72; // how far line ends run past the viewport edge, px
const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const f1 = (v) => Math.round(v * 10) / 10;

export function createLines(svg) {
  const A = svg.querySelector('#ln-a'), B = svg.querySelector('#ln-b'), C = svg.querySelector('#ln-c');
  const shades = svg.querySelector('#shades');
  const SL = svg.querySelector('#sh-l'), SR = svg.querySelector('#sh-r');
  const GL = svg.querySelector('#sg-l'), GR = svg.querySelector('#sg-r');
  let W = 1, H = 1;
  const last = new Float32Array(12).fill(NaN);
  const memo = {};

  function resize(w, h) {
    W = w; H = h;
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
  }

  function put(el, i, x1, y1, x2, y2) {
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
    if (memo[key] === value) return;
    memo[key] = value;
    el.setAttribute(name, value);
  }
  function poly(el, key, pts) {
    if (!el) return;
    attr(el, key, 'd', 'M' + pts.map((p) => `${f1(p[0])} ${f1(p[1])}`).join('L') + 'Z');
  }
  function grad(el, key, x1, y1, x2, y2) {
    if (!el) return;
    attr(el, key + 'x1', 'x1', f1(x1)); attr(el, key + 'y1', 'y1', f1(y1));
    attr(el, key + 'x2', 'x2', f1(x2)); attr(el, key + 'y2', 'y2', f1(y2));
  }

  // s: blended state; px, py: parallax shift in px (already scaled to 0.3 of the watch);
  // below: bottom of the calibre label column (px, -1 if none), C starts under it
  function update(s, px = 0, py = 0, below = -1) {
    const a0x = s.A0x * W, a1x = s.A1x * W;
    let a0y = s.A0y * H, a1y = s.A1y * H;
    // keep A under the copy block: move it down, parallel, but never past the start of B
    if (s.gY > 0) {
      const yAt = (x) => a0y + ((a1y - a0y) * (x - a0x)) / (a1x - a0x || 1);
      const lift = s.gY * H - Math.min(yAt(s.gX0 * W), yAt(s.gX1 * W));
      if (lift > 0) {
        const d = Math.min(lift, Math.max(0, s.By * H - 14 - yAt(s.Bx * W)));
        a0y += d; a1y += d;
      }
    }
    let dx = a1x - a0x, dy = a1y - a0y;
    const L = Math.hypot(dx, dy) || 1;
    dx /= L; dy /= L;
    const nx = -dy, ny = dx;
    const drift = s.drift || 0, lx = Math.max(0, s.lxp || 0);

    // A slides along itself in time with the hero sway
    const sa = 16 * drift;
    put(A, 0, a0x - dx * (M - sa) + px, a0y - dy * (M - sa) + py, a1x + dx * (M + sa) + px, a1y + dy * (M + sa) + py);

    // B and C end on A. With the sway their junctions glide along A (in opposite directions);
    // the explode pushes them off A and opens the junction, the reassembly closes it again.
    // minY: lowest the start may sit after the explode spread (C keeps under the calibre labels)
    const side = (sx, sy, t, phase, el, i, minY = -Infinity) => {
      const tx = a0x + (a1x - a0x) * t + dx * 10 * phase, ty = a0y + (a1y - a0y) * t + dy * 10 * phase;
      const sgn = Math.sign((sx - a0x) * nx + (sy - a0y) * ny) || 1;
      const spread = 18 * lx * sgn;
      sy = Math.max(sy, minY - ny * spread);
      let ux = tx - sx, uy = ty - sy;
      const l = Math.hypot(ux, uy) || 1;
      ux /= l; uy /= l;
      const sin = Math.max(0.3, Math.abs(ux * dy - uy * dx));
      const gap = (22 * lx) / sin; // at most ~40 px off A, perpendicular
      const ex = tx - ux * gap + nx * spread + px, ey = ty - uy * gap + ny * spread + py;
      // the start always runs off screen, however far the spread moved it: walk back from it to
      // the first viewport edge the line meets
      const ox = sx + nx * spread + px, oy = sy + ny * spread + py;
      const tX = ux > 0 ? (ox + 4) / ux : ux < 0 ? (W + 4 - ox) / -ux : Infinity;
      const tY = uy > 0 ? (oy + 4) / uy : uy < 0 ? (H + 4 - oy) / -uy : Infinity;
      const ext = Math.max(M, Math.min(tX, tY) + 2);
      put(el, i, ox - ux * ext, oy - uy * ext, ex, ey);
      return { ex, ey, ux, uy, sgn };
    };
    const b = side(s.Bx * W, s.By * H, s.Bt, drift, B, 4);
    let minY = -Infinity;
    if (below > 0) {
      // under the label column, but still on its side of A
      const yA = a0y + ((a1y - a0y) * (s.Cx * W - a0x)) / (a1x - a0x || 1);
      minY = Math.min(s.Cy * H + Math.max(0, below + 22 - s.Cy * H) * clamp01(s.labels || 0), yA - 24);
    }
    const c = side(s.Cx * W, s.Cy * H, s.Ct, -drift, C, 8, minY);

    if (!SL || !SR) return;
    const D = 3 * (W + H);
    const qx = a0x + px, qy = a0y + py; // a point of A as drawn

    // L: everything on B's side of A
    const bx = nx * b.sgn, by = ny * b.sgn;
    poly(SL, 'l', [
      [qx - dx * D, qy - dy * D], [qx + dx * D, qy + dy * D],
      [qx + dx * D + bx * D, qy + dy * D + by * D], [qx - dx * D + bx * D, qy - dy * D + by * D],
    ]);
    const dL = Math.min(0.46 * H, 0.36 * (W + H));
    grad(GL, 'gl', qx, qy, qx + bx * dL, qy + by * dL);

    // R: the wedge from J, where C (extended) meets A, between the ray back along C and the ray
    // along A towards A1
    const den = c.ux * dy - c.uy * dx;
    if (Math.abs(den) < 0.05) { attr(SR, 'rop', 'fill-opacity', '0'); return; }
    const k = ((qx - c.ex) * dy - (qy - c.ey) * dx) / den;
    const jx = c.ex + c.ux * k, jy = c.ey + c.uy * k;
    const rcx = -c.ux, rcy = -c.uy;
    poly(SR, 'r', [
      [jx, jy], [jx + rcx * D, jy + rcy * D],
      [jx + (rcx + dx) * D, jy + (rcy + dy) * D], [jx + dx * D, jy + dy * D],
    ]);
    // across C, into the wedge
    let mx = -c.uy, my = c.ux;
    if (mx * dx + my * dy < 0) { mx = -mx; my = -my; }
    const dR = Math.min(0.3 * H, 0.24 * (W + H));
    grad(GR, 'gr', jx, jy, jx + mx * dR, jy + my * dR);
    // once the explode opens the junction the wedge has no line along its open side: let it go
    attr(SR, 'rop', 'fill-opacity', (1 - 0.6 * clamp01(lx / 0.6)).toFixed(2));
  }

  function intro(gsap, reduced) {
    const els = [A, B, C];
    if (reduced) {
      gsap.set(els, { strokeDashoffset: 0 });
      if (shades) gsap.set(shades, { opacity: 1 });
      return;
    }
    gsap.fromTo(els, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.2, ease: 'power2.inOut', stagger: 0.6 });
    // the shadows settle in once A and B are down
    if (shades) gsap.fromTo(shades, { opacity: 0 }, { opacity: 1, duration: 1.6, delay: 1.1, ease: 'power1.out' });
  }

  return { resize, update, intro };
}
