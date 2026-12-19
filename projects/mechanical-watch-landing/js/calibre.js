// The calibre. models/eta6497.glb is used when it exists (Draco, one mesh per part, named);
// otherwise a procedural 6497-style movement is built with the same part names and roles.
//
// Calibre space (u, v, w), millimetres: seen from the case back, +w points at the viewer of the
// back, the top face of the mainplate is w = 0 and its dial side is w = -1.4. Level groups only
// translate along w, so anything parented to a level moves with it when the movement comes apart.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import {
  TAU, DEG, V2, arc, circlePts, chaikin, shape, extrude, gearShape, ringShape, latheZ, cylinderZ, merge,
  discUV, planarUV, smoothstep, clamp01,
} from './geom.js';

export const CAL = { diameter: 36.6, plateR: 18.3, step: 11 };

// labels, top level first (the order of disassembly)
export const LEVELS = [
  { key: 'balance', title: 'Мост баланса и баланс', note: '18 000 полуколебаний в час' },
  { key: 'pallet', title: 'Анкер', note: 'Швейцарский анкерный спуск' },
  { key: 'bridges', title: 'Мосты', note: 'Женевские полосы, синие винты' },
  { key: 'wheels', title: 'Колёса', note: 'Латунная колёсная передача' },
  { key: 'barrel', title: 'Барабан', note: 'Заводная пружина, 46 часов' },
  { key: 'plate', title: 'Платина', note: 'Основа калибра, перляж' },
];

const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

// ---------------------------------------------------------------- helpers
function hull(points) {
  const p = points.slice().sort((a, b) => a.x - b.x || a.y - b.y);
  const cross = (o, a, b) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
  const lower = [], upper = [];
  for (const q of p) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], q) <= 0) lower.pop();
    lower.push(q);
  }
  for (let i = p.length - 1; i >= 0; i--) {
    const q = p[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], q) <= 0) upper.pop();
    upper.push(q);
  }
  upper.pop(); lower.pop();
  return lower.concat(upper);
}

// quad from (x0, y0) to (x1, y1), counter-clockwise, widths w0 -> w1
function bar(x0, y0, x1, y1, w0, w1 = w0) {
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  return [
    V2(x0 + (nx * w0) / 2, y0 + (ny * w0) / 2), V2(x0 - (nx * w0) / 2, y0 - (ny * w0) / 2),
    V2(x1 - (nx * w1) / 2, y1 - (ny * w1) / 2), V2(x1 + (nx * w1) / 2, y1 + (ny * w1) / 2),
  ];
}

const rot2 = (pts, a) => {
  const c = Math.cos(a), s = Math.sin(a);
  return pts.map((p) => V2(p.x * c - p.y * s, p.x * s + p.y * c));
};

// spiral strip with a rectangular section; local origin on the balance axis
function hairspringGeometry({ r0, r1, turns, t, w0, h, a0 = 0, seg = 72 }) {
  const n = Math.ceil(turns * seg);
  const P = [], N = [], I = [];
  const strip = (fn) => {
    const base = P.length / 3;
    for (let i = 0; i <= n; i++) {
      const s = i / n, a = a0 + (s - 1) * turns * TAU, r = r0 + (r1 - r0) * s;
      const c = Math.cos(a), si = Math.sin(a);
      const [[ra, za], [rb, zb], nr, nz] = fn(r);
      P.push(c * ra, si * ra, za, c * rb, si * rb, zb);
      N.push(c * nr, si * nr, nz, c * nr, si * nr, nz);
    }
    for (let i = 0; i < n; i++) {
      const k = base + i * 2;
      I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
    }
  };
  strip((r) => [[r - t / 2, w0 + h], [r + t / 2, w0 + h], 0, 1]);
  strip((r) => [[r + t / 2, w0], [r - t / 2, w0], 0, -1]);
  strip((r) => [[r + t / 2, w0 + h], [r + t / 2, w0], 1, 0]);
  strip((r) => [[r - t / 2, w0], [r - t / 2, w0 + h], -1, 0]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setIndex(I);
  return g;
}

// the hairspring "breathes": coil i turns by theta * (1 - t), t = 0 at the collet, 1 at the stud
function hairspringMaterial(base, uniforms) {
  const m = base.clone();
  m.name = 'hairspring-live';
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uHsTheta = uniforms.theta;
    sh.uniforms.uHsR = uniforms.r;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
uniform float uHsTheta;
uniform vec2 uHsR;
vec2 hsRot(vec2 p, float a) { float c = cos(a), s = sin(a); return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
float hsT = clamp((length(position.xy) - uHsR.x) / (uHsR.y - uHsR.x), 0.0, 1.0);
float hsA = uHsTheta * (1.0 - hsT);
objectNormal.xy = hsRot(objectNormal.xy, hsA);`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
transformed.xy = hsRot(transformed.xy, hsA);`);
  };
  m.customProgramCacheKey = () => 'hairspring-breathing';
  return m;
}

