// The light: a photo studio described by formulas. Softboxes, the sky and the floor are evaluated in the
// shader for every reflected ray, so mirror edges stay razor sharp and a brushed surface gets its true streak.
import * as THREE from 'three';

const DEG = Math.PI / 180;

// One rig for the whole page. Its axis (azimuth 0, elevation 0) is a dark hole where the lens looks through: a flat
// face that mirrors the lens stays black, everything around it catches the panels. Azimuth to the right, elevation up.
// size: half extents along the panel's own axes; k: brightness; soft: edge; grad: brighter towards its top; roll: degrees.
// day / deep: the same lamp in the studio and under water.
const LAMPS = [
  // three narrow panels that radiate from the lens: they draw the crisp grey sectors on the bezel
  { day: { az: -27, el: 13, size: [.24, .066], k: 2.3, soft: .012, grad: .25, roll: -20 }, deep: { az: -21, el: 12, size: [.30, .04], k: .10, soft: .10, grad: 0, roll: -20 } },
  { day: { az: 18.5, el: 23, size: [.24, .092], k: 2.5, soft: .012, grad: .75, roll: 63 }, deep: { az: 12, el: 24, size: [.30, .06], k: .35, soft: .10, grad: .5, roll: 74 } },
  { day: { az: 19, el: -23, size: [.24, .088], k: 1.5, soft: .012, grad: .85, roll: -40 }, deep: { az: 14, el: -17, size: [.30, .06], k: 0, soft: .10, grad: 0, roll: -40 } },
  // key, left; strip, right; bank over the lens; wash from behind the top; card on the table; two rims
  { day: { az: -64, el: 24, size: [.40, .72], k: 2.5, soft: .05, grad: .3, roll: 8 }, deep: { az: -48, el: 50, size: [.40, .34], k: .62, soft: .30, grad: .3, roll: 8 } },
  { day: { az: 60, el: 6, size: [.10, 1.15], k: 3.4, soft: .025, grad: .2, roll: -4 }, deep: { az: 66, el: 40, size: [.10, .70], k: .60, soft: .10, grad: .5, roll: -12 } },
  { day: { az: 0, el: 54, size: [1.10, .19], k: 2.3, soft: .05, grad: 0, roll: 2 }, deep: { az: 6, el: 66, size: [1.00, .30], k: .80, soft: .25, grad: 0, roll: 2 } },
  { day: { az: 180, el: 42, size: [1.35, .40], k: 1.9, soft: .22, grad: .2, roll: 0 }, deep: { az: 180, el: 58, size: [1.30, .50], k: .70, soft: .35, grad: .2, roll: 0 } },
  { day: { az: 0, el: -58, size: [.95, .22], k: 1.25, soft: .10, grad: 0, roll: 0 }, deep: { az: 0, el: -58, size: [.95, .22], k: 0, soft: .10, grad: 0, roll: 0 } },
  { day: { az: 118, el: 14, size: [.24, .95], k: 2.0, soft: .07, grad: .2, roll: -5 }, deep: { az: 118, el: 44, size: [.20, .70], k: .42, soft: .16, grad: .4, roll: -5 } },
  { day: { az: -124, el: 4, size: [.30, .90], k: 1.5, soft: .09, grad: .2, roll: 5 }, deep: { az: -124, el: 40, size: [.20, .70], k: .30, soft: .16, grad: .4, roll: 5 } },
  // the travelling glint: a thin strip that crosses in front of the watch
  { day: { az: 0, el: 6, size: [.055, 1.3], k: 0, soft: .02, grad: 0, roll: 24 }, deep: { az: 0, el: 6, size: [.055, 1.3], k: 0, soft: .02, grad: 0, roll: 24 } },
];
export const BOXES = LAMPS.length, GLINT = BOXES - 1;
const AIR = {
  day: { tint: [1, 1, 1], sky: [.205, .212, .202], floor: [.094, .096, .092], horizon: [.05, .052, .05] },
  deep: { tint: [.46, .78, .70], sky: [.020, .092, .086], floor: [.002, .010, .010], horizon: [.006, .026, .026] },
};

