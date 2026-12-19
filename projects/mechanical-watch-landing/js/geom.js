// Small geometry toolkit shared by the case and the procedural calibre. Units: millimetres.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const TAU = Math.PI * 2;
export const DEG = Math.PI / 180;
export const V2 = (x, y) => new THREE.Vector2(x, y);

export const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const smoothstep = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;

// points along an arc, angles in degrees
export function arc(cx, cy, r, a0, a1, stepDeg = 2) {
  const n = Math.max(2, Math.ceil(Math.abs(a1 - a0) / stepDeg));
  const out = [];
  for (let i = 0; i <= n; i++) {
    const a = (a0 + ((a1 - a0) * i) / n) * DEG;
    out.push(V2(cx + r * Math.cos(a), cy + r * Math.sin(a)));
  }
  return out;
}

export function circlePts(r, n = 96, cx = 0, cy = 0) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU;
    out.push(V2(cx + r * Math.cos(a), cy + r * Math.sin(a)));
  }
  return out;
}

// polar outline r(theta) sampled n times
export function polar(n, rFn) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU;
    const r = rFn(a);
    out.push(V2(r * Math.cos(a), r * Math.sin(a)));
  }
  return out;
}

// corner rounding for closed polylines
export function chaikin(pts, iters = 2) {
  let p = pts;
  for (let k = 0; k < iters; k++) {
    const o = [];
    for (let i = 0; i < p.length; i++) {
      const a = p[i], b = p[(i + 1) % p.length];
      o.push(V2(a.x * 0.75 + b.x * 0.25, a.y * 0.75 + b.y * 0.25));
      o.push(V2(a.x * 0.25 + b.x * 0.75, a.y * 0.25 + b.y * 0.75));
    }
    p = o;
  }
  return p;
}

// drop consecutive duplicates (earcut dislikes zero-length edges)
function clean(pts) {
  const o = [];
  for (const p of pts) {
    const q = o[o.length - 1];
    if (!q || q.distanceToSquared(p) > 1e-8) o.push(p);
  }
  if (o.length > 2 && o[0].distanceToSquared(o[o.length - 1]) < 1e-8) o.pop();
  return o;
}

export function shape(outer, holes = []) {
  const s = new THREE.Shape(clean(outer));
  for (const h of holes) s.holes.push(new THREE.Path(clean(h)));
  return s;
}

// Smooth normals of one geometry group (non-indexed), keeping hard edges above a threshold angle.
export function smoothGroup(geo, materialIndex = 1, thresholdDeg = 48) {
  const pos = geo.attributes.position, nor = geo.attributes.normal;
  const grp = geo.groups.find((g) => g.materialIndex === materialIndex);
  const start = grp ? grp.start : 0;
  const end = grp ? grp.start + grp.count : pos.count;
  const cosT = Math.cos(thresholdDeg * DEG);
  const q = 2e4;
  const key = (i) => `${Math.round(pos.getX(i) * q)}|${Math.round(pos.getY(i) * q)}|${Math.round(pos.getZ(i) * q)}`;
  const fn = [], fa = [];
  const buckets = new Map();
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const e1 = new THREE.Vector3(), e2 = new THREE.Vector3();
  for (let i = start; i < end; i += 3) {
    a.fromBufferAttribute(pos, i); b.fromBufferAttribute(pos, i + 1); c.fromBufferAttribute(pos, i + 2);
    e1.subVectors(c, b); e2.subVectors(a, b);
    const n = new THREE.Vector3().crossVectors(e1, e2);
    const area = n.length();
    if (area > 1e-12) n.divideScalar(area);
    const f = fn.length;
    fn.push(n); fa.push(area);
    for (let j = 0; j < 3; j++) {
      const k = key(i + j);
      let l = buckets.get(k);
      if (!l) buckets.set(k, (l = []));
      l.push(f);
    }
  }
  const acc = new THREE.Vector3();
  for (let i = start, f = 0; i < end; i += 3, f++) {
    const nf = fn[f];
    for (let j = 0; j < 3; j++) {
      const l = buckets.get(key(i + j));
      acc.set(0, 0, 0);
      for (const o of l) if (fn[o].dot(nf) >= cosT) acc.addScaledVector(fn[o], fa[o] + 1e-9);
      if (acc.lengthSq() < 1e-14) acc.copy(nf);
      acc.normalize();
      nor.setXYZ(i + j, acc.x, acc.y, acc.z);
    }
  }
  nor.needsUpdate = true;
  return geo;
}