function screwGeos(r, x, y, w, ang) {
  const head = latheZ([[r, 0], [r, 0.17], [r - 0.12, 0.25], [0, 0.25]], 28);
  head.translate(x, y, w);
  const slot = new THREE.BoxGeometry(2 * (r - 0.12), Math.max(0.11, r * 0.17), 0.07);
  slot.rotateZ(ang);
  slot.translate(x, y, w + 0.22);
  return { head, slot };
}

function jewelGeos(r, x, y, w) {
  const sink = latheZ([[r + 0.42, w + 0.008], [r - 0.01, w + 0.005]], 32);
  sink.translate(x, y, 0);
  const ruby = cylinderZ(r, 0.08, w - 0.05, 28);
  ruby.translate(x, y, 0);
  return { sink, ruby };
}

// ---------------------------------------------------------------- procedural movement
function buildProcedural(M) {
  const C = M.cal;
  const root = new THREE.Group(); root.name = 'Calibre_6497';
  const levels = LEVELS.map((l, i) => { const g = new THREE.Group(); g.name = `Level_${i}_${l.key}`; root.add(g); return g; });
  const mesh = (parent, geo, mat, name) => { const m = new THREE.Mesh(geo, mat); m.name = name; parent.add(m); return m; };
  const pivot = (parent, name, [x, y]) => { const g = new THREE.Group(); g.name = name; g.position.set(x, y, 0); parent.add(g); return g; };
  const P = {
    barrel: [-6.8, 5.6], centre: [0, 0], third: [5.66, -0.69], fourth: [8.2, -5.9], escape: [4.6, -9.4],
    pallet: [1.0, -10.2], balance: [-4, -10], crown: [-13.43, -0.48],
  };
  const R = 17.9;
  const edge = (a0, a1, r = R) => arc(0, 0, r, a0, a1, 1.5);
  const band = (a0, a1, r0, r1 = R) => [...edge(a0, a1, r1), ...edge(a1, a0, r0)];
  const small = levels.map(() => ({ heads: [], slots: [], sinks: [], rubies: [] }));
  const screw = (lvl, r, [x, y], w, ang = 0.7) => { const s = screwGeos(r, x, y, w, ang); small[lvl].heads.push(s.head); small[lvl].slots.push(s.slot); };
  const jewel = (lvl, r, [x, y], w) => { const j = jewelGeos(r, x, y, w); small[lvl].sinks.push(j.sink); small[lvl].rubies.push(j.ruby); };
  const bridge = (lvl, name, outline, holes, w0, w1, foot) => {
    mesh(levels[lvl], extrude(shape(outline, holes), w1 - w0, { bevel: 0.16, segs: 2, z0: w0, smooth: 50 }), [C.bridge, C.bevel], name);
    if (foot) mesh(levels[lvl], extrude(shape(foot), w0 + 0.02, { z0: 0, smooth: 50 }), [C.bridge, C.bevel], `${name}_Foot`);
  };

  // ---- level 5: mainplate, with a recess under the balance
  mesh(levels[5], extrude(shape(circlePts(CAL.plateR, 256), [circlePts(6.4, 96, ...P.balance)]), 0.7, { bevel: 0.12, segs: 2, z0: -0.7 }), [C.plate, C.steel], 'Mainplate');
  mesh(levels[5], extrude(shape(circlePts(CAL.plateR, 256)), 0.7, { bevel: 0.12, segs: 2, z0: -1.4 }), [C.plate, C.steel], 'Mainplate_Dial_Side');

  // ---- level 4: barrel
  const barrel = pivot(levels[4], 'Barrel', P.barrel);
  mesh(barrel, merge([
    extrude(gearShape({ r: 7.6, teeth: 96, depth: 0.3, spokes: 0, hole: 1.0 }), 0.5, { z0: 0.25, smooth: 0 }),
    latheZ([[7.25, 0.74], [7.25, 1.66], [7.08, 1.8], [1.0, 1.8]], 160),
  ]), C.brass, 'Barrel_Drum');
  mesh(barrel, cylinderZ(0.98, 2.1, -0.2, 32), C.steel, 'Barrel_Arbor');

  // ---- level 3: going train and escape wheel
  const wheel = (name, at, spec, w0, thick, pin, arborR, arborTop, mat) => {
    const g = pivot(levels[3], name, at);
    const body = extrude(gearShape(spec), thick, { z0: w0, smooth: 0 });
    const collet = cylinderZ(Math.max(0.45, spec.r * spec.hub * 0.8), 0.2, w0 + thick, 28);
    mesh(g, merge([body, collet]), mat, `${name}_Wheel`);
    const pg = extrude(gearShape({ r: pin.r, teeth: pin.teeth, depth: pin.depth, spokes: 0, hole: 0 }), pin.w1 - pin.w0, { z0: pin.w0, smooth: 0 });
    mesh(g, merge([pg, cylinderZ(arborR, arborTop + 0.05, -0.05, 20)]), C.steel, `${name}_Pinion`);
    return g;
  };
  const centre = wheel('Center_Wheel', P.centre, { r: 4.8, teeth: 80, depth: 0.2, spokes: 4, hub: 0.2, rim: 0.09, spokeW: 0.1, hole: 0.42 }, 1.4, 0.24, { r: 1.2, teeth: 12, depth: 0.3, w0: 0.2, w1: 0.8 }, 0.42, 1.9, C.brass);
  const third = wheel('Third_Wheel', P.third, { r: 5.0, teeth: 75, depth: 0.2, spokes: 4, hub: 0.18, rim: 0.09, spokeW: 0.1, hole: 0.2 }, 0.95, 0.24, { r: 0.9, teeth: 10, depth: 0.24, w0: 1.33, w1: 1.72 }, 0.2, 1.9, C.brass);
  const fourth = wheel('Fourth_Wheel', P.fourth, { r: 4.3, teeth: 70, depth: 0.2, spokes: 4, hub: 0.2, rim: 0.1, spokeW: 0.11, hole: 0.2 }, 0.35, 0.24, { r: 0.8, teeth: 10, depth: 0.22, w0: 0.88, w1: 1.27 }, 0.2, 1.9, C.brass);
  const escape = wheel('Escape_Wheel', P.escape, { r: 2.4, teeth: 15, depth: 0.45, spokes: 5, hub: 0.28, rim: 0.12, spokeW: 0.1, hole: 0.15, profile: 'club' }, 0.9, 0.2, { r: 0.72, teeth: 7, depth: 0.2, w0: 0.3, w1: 0.66 }, 0.15, 1.3, C.steel);

  // ---- level 2: barrel bridge, train bridge, ratchet and crown wheels
  const barrelBridge = chaikin([...edge(97, 194), V2(-12.2, -4.9), V2(-7.6, -3.9), V2(-4.9, -2.4), V2(-3.0, -0.4), V2(-2.3, 3.2), V2(-2.5, 9.5)], 2);
  bridge(2, 'Barrel_Bridge', barrelBridge, [], 1.9, 3.1, band(99, 192, 16.3));
  const trainBridge = chaikin([...edge(-50, 95.3), V2(-1.98, 9.5), V2(-1.78, 3.2), V2(-2.5, -0.9), V2(-1.2, -3.3), V2(1.6, -5.0), V2(4.2, -6.0), V2(6.6, -7.6), V2(9.3, -10.6)], 2);
  bridge(2, 'Train_Bridge', trainBridge, [circlePts(2.6, 64, 8.6, 1.8)], 1.9, 3.1, band(-48, 93, 16.3));
  const ratchet = extrude(gearShape({ r: 6.2, teeth: 60, depth: 0.34, spokes: 0, hole: 0, profile: 'saw' }), 0.4, { bevel: 0.04, segs: 1, z0: 3.1, smooth: 0 });
  discUV(ratchet, 6.2);
  ratchet.translate(...P.barrel, 0);
  mesh(levels[2], ratchet, C.grained, 'Ratchet_Wheel');
  const crownW = extrude(gearShape({ r: 2.8, teeth: 30, depth: 0.24, spokes: 0, hole: 0 }), 0.35, { bevel: 0.03, segs: 1, z0: 3.1, smooth: 0 });
  discUV(crownW, 2.8);
  crownW.translate(...P.crown, 0);
  mesh(levels[2], crownW, C.grained, 'Crown_Wheel');
  screw(2, 1.25, P.barrel, 3.5, 0.4);
  screw(2, 0.85, P.crown, 3.45, 1.2);
  for (const at of [[-15.6, 6.5], [-9.0, -2.6], [-5.5, 14.5], [14.5, 3.0], [12.6, -9.2], [2.6, 14.0]]) screw(2, 0.75, at, 3.1, Math.atan2(at[1], at[0]) + 0.5);
  jewel(2, 0.5, P.centre, 3.1);
  jewel(2, 0.45, P.third, 3.1);
  jewel(2, 0.45, P.fourth, 3.1);

  // ---- level 1: pallet fork and pallet bridge (it sits below the balance rim)
  const pallet = pivot(levels[1], 'Pallet_Fork', P.pallet);
  const toBal = Math.atan2(P.balance[1] - P.pallet[1], P.balance[0] - P.pallet[0]);
  const lever = rot2([
    V2(-0.3, -0.3), V2(2.9, -0.2), V2(3.3, -0.55), V2(4.2, -0.55), V2(4.2, -0.2), V2(3.75, -0.2),
    V2(3.75, 0.2), V2(4.2, 0.2), V2(4.2, 0.55), V2(3.3, 0.55), V2(2.9, 0.2), V2(-0.3, 0.3),
  ], toBal);
  const stones = [[2.34, -8.32], [3.01, -11.33]].map(([x, y]) => [x - P.pallet[0], y - P.pallet[1]]);
  const esc = [P.escape[0] - P.pallet[0], P.escape[1] - P.pallet[1]];
  const palletBody = [
    extrude(shape(lever), 0.2, { z0: 0.92, smooth: 0 }),
    ...stones.map(([x, y]) => extrude(shape(bar(0, 0, x, y, 0.46, 0.36)), 0.2, { z0: 0.92, smooth: 0 })),
    extrude(shape(circlePts(0.5, 28)), 0.2, { z0: 0.92, smooth: 0 }),
    cylinderZ(0.15, 1.35, -0.05, 16),
  ];
  mesh(pallet, merge(palletBody), C.steel, 'Pallet_Fork_Body');
  const stoneGeos = stones.map(([x, y]) => {
    const dx = esc[0] - x, dy = esc[1] - y, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L;
    return extrude(shape(bar(x - ux * 0.2, y - uy * 0.2, x + ux * 0.42, y + uy * 0.42, 0.26)), 0.24, { z0: 0.9, smooth: 0 });
  });
  mesh(pallet, merge(stoneGeos), C.ruby, 'Pallet_Stones');
  const pbA = chaikin(hull([...edge(-97, -87), ...circlePts(1.3, 32, ...P.pallet)]), 2);
  const pbB = chaikin(hull([...edge(-83, -72), ...circlePts(1.2, 32, ...P.escape)]), 2);
  bridge(1, 'Pallet_Bridge', pbA, [], 1.3, 1.95, band(-97, -72, 16.4));
  bridge(1, 'Pallet_Bridge_Escape', pbB, [], 1.3, 1.95, null);
  jewel(1, 0.38, P.pallet, 1.95);
  jewel(1, 0.38, P.escape, 1.95);
  screw(1, 0.62, [Math.cos(-92 * DEG) * 16.6, Math.sin(-92 * DEG) * 16.6], 1.95, 0.3);

  // ---- level 0: balance, hairspring, balance cock with regulator
  const balance = pivot(levels[0], 'Balance_Wheel', P.balance);
  const arms = [90, 210, 330].map((a) => extrude(shape(rot2(bar(0.4, 0, 5.45, 0, 0.55, 0.4), a * DEG)), 0.3, { z0: 2.15, smooth: 0 }));
  mesh(balance, merge([
    extrude(ringShape(5.8, 5.25, 160), 0.45, { bevel: 0.05, segs: 1, z0: 2.1, smooth: 40 }),
    ...arms,
    cylinderZ(0.62, 0.42, 2.1, 28),
  ]), C.gold, 'Balance_Rim');
  mesh(balance, merge([
    cylinderZ(0.22, 2.9, 0, 16),
    cylinderZ(0.9, 0.1, 0.95, 32),
    cylinderZ(0.55, 0.26, 2.58, 24),
  ]), C.steel, 'Balance_Staff');
  const pin = cylinderZ(0.09, 0.3, 0.92, 12); pin.translate(0.62, 0, 0);
  mesh(balance, pin, C.ruby, 'Impulse_Pin');

  const footAngle = -146;
  const studA = Math.atan2(Math.sin(footAngle * DEG) * 16.8 - P.balance[1], Math.cos(footAngle * DEG) * 16.8 - P.balance[0]);
  const hsUniforms = { theta: { value: 0 }, r: { value: new THREE.Vector2(0.7, 3.65) } };
  const hs = mesh(levels[0], hairspringGeometry({ r0: 0.72, r1: 3.62, turns: 11, t: 0.07, w0: 2.63, h: 0.17, a0: studA }), hairspringMaterial(C.hairspring, hsUniforms), 'Hairspring');
  hs.position.set(...P.balance, 0);
  const stud = new THREE.BoxGeometry(0.55, 0.5, 0.32);
  stud.translate(Math.cos(studA) * 3.75 + P.balance[0], Math.sin(studA) * 3.75 + P.balance[1], 2.75);
  const cock = chaikin(hull([...edge(-160, -132), ...circlePts(2.3, 40, ...P.balance)]), 2);
  bridge(0, 'Balance_Cock', cock, [], 2.9, 3.65, band(-160, -132, 15.7));
  const idxEnd = [P.balance[0] + Math.cos(68 * DEG) * 6.2, P.balance[1] + Math.sin(68 * DEG) * 6.2];
  mesh(levels[0], merge([
    extrude(shape(bar(...P.balance, ...idxEnd, 0.75, 0.22)), 0.1, { z0: 3.65, smooth: 0 }),
    extrude(shape(circlePts(1.55, 48, ...P.balance), [circlePts(1.0, 48, ...P.balance)]), 0.1, { z0: 3.65, smooth: 0 }),
    stud,
  ]), C.steel, 'Regulator_Index');
  const lyre = latheZ([[0.95, 3.65], [0.95, 3.72], [0.6, 3.74]], 32); lyre.translate(...P.balance, 0);
  mesh(levels[0], lyre, C.gold, 'Shock_Setting');
  jewel(0, 0.4, P.balance, 3.745);
  screw(0, 0.7, [Math.cos(footAngle * DEG) * 16.8, Math.sin(footAngle * DEG) * 16.8], 3.65, 1.0);

  // merged small parts, one draw call per material and level
  small.forEach((s, i) => {
    if (s.heads.length) {
      mesh(levels[i], merge(s.heads), C.blue, `Screws_L${i}`);
      mesh(levels[i], merge(s.slots), C.slot, `Screw_Slots_L${i}`);
    }
    if (s.rubies.length) {
      mesh(levels[i], merge(s.sinks), C.bevel, `Jewel_Sinks_L${i}`);
      mesh(levels[i], merge(s.rubies), C.ruby, `Jewels_L${i}`);
    }
  });

  const anchors = [
    [-9.45, -11.98, 2.55], // balance rim
    [2.6, -12.9, 1.95], // pallet bridge
    [11.4, 5.6, 3.1], // train bridge
    [-3.08, 3.68, 1.65], // centre wheel
    [-13.0, 9.3, 1.8], // barrel drum
    [17.0, -6.2, 0], // plate rim
  ];
  return {
    root, levels, anchors,
    movers: { balance, hairspring: hsUniforms, pallet, escape, centre, third, fourth, barrel },
  };
}

