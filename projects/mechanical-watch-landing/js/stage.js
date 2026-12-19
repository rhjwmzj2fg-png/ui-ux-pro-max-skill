// Renderer, camera, studio environment and the soft shadow under the watch.
import * as THREE from 'three';
import { HorizontalBlurShader } from 'three/addons/shaders/HorizontalBlurShader.js';
import { VerticalBlurShader } from 'three/addons/shaders/VerticalBlurShader.js';

// Studios built from a gradient dome and emissive softboxes, prefiltered with PMREM.
//   bright: a high-key product studio (a light sweep all round, large diffusers above and at the
//           sides, a darker floor and a small dark card around the camera): satin steel reads
//           light, as on a catalogue shot, and the polished bevels get crisp edges;
//   dark:   the same softboxes in a dark room, for the lacquer dial, the ceramic insert and the
//           sapphire, which stay deep black with long, clean highlights.
function buildEnvironment(renderer, mobile, kind) {
  const bright = kind === 'bright';
  const env = new THREE.Scene();
  const dome = new THREE.Mesh(
    new THREE.SphereGeometry(90, 48, 24),
    new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false,
      uniforms: bright ? {
        top: { value: new THREE.Color(0.78, 0.8, 0.77) },
        mid: { value: new THREE.Color(0.4, 0.415, 0.395) },
        bottom: { value: new THREE.Color(0.13, 0.135, 0.13) },
      } : {
        top: { value: new THREE.Color(0.36, 0.364, 0.36) },
        mid: { value: new THREE.Color(0.14, 0.142, 0.14) },
        bottom: { value: new THREE.Color(0.03, 0.03, 0.03) },
      },
      vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `uniform vec3 top, mid, bottom; varying vec3 vD;
        void main(){ float y = vD.y; vec3 c = y > 0.0 ? mix(mid, top, pow(y, 0.7)) : mix(mid, bottom, pow(-y, 0.5)); gl_FragColor = vec4(c, 1.0); }`,
    }),
  );
  env.add(dome);
  const box = (w, h, hex, k, pos, round = false) => {
    const geo = round ? new THREE.CircleGeometry(w / 2, 48) : new THREE.PlaneGeometry(w, h);
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(...pos);
    m.lookAt(0, 0, 0);
    if (round && h !== w) m.scale.y = h / w;
    env.add(m);
    return m;
  };
  if (bright) {
    box(110, 56, 0xffffff, 2.3, [0, 84, 6]); // overhead diffuser
    box(52, 40, 0xffffff, 2.9, [-60, 36, 44]); // key, above front left
    box(16, 74, 0xffffff, 2.7, [72, 6, 26]); // tall strip, right
    box(64, 30, 0xffffff, 1.6, [-8, 26, -82]); // back
    box(44, 30, 0xd8cbb8, 1.1, [-68, -12, 30]); // warm fill, low left
    box(50, 34, 0x000000, 0, [0, 13, 88], true); // dark card around the camera
    box(26, 60, 0x000000, 0, [-82, -14, -24]); // flags low at the sides: the edges of the case
    box(26, 60, 0x000000, 0, [84, -16, -18]);
    box(130, 22, 0x000000, 0, [0, -6, -88]); // dark band behind, low: depth on the flanks
  } else {
    box(46, 30, 0xffffff, 4.2, [-44, 52, 46]); // key, above front left
    box(10, 64, 0xffffff, 3.6, [70, 8, 28]); // strip, right
    box(96, 7, 0xffffff, 2.6, [0, 74, -8]); // long top strip: line highlight on bezel and crystal
    box(40, 26, 0xd8cbb8, 1.3, [-66, -14, 30]); // warm fill, low left
    box(30, 30, 0xffffff, 2.2, [10, 30, -78], true); // back rim
    box(60, 12, 0xe9ede6, 0.9, [0, -46, 60]); // low front bounce, page colour
  }
  const pmrem = new THREE.PMREMGenerator(renderer);
  const rt = pmrem.fromScene(env, 0.012, 0.1, 200, { size: mobile ? 128 : 256 });
  pmrem.dispose();
  env.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
  return rt.texture;
}

