# Шаг 5. Перенос запечённого света с опорных точек на вершины mid.bin -> light.bin (4 байта на вершину).
#   R: двери закрыты, панорама; G: глухая крыша; B: контурная подсветка; A: двери открыты.   значение = (L/ENV)^(1/2.2), для B (L/AMB)^(1/2.2)
import sys, os, json, time, numpy as np
from scipy.spatial import cKDTree
D = sys.argv[1]; ENV, AMB = 2., .1; J = json.load(open(os.path.join(D, 'mid.json'))); T = J['items']; START = np.cumsum([0]+[e['nv'] for e in T]); n = START[-1]; R = np.full((n, 4), np.nan, np.float32); H = float(os.environ.get('H', 4))*1e-3
def spread(P, N, L, X, M, k=12, h=H*.8, hard=None):
    """свет в точках X с нормалями M: среднее ближайших опорных точек с похожей нормалью; полностью чёрные точки внутри соседних деталей не портят видимую поверхность"""
    out = np.empty(len(X), np.float32); t = cKDTree(P)
    for a in range(0, len(X), 400000):
        x, m = X[a:a+400000], M[a:a+400000]; d, i = t.query(x, k, workers=4); c = np.clip(np.einsum('nkj,nj->nk', N[i], m), 0, 1); w = np.exp(-(d/h)**2)*c**4+1e-9*np.exp(-(d/(h*3))**2)*c+1e-30/(d+1e-4); l = L[i]; big = (l*w).sum(1)/w.sum(1); dark = l < .04*big[:, None]
        g = np.nonzero(hard[a:a+400000])[0] if hard is not None else ()
        if len(g): s = np.sort(np.where(c[g] > .8, l[g], -1.), 1); m1 = (s >= 0).sum(1); top = s[np.arange(len(g)), np.clip(k-1-m1//4, 0, k-1)]; q = dark[g] | (l[g] < .6*np.maximum(top, 0)[:, None]); dark[g] = q; w[g] = np.where(q, w[g]*1e-3, w[g]+1e-3*c[g])
        w2 = np.where(dark, w*.15, w); out[a:a+400000] = (l*w2).sum(1)/w2.sum(1)
    return out
def calm(P, N, L, k=28, h=.010, sig=.30, it=4):
    """убирает зерно запекания: среднее соседей с той же нормалью и похожей яркостью; границы теней остаются"""
    n = len(P); t = cKDTree(P); I = np.empty((n, k), np.int32); W = np.empty((n, k), np.float32)
    for a in range(0, n, 300000):
        d, i = t.query(P[a:a+300000], k, workers=4); c = np.clip(np.einsum('nkj,nj->nk', N[i], N[a:a+300000]), 0, 1); I[a:a+300000] = i; W[a:a+300000] = np.exp(-(d/h)**2)*c**12
    out = L.astype(np.float32).copy()
    for q in range(it):
        new = np.empty_like(out)
        for a in range(0, n, 300000):
            l = out[I[a:a+300000]]; m = out[a:a+300000, None]; g = np.median(l[:, :12], 1)[:, None]; r = np.where(m < .08*g, g, m); w = W[a:a+300000]*np.exp(-((l-r)/(sig*np.maximum(r, .004)))**2)+1e-12; new[a:a+300000] = (l*w).sum(1)/w.sum(1)
        out = new
    return out
DIR = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]+[[a*.577, b*.577, c*.577] for a in (1, -1) for b in (1, -1) for c in (1, -1)])
def cells(P, N, L, e):
    """усреднение по кубикам со стороной e и направлению нормали"""
    q = np.floor(P/e).astype(np.int64)+4096; key = ((q[:, 0]*8192+q[:, 1])*8192+q[:, 2])*16+np.argmax(N@DIR.T, 1); u, i, n = np.unique(key, return_inverse=True, return_counts=True); f = lambda v: np.bincount(i, v, len(u))/n
    C = np.stack([f(P[:, k]) for k in range(3)], 1); M = np.stack([f(N[:, k]) for k in range(3)], 1); M /= np.maximum(np.linalg.norm(M, axis=1), 1e-6)[:, None]; m = f(L); g = L > .1*m[i]; w = np.maximum(np.bincount(i, g, len(u)), 1); return C, M, np.bincount(i, L*g, len(u))/w
def wide(P, N, L, e, h, sig, k=32):
    """широкое сглаживание: считается на кубиках e, радиус h, затем возвращается в точки"""
    C, M, l = cells(P, N, L, e); l = calm(C, M, l, k, h, sig, 3); t = cKDTree(C); out = np.empty(len(P), np.float32)
    for a in range(0, len(P), 300000): d, i = t.query(P[a:a+300000], 8, workers=4); w = np.exp(-(d/e)**2)*np.clip(np.einsum('nkj,nj->nk', M[i], N[a:a+300000]), 0, 1)**8+1e-9/(d+1e-4); out[a:a+300000] = (l[i]*w).sum(1)/w.sum(1)
    return out
def quiet(P, N, L, amb=False):
    """зерно убирается на трёх масштабах; широкий масштаб берётся там, где отличие от него похоже на шум, а не на тень"""
    f = calm(P, N, L, sig=.6 if amb else .30); t = None
    for e, h, lim in ((.014, .032, .085), (.040, .095, .045)):
        w = wide(P, N, f, e, h, .25 if not amb else .5); dev = wide(P, N, np.abs(f-w)/np.maximum(w, .003), e, h, 9.); k = 1/(1+(dev/lim)**4); f = f*(1-k)+w*k
    return f
