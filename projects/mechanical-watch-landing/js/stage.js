// Renderer, camera, the soft shadow on the floor and what floats in the water.
// The surfaces bring their own light and colour curve (finish.js), so the renderer only draws.
import * as THREE from 'three';

const QUAD = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';

// Contact shadow: the height of a light stand-in of the watch, seen from below and blurred twice.
function contactShadow(renderer, { size = 200, far = 70, res = 384 } = {}) {
  const group = new THREE.Group(), solid = new THREE.Scene(), body = new THREE.Group();
  solid.add(body); body.matrixAutoUpdate = false;
  const opt = { depthBuffer: false, generateMipmaps: false };
  const a = new THREE.WebGLRenderTarget(res, res, opt), b = new THREE.WebGLRenderTarget(res, res, opt);
  const cam = new THREE.OrthographicCamera(-size / 2, size / 2, size / 2, -size / 2, 0, far);
  cam.rotation.x = Math.PI / 2;
  const depth = new THREE.ShaderMaterial({ side: THREE.DoubleSide, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    vertexShader: 'varying float vD; void main() { vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.); vD = p.z * .5 + .5; gl_Position = p; }',
    fragmentShader: 'varying float vD; void main() { float k = clamp(1. - vD, 0., 1.); gl_FragColor = vec4(k * k * 1.25, k * .9, 0., 1.); }' });
  // the stand-in: the round band and the head
  const band = new THREE.TorusGeometry(31, 1.6, 4, 64); band.scale(1, 1, 6.2); band.rotateY(Math.PI / 2); band.translate(0, 0, -23.39);
  const head = new THREE.CylinderGeometry(22, 20, 9.5, 48); head.rotateX(Math.PI / 2); head.translate(0, 0, -2.2);
  const lugs = new THREE.BoxGeometry(27, 49, 5.5); lugs.translate(0, 0, -2.4);
  for (const g of [band, head, lugs]) body.add(new THREE.Mesh(g, depth));
  const blur = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { t: { value: null }, d: { value: new THREE.Vector2() } }, vertexShader: QUAD,
    fragmentShader: 'uniform sampler2D t; uniform vec2 d; varying vec2 vUv; void main() { vec4 s = texture2D(t, vUv) * .1964826; vec2 o1 = d * 1.4117647, o2 = d * 3.2941176, o3 = d * 5.1764706; s += (texture2D(t, vUv + o1) + texture2D(t, vUv - o1)) * .2969069; s += (texture2D(t, vUv + o2) + texture2D(t, vUv - o2)) * .0944704; s += (texture2D(t, vUv + o3) + texture2D(t, vUv - o3)) * .0103814; gl_FragColor = s; }' });
  const qs = new THREE.Scene(), qm = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), blur), qc = new THREE.Camera(); qm.frustumCulled = false; qs.add(qm);
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(size, size).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: { t: { value: a.texture }, k: { value: 0 }, c: { value: new THREE.Vector3(.135, .165, .135) } }, vertexShader: 'varying vec2 vUv; void main() { vUv = vec2(uv.x, 1. - uv.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform sampler2D t; uniform float k; uniform vec3 c; varying vec2 vUv; void main() { vec4 s = texture2D(t, vUv); float a = clamp(s.r * .72 + s.g * .20, 0., .86) * k; gl_FragColor = vec4(c * a, a); }' }));
  plane.renderOrder = -50; plane.frustumCulled = false; group.add(plane);
  const pass = (r) => {
    blur.uniforms.t.value = a.texture; blur.uniforms.d.value.set(r / res, 0); renderer.setRenderTarget(b); renderer.render(qs, qc);
    blur.uniforms.t.value = b.texture; blur.uniforms.d.value.set(0, r / res); renderer.setRenderTarget(a); renderer.render(qs, qc);
  };
  return {
    // m: matrix of the watch, floor: height of the floor, k: strength
    update(m, x, floor, z, k) {
      plane.material.uniforms.k.value = k; group.visible = k > .004;
      if (!group.visible) return;
      group.position.set(x, floor, z);
      body.matrix.copy(m); body.matrixWorldNeedsUpdate = true;
      cam.position.set(x, floor, z); cam.updateMatrixWorld();
      renderer.setRenderTarget(a); renderer.clear(); renderer.render(solid, cam);
      pass(4.2); pass(2.4); pass(1.1);
      renderer.setRenderTarget(null);
    },
    group,
  };
}