// Contact shadow (depth from below, blurred twice), after the three.js example.
const _clear = new THREE.Color();
function contactShadow(renderer, scene, { size = 190, far = 64, res = 512, darkness = 1.35, blur = 3.2, tint = 0x2b332b } = {}) {
  const group = new THREE.Group(); group.name = 'ContactShadow';
  const rt = new THREE.WebGLRenderTarget(res, res); rt.texture.generateMipmaps = false;
  const rtBlur = new THREE.WebGLRenderTarget(res, res); rtBlur.texture.generateMipmaps = false;
  const geo = new THREE.PlaneGeometry(size, size).rotateX(Math.PI / 2);
  // the depth pass writes white with the shadow in alpha; the plane colours it in the page's hue
  const mat = new THREE.MeshBasicMaterial({ map: rt.texture, color: tint, transparent: true, depthWrite: false, opacity: 0 });
  const plane = new THREE.Mesh(geo, mat);
  plane.scale.y = -1;
  plane.renderOrder = -1;
  group.add(plane);
  // the blur passes draw this plane through the shadow camera, which only sees layer 1
  const blurPlane = new THREE.Mesh(geo); blurPlane.visible = false; blurPlane.layers.set(1); group.add(blurPlane);
  const cam = new THREE.OrthographicCamera(-size / 2, size / 2, size / 2, -size / 2, 0, far);
  cam.rotation.x = Math.PI / 2;
  cam.layers.set(1);
  group.add(cam);
  const depth = new THREE.MeshDepthMaterial();
  depth.userData.darkness = { value: darkness };
  depth.onBeforeCompile = (sh) => {
    sh.uniforms.darkness = depth.userData.darkness;
    sh.fragmentShader = 'uniform float darkness;\n' + sh.fragmentShader.replace(
      'gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );',
      'gl_FragColor = vec4( vec3( 1.0 ), ( 1.0 - fragCoordZ ) * darkness );',
    );
  };
  depth.depthTest = false; depth.depthWrite = false;
  // parts that fade out (userData.fade, set in watch.js) leave the depth pass and are drawn after
  // it on their own, their darkness scaled by the fade, so their shadow fades with them. The max
  // blend keeps the darker of the two where they overlap.
  const fadeDepth = new THREE.MeshDepthMaterial({ transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation });
  fadeDepth.userData.darkness = { value: darkness };
  fadeDepth.onBeforeCompile = (sh) => {
    sh.uniforms.darkness = fadeDepth.userData.darkness;
    sh.fragmentShader = 'uniform float darkness;\n' + sh.fragmentShader.replace(
      'gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );',
      'gl_FragColor = vec4( vec3( 1.0 ), ( 1.0 - fragCoordZ ) * darkness );',
    );
  };
  fadeDepth.depthTest = false; fadeDepth.depthWrite = false;
  const fading = [], held = [], swap = [];
  const hBlur = new THREE.ShaderMaterial(HorizontalBlurShader); hBlur.depthTest = false;
  const vBlur = new THREE.ShaderMaterial(VerticalBlurShader); vBlur.depthTest = false;
  const blurPass = (amount) => {
    blurPlane.visible = true;
    blurPlane.material = hBlur; hBlur.uniforms.tDiffuse.value = rt.texture; hBlur.uniforms.h.value = amount / 256;
    renderer.setRenderTarget(rtBlur); renderer.render(blurPlane, cam);
    blurPlane.material = vBlur; vBlur.uniforms.tDiffuse.value = rtBlur.texture; vBlur.uniforms.v.value = amount / 256;
    renderer.setRenderTarget(rt); renderer.render(blurPlane, cam);
    blurPlane.visible = false;
  };
  function render() {
    if (mat.opacity < 0.01) return;
    const env = scene.environment;
    plane.visible = false;
    held.length = 0;
    for (const o of fading) if (o.visible && o.userData.fade < 0.999) { o.visible = false; held.push(o); }
    scene.overrideMaterial = depth;
    scene.environment = null;
    const alpha = renderer.getClearAlpha();
    renderer.getClearColor(_clear);
    renderer.setClearColor(0xffffff, 0); // white under the alpha, so the blur keeps the tint even
    renderer.setRenderTarget(rt);
    renderer.clear();
    renderer.render(scene, cam);
    scene.overrideMaterial = null;
    scene.environment = env;
    if (held.length) {
      const auto = renderer.autoClear;
      renderer.autoClear = false;
      for (const o of held) {
        o.visible = true;
        fadeDepth.userData.darkness.value = darkness * o.userData.fade;
        o.traverse((m) => { if (m.isMesh) { swap.push(m, m.material); m.material = fadeDepth; } });
        renderer.render(o, cam);
        for (let i = 0; i < swap.length; i += 2) swap[i].material = swap[i + 1];
        swap.length = 0;
      }
      renderer.autoClear = auto;
    }
    blurPass(blur);
    blurPass(blur * 0.4);
    renderer.setRenderTarget(null);
    renderer.setClearColor(_clear, alpha);
    plane.visible = true;
  }
  return { group, render, material: mat, target: rt, fading };
}

