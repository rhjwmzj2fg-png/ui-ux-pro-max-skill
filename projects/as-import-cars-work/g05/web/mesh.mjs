// Общие функции веб-конвейера: чтение и запись сеток, классы материалов, упрощение (meshoptimizer), параллельный запуск.
import fs from 'node:fs'; import path from 'node:path'; import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { createRequire } from 'node:module'
export const MOD = process.env.WEBMOD || process.cwd()                                   // папка, где лежит node_modules
export const lib = async n => import(createRequire(path.join(MOD, 'x.js')).resolve(n))
export const { MeshoptSimplifier: S } = await lib('meshoptimizer/simplifier').catch(() => lib('meshoptimizer')); await S.ready
// зеркальные и полированные поверхности: нормали беречь строже
export const SHINY = new Set('paint paint_in gloss glass glass_rear glass_roof lens lens_red alu alu_dark chrome chrome_dark piano satin_silver mirror steel steel_bw rim rim_face rim_paint rim_orbit caliper_m glass_black lamp_glass lamp_silver lamp_refl plate roundel_blue roundel_white roundel_black exhaust frit frit_rim toggle satin_graphite decor crystal'.split(' '))
export const FLOATS = 8                                                                    // P3 N3 U2
export function load(dir, name) { const J = JSON.parse(fs.readFileSync(path.join(dir, name+'.json'))), fd = fs.openSync(path.join(dir, name+'.bin')); const rd = (T, n, off) => { const a = new T(n), b = new Uint8Array(a.buffer); let k = 0; while (k < b.length) k += fs.readSync(fd, b, k, b.length-k, off+k); return a }
  const lp = path.join(dir, 'light.bin'), lf = J.light && fs.existsSync(lp) ? fs.openSync(lp) : null, first = new Map(); { let v = 0; for (const e of J.items) { first.set(e, v); v += e.nv } }   // свет: 4 байта на вершину, в порядке деталей
  J.get = e => { let o = e.off; const f = (T, n) => { const a = rd(T, n, o); o += a.byteLength; return a }; const g = { P: f(Float32Array, e.nv*3), N: f(Float32Array, e.nv*3), U: f(Float32Array, e.nv*2), I: f(Uint32Array, e.nt*3) }; if (lf !== null) { g.L = new Uint8Array(e.nv*4); fs.readSync(lf, g.L, 0, g.L.length, first.get(e)*4) } return g }; return J }
export class Out { constructor(dir, name) { this.p = path.join(dir, name); this.fd = fs.openSync(this.p+'.bin', 'w'); this.off = 0; this.items = [] }
  add(e, g) { const r = { ...e, off: this.off, nv: g.P.length/3, nt: g.I.length/3 }; for (const k of ['P', 'N', 'U', 'I', 'L']) if (g[k]) { const b = Buffer.from(g[k].buffer, g[k].byteOffset, g[k].byteLength); fs.writeSync(this.fd, b); this.off += b.length } this.items.push(r) }
  close(extra = {}) { fs.closeSync(this.fd); this.items.sort((a, b) => a.i-b.i); fs.writeFileSync(this.p+'.json', JSON.stringify({ ...extra, items: this.items })) } }
