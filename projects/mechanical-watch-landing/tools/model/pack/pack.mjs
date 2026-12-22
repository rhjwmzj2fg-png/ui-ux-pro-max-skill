// raw arrays -> submarine.glb: KHR_mesh_quantization + EXT_meshopt_compression
import { readFileSync, writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { MeshoptEncoder as E } from 'meshoptimizer';
const [, , src, dst, only] = process.argv;
await E.ready;
const meta = JSON.parse(readFileSync(src + '.json')).filter((m) => !only || (only === 'calibre') === m.name.startsWith('c:')), blob = readFileSync(src + '.bin');
const f32 = ([o, n]) => new Float32Array(blob.buffer.slice(blob.byteOffset + o, blob.byteOffset + o + n * 4));
const u32 = ([o, n]) => new Uint32Array(blob.buffer.slice(blob.byteOffset + o, blob.byteOffset + o + n * 4));
const u8 = ([o, n]) => new Uint8Array(blob.buffer.slice(blob.byteOffset + o, blob.byteOffset + o + n));
const PBR = {
  polish: [[.80, .81, .82], 1, .08], satin: [[.72, .73, .74], 1, .35], caseback: [[.72, .73, .74], 1, .33], engraved: [[.30, .31, .32], 1, .5],
  ceramic: [[.012, .012, .013], 0, .05], platinum: [[.84, .84, .83], 1, .4], dial: [[.010, .010, .011], 0, .06], print: [[.86, .86, .83], 0, .6], lume: [[.88, .89, .84], 0, .6], hand: [[.86, .87, .88], 1, .07],
  rehaut: [[.70, .71, .72], 1, .15], dark: [[.04, .04, .04], 0, .6], plate: [[.76, .76, .75], 1, .35], bridge: [[.80, .81, .82], 1, .28], bunder: [[.62, .63, .64], 1, .5], bside: [[.70, .71, .72], 1, .35], bevel: [[.86, .87, .88], 1, .06],
  sink: [[.86, .87, .88], 1, .08], gilt: [[.90, .68, .36], 1, .3], brass: [[.84, .66, .37], 1, .25], gold: [[.90, .70, .40], 1, .1], steel: [[.78, .79, .81], 1, .08], snail: [[.74, .75, .77], 1, .25], blue: [[.05, .09, .36], 1, .1], slot: [[.02, .02, .03], 0, .6],
  ruby: [[.50, .02, .08], 0, .05], balance: [[.86, .70, .44], 1, .14], glass: [[1, 1, 1], 0, 0],
};
const chunks = []; let size = 0, raw = 0; const views = [], accessors = [], meshes = [], nodes = [], materials = [], matIndex = {};
const stat = {};
function view(data, count, stride, mode, filter = 'NONE') {
  const enc = E.encodeGltfBuffer(data, count, stride, mode, 0);
  while (size % 4) { chunks.push(Buffer.from([0])); size++; }
  views.push({ buffer: 1, byteOffset: raw, byteLength: count * stride, ...(mode === 'ATTRIBUTES' ? { byteStride: stride } : {}),
    extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: size, byteLength: enc.length, byteStride: stride, count, mode, ...(filter === 'NONE' ? {} : { filter }) } } });
  raw += count * stride; raw = (raw + 3) & ~3; chunks.push(Buffer.from(enc)); size += enc.length; stat[mode + filter] = (stat[mode + filter] || 0) + enc.length;
  return views.length - 1;
}
const acc = (a) => accessors.push(a) - 1;
let tris = 0, verts = 0;
for (const it of meta) {
  // one dequantisation box for the item
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const p of it.prims) { const v = f32(p.v); for (let i = 0; i < v.length; i++) { const k = i % 3; if (v[i] < lo[k]) lo[k] = v[i]; if (v[i] > hi[k]) hi[k] = v[i]; } }
  if (!it.prims.length) { const v = f32(it.lines); for (let i = 0; i < v.length; i++) { const k = i % 3; if (v[i] < lo[k]) lo[k] = v[i]; if (v[i] > hi[k]) hi[k] = v[i]; } }
  const ext = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) || 1;
  const quant = (v, map, n) => { const q = new Uint16Array(n * 4); for (let i = 0; i < v.length / 3; i++) { const j = map ? map[i] : i; if (j === 0xffffffff) continue; for (let k = 0; k < 3; k++) q[j * 4 + k] = Math.round((v[i * 3 + k] - lo[k]) / ext * 65535); } return new Uint8Array(q.buffer); };
  const prims = [];
  for (const p of it.prims) {
    const v = f32(p.v), n = f32(p.n), ix = u32(p.t);
    const [map, unique] = E.reorderMesh(ix, true, false);     // triangles for the vertex cache, vertices in order of use
    const mm = new Float32Array(unique * 4); for (let i = 0; i < map.length; i++) if (map[i] !== 0xffffffff) for (let k = 0; k < 3; k++) mm[map[i] * 4 + k] = n[i * 3 + k];
    const by = (a, w) => { const o = new Uint8Array(unique * w); for (let i = 0; i < map.length; i++) if (map[i] !== 0xffffffff) o.set(a.subarray(i * w, i * w + w), map[i] * w); return o; };
    const attributes = {};
    const pv = view(quant(v, map, unique), unique, 8, 'ATTRIBUTES');
    attributes.POSITION = acc({ bufferView: pv, componentType: 5123, normalized: true, count: unique, type: 'VEC3', min: lo.map((x) => 0), max: [0, 1, 2].map((k) => Math.round((hi[k] - lo[k]) / ext * 65535)) });
    const nv = view(E.encodeFilterOct(mm, unique, 8, 12), unique, 8, 'ATTRIBUTES', 'OCTAHEDRAL');
    attributes.NORMAL = acc({ bufferView: nv, componentType: 5122, normalized: true, count: unique, type: 'VEC3' });
    if (p.c0) for (const [key, name] of [['c0', '_VIS0'], ['c1', '_VIS1']]) attributes[name] = acc({ bufferView: view(by(u8(p[key]), 4), unique, 4, 'ATTRIBUTES'), componentType: 5121, normalized: true, count: unique, type: 'VEC4' });
    const small = unique < 65536; const idx = small ? new Uint16Array(ix) : ix;
    const iv = view(new Uint8Array(idx.buffer, idx.byteOffset, idx.byteLength), idx.length, small ? 2 : 4, 'TRIANGLES');
    if (!(p.mat in matIndex)) { const [c, m, r] = PBR[p.mat]; matIndex[p.mat] = materials.push({ name: p.mat, pbrMetallicRoughness: { baseColorFactor: [...c, p.mat === 'glass' ? .12 : 1], metallicFactor: m, roughnessFactor: r }, ...(p.mat === 'glass' ? { alphaMode: 'BLEND' } : {}) }) - 1; }
    prims.push({ attributes, indices: acc({ bufferView: iv, componentType: small ? 5123 : 5125, count: idx.length, type: 'SCALAR' }), material: matIndex[p.mat] });
    tris += idx.length / 3; verts += unique;
  }
  if (it.lines) {
    const s = f32(it.lines), n = s.length / 3;
    if (!('line' in matIndex)) matIndex.line = materials.push({ name: 'line', pbrMetallicRoughness: { baseColorFactor: [0, 0, 0, 1], metallicFactor: 0 } }) - 1;
    prims.push({ mode: 1, attributes: { POSITION: acc({ bufferView: view(quant(s, null, n), n, 8, 'ATTRIBUTES'), componentType: 5123, normalized: true, count: n, type: 'VEC3', min: [0, 0, 0], max: [65535, 65535, 65535] }) }, material: matIndex.line });
  }
  nodes.push({ name: it.name, mesh: meshes.push({ name: it.name, primitives: prims }) - 1, translation: lo, scale: [ext, ext, ext] });
}
while (size % 4) { chunks.push(Buffer.from([0])); size++; }
const json = { asset: { version: '2.0', generator: 'DeNora studio: tools/model' }, extensionsUsed: ['KHR_mesh_quantization', 'EXT_meshopt_compression'], extensionsRequired: ['KHR_mesh_quantization', 'EXT_meshopt_compression'],
  scene: 0, scenes: [{ nodes: nodes.map((_, i) => i) }], nodes, meshes, materials, accessors, bufferViews: views,
  buffers: [{ byteLength: size }, { byteLength: raw, extensions: { EXT_meshopt_compression: { fallback: true } } }] };
let j = Buffer.from(JSON.stringify(json)); while (j.length % 4) j = Buffer.concat([j, Buffer.from(' ')]);
const bin = Buffer.concat(chunks), head = Buffer.alloc(12), h1 = Buffer.alloc(8), h2 = Buffer.alloc(8);
head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + 8 + j.length + 8 + bin.length, 8);
h1.writeUInt32LE(j.length, 0); h1.writeUInt32LE(0x4e4f534a, 4); h2.writeUInt32LE(bin.length, 0); h2.writeUInt32LE(0x004e4942, 4);
const glb = Buffer.concat([head, h1, j, h2, bin]); writeFileSync(dst, glb);
console.log('glb', (glb.length / 1024).toFixed(0), 'KB, gzip', (gzipSync(glb).length / 1024).toFixed(0), 'KB; json', (j.length / 1024).toFixed(0), 'KB;', tris, 'triangles', verts, 'vertices', Object.fromEntries(Object.entries(stat).map(([k, v]) => [k, (v / 1024 | 0) + ' KB'])));
