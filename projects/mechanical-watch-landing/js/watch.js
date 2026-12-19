// The watch head and bracelet, modelled around a 36.6 mm calibre. Head-local axes:
// +Z = dial normal (towards the viewer), +Y = 12 o'clock, +X = 3 o'clock (crown). Units: mm.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import {
  TAU, DEG, V2, polar, circlePts, chaikin, shape, extrude, latheZ, cylinderZ, merge, discUV,
  smoothstep, clamp01,
} from './geom.js';

export const DIM = {
  dialR: 16.5,
  calibreZ: -1.85, // back face of the mainplate in head space
  explodeStep: 10.5,
};

const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

function mesh(geo, mat, name, parent) {
  const m = new THREE.Mesh(geo, mat);
  m.name = name;
  if (parent) parent.add(m);
  return m;
}

// ---------- case ----------
function buildCase(ext, parent) {
  const g = new THREE.Group(); g.name = 'Case'; parent.add(g);
  const R = 21.0;
  const outline = polar(720, (a) => {
    let d = a / DEG; if (d > 180) d -= 360;
    const ad = Math.abs(d);
    const guard = smoothstep(9.5, 12.5, ad) * (1 - smoothstep(19, 27, ad));
    return R + 2.45 * guard;
  });
  const ring = extrude(shape(outline, [circlePts(19.0, 256)]), 6.8, { bevel: 0.55, segs: 4, z0: -5.8 });
  mesh(ring, [ext.satin, ext.steel], 'Case_Middle', g);

  // lugs, drawn as a side profile (y, z) and extruded across x: broad (4.7 mm) satin tops with a
  // polished chamfer, rooted inside the case middle
  const prof = [[12.0, 0.95], [18.6, 0.95], [21.4, 0.32], [23.6, -0.9], [24.9, -2.35], [25.2, -3.6], [24.8, -4.9], [23.5, -5.6], [19.0, -5.75], [12.0, -5.75]];
  const lugW = 4.7;
  const toX = new THREE.Matrix4().set(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1);
  const lugs = [];
  for (const s of [1, -1]) {
    const pts = chaikin(prof.map(([y, z]) => V2(s * y, z)), 3);
    const hole = circlePts(0.45, 20, s * 23.4, -3.2);
    for (const x0 of [10.9, -10.9 - lugW]) {
      const lg = extrude(shape(pts, [hole]), lugW, { bevel: 0.42, segs: 3 });
      lg.applyMatrix4(toX);
      lg.translate(x0, 0, 0);
      // in plan the outer edge draws in towards the tip: 4.7 mm at the case, about 3.4 at the end
      const pa = lg.attributes.position;
      for (let i = 0; i < pa.count; i++) {
        const x = pa.getX(i), ax = Math.abs(x) - 10.9;
        if (ax <= 0) continue;
        pa.setX(i, Math.sign(x) * (10.9 + ax * (1 - 0.28 * smoothstep(15, 25.4, Math.abs(pa.getY(i))))));
      }
      lugs.push(lg);
    }
  }
  // merge lugs keeping the two material groups (flanks polished, tops satin); the flanks are flat,
  // so after the taper their normals are simply recomputed per face
  const caps = [], sides = [];
  for (const lg of lugs) {
    const g0 = lg.groups.find((q) => q.materialIndex === 0), g1 = lg.groups.find((q) => q.materialIndex === 1);
    const cap = sliceGroup(lg, g0); cap.computeVertexNormals();
    caps.push(cap); sides.push(sliceGroup(lg, g1));
  }
  mesh(merge(caps), ext.steel, 'Lug_Flanks', g);
  mesh(merge(sides), ext.satin, 'Lug_Tops', g);

  // crown + tube at 3 o'clock
  const crownOutline = polar(24 * 8, (a) => 3.5 - 0.22 * Math.pow(0.5 + 0.5 * Math.cos(24 * a), 1.5));
  const crown = extrude(shape(crownOutline), 3.5, { bevel: 0.42, segs: 4, smooth: 38 });
  crown.rotateY(Math.PI / 2);
  crown.translate(22.2, 0, -2.4);
  mesh(crown, ext.steel, 'Crown', g);
  const tube = new THREE.CylinderGeometry(1.7, 1.7, 1.6, 40);
  tube.rotateZ(Math.PI / 2);
  tube.translate(21.5, 0, -2.4);
  mesh(tube, ext.steel, 'Crown_Tube', g);
  return g;
}

// copy one group of a non-indexed geometry into its own geometry
function sliceGroup(geo, grp) {
  const out = new THREE.BufferGeometry();
  for (const k of ['position', 'normal', 'uv']) {
    const a = geo.attributes[k];
    out.setAttribute(k, new THREE.BufferAttribute(a.array.slice(grp.start * a.itemSize, (grp.start + grp.count) * a.itemSize), a.itemSize));
  }
  return out;
}