export function compact(g, I) { const [remap, n] = S.compactMesh(I), r = { I }; for (const [k, w] of [['P', 3], ['N', 3], ['U', 2], ['L', 4]]) if (g[k]) { const s = g[k], d = new s.constructor(n*w); for (let i = 0; i < remap.length; i++) if (remap[i] !== 0xffffffff) for (let c = 0; c < w; c++) d[remap[i]*w+c] = s[i*w+c]; r[k] = d } return r }
/** упрощение с допуском err (мм); wn, wu, wl: вес нормали, развёртки, света; move: можно двигать вершины */
export function simplify(g, { err, wn = 1, wu = 0, wl = 0, target = 0, flags = ['ErrorAbsolute', 'Prune'], move = false, lock = null }) {
  const n = g.P.length/3, w = 3+(wu ? 2 : 0)+(wl && g.L ? 4 : 0), A = new Float32Array(n*w), W = [wn, wn, wn]; if (wu) W.push(wu, wu); if (wl && g.L) W.push(wl, wl, wl, wl)
  for (let i = 0; i < n; i++) { let o = i*w; A[o++] = g.N[i*3]; A[o++] = g.N[i*3+1]; A[o++] = g.N[i*3+2]; if (wu) { A[o++] = g.U[i*2]; A[o++] = g.U[i*2+1] } if (wl && g.L) for (let c = 0; c < 4; c++) A[o++] = g.L[i*4+c]/255 }
  if (!move) { const [I, e] = S.simplifyWithAttributes(g.I, g.P, 3, A, w, W, lock, Math.floor(target)*3, err*1e-3, flags); return I.length ? compact(g, I) : null }
  const I = g.I.slice(), P = g.P.slice(), [k] = S.simplifyWithUpdate(I, P, 3, A, w, W, lock, Math.floor(target)*3, err*1e-3, flags); if (!k) return null; const N = new Float32Array(n*3), U = g.U.slice(), L = g.L ? g.L.slice() : null
  for (let i = 0; i < n; i++) { let o = i*w, x = A[o++], y = A[o++], z = A[o++]; const l = Math.hypot(x, y, z) || 1; N[i*3] = x/l; N[i*3+1] = y/l; N[i*3+2] = z/l; if (wu) { U[i*2] = A[o++]; U[i*2+1] = A[o++] } if (wl && L) for (let c = 0; c < 4; c++) L[i*4+c] = Math.max(0, Math.min(255, Math.round(A[o++]*255))) }
  return compact({ ...g, P, N, U, ...(L ? { L } : {}) }, I.subarray(0, k)) }
/** сливает вершины, совпавшие по месту и почти совпавшие по нормали (tn), развёртке (если uv) и свету: меньше вершин и меньше помех упрощению */
/** грани, у которых обход спорит с нормалями вершин, переворачиваются: краска рисуется только с лица */
export function turned(g) { const { P, N, I } = g; for (let t = 0; t < I.length; t += 3) { const a = I[t]*3, b = I[t+1]*3, c = I[t+2]*3, ux = P[b]-P[a], uy = P[b+1]-P[a+1], uz = P[b+2]-P[a+2], vx = P[c]-P[a], vy = P[c+1]-P[a+1], vz = P[c+2]-P[a+2], x = uy*vz-uz*vy, y = uz*vx-ux*vz, z = ux*vy-uy*vx; if (x*(N[a]+N[b]+N[c])+y*(N[a+1]+N[b+1]+N[c+1])+z*(N[a+2]+N[b+2]+N[c+2]) < 0) { const q = I[t+1]; I[t+1] = I[t+2]; I[t+2] = q } } return g }
export function weld(g, { uv = true, tn = .02, tl = 6, tu = 1e-5 } = {}) {
  const n = g.P.length/3, map = new Map(), re = new Uint32Array(n), keep = [], F = new Int32Array(g.P.buffer, g.P.byteOffset, n*3)
  for (let i = 0; i < n; i++) { let k = F[i*3]+','+F[i*3+1]+','+F[i*3+2]+','+Math.round(g.N[i*3]/tn)+','+Math.round(g.N[i*3+1]/tn)+','+Math.round(g.N[i*3+2]/tn); if (uv) k += ','+Math.round(g.U[i*2]/tu)+','+Math.round(g.U[i*2+1]/tu); if (g.L && tl) k += ','+Math.round(g.L[i*4]/tl)+','+Math.round(g.L[i*4+3]/tl); let j = map.get(k); if (j === undefined) { j = keep.length; map.set(k, j); keep.push(i) } re[i] = j }
  if (keep.length === n) return g; const r = {}; for (const [k, w] of [['P', 3], ['N', 3], ['U', 2], ['L', 4]]) if (g[k]) { const d = new g[k].constructor(keep.length*w); keep.forEach((i, j) => { for (let c = 0; c < w; c++) d[j*w+c] = g[k][i*w+c] }); r[k] = d }
  const I = []; for (let t = 0; t < g.I.length; t += 3) { const a = re[g.I[t]], b = re[g.I[t+1]], c = re[g.I[t+2]]; if (a !== b && b !== c && a !== c) I.push(a, b, c) } r.I = Uint32Array.from(I); return r }