// ---------------------------------------------------------------- GLB movement
// Mesh names come from the STEP tree; these patterns cover English, French and German part names.
const ROLE_RULES = [
  ['hairspring', /hair\s*spring|hairspring|spiral|spirale|unruhspirale/],
  ['balanceCock', /cock|coq|balance[\s_-]*bridge|pont[\s_-]*de[\s_-]*balancier|unruhkloben/],
  ['regulator', /regulat|raquette|index|stud|piton|shock|incabloc|kif/],
  ['balance', /balance|balancier|unruh|roller|plateau|impulse|ellipse/],
  ['palletBridge', /pallet[\s_-]*(bridge|cock)|anchor[\s_-]*bridge|pont[\s_-]*d.?ancre|ankerkloben|ankerbr/],
  ['pallet', /pallet|anchor|ancre|anker|lever|fork|fourchette/],
  ['escape', /escape|echappement|échappement|ankerrad/],
  ['ratchet', /ratchet|rochet|sperrad|crown[\s_-]*wheel|couronne|kronrad|click|cliquet|klinke/],
  ['screw', /screw|\bvis\b|schraube/],
  ['jewel', /jewel|ruby|rubis|stein|pierre|chaton/],
  ['barrel', /barrel|barillet|federhaus|mainspring|ressort/],
  ['bridge', /bridge|pont|br[uü]cke|kloben/],
  ['wheel', /wheel|roue|\brad\b|pinion|pignon|gear|trieb|minuterie/],
  ['plate', /plate|platine|werkplatte|main[\s_-]*plate/],
  ['keyless', /stem|tige|setting|yoke|sliding|winding|bascule|tirette|kupplung|aufzug/],
];
const ROLE_LEVEL = {
  hairspring: 0, balanceCock: 0, regulator: 0, balance: 0,
  palletBridge: 1, pallet: 1,
  ratchet: 2, bridge: 2,
  escape: 3, wheel: 3,
  barrel: 4,
  plate: 5, keyless: 5,
};
function classify(name) {
  const n = name.toLowerCase();
  for (const [role, re] of ROLE_RULES) if (re.test(n)) return role;
  return null;
}
function wheelKey(name) {
  const n = name.toLowerCase();
  if (/cent|great|grande|minute[\s_-]*wheel|großbod|grossbod/.test(n)) return 'centre';
  if (/third|3rd|moyenne|kleinbod/.test(n)) return 'third';
  if (/fourth|4th|seconde|second|sekunden/.test(n)) return 'fourth';
  return null;
}