// ---------- bezel ----------
function buildBezel(ext, parent) {
  const g = new THREE.Group(); g.name = 'Bezel'; parent.add(g);
  const spin = new THREE.Group(); spin.name = 'Bezel_Spin'; g.add(spin);
  const outer = polar(90 * 8, (a) => 21.85 - 0.34 * Math.pow(0.5 + 0.5 * Math.cos(90 * a), 2));
  const ring = extrude(shape(outer, [circlePts(16.95, 256)]), 2.2, { bevel: 0.22, segs: 3, z0: 1.0, smooth: 40 });
  mesh(ring, ext.steel, 'Bezel_Ring', spin);
  const insert = latheZ([[20.62, 3.22], [16.98, 3.4]], 360);
  mesh(insert, ext.ceramic, 'Bezel_Insert', spin);
  // lume pip in a polished cup at zero
  const cup = latheZ([[0.98, 3.27], [0.98, 3.46], [0.74, 3.48]], 40);
  cup.translate(0, 19.25, 0);
  mesh(cup, ext.steel, 'Bezel_Pip_Cup', spin);
  const pip = cylinderZ(0.74, 0.18, 3.28, 32);
  pip.translate(0, 19.25, 0);
  mesh(pip, ext.lume, 'Bezel_Pip', spin);
  return { group: g, spin };
}

// ---------- dial, markers, hands ----------
function offsetPoly(pts, d) {
  // outward offset of a convex polygon (counter-clockwise)
  const n = pts.length, out = [];
  for (let i = 0; i < n; i++) {
    const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n];
    const e0 = V2(p1.x - p0.x, p1.y - p0.y).normalize(), e1 = V2(p2.x - p1.x, p2.y - p1.y).normalize();
    const n0 = V2(e0.y, -e0.x), n1 = V2(e1.y, -e1.x);
    const m = V2(n0.x + n1.x, n0.y + n1.y).normalize();
    const k = d / Math.max(0.3, m.dot(n1));
    out.push(V2(p1.x + m.x * k, p1.y + m.y * k));
  }
  return out;
}
const rotPts = (pts, a) => pts.map((p) => V2(p.x * Math.cos(a) - p.y * Math.sin(a), p.x * Math.sin(a) + p.y * Math.cos(a)));

function buildDial(ext, parent) {
  const g = new THREE.Group(); g.name = 'Dial'; parent.add(g);
  const disc = new THREE.CircleGeometry(DIM.dialR, 160);
  mesh(disc, ext.dial, 'Dial_Face', g);
  const edge = new THREE.CylinderGeometry(DIM.dialR, DIM.dialR, 0.4, 160, 1, true);
  edge.rotateX(Math.PI / 2); edge.translate(0, 0, -0.2);
  mesh(edge, ext.flange, 'Dial_Edge', g);
  const back = new THREE.CircleGeometry(DIM.dialR, 96); back.rotateY(Math.PI); back.translate(0, 0, -0.4);
  mesh(back, ext.flange, 'Dial_Back', g);
  const flange = latheZ([[16.95, 1.42], [15.45, 0.0]], 220);
  mesh(flange, ext.flange, 'Flange', g);

  // hour markers: triangle at 12, batons at 3/6/9, round plots elsewhere
  const sur = [], lum = [];
  const tri = [V2(-1.68, 14.05), V2(0, 10.35), V2(1.68, 14.05)];
  const bat = [V2(-0.72, 10.5), V2(0.72, 10.5), V2(0.72, 14.05), V2(-0.72, 14.05)];
  for (let h = 0; h < 12; h++) {
    const a = -h * 30 * DEG;
    let inner, outer;
    if (h === 0) { inner = chaikin(tri, 1); outer = chaikin(offsetPoly(tri, 0.3), 2); }
    else if (h % 3 === 0) { inner = chaikin(bat, 1); outer = chaikin(offsetPoly(bat, 0.28), 2); }
    else { inner = circlePts(1.3, 40, 0, 12.55); outer = circlePts(1.6, 40, 0, 12.55); }
    inner = rotPts(inner, a); outer = rotPts(outer, a);
    sur.push(extrude(shape(outer, [inner]), 0.42, { bevel: 0.05, segs: 1, smooth: 40 }));
    lum.push(extrude(shape(inner), 0.34, { smooth: 40 }));
  }
  mesh(merge(sur), ext.hands, 'Marker_Surrounds', g);
  mesh(merge(lum), ext.lume, 'Marker_Lume', g);

  const hands = buildHands(ext, g);
  return { group: g, hands };
}

