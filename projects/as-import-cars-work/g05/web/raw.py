# Шаг 1. Вся машина со всеми вариантами (аудио, HUD, крыши, фары, три комплекта колёс) -> сварённые сетки в одном файле.
#   python raw.py <папка> <узлы через запятую>      -> raw.bin (P f32x3, N f32x3, U f32x2, I u32) и raw.json (смещения, пивоты, материалы)
import sys, os, json, time, numpy as np
import mats
REC = {}
def rec(name, col='#808080', **k): REC.setdefault(name[3:], dict(col=col, **k))
mats.make = rec; mats.thin = lambda name, tint='#ffffff', rough=0., ior=1.5: REC.setdefault(name[3:], dict(col=tint, rough=rough, ior=ior, thin=True))
import asm, car as C, lib as L, srvx
from base import CABIN, BODY
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); F = open(os.path.join(OUT, 'raw.bin'), 'wb'); T = []; H = np.array([0x9E3779B97F4A7C15, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9, 0xD6E8FEB86659FD93, 0xA0761D6478BD642F, 0xE7037ED1A0B428DB, 0x8EBC6AF09C88C6E3, 0x589965CC75374CC3], np.uint64)
def weld(P, N, U):
    """углы треугольников -> вершины; сливаются совпавшие по месту (1 мкм), нормали (1/1000) и развёртке (10 мкм)"""
    q = np.concatenate([np.rint(P*1e6), np.rint(N*1e3), np.rint(U*1e5)], 1).astype(np.int64).astype(np.uint64); h = (q*H).sum(1, dtype=np.uint64); h ^= h >> np.uint64(31); u, i, j = np.unique(h, return_index=True, return_inverse=True); o = np.argsort(i); r = np.empty(len(o), np.int64); r[o] = np.arange(len(o)); return i[o], r[j].astype(np.uint32)
def dump(name, d, piv):
    for m, l in d.items():
        P, N, U = (np.concatenate([np.asarray(q[k], np.float32).reshape(-1, w) for q in l]) for k, w in ((0, 3), (1, 3), (2, 2))); N = np.nan_to_num(N); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); U = np.nan_to_num(U); i, I = weld(P, N, U); I = I.reshape(-1, 3); k = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); I = I[k]
        if not len(I): continue
        e = dict(obj=name, mat=m, nv=len(i), nt=len(I), off=F.tell(), piv=[float(v) for v in piv], lo=P[i].min(0).tolist(), hi=P[i].max(0).tolist())
        for x in (P[i], N[i], U[i], I): F.write(x.tobytes())
        T.append(e)
class Raw(srvx.Car):
    def emit(s, n):
        d = {}; piv = (0, 0, 0); done = s.done()
        for u in s.U.values():
            for b, t in u.get(n): d.setdefault(b, []).append(t)
            if n in u.piv: piv = u.piv[n]
        o = C.Out()
        for ids, a, m, k, sl in s.rows():
            if a == n: o.add(n, m, asm.rest(s.c, tuple(ids), k, sl, done))
        if n == 'Dash_Decor': o.add(n, 'decor', L.unwrap(dict(s.c.smooth(595, k=4), uv=None)))
        for m, l in o.d.get(n, {}).items(): d.setdefault(m, []).extend(l)
        dump(n, d, piv)
t0 = time.time(); Raw(sys.argv[2].split(',')); F.close(); json.dump(dict(mats=REC, items=T), open(os.path.join(OUT, 'raw.json'), 'w')); print('СЕТКИ', len({e['obj'] for e in T}), 'объектов', len(T), 'кусков', sum(e['nt'] for e in T), 'треугольников', sum(e['nv'] for e in T), 'вершин', '%.0f с' % (time.time()-t0))