function loadGLB(url, dracoPath, onProgress) {
  return new Promise((resolve, reject) => {
    const loader = new GLTFLoader();
    const draco = new DRACOLoader();
    draco.setDecoderPath(dracoPath);
    loader.setDRACOLoader(draco);
    loader.load(url, (g) => { draco.dispose(); resolve(g); }, (e) => {
      if (onProgress) onProgress(e.total ? e.loaded / e.total : Math.min(0.95, e.loaded / 8e6));
    }, (err) => { draco.dispose(); reject(err); });
  });
}

function prepareGLB(gltf, M) {
  const C = M.cal;
  const scene = gltf.scene;
  scene.updateMatrixWorld(true);
  const items = [];
  scene.traverse((o) => {
    if (!o.isMesh || !o.geometry || !o.geometry.attributes.position) return;
    const names = [];
    for (let p = o; p && p !== scene; p = p.parent) if (p.name) names.push(p.name);
    const geo = o.geometry.clone();
    geo.applyMatrix4(o.matrixWorld);
    const name = names.join(' / ') || `part_${items.length}`;
    const role = classify(name);
    items.push({ name, geo, role });
  });
  if (!items.length) throw new Error('GLB has no meshes');

  // orientation: the thinnest axis is the thickness of the movement
  const all = new THREE.Box3();
  for (const it of items) { it.geo.computeBoundingBox(); all.union(it.geo.boundingBox); }
  const size = all.getSize(new THREE.Vector3());
  const ax = [size.x, size.y, size.z];
  const t = ax.indexOf(Math.min(...ax));
  const perm = [[1, 2, 0], [2, 0, 1], [0, 1, 2]][t];
  const R = new THREE.Matrix4().set(
    perm[0] === 0 ? 1 : 0, perm[0] === 1 ? 1 : 0, perm[0] === 2 ? 1 : 0, 0,
    perm[1] === 0 ? 1 : 0, perm[1] === 1 ? 1 : 0, perm[1] === 2 ? 1 : 0, 0,
    perm[2] === 0 ? 1 : 0, perm[2] === 1 ? 1 : 0, perm[2] === 2 ? 1 : 0, 0,
    0, 0, 0, 1,
  );
  for (const it of items) { it.geo.applyMatrix4(R); it.geo.computeBoundingBox(); }
  const boxOf = (list) => { const b = new THREE.Box3(); for (const it of list) b.union(it.geo.boundingBox); return b; };
  let plates = items.filter((it) => it.role === 'plate');
  if (!plates.length) {
    // the largest flat part is the mainplate
    let best = null, area = 0;
    for (const it of items) { const s = it.geo.boundingBox.getSize(new THREE.Vector3()); if (s.x * s.y > area) { area = s.x * s.y; best = it; } }
    best.role = 'plate'; plates = [best];
  }
  let pb = boxOf(plates), ab = boxOf(items);
  const pc = pb.getCenter(new THREE.Vector3()), ac = ab.getCenter(new THREE.Vector3());
  const flip = pc.z > ac.z; // bridges must sit on +w
  const ps = pb.getSize(new THREE.Vector3());
  const s = CAL.diameter / Math.max(ps.x, ps.y);
  const T = new THREE.Matrix4().makeTranslation(-pc.x, -pc.y, flip ? -pb.min.z : -pb.max.z);
  const F = new THREE.Matrix4().makeRotationX(flip ? Math.PI : 0);
  const S = new THREE.Matrix4().makeScale(s, s, s);
  const X = new THREE.Matrix4().multiplyMatrices(S, F).multiply(T);
  for (const it of items) {
    it.geo.applyMatrix4(X);
    for (const k of Object.keys(it.geo.attributes)) if (!['position', 'normal'].includes(k)) it.geo.deleteAttribute(k);
    if (!it.geo.attributes.normal) it.geo.computeVertexNormals();
    planarUV(it.geo);
    it.geo.computeBoundingBox();
    const b = it.geo.boundingBox;
    it.c = b.getCenter(new THREE.Vector3());
    it.size = b.getSize(new THREE.Vector3());
    // unnamed parts: decide by height
    if (!it.role) it.role = it.c.z > 2.0 ? 'bridge' : it.c.z > 0.2 ? 'wheel' : 'plate';
    it.level = ROLE_LEVEL[it.role] ?? 5;
  }
  // screws and jewels belong to the part right under them
  for (const it of items) {
    if (it.role !== 'screw' && it.role !== 'jewel') continue;
    let host = null, best = Infinity;
    for (const o of items) {
      if (o === it || o.role === 'screw' || o.role === 'jewel') continue;
      const b = o.geo.boundingBox;
      if (it.c.x < b.min.x || it.c.x > b.max.x || it.c.y < b.min.y || it.c.y > b.max.y) continue;
      const d = Math.abs(it.geo.boundingBox.min.z - b.max.z);
      if (d < best) { best = d; host = o; }
    }
    it.level = host ? host.level : 2;
  }

  const root = new THREE.Group(); root.name = 'Calibre_6497_GLB';
  const levels = LEVELS.map((l, i) => { const g = new THREE.Group(); g.name = `Level_${i}_${l.key}`; root.add(g); return g; });
  const matFor = (role) => ({
    plate: C.plate, bridge: C.bridge, palletBridge: C.bridge, balanceCock: C.bridge, ratchet: C.grained,
    wheel: C.brass, barrel: C.brass, escape: C.steel, pallet: C.steel, balance: C.gold, regulator: C.steel,
    screw: C.blue, jewel: C.ruby, keyless: C.steel,
  }[role] || C.steel);

  // moving groups
  const movers = { hairspring: null };
  const groupBy = (key, list) => {
    if (!list.length) return null;
    const main = list.reduce((a, b) => (a.size.x * a.size.y >= b.size.x * b.size.y ? a : b));
    const g = new THREE.Group(); g.name = key;
    g.position.set(main.c.x, main.c.y, 0);
    for (const it of list) {
      it.geo.translate(-main.c.x, -main.c.y, 0);
      const m = new THREE.Mesh(it.geo, matFor(it.role)); m.name = it.name;
      g.add(m); it.used = true;
    }
    levels[list[0].level].add(g);
    return g;
  };
  const by = (fn) => items.filter((it) => !it.used && fn(it));
  movers.balance = groupBy('Balance', by((it) => it.role === 'balance'));
  const hsItems = by((it) => it.role === 'hairspring');
  if (hsItems.length && movers.balance) {
    const cx = movers.balance.position.x, cy = movers.balance.position.y;
    const geo = merge(hsItems.map((it) => it.geo.translate(-cx, -cy, 0)));
    geo.computeBoundingBox();
    const rMax = Math.max(...[geo.boundingBox.max.x, -geo.boundingBox.min.x, geo.boundingBox.max.y, -geo.boundingBox.min.y]);
    const uni = { theta: { value: 0 }, r: { value: new THREE.Vector2(rMax * 0.18, rMax) } };
    const m = new THREE.Mesh(geo, hairspringMaterial(C.hairspring, uni)); m.name = 'Hairspring';
    m.position.set(cx, cy, 0); levels[0].add(m);
    hsItems.forEach((it) => { it.used = true; });
    movers.hairspring = uni;
  }
  movers.pallet = groupBy('Pallet', by((it) => it.role === 'pallet'));
  movers.escape = groupBy('Escape', by((it) => it.role === 'escape'));
  movers.barrel = groupBy('Barrel', by((it) => it.role === 'barrel'));
  for (const k of ['centre', 'third', 'fourth']) movers[k] = groupBy(k, by((it) => it.role === 'wheel' && wheelKey(it.name) === k));

  // everything else is static: merge per level and material
  const buckets = new Map();
  for (const it of items) {
    if (it.used) continue;
    const mat = matFor(it.role);
    if (it.role === 'ratchet') discUV(it.geo, Math.max(it.size.x, it.size.y) / 2, it.c.x, it.c.y);
    const key = `${it.level}|${mat.uuid}`;
    if (!buckets.has(key)) buckets.set(key, { level: it.level, mat, geos: [], names: [] });
    const b = buckets.get(key); b.geos.push(it.geo); b.names.push(it.name);
  }
  for (const b of buckets.values()) {
    const indexed = b.geos.every((g) => g.index);
    const geo = indexed ? mergeGeometries(b.geos, false) : merge(b.geos);
    if (!geo) continue;
    const m = new THREE.Mesh(geo, b.mat);
    m.name = b.names.length === 1 ? b.names[0] : `${b.mat.name}_L${b.level}`;
    levels[b.level].add(m);
  }

  // label anchors: top centre of each level
  const anchors = levels.map((g, i) => {
    if (i === 5) return [Math.cos(-20 * DEG) * 17, Math.sin(-20 * DEG) * 17, 0];
    const b = new THREE.Box3().setFromObject(g);
    if (b.isEmpty()) return [0, 0, 0];
    const c = b.getCenter(new THREE.Vector3());
    return [c.x, c.y, b.max.z];
  });
  return { root, levels, anchors, movers };
}

