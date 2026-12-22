// The watch: puts the modelled parts together, spreads them for the exploded view, turns the hands.
// Head space, mm: +Z out of the dial, +Y to 12, +X to 3. The dial face is z = 0.
import * as THREE from 'three';
import { STUDIO_GLSL } from './studio.js';
import { DIAL_GLSL } from './finish.js';

const TAU = Math.PI * 2, DEG = Math.PI / 180;
const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const smoothstep = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const ease = (t) => t * t * t * (t * (t * 6 - 15) + 10);

// taken from the model (tools/model): the drawing quotes these
export const DIM = { bezel: 44, height: 11.22, lug: 22, lugs: 50, top: 4.02, back: -7.2 };
const LOOP = { R: 31, zc: 23.386, side: 51.0, centre: 56.4, pitch: 16.35, rows: 6 };

export const COLOURS = {
  black: { dial: [.0055, .0055, .006], sun: .10, bezel: [.006, .006, .0065] },
  sage: { dial: [.150, .205, .150], sun: .62, bezel: [.042, .062, .043] },
  blue: { dial: [.010, .030, .105], sun: .95, bezel: [.007, .016, .055] },
};

const GLASS_VERT = /* glsl */`
varying vec3 vW, vN; varying float vZ;
void main() { vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vN = mat3(modelMatrix) * normal; vZ = abs(normal.z); gl_Position = projectionMatrix * viewMatrix * w; }`;
const GLASS_FRAG = /* glsl */`
uniform highp mat4 modelMatrix;
uniform float uFade, uExposure, uCoat, uApart, uNear; uniform vec3 uDraw;
varying vec3 vW, vN; varying float vZ;
${STUDIO_GLSL}
void main() {
  vec3 n = normalize(vN), v = normalize(cameraPosition - vW); float nv = abs(dot(n, v)); if (dot(n, v) < 0.) n = -n;
  vec3 dx = dFdx(vN), dy = dFdy(vN); float s2 = 3e-5 + min(dot(dx, dx) + dot(dy, dy), .3) * .5;
  vec3 r = normalize(reflect(-v, n) + vW * uNear), axis = normalize(mat3(modelMatrix) * vec3(0., 0., 1.)); float f = .035 + .965 * pow(1. - nv, 5.);
  // anti-reflective coating: a faint violet at rest, neutral at a grazing angle
  vec3 coat = mix(vec3(.30, .34, .62), vec3(1.), smoothstep(.0, .75, 1. - nv));
  vec3 e = studio(r, vec3(0.), vec3(0.), s2);
  float rim = 1. - smoothstep(.90, .99, vZ);                       // bevel and wall of the crystal
  // light piped through the edge: bright lines with clear glass between them
  vec3 t = refract(-v, n, .565), g = studio(t, vec3(0.), vec3(0.), .004) * .5 + studio(reflect(t, axis), vec3(0.), vec3(0.), .006) * .35;
  vec3 col = e * f * mix(coat * uCoat, vec3(1.), rim) + g * rim * (.35 + .5 * f);
  float a = mix(f * .35, .16 + .5 * f, rim);
  col = 1. - exp(-col * uExposure * 1.15);
  col = pow(max(col, 0.), vec3(.4545)) * mix(pow(max(f * 3., .02), .55), .82, rim);
  // lifted off the watch it stands against the light page: clear glass is drawn by its dark edges and a few glints
  if (uApart > .001) {
    float wall = 1. - smoothstep(.25, .75, vZ), edge = pow(1. - nv, mix(1.2, 2.4, wall));
    float ink = mix(.045 + .10 * edge, mix(.42, .16, wall) + .60 * edge * wall, rim);
    vec3 tone = mix(vec3(.50, .60, .55), vec3(.13, .17, .15), clamp(edge * wall + .25 * rim, 0., 1.));
    vec3 hi = 1. - exp(-e * uExposure * mix(.22 * f, .16 + .5 * f, rim));
    col = mix(col, tone * ink + hi * .9, uApart); a = mix(a, ink + hi.g * .5, uApart);
  }
  gl_FragColor = vec4(col, a) * uFade * (1. - clamp(dot(gl_FragCoord.xy, uDraw.xy) + uDraw.z + .5, 0., 1.));
}`;
const DEPTH_FRAG = 'void main() { gl_FragColor = vec4(0.); }';
// light that spills from the lume: a disc under the crystal that adds a soft halo round every marker and the hands, and
// a small one over the pearl of the bezel
const HALO_FRAG = /* glsl */`
uniform float uGlow, uFade; uniform vec4 uHands; varying vec2 vQ;
${DIAL_GLSL}
float spill(float d, float far) { return exp(-max(d, 0.) / far); }
float both(float a, float b) { return a + b - a * b; }
void main() {
  // the light of all twelve markers adds up, each measured from its own outline: no crease half way between two of them
  float near = 0., wide = 0.; vec2 q = vQ;
  for (int i = 0; i < 12; i++) {
    float d;
    if (i == 0) {
      vec2 t = vec2(abs(q.x), q.y);
      d = max(t.y - 13.12, dot(t - vec2(0., 8.72), vec2(.9255, -.3786))) < 0. ? 0. : min(seg(t, vec2(0., 13.12), vec2(1.8, 13.12), 0.), seg(t, vec2(1.8, 13.12), vec2(0., 8.72), 0.));
    } else if (i == 3 || i == 6 || i == 9) d = length(max(abs(q - vec2(0., 11.18)) - vec2(.865, 2.2), 0.));
    else d = length(q - vec2(0., 11.92)) - 1.34;
    near += spill(d, .85); wide += spill(d, 2.3);
    q = mat2(.8660254, .5, -.5, .8660254) * q;   // the next hour turns up
  }
  vec2 dh = vec2(sin(uHands.x), cos(uHands.x)), dm = vec2(sin(uHands.y), cos(uHands.y)), ds = vec2(sin(uHands.z), cos(uHands.z));
  float ring = length(vQ - dh * 5.36) - 1.3, arm = seg(vQ, dh * 1.6, dh * 8., .2), m = seg(vQ, dm * 2.2, dm * 12.6, .4), s = length(vQ - ds * 7.9) - .5;
  float a = near * .55 + wide * .26 + (both(spill(ring, .8), spill(arm, .8)) + spill(m, .8)) * .42 + spill(s, .7) * .35;
  a += both(both(spill(ring, 2.3), spill(arm, 2.3)), spill(m, 2.3)) * .2;
  a *= smoothstep(16.9, 14.6, length(vQ));
  vec3 c = vec3(.10, .62, .43) * a * uGlow * uFade;
  gl_FragColor = vec4(pow(c, vec3(.62)) * .62, 0.);
}`;
const PEARL_FRAG = /* glsl */`
uniform float uGlow, uFade; varying vec2 vQ;
void main() {
  float r = length(vQ), a = (exp(-max(r - .9, 0.) / .8) * .5 + exp(-max(r - .9, 0.) / 2.2) * .24) * smoothstep(6., 3.5, r);
  gl_FragColor = vec4(pow(vec3(.10, .62, .43) * a * uGlow * uFade, vec3(.62)) * .62, 0.);
}`;

