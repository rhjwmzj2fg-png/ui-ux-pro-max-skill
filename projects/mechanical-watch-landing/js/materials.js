// PBR materials and procedural textures (canvas-generated, no image files).
import * as THREE from 'three';

const TAU = Math.PI * 2;

function makeCanvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return c;
}

function rng(seed) {
  let s = seed >>> 0;
  return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
}

// Tangent-space normal map from a per-pixel tilt function fn(u, v) -> [nx, ny].
function normalMap(size, fn, aniso) {
  const c = makeCanvas(size, size);
  const ctx = c.getContext('2d');
  const img = ctx.createImageData(size, size);
  const d = img.data;
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const n = fn((x + 0.5) / size, (y + 0.5) / size);
      const nx = Math.max(-0.95, Math.min(0.95, n[0]));
      const ny = Math.max(-0.95, Math.min(0.95, n[1]));
      const nz = Math.sqrt(Math.max(0.0001, 1 - nx * nx - ny * ny));
      const i = (y * size + x) * 4;
      d[i] = (nx * 0.5 + 0.5) * 255;
      // canvas rows go down, texture v goes up: flip the y tilt so the map reads in uv space
      d[i + 1] = (-ny * 0.5 + 0.5) * 255;
      d[i + 2] = (nz * 0.5 + 0.5) * 255;
      d[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = aniso;
  return t;
}

// Fine linear brushing (satin): scratches run along u.
function brushedTexture(aniso) {
  const size = 512;
  const r = rng(11);
  const h = new Float32Array(size);
  for (let i = 0; i < size; i++) h[i] = r() * 0.7 + (r() < 0.06 ? r() * 1.6 : 0);
  return normalMap(size, (u, v) => {
    const y = Math.floor(v * size) % size;
    const y1 = (y + 1) % size;
    const wob = Math.sin(u * TAU * 3 + y * 0.37) * 0.04;
    return [0, (h[y1] - h[y]) * 0.42 + wob * 0.3];
  }, aniso);
}

// Côtes de Genève: one stripe per tile across u, arcs repeating along v.
function genevaTexture(aniso) {
  const N = 6;
  return normalMap(512, (u, v) => {
    const s = u - 0.5;
    const ph = TAU * (v * N + 1.15 * s * s * N);
    const ripple = Math.cos(ph);
    return [s * 0.62 + ripple * s * 0.07, ripple * 0.05];
  }, aniso);
}

// Perlage: overlapping discs, each with a dome tilt and concentric graining.
function perlageTexture(aniso) {
  const size = 512;
  const cells = 4;
  const step = size / cells;
  const R = step * 0.74;
  const nx = new Float32Array(size * size);
  const ny = new Float32Array(size * size);
  for (let j = -1; j <= cells + 1; j++) {
    for (let i = -1; i <= cells + 1; i++) {
      const cx = (i + (j % 2 ? 0.5 : 0)) * step;
      const cy = j * step;
      for (let y = Math.floor(cy - R); y <= cy + R; y++) {
        for (let x = Math.floor(cx - R); x <= cx + R; x++) {
          const dx = x - cx, dy = y - cy;
          const rr = Math.sqrt(dx * dx + dy * dy);
          if (rr > R) continue;
          const t = rr / R;
          const px = ((x % size) + size) % size, py = ((y % size) + size) % size;
          const k = py * size + px;
          const ring = Math.sin(t * 34) * 0.06;
          const ux = rr > 0.001 ? dx / rr : 0, uy = rr > 0.001 ? dy / rr : 0;
          nx[k] = ux * (t * 0.22 + ring) - uy * 0.05 * t;
          ny[k] = uy * (t * 0.22 + ring) + ux * 0.05 * t;
        }
      }
    }
  }
  return normalMap(size, (u, v) => {
    const x = Math.min(size - 1, Math.floor(u * size)), y = Math.min(size - 1, Math.floor(v * size));
    const k = y * size + x;
    return [nx[k], ny[k]];
  }, aniso);
}

// Anisotropy direction map for circular graining on discs with uv in [0,1] around (0.5, 0.5).
function circularAnisoTexture() {
  const size = 256;
  const c = makeCanvas(size, size);
  const ctx = c.getContext('2d');
  const img = ctx.createImageData(size, size);
  const d = img.data;
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const u = (x + 0.5) / size - 0.5, v = 0.5 - (y + 0.5) / size;
      const r = Math.hypot(u, v) || 1;
      const tx = -v / r, ty = u / r;
      const i = (y * size + x) * 4;
      d[i] = (tx * 0.5 + 0.5) * 255;
      d[i + 1] = (ty * 0.5 + 0.5) * 255;
      d[i + 2] = 255;
      d[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.NoColorSpace;
  return t;
}

// ---------- bezel insert: unwrapped strip, x = clockwise angle from 12, top = outer edge ----------
function bezelArt(aniso) {
  const W = 4096, H = 128;
  const color = makeCanvas(W, H), orm = makeCanvas(W, H);
  const cx = color.getContext('2d'), ox = orm.getContext('2d');
  cx.fillStyle = '#0a0a0b'; cx.fillRect(0, 0, W, H);
  const sheen = cx.createLinearGradient(0, 0, 0, H);
  sheen.addColorStop(0, 'rgba(255,255,255,0.035)');
  sheen.addColorStop(1, 'rgba(255,255,255,0)');
  cx.fillStyle = sheen; cx.fillRect(0, 0, W, H);
  // ORM: R = 1, G = roughness, B = metalness
  ox.fillStyle = 'rgb(255, 34, 0)'; ox.fillRect(0, 0, W, H);

  const pxmm = W / (TAU * 18.78);
  const X = (m) => (((m / 60) + 0.5) % 1) * W;
  const both = (fn) => {
    for (const [ctx, fill] of [[cx, '#d9dbdd'], [ox, 'rgb(255, 70, 255)']]) {
      ctx.fillStyle = fill;
      fn(ctx);
    }
  };
  const wrapped = (x, fn) => both((ctx) => { for (const dx of [-W, 0, W]) fn(ctx, x + dx); });

  for (let m = 1; m < 60; m++) {
    if (m % 10 === 0) continue;
    const x0 = X(m);
    if (m % 5 === 0) {
      const w = 0.78 * pxmm;
      wrapped(x0, (ctx, x) => ctx.fillRect(x - w / 2, H * 0.17, w, H * 0.62));
    } else if (m < 15) {
      const w = 0.3 * pxmm;
      wrapped(x0, (ctx, x) => ctx.fillRect(x - w / 2, H * 0.3, w, H * 0.38));
    }
  }
  const fontPx = Math.round(2.45 * pxmm / 0.72);
  for (const m of [10, 20, 30, 40, 50]) {
    const x0 = X(m);
    wrapped(x0, (ctx, x) => {
      ctx.save();
      ctx.translate(x, H * 0.52);
      ctx.scale(0.9, 1);
      ctx.font = `600 ${fontPx}px Inter, Arial, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(String(m), 0, 2);
      // a thin outline in the same paint: the engraved numerals read heavier, as on a dive bezel
      ctx.strokeStyle = ctx.fillStyle; ctx.lineWidth = 0.1 * pxmm; ctx.lineJoin = 'round';
      ctx.strokeText(String(m), 0, 2);
      ctx.restore();
    });
  }
  // zero triangle, pointing to the centre (down in the strip)
  const tw = 3.5 * pxmm;
  wrapped(X(0), (ctx, x) => {
    ctx.beginPath();
    ctx.moveTo(x - tw / 2, H * 0.1);
    ctx.lineTo(x + tw / 2, H * 0.1);
    ctx.lineTo(x, H * 0.9);
    ctx.closePath();
    ctx.fill();
  });

  const map = new THREE.CanvasTexture(color);
  map.colorSpace = THREE.SRGBColorSpace;
  const ormT = new THREE.CanvasTexture(orm);
  ormT.colorSpace = THREE.NoColorSpace;
  // lathe uv: u runs counter-clockwise from 6 o'clock, v = 0 at the outer edge -> mirror both
  for (const t of [map, ormT]) {
    t.wrapS = THREE.RepeatWrapping;
    t.repeat.set(-1, -1);
    t.offset.set(0, 1);
    t.anisotropy = aniso;
  }
  return { map, orm: ormT };
}

// ---------- dial print: planar, canvas covers [-R, R] ----------
function dialArt(aniso, R) {
  const S = 2048, k = S / (2 * R);
  const c = makeCanvas(S, S);
  const x = c.getContext('2d');
  const g = x.createRadialGradient(S / 2, S * 0.46, 0, S / 2, S / 2, S / 2);
  g.addColorStop(0, '#101012');
  g.addColorStop(0.7, '#08080a');
  g.addColorStop(1, '#040405');
  x.fillStyle = g; x.fillRect(0, 0, S, S);
  x.translate(S / 2, S / 2);
  x.fillStyle = '#ecebe5';
  for (let m = 0; m < 60; m++) {
    x.save();
    x.rotate((m / 60) * TAU);
    const five = m % 5 === 0;
    const w = (five ? 0.36 : 0.17) * k;
    const r0 = (five ? 14.35 : 14.72) * k, r1 = 15.32 * k;
    x.fillRect(-w / 2, -r1, w, r1 - r0);
    x.restore();
  }
  // fine outer ring of the track
  x.strokeStyle = 'rgba(236,235,229,0.55)';
  x.lineWidth = 0.07 * k;
  x.beginPath(); x.arc(0, 0, 15.42 * k, 0, TAU); x.stroke();
  // depth rating above the 6 o'clock baton
  x.font = `500 ${0.78 * k}px Inter, Arial, sans-serif`;
  x.textAlign = 'center'; x.textBaseline = 'middle';
  x.save(); x.scale(1.06, 1);
  x.fillText('300 M', 0, 7.6 * k);
  x.restore();
  x.fillStyle = 'rgba(236,235,229,0.7)';
  x.font = `500 ${0.56 * k}px Inter, Arial, sans-serif`;
  x.fillText('1000 FT', 0, 8.65 * k);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = aniso;
  return t;
}

function blobTexture() {
  const c = makeCanvas(256, 256);
  const x = c.getContext('2d');
  const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, 'rgba(0,0,0,0.55)');
  g.addColorStop(0.45, 'rgba(0,0,0,0.28)');
  g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.NoColorSpace;
  return t;
}

// Sapphire shows only its reflection. It is written as premultiplied colour whose alpha follows the
// reflection's brightness, so over the page it stays clear (plain additive blending would leave an
// opaque dark disc on the transparent canvas) and over the dial it adds light.
function sapphire(P) {
  const m = P({
    name: 'sapphire', color: 0x000000, metalness: 0, roughness: 0.02, ior: 1.77, specularIntensity: 1,
    transparent: true, premultipliedAlpha: true, depthWrite: false, envMapIntensity: 1.35,
  });
  m.userData.noDepthWrite = true;
  m.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <premultiplied_alpha_fragment>', [
      'gl_FragColor.rgb *= diffuseColor.a;',
      'float sNdV = abs(dot(normalize(normal), normalize(vViewPosition)));',
      'float sBody = (0.035 + 0.42 * pow(1.0 - sNdV, 3.0)) * diffuseColor.a;',
      'gl_FragColor.a = clamp(max(max(max(gl_FragColor.r, gl_FragColor.g), gl_FragColor.b), sBody), 0.0, 1.0);',
      'gl_FragColor.rgb += vec3(0.04, 0.05, 0.055) * sBody;',
    ].join('\n'));
  };
  return m;
}

export function createMaterials(renderer, { dialRadius }) {
  const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const tex = {
    brushed: brushedTexture(aniso),
    geneva: genevaTexture(aniso),
    perlage: perlageTexture(aniso),
    circular: circularAnisoTexture(),
    bezel: bezelArt(aniso),
    dial: dialArt(aniso, dialRadius),
    blob: blobTexture(),
  };
  // per-use repeats (geometry uv is in millimetres unless noted)
  const brushedMM = tex.brushed.clone(); brushedMM.repeat.set(1 / 7, 1 / 7);
  const genevaMM = tex.geneva.clone(); genevaMM.repeat.set(1 / 2.5, 1 / 2.5);
  const perlageMM = tex.perlage.clone(); perlageMM.repeat.set(1 / 2.6, 1 / 2.6);
  const brushedLink = tex.brushed.clone(); brushedLink.repeat.set(1 / 6, 1 / 6);

  const P = (o) => new THREE.MeshPhysicalMaterial(o);

  // exterior (fades out in the calibre section, so every instance here is unique to the case)
  const ext = {
    // 904L-like steel in a high-key studio: polished bevels crisp, satin surfaces light and soft
    steel: P({ name: 'steel-polished', color: 0xd0d3d5, metalness: 1, roughness: 0.1 }),
    satin: P({
      name: 'steel-satin', color: 0xc8cbcd, metalness: 1, roughness: 0.34,
      anisotropy: 0.8, anisotropyRotation: Math.PI / 2,
      normalMap: brushedMM, normalScale: new THREE.Vector2(0.3, 0.3),
    }),
    // bracelet parts carry a vertex colour: a baked occlusion term for the inside of the loop.
    // Outer links satin; the raised centre links a finer satin, so they read a shade brighter
    linkSatin: P({
      name: 'link-satin', color: 0xc6c9cb, metalness: 1, roughness: 0.36, vertexColors: true,
      anisotropy: 0.7, anisotropyRotation: Math.PI / 2,
      normalMap: brushedLink, normalScale: new THREE.Vector2(0.25, 0.25),
    }),
    linkPolish: P({
      name: 'link-centre', color: 0xd0d3d5, metalness: 1, roughness: 0.22, vertexColors: true,
      anisotropy: 0.5, anisotropyRotation: Math.PI / 2,
      normalMap: brushedLink, normalScale: new THREE.Vector2(0.15, 0.15),
    }),
    caseback: P({
      name: 'caseback-satin', color: 0xc8cbcd, metalness: 1, roughness: 0.3,
      anisotropy: 0.9, anisotropyMap: tex.circular,
    }),
    ceramic: P({
      name: 'ceramic-insert', color: 0xffffff, map: tex.bezel.map,
      roughnessMap: tex.bezel.orm, metalnessMap: tex.bezel.orm, roughness: 1, metalness: 1,
      clearcoat: 0.8, clearcoatRoughness: 0.05,
    }),
    dial: P({
      name: 'dial-lacquer', color: 0xffffff, map: tex.dial, roughness: 0.22, metalness: 0,
      clearcoat: 1, clearcoatRoughness: 0.035,
    }),
    flange: P({ name: 'flange', color: 0x0c0c0d, roughness: 0.3, metalness: 0, clearcoat: 0.6, clearcoatRoughness: 0.1 }),
    lume: P({ name: 'lume', color: 0xf3f2ea, roughness: 0.5, metalness: 0, emissive: 0x2a3a2e, emissiveIntensity: 0.25 }),
    hands: P({ name: 'hands-steel', color: 0xdfe2e4, metalness: 1, roughness: 0.1 }),
    glass: sapphire(P),
  };

  // calibre (never fades)
  const cal = {
    plate: P({
      name: 'mainplate-perlage', color: 0xd3d6d9, metalness: 1, roughness: 0.3,
      normalMap: perlageMM, normalScale: new THREE.Vector2(0.55, 0.55),
    }),
    bridge: P({
      name: 'bridge-geneva', color: 0xdadde0, metalness: 1, roughness: 0.17,
      normalMap: genevaMM, normalScale: new THREE.Vector2(0.75, 0.75),
    }),
    bevel: P({ name: 'bridge-anglage', color: 0xe2e5e7, metalness: 1, roughness: 0.05 }),
    brass: P({ name: 'brass', color: 0xd6ac5c, metalness: 1, roughness: 0.24 }),
    gold: P({ name: 'glucydur', color: 0xc99f57, metalness: 1, roughness: 0.18 }),
    steel: P({ name: 'cal-steel', color: 0xd9dcdf, metalness: 1, roughness: 0.09 }),
    grained: P({
      name: 'ratchet-grained', color: 0xd3d6d9, metalness: 1, roughness: 0.22,
      anisotropy: 0.9, anisotropyMap: tex.circular,
    }),
    blue: P({
      name: 'blued-screw', color: 0x2b49b8, metalness: 1, roughness: 0.2,
      iridescence: 0.55, iridescenceIOR: 1.9, iridescenceThicknessMinimum: 280, iridescenceThicknessMaximum: 340,
    }),
    slot: new THREE.MeshBasicMaterial({ name: 'screw-slot', color: 0x07080c }),
    ruby: P({
      name: 'ruby', color: 0xb0122f, metalness: 0, roughness: 0.04, ior: 1.76, specularIntensity: 1,
      clearcoat: 1, clearcoatRoughness: 0.02, emissive: 0x3d0010, emissiveIntensity: 0.6,
    }),
    hairspring: new THREE.MeshStandardMaterial({ name: 'hairspring', color: 0xc9cfd6, metalness: 1, roughness: 0.25 }),
  };

  const shadowBlob = new THREE.MeshBasicMaterial({ map: tex.blob, transparent: true, depthWrite: false, color: 0x1e231e });

  return { ext, cal, tex, shadowBlob };
}