export function createStudio() {
  const arr = () => ({ value: Array.from({ length: BOXES }, () => new THREE.Vector4()) });
  const u = {
    uBC: arr(), uBU: arr(), uBV: arr(), uBS: arr(),
    uSky: { value: new THREE.Vector3() }, uFloor: { value: new THREE.Vector3() }, uHorizon: { value: new THREE.Vector3() },
    uTint: { value: new THREE.Vector3(1, 1, 1) }, uExposure: { value: 1 }, uTime: { value: 0 }, uWater: { value: 0 }, uGlow: { value: 0 }, uSurf: { value: new THREE.Vector4(0, 0, 1, 0) }, uNear: { value: 1 / 200 },
  };
  // every lamp has a dimmer: the intro switches them on one after another
  const dim = new Float32Array(BOXES).fill(1), glint = { pos: 0, power: 0 }, key = new THREE.Vector3(-.5, .6, .6);
  const q = new THREE.Quaternion(), e = new THREE.Euler(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  const mix = (x, y, t) => x + (y - x) * t;
  let last = '';

  // aim: where the hole of the rig points, degrees (the direction a flat dial mirrors at rest); deep: 0 studio, 1 under water
  function update({ aimX = 0, aimY = 0, deep = 0, ambient = 1 } = {}) {
    const id = [aimX, aimY, deep, ambient, glint.pos, glint.power, ...dim].map((v) => v.toFixed(3)).join();
    if (id === last) return;
    last = id;
    e.set(-aimY * DEG, aimX * DEG, 0, 'YXZ'); q.setFromEuler(e);
    for (const [n, un] of [['sky', u.uSky], ['floor', u.uFloor], ['horizon', u.uHorizon]]) un.value.set(...AIR.day[n].map((v, i) => mix(v, AIR.deep[n][i], deep) * ambient));
    u.uTint.value.set(...AIR.day.tint.map((v, i) => mix(v, AIR.deep.tint[i], deep)));
    key.set(0, 0, 0);
    for (let i = 0; i < BOXES; i++) {
      const p = LAMPS[i].day, s = LAMPS[i].deep, L = (k) => mix(p[k], s[k], deep);
      const az = (i === GLINT ? glint.pos : L('az')) * DEG, el = L('el') * DEG, roll = L('roll') * DEG, k = i === GLINT ? glint.power : L('k') * dim[i];
      c.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
      a.crossVectors(up, c).normalize(); b.crossVectors(c, a);
      a.applyQuaternion(q); b.applyQuaternion(q); c.applyQuaternion(q);
      const cr = Math.cos(roll), sr = Math.sin(roll);
      u.uBC.value[i].set(c.x, c.y, c.z, k);
      u.uBU.value[i].set(a.x * cr + b.x * sr, a.y * cr + b.y * sr, a.z * cr + b.z * sr, mix(p.size[0], s.size[0], deep));
      u.uBV.value[i].set(b.x * cr - a.x * sr, b.y * cr - a.y * sr, b.z * cr - a.z * sr, mix(p.size[1], s.size[1], deep));
      u.uBS.value[i].set(L('soft'), L('grad'), 0, 0);
      if (i === 3 || i === 5) key.addScaledVector(c, i === 3 ? 1 : .8); // the lamps that throw the shadows
    }
    key.normalize();
  }
  update();
  return { uniforms: u, update, dim, glint, key, lamps: LAMPS };
}

// GLSL: radiance of the studio along d. B and T are the spreads of a brushed finish, s2 the squared blur
export const STUDIO_GLSL = /* glsl */`
#define NB ${BOXES}
uniform vec4 uBC[NB], uBU[NB], uBV[NB], uBS[NB];
uniform vec3 uSky, uFloor, uHorizon, uTint;
float sg(float t) { return t * inversesqrt(1. + t * t); }
vec3 studio(vec3 d, vec3 B, vec3 T, float s2) {
  float sy = sqrt(s2 + B.y * B.y + T.y * T.y);
  float h = .5 + .5 * sg((d.y - .06) / (.26 + sy));
  vec3 L = mix(uFloor, uSky, h) * (.66 + .75 * d.y * d.y) - uHorizon * exp(-pow(d.y / (.16 + sy), 2.)) * .8;
  float w = 0.;
  for (int i = 0; i < NB; i++) {
    float k = uBC[i].w;
    if (k == 0.) continue;
    vec3 u = uBU[i].xyz, v = uBV[i].xyz;
    float z = 1.001 + dot(uBC[i].xyz, d), f = 2. / z, x = dot(d, u) * f, y = dot(d, v) * f;
    k *= min(1., (z - .001) * 40.);   // straight away from the lamp the projection folds back on itself: no light there
    float e = uBS[i].x; e *= e;
    float bx = dot(B, u), tx = dot(T, u), by = dot(B, v), ty = dot(T, v);
    float ix = inversesqrt(s2 + e * .25 + bx * bx + tx * tx), iy = inversesqrt(s2 + e * .25 + by * by + ty * ty);
    float hw = uBU[i].w, hh = uBV[i].w;
    float X = .5 * (sg((x + hw) * ix) - sg((x - hw) * ix)), Y = .5 * (sg((y + hh) * iy) - sg((y - hh) * iy));
    w += k * X * Y * (1. + uBS[i].y * clamp(y / hh, -1., 1.));
  }
  return max(L + w * uTint, 0.);
}`;