// Suspended motes and a few bubbles. They live in a box round the point the camera looks at and wrap round inside it.
function waterLife(count) {
  const n = count, pos = new Float32Array(n * 3), rnd = new Float32Array(n * 4);
  let s = 77; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { pos.set([R(), R(), R()], i * 3); rnd.set([R(), R(), R(), i < n * .13 ? 1 : 0], i * 4); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('rnd', new THREE.BufferAttribute(rnd, 4));
  const u = { uC: { value: new THREE.Vector3() }, uBox: { value: new THREE.Vector3(190, 150, 130) }, uRise: { value: 0 }, uTime: { value: 0 }, uPx: { value: 1 }, uK: { value: 0 }, uB: { value: 0 }, uTone: { value: new THREE.Vector3(.75, .92, .84) }, uCopy: { value: new THREE.Vector4(2, 2, 2, 2) } };
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: u,
    vertexShader: `attribute vec4 rnd; uniform vec4 uCopy; uniform vec3 uC, uBox; uniform float uRise, uTime, uPx, uK, uB; varying float vA, vB; varying vec2 vR;
      void main() { vB = rnd.w; float t = uTime;
        vec3 p = position; p.y = fract(p.y + uRise * (vB > .5 ? 1.9 + rnd.x : .7 + .6 * rnd.x) + (vB > .5 ? t * (.045 + .05 * rnd.y) : t * .002));
        p = (p - .5) * uBox; p.x += sin(t * (.25 + rnd.y) + rnd.z * 40.) * (vB > .5 ? 1.6 : 3.2); p.z += cos(t * (.2 + rnd.x) + rnd.y * 40.) * 2.4;
        vec4 q = viewMatrix * vec4(uC + p, 1.); gl_Position = projectionMatrix * q;
        float mm = vB > .5 ? .5 + 1.5 * rnd.z * rnd.z : .16 + .34 * rnd.z; gl_PointSize = clamp(mm * uPx / -q.z, 1., 90.);
        float edge = smoothstep(.5, .36, abs(p.y / uBox.y)); vA = edge * (vB > .5 ? uB : uK * (.3 + .7 * rnd.y)); vR = rnd.xy;
        vec2 s = gl_Position.xy / gl_Position.w, d = max(uCopy.xy - s, s - uCopy.zw); if (vB > .5) vA *= smoothstep(-.02, .05, max(d.x, d.y)); }`,
    fragmentShader: `uniform vec3 uTone; varying float vA, vB; varying vec2 vR;
      void main() { vec2 q = gl_PointCoord * 2. - 1.; float r = length(q); if (r > 1.) discard;
        if (vB > .5) { float rim = smoothstep(.62, .96, r) * smoothstep(1., .94, r), hi = smoothstep(.34, .0, length(q - vec2(-.38, -.42))); float a = (rim * .75 + hi * .9 + .05) * vA; gl_FragColor = vec4(uTone * a * 1.05, a * .35); }
        else { float a = pow(1. - r, 1.6) * vA * .7; gl_FragColor = vec4(uTone * a, 0.); } }` });
  const p = new THREE.Points(g, m); p.frustumCulled = false; p.renderOrder = 30; p.visible = false;
  return { points: p, u };
}

export function createStage(canvas, { mobile }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, premultipliedAlpha: true, stencil: false, powerPreference: 'high-performance' });
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.toneMapping = THREE.NoToneMapping;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(26, 1, 4, 1400);
  const shadow = contactShadow(renderer, { res: mobile ? 256 : 384 }); scene.add(shadow.group);
  const life = waterLife(mobile ? 150 : 230); scene.add(life.points);

  const dprCap = Math.min(window.devicePixelRatio || 1, 2);
  let dpr = dprCap, W = 1, H = 1;
  function setSize(w, h) {
    W = w; H = h;
    renderer.setPixelRatio(dpr); renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  // adaptive resolution: drop the pixel ratio when frames run long, recover when they are quick
  let ema = 16.7, slowFor = 0, fastFor = 0, last = 0, ups = 0;
  function adapt(now) {
    if (!last || document.hidden) { last = now; return; }
    const dt = Math.min(100, now - last); last = now;
    ema += (dt - ema) * .05;
    if (ema > 20.5) { slowFor += dt; fastFor = 0; } else if (ema < 17.4) { fastFor += dt; slowFor = 0; } else slowFor = fastFor = 0;
    if (slowFor > 900 && dpr > 1) { dpr = Math.max(1, dpr - .25); slowFor = 0; ema = 17; setSize(W, H); }
    if (fastFor > 6000 && dpr < dprCap && ups < 3) { dpr = Math.min(dprCap, dpr + .25); fastFor = 0; ups++; setSize(W, H); }
  }
  return { renderer, scene, camera, shadow, life, setSize, adapt, render() { renderer.render(scene, camera); }, get size() { return { W, H, dpr }; } };
}
