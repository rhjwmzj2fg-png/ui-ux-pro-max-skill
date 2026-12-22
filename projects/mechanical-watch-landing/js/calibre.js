// The movement: six levels of the modelled calibre 6497, live and separable.
// Calibre space (u, v, w), mm: seen from the back, +w towards the viewer, w = 0 is the top of the main plate.
import * as THREE from 'three';

const TAU = Math.PI * 2, DEG = Math.PI / 180;
const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const ease = (t) => t * t * t * (t * (t * 6 - 15) + 10);

export const LEVELS = [
  { key: 'balance', title: 'Мост баланса и\u00a0баланс', note: '18\u00a0000 полуколебаний в\u00a0час' },
  { key: 'pallet', title: 'Анкер', note: 'Швейцарский анкерный спуск' },
  { key: 'bridges', title: 'Мосты', note: 'Женевские полосы, синие винты' },
  { key: 'wheels', title: 'Колёса', note: 'Латунная колёсная передача' },
  { key: 'barrel', title: 'Барабан', note: 'Заводная пружина, 46\u00a0часов' },
  { key: 'plate', title: 'Платина', note: 'Основа калибра, перляж' },
];
const RISE = [58, 47.5, 33, 22, 11, 0];   // how far each level lifts off the plate in the exploded view, mm
const AXIS = { barrel: [-6.8, 5.6], centre: [0, 0], third: [5.66, -.69], fourth: [8.2, -5.9], escape: [4.6, -9.4], pallet: [1.0, -10.2], balance: [-4, -10] };
const LEVEL_OF = { balance: 0, cock: 0, pallet: 1, palletBridge: 1, barrelBridge: 2, trainBridge: 2, centre: 3, third: 3, fourth: 3, escape: 3, barrel: 4, plate: 5 };
// where the leader lines of the labels land: on the side of each part that faces the column, right or (portrait) left
const ANCHORS = {
  right: [[1.25, -10.6, 2.35], [3.1, -9.6, 1.5], [17.2, 1.2, 3.0], [12.1, -5.9, 1.3], [-1.04, .41, 1.2], [17.0, -6.2, 0]],
  left: [[-9.0, -13.2, 3.7], [1.65, -14.55, 2.2], [-16.2, -4.6, 1.4], [-3.3, 3.45, 1.6], [-13.0, 9.3, 1.8], [-16.8, -6.6, 0]],
};

// hairspring: a flat coil that breathes. t = 0 at the collet turns with the balance, t = 1 is held by the stud
function hairspring(fin, group) {
  const turns = 11.4, r0 = .74, r1 = 3.7, w0 = 2.62, h = .17, half = .022, SEG = 640;
  const pos = [], nor = [], idx = [];
  // position carries (t, side, height); the shader bends it
  for (let i = 0; i <= SEG; i++) for (const [s, z, ns, nz] of [[1, 0, 1, 0], [1, 1, 1, 0], [1, 1, 0, 1], [-1, 1, 0, 1], [-1, 1, -1, 0], [-1, 0, -1, 0]]) { pos.push(i / SEG, s, z); nor.push(ns, 0, nz); }
  for (let i = 0; i < SEG; i++) for (const k of [0, 2, 4]) { const a = i * 6 + k, b = a + 1, c = a + 6, d = a + 7; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx);
  const theta = { value: 0 }, m = fin.make('spring', group);
  m.defines.SPRING = 1; m.side = THREE.DoubleSide;
  m.uniforms.uSpring = { value: new THREE.Vector4(r0, r1, turns * TAU, w0) }; m.uniforms.uSpringB = { value: new THREE.Vector4(h, half, 206 * DEG, 0) }; m.uniforms.uTheta = theta;
  m.blending = THREE.NoBlending;
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.name = 'Hairspring';
  return { mesh, theta };
}

export function createCalibre(items, fin) {
  const root = new THREE.Group(); root.name = 'calibre';
  const levels = LEVELS.map((l, i) => { const g = new THREE.Group(); g.name = `level-${i}-${l.key}`; root.add(g); return g; });
  const groups = LEVELS.map(() => ({ fade: { value: 1 }, apart: { value: 0 }, glow: { value: 0 } }));
  groups[5].bare = { value: new THREE.Vector4(-8.5, -11, 8.5, 0) }; // where the foot of the balance cock stood on the plate
  const mats = new Map(), movers = {}; let meshes = 0;
  for (const [name, k] of Object.entries(LEVEL_OF)) {
    const it = items.get(`c:${name}`), g = new THREE.Group(); g.name = name;
    if (!it) throw new Error(`calibre part missing: ${name}`);
    for (const p of it.prims) {
      const key = `${k}:${p.mat}`;
      if (!mats.has(key)) { const m = fin.make(p.mat, groups[k]); m.blending = THREE.NoBlending; mats.set(key, m); }
      const mesh = new THREE.Mesh(p.geo, mats.get(key)); mesh.name = `${name}:${p.mat}`; g.add(mesh); meshes++;
    }
    if (AXIS[name]) { g.position.set(...AXIS[name], 0); movers[name] = g; }
    levels[k].add(g);
  }
  const hs = hairspring(fin, groups[0]); hs.mesh.position.set(...AXIS.balance, 0); levels[0].add(hs.mesh);
  const anchors = ANCHORS.right.map((p, i) => { const o = new THREE.Object3D(); levels[i].add(o); return o; });
  let side = '';
  function setSide(s) { if (s !== side) { side = s; anchors.forEach((o, i) => o.position.set(...ANCHORS[s][i])); } }
  setSide('right');

  const sep = new Float32Array(6);
  function setExplode(e) {
    for (let k = 0; k < 5; k++) {
      const t = ease(clamp01((e - .085 * k) / .58)); sep[k] = t;
      levels[k].position.z = RISE[k] * t;
    }
    sep[5] = sep[4];
    // baked shade between neighbours lifts as soon as they part
    for (let k = 0; k < 6; k++) groups[k].apart.value = clamp01(Math.max(k < 5 ? sep[k] - (sep[k + 1] || 0) * (k < 4 ? 1 : 0) : 0, k > 0 ? sep[k - 1] : 0, sep[k]) * 5);
    const lit = (x) => 1 - (1 - clamp01(x)) ** 2; // light runs in fast under a part that lifts
    groups[5].bare.value.w = lit(sep[0] * 8); groups[5].apart.value = lit(Math.max(sep[2] * 2.6, sep[4] * 5));
  }

  // T: seconds since the epoch. 18 000 beats an hour: the balance swings at 2.5 Hz, the train steps 5 times a second.
  const AMP = 4.6, LIFT = 6.5 * DEG, STEP = TAU / 30;
  const snap = (x) => { const t = clamp01(x / .1); return t * t * (3 - 2 * t); };
  function update(T) {
    const bal = AMP * Math.sin(TAU * 2.5 * T);
    movers.balance.rotation.z = bal; hs.theta.value = bal;
    movers.pallet.rotation.z = LIFT * Math.max(-1, Math.min(1, bal / .35));
    const beats = T * 5, k = Math.floor(beats), step = (k % 300) + snap(beats - k);
    movers.escape.rotation.z = -step * STEP;
    movers.fourth.rotation.z = (step * STEP) / 10;
    movers.third.rotation.z = -((T % 450) / 450) * TAU;
    movers.centre.rotation.z = ((T % 3600) / 3600) * TAU;
    movers.barrel.rotation.z = -((T % 28800) / 28800) * TAU;
  }
  return { root, levels, groups, anchors, setSide, sep, setExplode, update, meshes };
}