SHINY = set('paint gloss glass glass_rear glass_roof lens lens_red alu alu_dark chrome chrome_dark piano satin_silver mirror steel steel_bw rim rim_face rim_paint rim_orbit caliper_m glass_black lamp_glass lamp_silver lamp_refl plate exhaust frit satin_graphite decor crystal'.split())   # у зеркальных и глянцевых деталей важна общая освещённость места, а не мелкое зерно
def panel(P, N, L, X, M):
    """свет крашеных и глянцевых деталей: верхняя часть значений соседей в радиусе 2-3 см с той же нормалью; тень зазора не тянется на панель длинными треугольниками"""
    C, K, l = cells(P, N, L, .008); t = cKDTree(C); out = np.empty(len(X), np.float32); k = 28
    for a in range(0, len(X), 300000):
        x, m = X[a:a+300000], M[a:a+300000]; d, i = t.query(x, k, workers=4); c = np.clip(np.einsum('nkj,nj->nk', K[i], m), 0, 1); v = l[i]; w = np.exp(-(d/.016)**2)*c**10+1e-7*c/(d+1e-3); near = c > .85; s = np.sort(np.where(near, v, -1.), 1); n = (s >= 0).sum(1); top = s[np.arange(len(x)), np.clip(k-1-n//4, 0, k-1)]; w = np.where(near & (v < .84*np.maximum(top, 0)[:, None]), w*1e-3, w); out[a:a+300000] = (v*w).sum(1)/w.sum(1)
    return out
def run(r):
    q = dict(np.load(os.path.join(D, f'probe-{r}.npz'))); g = q['L'] > 0; q['P'], q['N'], q['L'] = q['P'][g], q['N'][g], q['L'][g]; f = os.path.join(D, f'calm-{r}.npy')
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(os.path.join(D, f'probe-{r}.npz')): np.save(f, quiet(q['P'], q['N'], q['L'], r == 'amb'))
    q['L'] = np.load(f); return q
HARD = np.concatenate([np.full(e['nv'], e['mat'] in SHINY) for e in T]); miss = []; t0 = time.time(); pano = run('pano'); base = pano['V']
for r, c in (('pano', 0), ('solid', 1), ('amb', 2), ('open', 3)):
    if not os.path.exists(os.path.join(D, f'probe-{r}.npz')): print('нет прохода', r); R[:, c] = 0 if r == 'amb' else np.nan; miss.append(c); continue
    q = run(r) if r != 'pano' else pano; h = HARD[q['V']]; v = np.empty(len(h), np.float32); v[~h] = spread(q['P'], q['N'], q['L'], q['vP'][~h], q['vN'][~h]); v[h] = panel(q['P'], q['N'], q['L'], q['vP'][h], q['vN'][h]); R[q['V'], c] = v; print(r, len(q['V']), '%.0f с' % (time.time()-t0), flush=True)
for r in ('b', 'c'):
    if os.path.exists(os.path.join(D, f'probe-{r}.npz')): q = run(r); R[q['V'], 0] = spread(q['P'], q['N'], q['L'], q['vP'], q['vN'])
for c in miss:
    if c != 2: R[:, c] = R[:, 0]   # черновик: проход ещё не посчитан
# чего нет в проходе (другая комплектация, глухая крыша в проходе с панорамой): по ближайшей посчитанной вершине, с сохранением отношения
buf = open(os.path.join(D, 'mid.bin'), 'rb'); P = np.empty((n, 3), np.float32); N = np.empty((n, 3), np.float32)
for e, a in zip(T, START): buf.seek(e['off']); q = np.frombuffer(buf.read(24*e['nv']), np.float32); P[a:a+e['nv']] = q[:3*e['nv']].reshape(-1, 3); N[a:a+e['nv']] = q[3*e['nv']:].reshape(-1, 3)
ok = np.isfinite(R[:, 0]); rows = np.nonzero(ok)[0]; rows = rows[np.isfinite(R[rows]).all(1)]; t = cKDTree(np.c_[P[rows], N[rows]*.01]); bad = np.nonzero(~np.isfinite(R).all(1))[0]; i = rows[t.query(np.c_[P[bad], N[bad]*.01], workers=4)[1]]; q = R[i]; mine = np.where(np.isfinite(R[bad, 0]), R[bad, 0], np.where(np.isfinite(R[bad, 1]), R[bad, 1], q[:, 0])); k = np.clip(mine/np.maximum(q[:, 0], 1e-4), 0, 3)
for c in range(4): v = R[bad, c]; R[bad, c] = np.where(np.isfinite(v), v, q[:, c] if c == 2 else q[:, c]*k)
enc = np.clip((np.clip(R/np.array([ENV, ENV, AMB, ENV], np.float32), 0, 1))**(1/2.2)*255+.5, 0, 255).astype(np.uint8); enc.tofile(os.path.join(D, 'light.bin')); J['light'] = dict(env=ENV, amb=AMB, gamma=2.2); json.dump(J, open(os.path.join(D, 'mid.json'), 'w')); print('СВЕТ', n, 'вершин, перенесено', len(bad), 'из соседей; медианы', np.median(enc, 0).tolist(), '%.0f с' % (time.time()-t0))