function blobShadow(material) {
  const group = new THREE.Group(); group.name = 'BlobShadow';
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(150, 110).rotateX(-Math.PI / 2), material);
  plane.renderOrder = -1;
  material.opacity = 0;
  group.add(plane);
  return { group, render() {}, material };
}

export function createStage(canvas, { mobile }) {
  const renderer = new THREE.WebGLRenderer({
    canvas, antialias: true, alpha: true, stencil: false, powerPreference: 'high-performance',
  });
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  scene.environment = buildEnvironment(renderer, mobile, 'bright');
  scene.environmentIntensity = 1;
  const darkEnv = buildEnvironment(renderer, mobile, 'dark');
  const darkMats = [];
  // materials that keep the dark studio (an own envMap does not follow scene.environmentRotation)
  function useDarkEnv(mats) {
    for (const m of mats) { m.envMap = darkEnv; m.envMapRotation.copy(scene.environmentRotation); darkMats.push(m); }
  }
  function setEnvRotation(y) {
    scene.environmentRotation.y = y;
    for (const m of darkMats) m.envMapRotation.y = y;
  }

  const key = new THREE.DirectionalLight(0xffffff, 1.5);
  key.position.set(-50, 80, 70);
  const rim = new THREE.DirectionalLight(0xd8cbb8, 0.7);
  rim.position.set(70, 20, -60);
  scene.add(key, rim);

  const camera = new THREE.PerspectiveCamera(26, 1, 4, 1400);
  let shadow = { group: new THREE.Group(), render() {}, material: { opacity: 0 } };
  // simple blob on phones, blurred contact shadow elsewhere
  function initShadow(blobMaterial) {
    shadow = mobile ? blobShadow(blobMaterial) : contactShadow(renderer, scene);
    scene.add(shadow.group);
    return shadow;
  }

  const dprCap = Math.min(window.devicePixelRatio || 1, mobile ? 1.5 : 2);
  let dpr = dprCap, W = 1, H = 1;
  function setSize(w, h) {
    W = w; H = h;
    renderer.setPixelRatio(dpr);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }

  // adaptive resolution: drop the pixel ratio when frames run long, recover when they are quick
  let ema = 16.7, slowFor = 0, fastFor = 0, last = 0;
  function adapt(now) {
    if (!last) { last = now; return; }
    const dt = Math.min(100, now - last); last = now;
    ema += (dt - ema) * 0.05;
    if (ema > 21) { slowFor += dt; fastFor = 0; } else if (ema < 14.5) { fastFor += dt; slowFor = 0; } else { slowFor = fastFor = 0; }
    if (slowFor > 1200 && dpr > 1) { dpr = Math.max(1, dpr - 0.25); slowFor = 0; setSize(W, H); }
    if (fastFor > 4000 && dpr < dprCap) { dpr = Math.min(dprCap, dpr + 0.25); fastFor = 0; setSize(W, H); }
  }

  function render() {
    shadow.render();
    renderer.render(scene, camera);
  }

  return { renderer, scene, camera, initShadow, useDarkEnv, setEnvRotation, setSize, render, adapt, get shadow() { return shadow; }, get size() { return { W, H, dpr }; } };
}
