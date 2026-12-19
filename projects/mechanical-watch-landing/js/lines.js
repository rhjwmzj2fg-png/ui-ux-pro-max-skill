// The three background lines. Geometry comes from the blended section state, so a layout change
// morphs together with the camera; explode, drift and parallax are applied on top.
const M = 72; // how far line ends run past the viewport edge, px
const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);

export function createLines(svg) {
  const A = svg.querySelector('#ln-a'), B = svg.querySelector('#ln-b'), C = svg.querySelector('#ln-c');
  let W = 1, H = 1;
  const last = new Float32Array(12).fill(NaN);

  function resize(w, h) {
    W = w; H = h;
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
  }

  function put(el, i, x1, y1, x2, y2) {
    const v = [x1, y1, x2, y2];
    for (let k = 0; k < 4; k++) {
      const r = Math.round(v[k] * 10) / 10;
      if (r !== last[i + k]) {
        last[i + k] = r;
        el.setAttribute(['x1', 'y1', 'x2', 'y2'][k], r);
      }
    }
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

    // minY: lowest the start may sit after the explode spread (C keeps under the calibre labels)
    const side = (sx, sy, t, phase, el, i, minY = -Infinity) => {
      const tx = a0x + (a1x - a0x) * t, ty = a0y + (a1y - a0y) * t;
      const sgn = Math.sign((sx - a0x) * nx + (sy - a0y) * ny) || 1;
      const spread = 58 * lx * sgn;
      sy = Math.max(sy, minY - ny * spread);
      let ux = tx - sx, uy = ty - sy;
      const l = Math.hypot(ux, uy) || 1;
      ux /= l; uy /= l;
      const sin = Math.max(0.3, Math.abs(ux * dy - uy * dx));
      // perpendicular clearance from A: 15-20 px at rest, breathing with the sway, opening with the explode
      const gap = (17.5 - 2.5 * phase + 96 * lx) / sin;
      const ex = tx - ux * gap + nx * spread + px, ey = ty - uy * gap + ny * spread + py;
      // the start always runs off screen, however far the spread moved it: walk back from it to
      // the first viewport edge the line meets
      const ox = sx + nx * spread + px, oy = sy + ny * spread + py;
      const tX = ux > 0 ? (ox + 4) / ux : ux < 0 ? (W + 4 - ox) / -ux : Infinity;
      const tY = uy > 0 ? (oy + 4) / uy : uy < 0 ? (H + 4 - oy) / -uy : Infinity;
      const ext = Math.max(M, Math.min(tX, tY) + 2);
      put(el, i, ox - ux * ext, oy - uy * ext, ex, ey);
    };
    side(s.Bx * W, s.By * H, s.Bt, drift, B, 4);
    let minY = -Infinity;
    if (below > 0) {
      // under the label column, but still on its side of A
      const yA = a0y + ((a1y - a0y) * (s.Cx * W - a0x)) / (a1x - a0x || 1);
      minY = Math.min(s.Cy * H + Math.max(0, below + 22 - s.Cy * H) * clamp01(s.labels || 0), yA - 24);
    }
    side(s.Cx * W, s.Cy * H, s.Ct, -drift, C, 8, minY);
  }

  function intro(gsap, reduced) {
    const els = [A, B, C];
    if (reduced) { gsap.set(els, { strokeDashoffset: 0 }); return; }
    gsap.fromTo(els, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.2, ease: 'power2.inOut', stagger: 0.6 });
  }

  return { resize, update, intro };
}
