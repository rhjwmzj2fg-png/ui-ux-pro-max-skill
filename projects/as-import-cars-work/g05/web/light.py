# Шаг 5. Перенос запечённого света с опорных точек на вершины mid.bin -> light.bin (4 байта на вершину).
#   R: двери закрыты, панорама; G: глухая крыша; B: контурная подсветка; A: двери открыты.   значение = (L/ENV)^(1/2.2), для B (L/AMB)^(1/2.2)
import sys, os, json, time, numpy as np
from scipy.spatial import cKDTree
D = sys.argv[1]; ENV, AMB = 2., .5; J = json.load(open(os.path.join(D, 'mid.json'))); T = J['items']; START = np.cumsum([0]+[e['nv'] for e in T]); n = START[-1]; R = np.full((n, 4), np.nan, np.float32); H = float(os.environ.get('H', 4))*1e-3
def spread(P, N, L, X, M, k=10, h=H*.8):
    """свет в точках X с нормалями M: среднее ближайших опорных точек с похожей нормалью; полностью чёрные точки внутри соседних деталей не портят видимую поверхность"""
    out = np.empty(len(X), np.float32); t = cKDTree(P)
    for a in range(0, len(X), 400000):
        x, m = X[a:a+400000], M[a:a+400000]; d, i = t.query(x, k, workers=4); c = np.clip(np.einsum('nkj,nj->nk', N[i], m), 0, 1); w = np.exp(-(d/h)**2)*c**4+1e-9*np.exp(-(d/(h*3))**2)*c+1e-30/(d+1e-4); l = L[i]; big = (l*w).sum(1)/w.sum(1); dark = l < .04*big[:, None]; w2 = np.where(dark, w*.15, w); out[a:a+400000] = (l*w2).sum(1)/w2.sum(1)
    return out
def run(r): return dict(np.load(os.path.join(D, f'probe-{r}.npz')))
t0 = time.time(); pano = run('pano'); base = pano['V']
for r, c in (('pano', 0), ('solid', 1), ('amb', 2), ('open', 3)):
    if not os.path.exists(os.path.join(D, f'probe-{r}.npz')): print('нет прохода', r); continue
    q = run(r) if r != 'pano' else pano; R[q['V'], c] = spread(q['P'], q['N'], q['L'], q['vP'], q['vN']); print(r, len(q['V']), '%.0f с' % (time.time()-t0), flush=True)
for r in ('b', 'c'):
    if os.path.exists(os.path.join(D, f'probe-{r}.npz')): q = run(r); R[q['V'], 0] = spread(q['P'], q['N'], q['L'], q['vP'], q['vN'])
# чего нет в проходе (другая комплектация, глухая крыша в проходе с панорамой): по ближайшей посчитанной вершине, с сохранением отношения
buf = open(os.path.join(D, 'mid.bin'), 'rb'); P = np.empty((n, 3), np.float32); N = np.empty((n, 3), np.float32)
for e, a in zip(T, START): buf.seek(e['off']); q = np.frombuffer(buf.read(24*e['nv']), np.float32); P[a:a+e['nv']] = q[:3*e['nv']].reshape(-1, 3); N[a:a+e['nv']] = q[3*e['nv']:].reshape(-1, 3)
ok = np.isfinite(R[:, 0]); rows = np.nonzero(ok)[0]; rows = rows[np.isfinite(R[rows]).all(1)]; t = cKDTree(np.c_[P[rows], N[rows]*.01]); bad = np.nonzero(~np.isfinite(R).all(1))[0]; i = rows[t.query(np.c_[P[bad], N[bad]*.01], workers=4)[1]]; q = R[i]; mine = np.where(np.isfinite(R[bad, 0]), R[bad, 0], np.where(np.isfinite(R[bad, 1]), R[bad, 1], q[:, 0])); k = np.clip(mine/np.maximum(q[:, 0], 1e-4), 0, 3)
for c in range(4): v = R[bad, c]; R[bad, c] = np.where(np.isfinite(v), v, q[:, c] if c == 2 else q[:, c]*k)
enc = np.clip((np.clip(R/np.array([ENV, ENV, AMB, ENV], np.float32), 0, 1))**(1/2.2)*255+.5, 0, 255).astype(np.uint8); enc.tofile(os.path.join(D, 'light.bin')); J['light'] = dict(env=ENV, amb=AMB, gamma=2.2); json.dump(J, open(os.path.join(D, 'mid.json'), 'w')); print('СВЕТ', n, 'вершин, перенесено', len(bad), 'из соседей; медианы', np.median(enc, 0).tolist(), '%.0f с' % (time.time()-t0))
