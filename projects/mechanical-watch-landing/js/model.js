// Loads the watch and the movement (glTF binary, quantised, meshopt-compressed) and hands back plain geometry in mm.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const MESHOPT_JS = 'https://cdn.jsdelivr.net/npm/meshoptimizer@1.3.0/meshopt_decoder_reference.js';

const fromBase64 = (s) => { const b = atob(s.trim()), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a.buffer; };

async function bytes(url, size, onBytes) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const total = Number(r.headers.get('content-length')) || size;
  if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); onBytes(1); return b; }
  const rd = r.body.getReader(), parts = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onBytes(Math.min(1, n / Math.max(total, n))); }
  const out = new Uint8Array(n); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; }
  return out.buffer;
}

// a model embedded in the page (the single-file build), else the .glb, else its text twin for hosts that do not serve .glb
async function fetchModel(url, size, onBytes) {
  const inline = document.querySelector(`script[data-model="${url}"]`);
  if (inline) { onBytes(1); return fromBase64(inline.textContent); }
  try {
    const b = await bytes(url, size, onBytes);
    if (b.byteLength > 12 && new DataView(b).getUint32(0, true) === 0x46546c67) return b;
    throw new Error(`${url}: not a glb`);
  } catch (err) {
    const t = await bytes(url.replace(/\.glb$/, '.json'), size * 1.34, onBytes);
    return fromBase64(JSON.parse(new TextDecoder().decode(t)).glb);
  }
}

async function decoder() {
  if (MeshoptDecoder.supported) { try { await MeshoptDecoder.ready; return MeshoptDecoder; } catch { /* WebAssembly is off: use the script version */ } }
  const m = await import(MESHOPT_JS); return m.MeshoptDecoder;
}

function plain(attr, size, Type, normalized) {
  // interleaved or not, to a tight array of the same type
  const n = attr.count, out = new Type(n * size), src = attr.data ? attr.data.array : attr.array, st = attr.data ? attr.data.stride : attr.itemSize, of = attr.offset || 0;
  for (let i = 0; i < n; i++) for (let k = 0; k < size; k++) out[i * size + k] = k < attr.itemSize ? src[i * st + of + k] : 0;
  return new THREE.BufferAttribute(out, size, normalized);
}

// -> Map(name -> { prims: [{ mat, geo }], lines: Float32Array | null })
export async function loadModels(files, onProgress = () => {}) {
  const got = files.map(() => 0), sum = files.reduce((s, f) => s + f.size, 0);
  const report = () => onProgress(got.reduce((s, g, i) => s + g * files[i].size, 0) / sum);
  const [dec, ...raw] = await Promise.all([decoder(), ...files.map((f, i) => fetchModel(f.url, f.size, (k) => { got[i] = k; report(); }))]);
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(dec);
  const out = new Map();
  for (const buf of raw) {
    const g = await loader.parseAsync(buf, '');
    for (const node of [...g.scene.children]) {
      const list = node.isGroup || node.children.length ? node.children : [node], s = node.scale, t = node.position;
      const it = { prims: [], lines: null };
      for (const m of list) {
        const p = m.geometry.attributes.position, pos = new Float32Array(p.count * 3);
        for (let i = 0; i < p.count; i++) { pos[i * 3] = p.getX(i) * s.x + t.x; pos[i * 3 + 1] = p.getY(i) * s.y + t.y; pos[i * 3 + 2] = p.getZ(i) * s.z + t.z; }
        if (m.isLineSegments) { it.lines = pos; continue; }
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
        geo.setAttribute('normal', plain(m.geometry.attributes.normal, 4, Int16Array, true));
        for (const v of ['_vis0', '_vis1']) if (m.geometry.attributes[v]) geo.setAttribute(v, plain(m.geometry.attributes[v], 4, Uint8Array, true));
        geo.setIndex(m.geometry.index);
        it.prims.push({ mat: m.material.name, geo });
      }
      out.set(node.userData.name || node.name, it); // three.js strips ':' from node names and keeps the original here
    }
  }
  return out;
}