// ---------------------------------------------------------------- public
export async function createCalibre(M, { url, dracoPath, onProgress } = {}) {
  let built = null, source = 'procedural';
  if (url) {
    try {
      const gltf = await loadGLB(url, dracoPath, onProgress);
      built = prepareGLB(gltf, M);
      source = 'glb';
    } catch (err) {
      console.info('[calibre] %s not available, building the procedural movement.', url);
    }
  }
  if (!built) built = buildProcedural(M);
  const { root, levels, movers } = built;

  const anchors = built.anchors.map((p, i) => {
    const o = new THREE.Object3D(); o.name = `Anchor_${LEVELS[i].key}`;
    o.position.set(p[0], p[1], p[2]);
    levels[i].add(o);
    return o;
  });

  const sep = new Float32Array(6);
  function setExplode(e) {
    for (let k = 0; k < 5; k++) {
      const t = ease(clamp01((e - 0.085 * k) / 0.58));
      sep[k] = t;
      levels[k].position.z = (5 - k) * CAL.step * t;
    }
    sep[5] = sep[4];
  }

  // T: seconds since the epoch. 18 000 vph = 2.5 Hz balance, 5 beats per second.
  const AMP = 4.6, LIFT = 7 * DEG, STEP = TAU / 30;
  function update(T) {
    const bal = AMP * Math.sin(TAU * 2.5 * T);
    if (movers.balance) movers.balance.rotation.z = bal;
    if (movers.hairspring) movers.hairspring.theta.value = bal;
    if (movers.pallet) movers.pallet.rotation.z = LIFT * Math.max(-1, Math.min(1, bal / 0.35));
    const beats = T * 5, k = Math.floor(beats);
    const step = (k % 300) + smoothstep(0, 0.1, beats - k);
    if (movers.escape) movers.escape.rotation.z = -step * STEP;
    if (movers.fourth) movers.fourth.rotation.z = (step * STEP) / 10;
    if (movers.third) movers.third.rotation.z = -((T % 450) / 450) * TAU;
    if (movers.centre) movers.centre.rotation.z = ((T % 3600) / 3600) * TAU;
    if (movers.barrel) movers.barrel.rotation.z = -((T % 28800) / 28800) * TAU;
  }

  let meshes = 0;
  root.traverse((o) => { if (o.isMesh) meshes++; });
  return { root, levels, anchors, sep, setExplode, update, source, meshes };
}