function sym(right) {
  // right-hand side from tip downwards -> closed symmetric outline
  const left = right.slice().reverse().map((p) => V2(-p.x, p.y));
  return [...right, ...left];
}
function hubArc(r, from, to, n = 10) {
  const o = [];
  for (let i = 0; i <= n; i++) { const a = (from + ((to - from) * i) / n) * DEG; o.push(V2(Math.cos(a) * r, Math.sin(a) * r)); }
  return o;
}

function buildHands(ext, parent) {
  const mk = (name, frame, lume, z, extra = []) => {
    const grp = new THREE.Group(); grp.name = name; parent.add(grp);
    const geos = [extrude(shape(frame, [circlePts(0.4, 20)]), 0.12, { bevel: 0.02, segs: 1, z0: z, smooth: 40 }), ...extra.map((s) => extrude(s, 0.12, { bevel: 0.02, segs: 1, z0: z, smooth: 40 }))];
    mesh(merge(geos), ext.hands, name + '_Frame', grp);
    if (lume) {
      const ls = lume.map((l) => extrude(Array.isArray(l) ? shape(l) : l, 0.06, { z0: z + 0.1, smooth: 40 }));
      mesh(merge(ls), ext.lume, name + '_Lume', grp);
    }
    return grp;
  };
  // hour: sword
  const hourR = [V2(0, 10.4), V2(1.34, 6.5), V2(1.27, 4.4), V2(0.6, 1.5), ...hubArc(1.15, 58, -58), V2(0.55, -1.0), V2(0.55, -2.4)];
  const hourL = [V2(0, 9.35), V2(0.96, 6.45), V2(0.92, 4.6), V2(0.38, 2.5)];
  const hour = mk('Hand_Hour', sym(hourR), [sym(hourL)], 0.45);
  // minute: long sword
  const minR = [V2(0, 15.6), V2(0.96, 11.4), V2(0.98, 6.0), V2(0.5, 1.4), ...hubArc(0.95, 60, -60), V2(0.42, -0.95), V2(0.42, -2.3)];
  const minL = [V2(0, 14.55), V2(0.66, 11.2), V2(0.67, 6.2), V2(0.3, 2.5)];
  const minute = mk('Hand_Minute', sym(minR), [sym(minL)], 0.68);
  // seconds: needle with lume lollipop and counterweight
  const secR = [V2(0, 16.0), V2(0.13, 15.8), V2(0.17, 1.0), ...hubArc(0.72, 70, -70), V2(0.17, -1.0), V2(0.17, -3.0)];
  const ringS = shape(circlePts(1.2, 40, 0, 11.4), [circlePts(0.86, 40, 0, 11.4)]);
  const weight = shape(circlePts(0.85, 32, 0, -3.6));
  const second = mk('Hand_Second', sym(secR), [circlePts(0.86, 40, 0, 11.4)], 0.92, [ringS, weight]);
  const cap = latheZ([[0.8, 0.86], [0.8, 0.96], [0.56, 1.09], [0, 1.13]], 40);
  mesh(cap, ext.hands, 'Hand_Cap', parent);
  return { hour, minute, second };
}