export function buildWatch(items, fin, studio) {
  const root = new THREE.Group(), head = new THREE.Group(); root.name = 'watch'; root.add(head);
  const names = ['crystal', 'bezel', 'dial', 'case', 'calibre', 'caseback', 'braceletTop', 'braceletBottom'];
  const parts = {}, partT = {}, groups = {};
  for (const n of names) {
    const g = new THREE.Group(); g.name = n; head.add(g); parts[n] = g; partT[n] = 0;
    groups[n] = { fade: { value: 1 }, apart: { value: 0 }, glow: { value: 1 }, mats: [], veils: [] };
  }
  groups.case.bare = { value: new THREE.Vector4(0, 0, -19.3, 0) }; // the seat between the lugs, once the bracelet has left it
  const mats = new Map();
  const framed = (mat) => mat === 'hand' || mat === 'lume'; // the markers and hands know the outline of their lume
  const matFor = (mat, part, opt = {}) => {
    const key = `${part}:${mat}:${opt.band ? 1 : 0}:${opt.seam || ''}`;
    if (!mats.has(key)) {
      const m = fin.make(mat, groups[part], opt);
      m.blending = THREE.NoBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendEquation = THREE.AddEquation;
      mats.set(key, m); groups[part].mats.push(m);
    }
    return mats.get(key);
  };
  // while a part fades, a depth-only twin goes first: one sees its front, never its inside
  const veilMat = (src) => { const m = src.clone(); m.uniforms = src.uniforms; m.fragmentShader = DEPTH_FRAG; m.colorWrite = false; m.transparent = true; m.blending = THREE.NoBlending; return m; };
  const put = (name, part, parent = parts[part], opt = {}) => {
    const it = items.get(name), g = new THREE.Group(); g.name = name;
    for (const p of it.prims) {
      if (p.mat === 'glass') continue;
      const m = matFor(p.mat, part, framed(p.mat) ? { ...opt, seam: name } : opt);
      let mesh;
      if (opt.poses) { mesh = new THREE.InstancedMesh(p.geo, m, opt.poses.length); opt.poses.forEach((q, i) => mesh.setMatrixAt(i, q)); mesh.frustumCulled = false; }
      else if (opt.band) {
        const bg = new THREE.InstancedBufferGeometry(); for (const k of Object.keys(p.geo.attributes)) bg.setAttribute(k, p.geo.attributes[k]); bg.setIndex(p.geo.index);
        bg.setAttribute('aPhi', new THREE.InstancedBufferAttribute(new Float32Array(opt.band), 1)); bg.instanceCount = opt.band.length;
        mesh = new THREE.Mesh(bg, m); mesh.frustumCulled = false;
      } else mesh = new THREE.Mesh(p.geo, m);
      mesh.name = `${name}:${p.mat}`; g.add(mesh);
      if (part !== 'calibre') {
        const v = opt.poses ? new THREE.InstancedMesh(p.geo, null, opt.poses.length) : new THREE.Mesh(mesh.geometry);
        if (opt.poses) v.instanceMatrix = mesh.instanceMatrix;
        v.material = veilMat(m); v.frustumCulled = mesh.frustumCulled; v.renderOrder = -1; v.visible = false; v.name = 'veil'; groups[part].veils.push(v); g.add(v);
      }
    }
    parent.add(g); return g;
  };
  const rz = (a) => new THREE.Matrix4().makeRotationZ(a);

  // ---------------------------------------------------------------- case, bezel, dial
  put('case', 'case'); const crown = put('crown', 'case');
  const bezelSpin = new THREE.Group(); parts.bezel.add(bezelSpin);
  put('flute', 'bezel', bezelSpin, { poses: Array.from({ length: 60 }, (_, i) => rz(i * TAU / 60)) });
  put('insert', 'bezel', bezelSpin); put('pearl', 'bezel', bezelSpin);
  put('dial', 'dial'); put('rehaut', 'dial'); put('mark12', 'dial');
  const at = (h) => rz(-h * 30 * DEG);
  put('bar', 'dial', parts.dial, { poses: [3, 6, 9].map(at) });
  put('dot', 'dial', parts.dial, { poses: [1, 2, 4, 5, 7, 8, 10, 11].map(at) });
  const hands = {}; for (const n of ['hour', 'minute', 'second']) hands[n] = put(n, 'dial');

  // what stands on the lacquer is mirrored in it: upside-down twins that pass only where the dial covers them
  const mirror = new THREE.Group(); mirror.scale.z = -1; mirror.position.z = -.004; parts.dial.add(mirror);
  const mirrorMats = new Map();
  const reflectOf = (g, live) => {
    const c = new THREE.Group(); mirror.add(c);
    for (const m of g.children) {
      if (m.name === 'veil') continue;
      if (!mirrorMats.has(m.material)) {
        const q = m.material.clone(); q.uniforms = { ...m.material.uniforms, uGain: { value: .055 } };
        q.fragmentShader = m.material.fragmentShader.replace('void main() {', 'uniform float uGain;\nvoid main() {').replace(/gl_FragColor = vec4\((.*)\) \* uFade;/s, (_, a) => `float graze = pow(1. - clamp(dot(normalize(toWorld(vec3(0., 0., 1.))), v), 0., 1.), 3.);\n  gl_FragColor = vec4(min(${a.replace(/, 1\.$/, '')}, vec3(.62)) * (uGain + graze * .5) * (1. - drawn), 0.);`);
        q.depthFunc = THREE.GreaterDepth; q.depthWrite = false; q.blending = THREE.CustomBlending; q.blendSrc = THREE.OneFactor; q.blendDst = THREE.OneFactor; q.side = THREE.FrontSide;
        mirrorMats.set(m.material, q);
      }
      const t = m.isInstancedMesh ? new THREE.InstancedMesh(m.geometry, mirrorMats.get(m.material), m.count) : new THREE.Mesh(m.geometry, mirrorMats.get(m.material));
      if (m.isInstancedMesh) t.instanceMatrix = m.instanceMatrix;
      t.frustumCulled = false; t.renderOrder = -19; t.name = 'mirror'; c.add(t);
    }
    if (live) live.userData.twin = c;
    return c;
  };
  for (const g of parts.dial.children.slice()) if (['mark12', 'bar', 'dot'].includes(g.name)) reflectOf(g);
  for (const n of Object.keys(hands)) reflectOf(hands[n], hands[n]);
  parts.dial.traverse((o) => { if (o.name === 'dial:dial') o.renderOrder = -20; });

  // ---------------------------------------------------------------- movement, case back, sapphire
  const calibreMount = new THREE.Group(); calibreMount.position.z = -1.85; calibreMount.rotation.y = Math.PI; parts.calibre.add(calibreMount);
  put('back', 'caseback');
  const glass = (name, part) => {
    const m = new THREE.ShaderMaterial({ name: 'Sapphire', vertexShader: GLASS_VERT, fragmentShader: GLASS_FRAG, transparent: true, depthWrite: false, premultipliedAlpha: true,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...studio.uniforms, uDraw: fin.shared.draw, uFade: groups[part].fade, uApart: groups[part].apart, uCoat: { value: 1 } } });
    const mesh = new THREE.Mesh(items.get(name).prims[0].geo, m); mesh.name = 'Sapphire'; mesh.renderOrder = 10; parts[part].add(mesh); return m;
  };
  const crystal = glass('crystal', 'crystal'); glass('backglass', 'caseback');

  const haloDisc = (r, part, parent, frag, z) => {
    const m = new THREE.Mesh(new THREE.CircleGeometry(r, 48), new THREE.ShaderMaterial({ name: 'Halo', transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
      uniforms: { uGlow: studio.uniforms.uGlow, uFade: groups[part].fade, uHands: fin.shared.hands }, vertexShader: 'varying vec2 vQ; void main() { vQ = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: frag }));
    m.position.z = z; m.renderOrder = 9; m.visible = false; parent.add(m); return m;
  };
  const halos = [haloDisc(16.9, 'dial', parts.dial, HALO_FRAG, 3.1), haloDisc(6, 'bezel', bezelSpin, PEARL_FRAG, 3.42)]; halos[1].position.y = 19.15;
  function setGlow(on) { for (const h of halos) h.visible = on; }

  // ---------------------------------------------------------------- bracelet: a round loop of bent links
  for (const [part, sg] of [['braceletTop', 1], ['braceletBottom', -1]]) {
    groups[part].loop = { value: new THREE.Vector3(LOOP.R, LOOP.zc, 0) };
    const row = (from) => Array.from({ length: LOOP.rows }, (_, i) => sg * (from + LOOP.pitch * (i + .5)) * DEG);
    put('linkR', part, parts[part], { band: row(LOOP.side) }); put('linkL', part, parts[part], { band: row(LOOP.side) }); put('linkC', part, parts[part], { band: row(LOOP.centre) });
    const e = put('end', part); if (sg < 0) e.rotation.z = Math.PI;
    put('pin', part, parts[part], { band: [3, 4, 5].map((k) => sg * (LOOP.side + LOOP.pitch * (k + .5) + 2.4) * DEG) }); // screws of the links that come out
  }
  put('clasp', 'braceletBottom');

  // ---------------------------------------------------------------- exploded view
  // step: millimetres along the axis, start: when the part leaves; order from the glass down
  const plan = { crystal: [32.5, 0], bezel: [22, .1], dial: [11.3, .2], calibre: [-12.8, .3], caseback: [-25.2, .4] };
  const away = { crystal: [0, 0, 80], bezel: [0, 0, 64], dial: [0, 0, 48], case: [0, 0, 36], caseback: [84, 0, -10] };
  const exterior = ['crystal', 'bezel', 'dial', 'case', 'caseback', 'braceletTop', 'braceletBottom'];
  const fades = {};
  function setFade(n, f) {
    if (fades[n] !== undefined && Math.abs(fades[n] - f) < .002) return;
    fades[n] = f; const g = groups[n], on = f < .999 && f > .002;
    g.fade.value = f; parts[n].visible = f > .002; parts[n].userData.fade = f;
    for (const m of g.mats) { m.transparent = on; m.blending = on ? THREE.CustomBlending : THREE.NoBlending; }
    for (const v of g.veils) v.visible = on;
    if (n === 'dial') mirror.visible = !on;
  }
  function setExplode(e, a, down = 34) {
    for (const [name, [d, start]] of Object.entries(plan)) {
      const t = ease(clamp01((e - start) / .6)); partT[name] = t;
      parts[name].position.set(0, 0, d * t);
      groups[name].apart.value = smoothstep(.02, .45, t);
    }
    const aa = a * a;
    parts.case.position.set(0, 0, 0);
    for (const [name, v] of Object.entries(away)) { const p = parts[name].position; p.x += v[0] * aa; p.y += v[1] * aa; p.z += v[2] * aa; }
    groups.case.apart.value = Math.max(groups.bezel.apart.value, groups.calibre.apart.value);
    // the bracelet comes off before the head comes apart: its halves slide along the watch and dissolve on the way
    const tb = ease(clamp01(e / .5));
    groups.case.bare.value.w = smoothstep(.02, .3, tb);
    parts.braceletTop.position.set(0, (34 + 30 * aa) * tb, -4 * tb);
    parts.braceletBottom.position.set(0, -(down + 30 * aa) * tb, -4 * tb);
    const f = 1 - smoothstep(.03, .45, a), fl = f * (1 - smoothstep(.04, .34, e));
    for (const n of exterior) setFade(n, n.startsWith('bracelet') ? fl : f);
  }

  // ---------------------------------------------------------------- time, colours
  function setHands(hr, min, sec) {
    const a = (hr / 12) * TAU, b = (min / 60) * TAU, c = (sec / 60) * TAU;
    hands.hour.rotation.z = -a; hands.minute.rotation.z = -b; hands.second.rotation.z = -c;
    for (const h of Object.values(hands)) h.userData.twin.rotation.z = h.rotation.z;
    fin.shared.hands.value.set(a, b, c, fin.shared.hands.value.w);
  }
  function setTime(T, run = 1) {
    // T: seconds since epoch. The seconds hand makes 5 steps a second (18 000 beats an hour).
    // run: 0 the hands stand where the preloader left them (one o'clock) .. 1 the real time
    const d = new Date(T * 1000), sec = d.getSeconds() + Math.floor(d.getMilliseconds() / 200) * .2, min = d.getMinutes() + sec / 60, hr = (d.getHours() % 12) + min / 60;
    if (run < 1) { const h = (hr + 11) % 12; setHands(1 + h * run, (60 * Math.min(2, Math.floor(h)) + min) * run, (60 + sec) * run); }
    else setHands(hr, min, sec);
    return { sec, min, hr, date: d };
  }
  const S = fin.shared; let colour = 'black';
  const setA = (c) => { S.dialA.value.set(...c.dial); S.sunA.value = c.sun; S.bezelA.value.set(...c.bezel); };
  const setB = (c) => { S.dialB.value.set(...c.dial); S.sunB.value = c.sun; S.bezelB.value.set(...c.bezel); };
  setA(COLOURS.black); setB(COLOURS.black);
  // k: 0..1, the new colour spreads from the centre of the dial and then round the bezel
  function paint(name, k) {
    if (name !== colour) { setA(COLOURS[colour]); setB(COLOURS[name]); }
    S.dialWipe.value = -1 + 18.5 * clamp01(k / .62); S.bezelWipe.value = -.02 + 1.04 * clamp01((k - .38) / .62);
    if (k >= 1) { colour = name; setA(COLOURS[name]); S.dialWipe.value = -2; S.bezelWipe.value = -.1; }
  }

  // ---------------------------------------------------------------- outline: points on every part, for the shadow on the
  // floor and for whatever has to know what the watch covers on the screen
  const outline = {}, ring = (r, z, n = 48) => Array.from({ length: n }, (_, i) => new THREE.Vector3(r * Math.cos(i * TAU / n), r * Math.sin(i * TAU / n), z));
  const sample = (names, n) => names.flatMap((k) => items.get(k).prims.flatMap((p) => {
    const a = p.geo.attributes.position, st = Math.max(1, Math.floor(a.count / n)), o = [];
    for (let i = 0; i < a.count; i += st) o.push(new THREE.Vector3().fromBufferAttribute(a, i));
    return o;
  }));
  outline.case = sample(['case', 'crown'], 160); outline.caseback = sample(['back'], 60);
  outline.bezel = [...ring(22, 1.5, 72), ...ring(22, 2.4, 72)]; outline.crystal = ring(15.8, 3.8); outline.dial = ring(16.6, .4); outline.calibre = [...ring(18.3, -.5), ...ring(17.4, -5)];
  outline.braceletTop = []; outline.braceletBottom = [];
  for (let i = 0; i <= 96; i++) {
    const ph = (52 + i * 256 / 96) * DEG, k = Math.abs(ph > Math.PI ? TAU - ph : ph), u = clamp01((k - .9425) / 1.6755), w = 10.9 * (1 - .11825 * u * u * (3 - 2 * u) - .09675 * u);
    for (const x of [-w, w]) for (const h of [-1.35, 1.35]) (ph < Math.PI ? outline.braceletTop : outline.braceletBottom).push(new THREE.Vector3(x, (LOOP.R + h) * Math.sin(ph), -LOOP.zc + (LOOP.R + h) * Math.cos(ph)));
  }
  const whole = ['case', 'caseback', 'bezel', 'braceletTop', 'braceletBottom'].flatMap((n) => outline[n]);
  function lowestY(m) { const e = m.elements; let y = 1e9; for (const p of whole) y = Math.min(y, e[1] * p.x + e[5] * p.y + e[9] * p.z + e[13]); return y; }

  function setBezel(a) { bezelSpin.rotation.z = a; }
  return { root, head, parts, partT, groups, calibreMount, bezelSpin, setBezel, setGlow, crown, hands, crystal, outline, setExplode, setHands, setTime, setFade, paint, colour: () => colour, lowestY };
}