// Extrude along +Z; result spans z in [z0, z0 + depth] overall (bevel included).
export function extrude(sh, depth, { bevel = 0, size = bevel, segs = 3, z0 = 0, smooth = 48, curveSegments = 24 } = {}) {
  const inner = Math.max(0.001, depth - 2 * bevel);
  const g = new THREE.ExtrudeGeometry(sh, {
    depth: inner, steps: 1, curveSegments,
    bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: size, bevelSegments: segs,
  });
  g.translate(0, 0, z0 + bevel);
  if (smooth) smoothGroup(g, 1, smooth);
  return g;
}

// gear outline with optional spoke windows. profile: 'gear' | 'saw' | 'club'
export function gearShape({ r, teeth, depth = 0.3, spokes = 4, hub = 0.2, rim = 0.15, spokeW = 0.13, hole = 0.22, profile = 'gear' }) {
  const pts = [];
  const seg = TAU / teeth;
  const prof = {
    gear: [[0, 1], [0.2, 1], [0.31, 0.18], [0.39, 0], [0.61, 0], [0.69, 0.18], [0.8, 1]],
    saw: [[0, 1], [0.84, 0], [0.9, 0.08]],
    club: [[0, 1], [0.5, 1], [0.6, 0.1], [0.66, 0], [0.82, 0], [0.86, 0.45]],
  }[profile];
  for (let i = 0; i < teeth; i++) {
    for (const [t, d] of prof) {
      const a = (i + t) * seg;
      const rr = r - depth * d;
      pts.push(V2(Math.cos(a) * rr, Math.sin(a) * rr));
    }
  }
  const holes = [];
  if (spokes > 0) {
    const rIn = r * hub, rOut = r - depth - r * rim;
    const sw = r * spokeW;
    if (rOut - rIn > 0.25) {
      for (let s = 0; s < spokes; s++) {
        const m0 = (s / spokes) * TAU, m1 = ((s + 1) / spokes) * TAU;
        const ao0 = m0 + sw / 2 / rOut, ao1 = m1 - sw / 2 / rOut;
        const ai0 = m0 + sw / 2 / rIn, ai1 = m1 - sw / 2 / rIn;
        if (ai1 - ai0 < 0.05) continue;
        const w = [];
        const n = 20;
        for (let k = 0; k <= n; k++) { const a = ao0 + ((ao1 - ao0) * k) / n; w.push(V2(Math.cos(a) * rOut, Math.sin(a) * rOut)); }
        for (let k = n; k >= 0; k--) { const a = ai0 + ((ai1 - ai0) * k) / n; w.push(V2(Math.cos(a) * rIn, Math.sin(a) * rIn)); }
        holes.push(chaikin(w, 2));
      }
    }
  }
  if (hole > 0) holes.push(circlePts(hole, 24));
  return shape(pts, holes);
}

export function ringShape(rOut, rIn, n = 128) {
  return shape(circlePts(rOut, n), [circlePts(rIn, n)]);
}

// LatheGeometry around Z from (r, z) profile points
export function latheZ(profile, segments = 128) {
  const g = new THREE.LatheGeometry(profile.map(([r, z]) => V2(r, z)), segments);
  g.rotateX(Math.PI / 2);
  return g;
}

export function cylinderZ(r, h, z0 = 0, seg = 48, r2 = r) {
  const g = new THREE.CylinderGeometry(r2, r, h, seg, 1);
  g.rotateX(Math.PI / 2);
  g.translate(0, 0, z0 + h / 2);
  return g;
}

export function merge(geos) {
  const list = geos.filter(Boolean).map((g) => {
    const n = g.index ? g.toNonIndexed() : g;
    for (const k of Object.keys(n.attributes)) if (!['position', 'normal', 'uv'].includes(k)) n.deleteAttribute(k);
    if (!n.attributes.uv) n.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(n.attributes.position.count * 2), 2));
    n.clearGroups();
    return n;
  });
  return mergeGeometries(list, false);
}

// remap the uv of a planar part so [-r, r] maps to [0, 1] (for disc anisotropy maps)
export function discUV(geo, r, cx = 0, cy = 0) {
  const p = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) - cx) / (2 * r) + 0.5, (p.getY(i) - cy) / (2 * r) + 0.5);
  uv.needsUpdate = true;
  return geo;
}

// planar uv from position (mm)
export function planarUV(geo) {
  const p = geo.attributes.position;
  const a = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { a[i * 2] = p.getX(i); a[i * 2 + 1] = p.getY(i); }
  geo.setAttribute('uv', new THREE.BufferAttribute(a, 2));
  return geo;
}