// ---------- crystal + glints ----------
const glintVert = /* glsl */`
varying vec2 vP;
void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const glintFrag = /* glsl */`
uniform float uPos; uniform float uI; uniform float uW; uniform float uR; uniform vec3 uCol;
varying vec2 vP;
void main() {
  vec2 dir = normalize(vec2(0.82, 0.57));
  float d = dot(vP, dir) - uPos;
  float soft = exp(-d * d / (2.0 * uW * uW));
  float cw = uW * 0.16;
  float core = exp(-d * d / (2.0 * cw * cw));
  float r = length(vP) / uR;
  float edge = smoothstep(1.0, 0.93, r);
  float a = (soft * 0.32 + core * 0.7) * edge * uI;
  gl_FragColor = vec4(uCol * a, 1.0);
}`;

function buildCrystal(ext, parent) {
  const g = new THREE.Group(); g.name = 'Crystal'; parent.add(g);
  const geo = new THREE.CylinderGeometry(16.92, 16.92, 1.9, 160, 1);
  geo.rotateX(Math.PI / 2); geo.translate(0, 0, 1.4 + 0.95);
  const glass = mesh(geo, ext.glass, 'Crystal_Sapphire', g);
  glass.renderOrder = 2;
  const uniforms = { uPos: { value: -30 }, uI: { value: 0 }, uW: { value: 5.5 }, uR: { value: 16.9 }, uCol: { value: new THREE.Color(1, 0.985, 0.96) } };
  const mat = new THREE.ShaderMaterial({
    uniforms, vertexShader: glintVert, fragmentShader: glintFrag,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  });
  const disc = new THREE.CircleGeometry(16.9, 96); disc.translate(0, 0, 3.32);
  const gl = mesh(disc, mat, 'Glint_Crystal', g);
  gl.renderOrder = 3; gl.visible = false;
  return { group: g, glint: gl, uniforms };
}

function buildBezelGlint(spinGroup) {
  const uniforms = { uPos: { value: -30 }, uI: { value: 0 }, uW: { value: 3.2 }, uR: { value: 20.6 }, uCol: { value: new THREE.Color(1, 1, 1) } };
  const mat = new THREE.ShaderMaterial({
    uniforms, vertexShader: glintVert, fragmentShader: glintFrag,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  });
  const ring = new THREE.RingGeometry(17.0, 20.6, 180, 1); ring.translate(0, 0, 3.47);
  const m = mesh(ring, mat, 'Glint_Bezel', spinGroup.parent);
  m.renderOrder = 3; m.visible = false;
  return { mesh: m, uniforms };
}

// ---------- caseback ----------
function buildCaseback(ext, parent) {
  const g = new THREE.Group(); g.name = 'Caseback'; parent.add(g);
  const outer = polar(36 * 10, (a) => 19.4 - 0.34 * Math.pow(0.5 + 0.5 * Math.cos(36 * a), 4));
  const ring = extrude(shape(outer, [circlePts(14.6, 192)]), 1.8, { bevel: 0.35, segs: 4, z0: -7.6 });
  discUV(ring, 19.4);
  mesh(ring, [ext.caseback, ext.steel], 'Caseback_Ring', g);
  const win = cylinderZ(14.85, 1.2, -7.35, 128);
  const w = mesh(win, ext.glass, 'Caseback_Sapphire', g);
  w.renderOrder = 2;
  return g;
}

// ---------- bracelet ----------
// Fillet every corner of a closed outline with its own radius (0 keeps the point as it is).
function fillet(pts, radii, seg = 5) {
  const out = [];
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    const p = pts[i], r = radii[i] || 0;
    if (r <= 0) { out.push(p.clone()); continue; }
    const u0 = pts[(i - 1 + n) % n].clone().sub(p).normalize();
    const u1 = pts[(i + 1) % n].clone().sub(p).normalize();
    const ang = Math.acos(Math.max(-1, Math.min(1, u0.dot(u1))));
    const c = p.clone().add(u0.clone().add(u1).normalize().multiplyScalar(r / Math.sin(ang / 2)));
    const d0 = r / Math.tan(ang / 2);
    const p0 = p.clone().addScaledVector(u0, d0), p1 = p.clone().addScaledVector(u1, d0);
    const a0 = Math.atan2(p0.y - c.y, p0.x - c.x);
    let da = Math.atan2(p1.y - c.y, p1.x - c.x) - a0;
    while (da > Math.PI) da -= TAU;
    while (da < -Math.PI) da += TAU;
    for (let k = 0; k <= seg; k++) {
      const a = a0 + (da * k) / seg;
      out.push(V2(c.x + r * Math.cos(a), c.y + r * Math.sin(a)));
    }
  }
  return out;
}

// outward vertex normals of a counter-clockwise outline, and the running length (closing point included)
function outlineFrame(pts) {
  const n = pts.length, nor = [], len = [0];
  for (let i = 0; i < n; i++) {
    const a = pts[(i - 1 + n) % n], p = pts[i], b = pts[(i + 1) % n];
    const e0 = V2(p.x - a.x, p.y - a.y).normalize(), e1 = V2(b.x - p.x, b.y - p.y).normalize();
    nor.push(V2(e0.y + e1.y, -(e0.x + e1.x)).normalize());
    len.push(len[i] + p.distanceTo(b));
  }
  return { nor, len };
}

// link cross-sections, x across the bracelet, y along the outward normal of the loop
function centreOutline(w, h0, h1, dome, rTop, rBot) {
  const pts = [V2(-w / 2, h0), V2(w / 2, h0), V2(w / 2, h1)];
  const radii = [rBot, rBot, rTop];
  for (let k = 1; k < 8; k++) {
    const x = w / 2 - (w * k) / 8;
    pts.push(V2(x, h1 + dome * (1 - (2 * x / w) ** 2))); radii.push(0);
  }
  pts.push(V2(-w / 2, h1)); radii.push(rTop);
  return fillet(pts, radii);
}
function sideOutline(xi, xo, h0, hi, ho, rIn, rEdge, sign) {
  const pts = [V2(xi, h0), V2(xo, h0), V2(xo, ho)];
  const radii = [0.3, 0.55, rEdge];
  for (let k = 1; k < 8; k++) {
    const t = 1 - k / 8;
    pts.push(V2(xi + (xo - xi) * t, hi + (ho - hi) * t * t)); radii.push(0);
  }
  pts.push(V2(xi, hi)); radii.push(rIn);
  const o = fillet(pts, radii);
  return sign > 0 ? o : o.map((p) => V2(-p.x, p.y)).reverse();
}

// Arc-length parametrised curve in the y-z plane. n is the outward normal: the tangent turned by 90°.
function curvePath(fn, u0, u1, side, samples = 720) {
  const us = new Float64Array(samples + 1), ss = new Float64Array(samples + 1);
  let prev = fn(u0), acc = 0;
  for (let i = 0; i <= samples; i++) {
    const u = u0 + ((u1 - u0) * i) / samples;
    const p = fn(u);
    if (i) acc += p.distanceTo(prev);
    prev = p; us[i] = u; ss[i] = acc;
  }
  const uAt = (s) => {
    if (s <= 0) return u0;
    if (s >= acc) return u1;
    let lo = 0, hi = samples;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ss[m] < s) lo = m; else hi = m; }
    return us[lo] + ((us[hi] - us[lo]) * (s - ss[lo])) / Math.max(1e-9, ss[hi] - ss[lo]);
  };
  const du = (u1 - u0) * 1e-4;
  return {
    length: acc,
    frame(s, f) {
      const u = uAt(s);
      f.p.copy(fn(u));
      f.t.copy(fn(u + du)).sub(fn(u - du)).normalize();
      f.n.set(0, -side * f.t.z, side * f.t.y);
      return f;
    },
  };
}

// Sweep a closed outline along [s0, s1] of a path, both ends rounded with radius r. The vertex
// colour is a cheap occlusion term: faces that look into the loop or into the gap between two
// links reflect less of the studio.
const _f = { p: new THREE.Vector3(), t: new THREE.Vector3(), n: new THREE.Vector3() };
function sweep(path, s0, s1, outline, { r = 0.4, mid = 4, ends = 4, taper = () => 1 } = {}) {
  const { nor, len } = outlineFrame(outline);
  const np = outline.length, stride = np + 1, q = Math.PI / 2;
  const rings = [];
  for (let k = 0; k <= ends; k++) { const th = (k / ends) * q; rings.push([s0 + r * (1 - Math.cos(th)), r * (1 - Math.sin(th)), th, -1]); }
  for (let k = 1; k < mid; k++) rings.push([s0 + r + ((s1 - s0 - 2 * r) * k) / mid, 0, q, 0]);
  for (let k = ends; k >= 0; k--) { const th = (k / ends) * q; rings.push([s1 - r * (1 - Math.cos(th)), r * (1 - Math.sin(th)), th, 1]); }
  const pos = [], nrm = [], uv = [], col = [], idx = [];
  const occl = (ny, st) => (0.58 + 0.42 * smoothstep(-0.8, 0.6, ny)) * (0.55 + 0.45 * st);
  const m = V2(0, 0);
  rings.forEach(([s, ins, th, side], k) => {
    path.frame(s, _f);
    const tp = taper(s), st = Math.sin(th), ct = Math.cos(th);
    for (let j = 0; j <= np; j++) {
      const o = outline[j % np];
      m.set(nor[j % np].x / tp, nor[j % np].y).normalize();
      const x = o.x * tp - ins * m.x, h = o.y - ins * m.y;
      pos.push(x, _f.p.y + h * _f.n.y, _f.p.z + h * _f.n.z);
      // the outline normal, bent towards the path tangent on the rounded ends
      nrm.push(st * m.x, st * m.y * _f.n.y + side * ct * _f.t.y, st * m.y * _f.n.z + side * ct * _f.t.z);
      uv.push(s, len[j]);
      const a = occl(m.y, st);
      col.push(a, a, a);
    }
    if (k > 0) {
      for (let j = 0; j < np; j++) {
        const a = (k - 1) * stride + j, b = a + 1, c = a + stride, d = c + 1;
        idx.push(a, c, b, b, c, d);
      }
    }
  });
  // flat caps on the shrunken outline at both ends
  for (const [k, side] of [[0, -1], [rings.length - 1, 1]]) {
    path.frame(rings[k][0], _f);
    const base = pos.length / 3;
    let cx = 0, cy = 0, cz = 0;
    for (let j = 0; j < np; j++) { const i = (k * stride + j) * 3; cx += pos[i]; cy += pos[i + 1]; cz += pos[i + 2]; }
    const nx = 0, ny = side * _f.t.y, nz = side * _f.t.z;
    pos.push(cx / np, cy / np, cz / np); nrm.push(nx, ny, nz); uv.push(rings[k][0], 0); col.push(0.38, 0.38, 0.38);
    for (let j = 0; j < np; j++) {
      const i = (k * stride + j) * 3;
      pos.push(pos[i], pos[i + 1], pos[i + 2]); nrm.push(nx, ny, nz); uv.push(rings[k][0], len[j]); col.push(0.38, 0.38, 0.38);
    }
    for (let j = 0; j < np; j++) idx.push(base, base + 1 + j, base + 1 + ((j + 1) % np));
  }
  // wind every triangle to face along its vertex normals
  const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3();
  for (let i = 0; i < idx.length; i += 3) {
    const ia = idx[i] * 3, ib = idx[i + 1] * 3, ic = idx[i + 2] * 3;
    A.fromArray(pos, ia); B.fromArray(pos, ib).sub(A); C.fromArray(pos, ic).sub(A); B.cross(C);
    const d = B.x * (nrm[ia] + nrm[ib] + nrm[ic]) + B.y * (nrm[ia + 1] + nrm[ib + 1] + nrm[ic + 1]) + B.z * (nrm[ia + 2] + nrm[ib + 2] + nrm[ic + 2]);
    if (d < 0) { const t = idx[i + 1]; idx[i + 1] = idx[i + 2]; idx[i + 2] = t; }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  return g;
}

// Three-row bracelet closed into a loop around the wrist: polished centre links, satin outer
// links, solid end links between the lugs and a folding clasp at the bottom of the loop.
function buildBracelet(ext, head) {
  // closed into a circle, as on a display cushion (a wrist about 19 cm round): from the side the
  // loop is round, and its inner circle runs on through the edge of the crystal. It leaves the
  // lugs at the spring bar (y 23.4, z -3.05), where the lug tips slope at about the circle's angle.
  const R = 31;
  const phi0 = Math.asin(23.4 / R); // the spring bar's angle on the circle
  const zc = 3.05 + R * Math.cos(phi0); // the circle's centre, behind the head
  const circle = (side) => (phi) => new THREE.Vector3(0, side * R * Math.sin(phi), -zc + R * Math.cos(phi));
  const loop = { 1: curvePath(circle(1), phi0, Math.PI, 1), [-1]: curvePath(circle(-1), phi0, TAU - phi0, -1, 1440) };
  const total = loop[1].length;
  const claspHalf = 11.2, gap = 0.2;
  const taper = (s) => 1 - 0.16 * smoothstep(0, total - claspHalf, s);

  // solid end link: from inside the case to the spring bar, meeting the loop with the same tangent
  const c0 = V2(19.6, -2.75), c1 = V2(R * Math.sin(phi0), -zc + R * Math.cos(phi0));
  const t0 = V2(Math.cos(-18 * DEG), Math.sin(-18 * DEG));
  const t1 = V2(Math.cos(phi0), -Math.sin(phi0));
  const dd = c0.distanceTo(c1) / 3;
  const b1 = c0.clone().addScaledVector(t0, dd), b2 = c1.clone().addScaledVector(t1, -dd);
  const bez = (side) => (u) => {
    const v = 1 - u;
    const y = v * v * v * c0.x + 3 * v * v * u * b1.x + 3 * v * u * u * b2.x + u * u * u * c1.x;
    const z = v * v * v * c0.y + 3 * v * v * u * b1.y + 3 * v * u * u * b2.y + u * u * u * c1.y;
    return new THREE.Vector3(0, side * y, z);
  };

  // cross-sections (widths at the case; the rows taper towards the clasp)
  const centre = centreOutline(6.9, 0.1, 2.95, 0.1, 0.55, 0.35);
  const sideP = sideOutline(3.63, 10.75, 0.15, 2.92, 2.5, 0.35, 1.0, 1);
  const sideN = sideOutline(3.63, 10.75, 0.15, 2.92, 2.5, 0.35, 1.0, -1);
  const endCentre = centreOutline(6.9, -0.9, 3.0, 0.1, 0.55, 0.4);
  const endSideP = sideOutline(3.63, 10.75, -0.9, 2.97, 2.55, 0.35, 1.0, 1);
  const endSideN = sideOutline(3.63, 10.75, -0.9, 2.97, 2.55, 0.35, 1.0, -1);

  // rows between the end link and the clasp, pitch close to 6.1 mm
  const sA = gap, sB = total - claspHalf - gap;
  const nRows = Math.max(2, Math.round((sB - sA + gap) / 6.1));
  const pitch = (sB - sA + gap) / nRows;

  const halves = {};
  for (const side of [1, -1]) {
    const grp = new THREE.Group(); grp.name = side > 0 ? 'Bracelet_12' : 'Bracelet_6'; head.add(grp);
    const path = loop[side];
    const pol = [], sat = [];
    for (let i = 0; i < nRows; i++) {
      const s0 = sA + i * pitch, s1 = s0 + pitch - gap;
      pol.push(sweep(path, s0, s1, centre, { r: 0.4, taper }));
      sat.push(sweep(path, s0, s1, sideP, { r: 0.45, taper }), sweep(path, s0, s1, sideN, { r: 0.45, taper }));
    }
    mesh(mergeGeometries(pol), ext.linkPolish, grp.name + '_CentreLinks', grp);
    mesh(mergeGeometries(sat), ext.linkSatin, grp.name + '_OuterLinks', grp);
    const endPath = curvePath(bez(side), 0, 1, side, 240);
    const L = endPath.length;
    mesh(sweep(endPath, 0, L, endCentre, { r: 0.4, mid: 5 }), ext.linkPolish, grp.name + '_EndLink_Centre', grp);
    mesh(mergeGeometries([
      sweep(endPath, 0, L, endSideP, { r: 0.45, mid: 5 }),
      sweep(endPath, 0, L, endSideN, { r: 0.45, mid: 5 }),
    ]), ext.linkSatin, grp.name + '_EndLink_Sides', grp);
    halves[side] = grp;
  }
  // folding clasp across the bottom of the loop, carried by the 6 o'clock half
  const cl = loop[-1];
  const k = taper(total);
  const body = centreOutline(21.5 * k, -0.3, 3.0, 0.16, 0.9, 0.5);
  const cover = centreOutline(19.0 * k, 2.86, 3.5, 0.12, 0.3, 0.2);
  mesh(sweep(cl, total - claspHalf, total + claspHalf, body, { r: 0.7, mid: 12 }), ext.linkPolish, 'Clasp_Body', halves[-1]);
  mesh(sweep(cl, total - claspHalf + 1.5, total + claspHalf - 1.5, cover, { r: 0.3, mid: 12 }), ext.linkSatin, 'Clasp_Cover', halves[-1]);
  return { top: halves[1], bottom: halves[-1] };
}

// ---------- assembly ----------
export function buildWatch(M) {
  const ext = M.ext;

  const root = new THREE.Group(); root.name = 'Watch';
  const head = new THREE.Group(); head.name = 'Head'; root.add(head);

  const crystal = buildCrystal(ext, head);
  const bezel = buildBezel(ext, head);
  const bezelGlint = buildBezelGlint(bezel.spin);
  const dial = buildDial(ext, head);
  const caseG = buildCase(ext, head);
  const calibreSlot = new THREE.Group(); calibreSlot.name = 'Calibre_Slot'; head.add(calibreSlot);
  const calibreMount = new THREE.Group(); calibreMount.name = 'Calibre_Mount';
  calibreMount.rotation.y = Math.PI; calibreMount.position.z = DIM.calibreZ;
  calibreSlot.add(calibreMount);
  const caseback = buildCaseback(ext, head);
  const bracelet = buildBracelet(ext, head);

  const parts = {
    crystal: crystal.group, bezel: bezel.group, dial: dial.group, case: caseG,
    calibre: calibreSlot, caseback, braceletTop: bracelet.top, braceletBottom: bracelet.bottom,
  };
  const exterior = ['crystal', 'bezel', 'dial', 'case', 'caseback', 'braceletTop', 'braceletBottom'];
  const extMats = Object.values(ext);
  const D = DIM.explodeStep;
  // assembly order: crystal -> bezel -> dial with hands -> calibre -> case back
  const plan = { crystal: [3.1, 0.0], bezel: [2.1, 0.1], dial: [1.08, 0.2], calibre: [-1.22, 0.3], caseback: [-2.4, 0.4] };
  const away = { crystal: [0, 0, 80], bezel: [0, 0, 64], dial: [0, 0, 48], case: [0, 0, 36], caseback: [84, 0, -10] };
  let lastFade = -1, lastLinks = -1;

  const partT = { crystal: 0, bezel: 0, dial: 0, calibre: 0, caseback: 0 };
  // e: explode 0..1; a: exterior away 0..1; down: how far the 6 o'clock half of the bracelet
  // slides, mm (portrait frames keep it short: the copy lies right under the watch)
  function setExplode(e, a, down = 34) {
    for (const [name, [k, start]] of Object.entries(plan)) {
      const t = ease(clamp01((e - start) / 0.6));
      partT[name] = t;
      parts[name].position.set(0, 0, k * D * t);
    }
    const aa = a * a;
    for (const [name, v] of Object.entries(away)) {
      const pos = parts[name].position;
      if (!(name in plan)) pos.set(0, 0, 0); // the case is not in the plan: start it from rest every frame
      pos.x += v[0] * aa; pos.y += v[1] * aa; pos.z += v[2] * aa;
    }
    // the bracelet comes off before the head comes apart: its halves slide apart along the watch
    // and dissolve on the way, so neither sails across the copy
    const tb = ease(clamp01(e / 0.5));
    parts.braceletTop.position.set(0, (34 + 30 * aa) * tb, -4 * tb);
    parts.braceletBottom.position.set(0, -(down + 30 * aa) * tb, -4 * tb);
    // fade the exterior out on the way to the calibre section: the parts dissolve while they have
    // only begun to drift (a^2 of their way), so nothing sails across the copy
    const f = 1 - smoothstep(0.03, 0.45, a);
    const fl = f * (1 - smoothstep(0.04, 0.34, e)); // the bracelet's links
    if (Math.abs(f - lastFade) > 0.002 || Math.abs(fl - lastLinks) > 0.002) {
      lastFade = f; lastLinks = fl;
      for (const m of extMats) {
        const k = m === ext.linkPolish || m === ext.linkSatin ? fl : f;
        const base = m.userData.base || (m.userData.base = { transparent: m.transparent, opacity: m.opacity });
        const fading = k < 0.999;
        const tr = fading || base.transparent;
        // OPAQUE is a program define: flipping `transparent` needs a program switch (pre-warmed in main.js)
        if (m.transparent !== tr) { m.transparent = tr; m.needsUpdate = true; }
        m.opacity = base.opacity * k;
        m.depthWrite = m.userData.noDepthWrite ? false : !fading || k > 0.6;
      }
      for (const n of exterior) {
        const k = n === 'braceletTop' || n === 'braceletBottom' ? fl : f;
        parts[n].visible = k > 0.002;
        parts[n].userData.fade = k; // the contact shadow fades with the part (stage.js)
      }
    }
  }

  function setTime(T) {
    // T: seconds since epoch (float). Seconds hand steps 5 times per second (18 000 vph).
    const d = new Date(T * 1000);
    const sec = d.getSeconds() + Math.floor(d.getMilliseconds() / 200) * 0.2;
    const min = d.getMinutes() + sec / 60;
    const hr = (d.getHours() % 12) + min / 60;
    dial.hands.second.rotation.z = -(sec / 60) * TAU;
    dial.hands.minute.rotation.z = -(min / 60) * TAU;
    dial.hands.hour.rotation.z = -(hr / 12) * TAU;
    return { sec, min, hr, date: d };
  }

  function setGlint(pos, intensity) {
    const on = intensity > 0.001;
    crystal.glint.visible = on; bezelGlint.mesh.visible = on;
    crystal.uniforms.uPos.value = pos; crystal.uniforms.uI.value = intensity * 0.55;
    bezelGlint.uniforms.uPos.value = pos * 1.15; bezelGlint.uniforms.uI.value = intensity * 0.42;
  }

  // points on the assembled watch (head space) used to find the lowest point for the floor shadow
  root.updateMatrixWorld(true);
  const floorPts = [];
  const v = new THREE.Vector3(), m4 = new THREE.Matrix4(), inst = new THREE.Matrix4();
  for (const name of ['case', 'bezel', 'caseback', 'braceletTop', 'braceletBottom']) {
    parts[name].traverse((o) => {
      if (!o.isMesh) return;
      const pos = o.geometry.attributes.position;
      const count = o.isInstancedMesh ? o.count : 1;
      const stride = Math.max(1, Math.floor(pos.count / (o.isInstancedMesh ? 40 : 260)));
      for (let k = 0; k < count; k++) {
        m4.copy(o.matrixWorld);
        if (o.isInstancedMesh) { o.getMatrixAt(k, inst); m4.multiply(inst); }
        for (let i = 0; i < pos.count; i += stride) floorPts.push(v.fromBufferAttribute(pos, i).applyMatrix4(m4).clone());
      }
    });
  }
  const tmp = new THREE.Vector3();
  function lowestY(matrix) {
    let min = Infinity;
    for (const p of floorPts) { tmp.copy(p).applyMatrix4(matrix); if (tmp.y < min) min = tmp.y; }
    return min;
  }

  return {
    root, head, parts, partT, calibreMount, bezelSpin: bezel.spin, hands: dial.hands,
    glints: [crystal.glint, bezelGlint.mesh],
    exteriorMaterials: extMats, setExplode, setTime, setGlint, lowestY,
  };
}