/** рёбра длиннее edge (мм) делятся пополам; общая середина у соседних треугольников, поэтому щелей нет */
export function split(g, edge) {
  const E = (edge*1e-3)**2; let P = Array.from(g.P), N = Array.from(g.N), U = Array.from(g.U), I = Array.from(g.I)
  for (let pass = 0; pass < 8; pass++) { const mid = new Map(), J = []; let any = false
    const len = (a, b) => (P[a*3]-P[b*3])**2+(P[a*3+1]-P[b*3+1])**2+(P[a*3+2]-P[b*3+2])**2, cut = (a, b) => { if (len(a, b) <= E) return -1; const k = a < b ? a*67108864+b : b*67108864+a; let m = mid.get(k); if (m === undefined) { m = P.length/3; for (let c = 0; c < 3; c++) P.push((P[a*3+c]+P[b*3+c])/2); let x = N[a*3]+N[b*3], y = N[a*3+1]+N[b*3+1], z = N[a*3+2]+N[b*3+2]; const l = Math.hypot(x, y, z) || 1; N.push(x/l, y/l, z/l); U.push((U[a*2]+U[b*2])/2, (U[a*2+1]+U[b*2+1])/2); mid.set(k, m) } return m }
    for (let t = 0; t < I.length; t += 3) { const v = [I[t], I[t+1], I[t+2]], m = [cut(v[0], v[1]), cut(v[1], v[2]), cut(v[2], v[0])], n = m.filter(q => q >= 0).length; if (!n) { J.push(...v); continue } any = true
      if (n === 3) J.push(v[0], m[0], m[2], m[0], v[1], m[1], m[2], m[1], v[2], m[0], m[1], m[2])
      else if (n === 1) { const i = m.findIndex(q => q >= 0), a = v[i], b = v[(i+1)%3], c = v[(i+2)%3]; J.push(a, m[i], c, m[i], b, c) }
      else { const i = m.findIndex(q => q < 0), a = v[i], b = v[(i+1)%3], c = v[(i+2)%3], bc = m[(i+1)%3], ca = m[(i+2)%3]; if (len(a, bc) < len(b, ca)) J.push(a, b, bc, a, bc, ca, ca, bc, c); else J.push(a, b, ca, b, bc, ca, ca, bc, c) } }
    I = J; if (!any) break }
  return { ...g, P: Float32Array.from(P), N: Float32Array.from(N), U: Float32Array.from(U), I: Uint32Array.from(I) } }
/** job(e, i, J) для каждого куска в 4 потоках; done(e, i, результат) в главном, по мере готовности */
export async function pool(file, J, dir, name, args, done, threads = 4) {
  const order = J.items.map((e, i) => i).sort((a, b) => J.items[b].nt-J.items[a].nt); let k = 0, left = order.length
  await new Promise((ok, bad) => { for (let t = 0; t < threads; t++) { const w = new Worker(file, { workerData: { dir, name, args } }); w.on('error', bad); w.on('message', m => { if (m.i !== undefined) { done(J.items[m.i], m.i, m.g); left-- } if (k < order.length) w.postMessage(order[k++]); else w.postMessage(-1); if (!left) ok() }) } }) }
export function serve(job) { const { dir, name, args } = workerData, J = load(dir, name); parentPort.on('message', i => { if (i < 0) return process.exit(0); const g = job(J.items[i], J.get(J.items[i]), args, J); parentPort.postMessage({ i, g }, g ? Object.values(g).filter(a => a && a.buffer).map(a => a.buffer) : []) }); parentPort.postMessage({}) }
export { isMainThread, workerData }
