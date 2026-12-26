# Детали по размерам: скруглённые пластины, протяжки, тела вращения, накатка, швы, строчка, наклейки.
# Всё возвращает «суп» треугольников dict(P, N, uv) в метрах; рамка F(o,u,v) ставит деталь на место.
import numpy as np, mapbox_earcut as ec
from geo import unit, weld, build, tess, pick, read
from mathutils.bvhtree import BVHTree
from mathutils import Vector
MM = .001
VERSION = 3      # увеличить, если меняется поведение готовых функций: сбрасывает кэш узлов
def F(o, u, v): o = np.array(o, float); u = unit(np.array(u, float)); v = np.array(v, float); v = unit(v-u*(u@v)); return o, np.stack([u, v, np.cross(u, v)])
def shift(f, d): return f[0]+np.asarray(d, float)@f[1], f[1]
def turn(f, axis, deg):
    """повернуть рамку вокруг своей оси 0/1/2"""
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); R = {0: [[1, 0, 0], [0, c, s], [0, -s, c]], 1: [[c, 0, -s], [0, 1, 0], [s, 0, c]], 2: [[c, s, 0], [-s, c, 0], [0, 0, 1]]}[axis]; return f[0], np.array(R)@f[1]
def put(D, f):
    D = dict(D); D['P'] = D['P']@f[1]+f[0]; D['N'] = D['N']@f[1]; return D
def cat(*L):
    L = [d for d in (L[0] if len(L) == 1 and isinstance(L[0], (list, tuple)) else L) if d is not None and len(d['P'])]
    return dict(P=np.concatenate([d['P'] for d in L]), N=np.concatenate([d['N'] for d in L]), uv=np.concatenate([d['uv'] for d in L]))
def mirror(D, ax=1): D = dict(D); s = np.ones(3); s[ax] = -1; D['P'] = (D['P']*s)[:, ::-1]; D['N'] = (D['N']*s)[:, ::-1]; D['uv'] = D['uv'][:, ::-1]; return D
def soup(P, N, uv): return dict(P=np.asarray(P, float).reshape(-1, 3, 3), N=np.asarray(N, float).reshape(-1, 3, 3), uv=np.asarray(uv, float).reshape(-1, 3, 2))
def warp(D, f, e=1e-5):
    """деформация f(P (n,3)) -> (n,3); нормали через производные"""
    P = D['P'].reshape(-1, 3); N = D['N'].reshape(-1, 3); a = unit(np.cross(N, np.where(np.abs(N[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]))); b = np.cross(N, a); Q = f(P); d1 = (f(P+a*e)-f(P-a*e)); d2 = (f(P+b*e)-f(P-b*e)); D = dict(D); D['P'] = Q.reshape(-1, 3, 3); D['N'] = unit(np.cross(d1, d2)).reshape(-1, 3, 3); return D

# ---- плоские контуры (мм или м, против часовой)
def rnd(pts, r, seg=7):
    """скруглить углы: r число или список"""
    P = np.array(pts, float); n = len(P); r = [r]*n if np.isscalar(r) else r; out = []
    for i in range(n):
        p, a, b = P[i], P[i-1]-P[i], P[(i+1) % n]-P[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b); a, b = a/la, b/lb; ang = np.arccos(np.clip(a@b, -1, 1))
        if r[i] <= 0 or ang > 3.1: out.append(p[None]); continue
        t = min(r[i]/np.tan(ang/2), .495*la, .495*lb); R = t*np.tan(ang/2); c = p+unit(a+b)*R/np.sin(ang/2); s, e = p+a*t-c, p+b*t-c; th = np.arccos(np.clip(s@e/(R*R), -1, 1)); k = max(2, int(np.ceil(seg*th/(np.pi/2)))+1); q = np.linspace(0, 1, k)[:, None]; out.append(c+(np.sin((1-q)*th)*s+np.sin(q*th)*e)/np.sin(th))
    return np.concatenate(out)
def circle(r, n=48, c=(0, 0)): a = np.arange(n)*2*np.pi/n; return np.c_[np.cos(a)*r+c[0], np.sin(a)*r+c[1]]
def rect(w, h, r=0, c=(0, 0), seg=7): p = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]; return rnd(np.array(p)+c, r, seg) if r else np.array(p)+c
def area2(p): x, y = p[:, 0], p[:, 1]; return (x*np.roll(y, -1)-np.roll(x, -1)*y).sum()/2
def ccw(p): p = np.asarray(p, float); return p if area2(p) > 0 else p[::-1]
def vn2(p):
    """внешние нормали в вершинах контура (против часовой), k = поправка на угол"""
    e = unit(np.roll(p, -1, 0)-p); n = np.c_[e[:, 1], -e[:, 0]]; m = unit(n+np.roll(n, 1, 0)); k = 1/np.clip((m*n).sum(1), .35, 1); return m, k
def dedup(p, tol=1e-7): k = np.linalg.norm(p-np.roll(p, 1, 0), axis=1) > tol; return p[k]
def inset(p, d): m, k = vn2(p); return p-m*(d*k)[:, None]
def tri(outer, holes=()): R = [np.asarray(outer)]+[np.asarray(h) for h in holes]; V = np.concatenate(R); return V, ec.triangulate_float64(V, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3)
def _strip(A, B, NA, NB, uA, uB, closed=True):
    """полоса между двумя рядами точек"""
    n = len(A); i = np.arange(n if closed else n-1); j = (i+1) % n; P = np.stack([np.stack([A[i], A[j], B[j]], 1), np.stack([A[i], B[j], B[i]], 1)], 1).reshape(-1, 3, 3); N = np.stack([np.stack([NA[i], NA[j], NB[j]], 1), np.stack([NA[i], NB[j], NB[i]], 1)], 1).reshape(-1, 3, 3)
    ua, ub = uA, uB; q = lambda a, k: a[np.where(k >= n, 0, k)]; jj = i+1; ea = np.vstack([ua, ua[:1]]) if len(ua) == n else ua; eb = np.vstack([ub, ub[:1]]) if len(ub) == n else ub; U = np.stack([np.stack([ea[i], ea[jj], eb[jj]], 1), np.stack([ea[i], eb[jj], eb[i]], 1)], 1).reshape(-1, 3, 2); return P, N, U
def slab(poly, z1, z0=0., bev=.0003, seg=3, holes=(), dome=0., k=1., back=False, sides=True):
    """пластина: контур poly на высоте z0..z1, кромка скруглена радиусом bev; holes = отверстия с такой же кромкой; dome = выпуклость верха"""
    PP, NN, UU = [], [], []; tops = []
    for idx, p in enumerate([ccw(poly)]+[ccw(h)[::-1] for h in holes]):
        p = dedup(p*k); m, kk = vn2(p); rows = []
        if sides: rows.append((p, z0, 0.))
        for s in range(seg+1): t = np.pi/2*s/seg; rows.append((p-m*(kk*bev*(1-np.cos(t)))[:, None], z1-bev+bev*np.sin(t), t))
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1))]; h = 0; prev = None
        for q, z, t in rows:
            X = np.c_[q, np.full(len(q), z)]; N = np.c_[m*np.cos(t), np.full(len(q), np.sin(t))]
            if prev is not None:
                h2 = h+np.linalg.norm([(prev[0]-X)[0]]); a = _strip(prev[0], X, prev[1], N, np.c_[L, np.full(len(L), h)], np.c_[L, np.full(len(L), h2)]); PP.append(a[0]); NN.append(a[1]); UU.append(a[2]); h = h2
            prev = (X, N)
        tops.append(q)
    if dome and not holes:
        q = tops[0]; c = q.mean(0); K = 7; r = np.linspace(1, 0, K+1); rows = [np.c_[c+(q-c)*a, np.full(len(q), z1+dome*(1-a*a))] for a in r]; R = np.linalg.norm(q-c, axis=1)[:, None]; e = (q-c)/R
        nn = [unit(np.c_[e*(2*dome*a/R), np.ones(len(q))]) for a in r]
        for a in range(K): s = _strip(rows[a], rows[a+1], nn[a], nn[a+1], np.vstack([rows[a][:, :2], rows[a][:1, :2]]), np.vstack([rows[a+1][:, :2], rows[a+1][:1, :2]])); PP.append(s[0]); NN.append(s[1]); UU.append(s[2])
    else:
        V, T = tri(tops[0], tops[1:]); X = np.c_[V, np.full(len(V), z1)][T]; PP.append(X); NN.append(np.broadcast_to([0, 0, 1.], X.shape)); UU.append(V[T])
        if back: X = np.c_[V, np.full(len(V), z0)][T][:, ::-1]; PP.append(X); NN.append(np.broadcast_to([0, 0, -1.], X.shape)); UU.append(V[T][:, ::-1])
    return clean(soup(np.concatenate(PP), np.concatenate(NN), np.concatenate(UU)))
def flat(poly, z=0., holes=()): V, T = tri(ccw(poly), [ccw(h)[::-1] for h in holes]); X = np.c_[V, np.full(len(V), z)][T]; return soup(X, np.broadcast_to([0, 0, 1.], X.shape), V[T])

# ---- протяжка сечения вдоль линии, тела вращения, поверхности из сеток
def psegs(prof, closed=True, sharp=35.):
    """сечение -> отрезки с нормалями на концах; углы острее sharp остаются гранями"""
    p = np.asarray(prof, float); n = len(p); m = n if closed else n-1; i = np.arange(m); j = (i+1) % n; e = unit(p[j]-p[i]); nn = np.c_[e[:, 1], -e[:, 0]]; na, nb = nn.copy(), nn.copy(); c = np.cos(np.radians(sharp))
    for a in range(m):
        b = (a+1) % m
        if (a+1 < m or closed) and nn[a]@nn[b] > c: s = unit(nn[a]+nn[b]); nb[a] = s; na[b] = s
    return p[i], p[j], na, nb
def tangents(P, closed=False):
    if closed: T = unit(np.roll(P, -1, 0)-np.roll(P, 1, 0))
    else: d = unit(np.diff(P, axis=0)); T = unit(np.vstack([d[:1], d[:-1]+d[1:], d[-1:]]))
    return T
def sweep(path, prof, up=(0, 0, 1), closed=False, pclosed=True, caps=True, sharp=35., scale=None, vscale=1., miter=True):
    """сечение prof (вбок, вверх) вдоль path; up = вектор(ы) «вверх»"""
    prof = ccw(prof) if pclosed else np.asarray(prof, float); P = np.asarray(path, float); T = tangents(P, closed); U = np.broadcast_to(np.asarray(up, float), P.shape); S = unit(np.cross(T, U)); U = np.cross(S, T); a, b, na, nb = psegs(prof, pclosed, sharp); sc = np.ones((len(P), 2)) if scale is None else np.broadcast_to(np.asarray(scale, float).reshape(len(P), -1), (len(P), 2)); K = np.ones(len(P))
    if miter: d = unit(np.diff(np.vstack([P, P[:1]]) if closed else P, axis=0)); q = np.vstack([d[-1:], d]) if closed else np.vstack([d[:1], d, d[-1:]]); K = 1/np.clip((T*q[:len(P)]).sum(1), .5, 1)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]) if closed else P, axis=0), axis=1))]; w = np.r_[0, np.cumsum(np.linalg.norm(b-a, axis=1))]; n = len(P); i = np.arange(n if closed else n-1); j = (i+1) % n; at = lambda q, r: P[r][:, None]+(q[None, :, 0]*sc[r, :1]*K[r][:, None])[..., None]*S[r][:, None]+(q[None, :, 1]*sc[r, 1:])[..., None]*U[r][:, None]; nt = lambda q, r: unit(q[None, :, 0, None]*S[r][:, None]*sc[r, 1:][:, :, None]+q[None, :, 1, None]*U[r][:, None]*sc[r, :1][:, :, None])
    A0, B0, A1, B1 = at(a, i), at(b, i), at(a, j), at(b, j); n0, m0, n1, m1 = nt(na, i), nt(nb, i), nt(na, j), nt(nb, j); s = np.broadcast_to; m = len(a); l0, l1 = L[i][:, None]*vscale*np.ones(m), L[i+1][:, None]*vscale*np.ones(m); wa, wb = np.ones(len(i))[:, None]*w[:-1], np.ones(len(i))[:, None]*w[1:]; uv = lambda x, y: np.stack([x, y], -1)
    PP = [np.stack([A0, B0, B1], 2).reshape(-1, 3, 3), np.stack([A0, B1, A1], 2).reshape(-1, 3, 3)]; NN = [np.stack([n0, m0, m1], 2).reshape(-1, 3, 3), np.stack([n0, m1, n1], 2).reshape(-1, 3, 3)]; UU = [np.stack([uv(l0, wa), uv(l0, wb), uv(l1, wb)], 2).reshape(-1, 3, 2), np.stack([uv(l0, wa), uv(l1, wb), uv(l1, wa)], 2).reshape(-1, 3, 2)]
    if caps and not closed and pclosed:
        V, t = tri(ccw(prof)); fl = area2(np.asarray(prof, float)) > 0
        for r, sg in ((0, -1), (n-1, 1)):
            X = P[r]+(V[:, :1]*sc[r, 0])*S[r]+(V[:, 1:]*sc[r, 1])*U[r]; q = X[t] if sg < 0 else X[t][:, ::-1]; c = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]).sum(0)@T[r]*sg; q = q if c > 0 else q[:, ::-1]; PP.append(q); NN.append(np.broadcast_to(T[r]*sg, q.shape)); UU.append(V[t] if len(V[t]) else np.zeros((0, 3, 2)))
    D = soup(np.concatenate(PP), np.concatenate(NN), np.concatenate(UU)); return fixwind(D)
def fixwind(D):
    """обход вершин по нормалям"""
    P, N = D['P'], D['N']; c = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); bad = (c*N.sum(1)).sum(1) < 0; D = {k: v.copy() for k, v in D.items() if v is not None}
    for k in D: D[k][bad] = D[k][bad][:, ::-1]
    return D
def tube(path, r, n=12, closed=False, up=(0, 0, 1), caps=True): return sweep(path, circle(r, n), up, closed, True, caps, sharp=80)
def facing(D, d):
    """развернуть деталь лицом к направлению d (или функции d(P))"""
    P = D['P'].mean(1); w = np.linalg.norm(np.cross(D['P'][:, 1]-D['P'][:, 0], D['P'][:, 2]-D['P'][:, 0]), axis=1); q = d(P) if callable(d) else np.asarray(d, float); D = dict(D); D['N'] = D['N']*(1 if (w*(D['N'].mean(1)*q).sum(1)).sum() >= 0 else -1); return fixwind(D)
def revolve(prof, n=64, sharp=30., a0=0., a1=360., out=True):
    """сечение (радиус, высота) вокруг оси w; out: лицом наружу и к +w, False: внутрь, None: по ходу сечения"""
    full = abs(a1-a0) >= 359.9; a, b, na, nb = psegs(prof, False, sharp); t = np.radians(np.linspace(a0, a1, n+1)); c, s = np.cos(t), np.sin(t); at = lambda q, k: np.stack([q[None, :, 0]*c[k][:, None], q[None, :, 0]*s[k][:, None], np.broadcast_to(q[None, :, 1], (len(k), len(q)))], -1); i = np.arange(n); j = i+1; L = np.r_[0, np.cumsum(np.linalg.norm(b-a, axis=1))]; R = max(np.abs(np.asarray(prof)[:, 0]).max(), 1e-6); m = len(a); u0 = (t[i]*R)[:, None]*np.ones(m); u1 = (t[j]*R)[:, None]*np.ones(m); l0 = np.ones(n)[:, None]*L[:-1]; l1 = np.ones(n)[:, None]*L[1:]; uv = lambda x, y: np.stack([x, y], -1)
    A0, B0, A1, B1 = at(a, i), at(b, i), at(a, j), at(b, j); n0, m0, n1, m1 = at(na, i), at(nb, i), at(na, j), at(nb, j)
    D = soup(np.concatenate([np.stack([A0, B0, B1], 2).reshape(-1, 3, 3), np.stack([A0, B1, A1], 2).reshape(-1, 3, 3)]), np.concatenate([np.stack([n0, m0, m1], 2).reshape(-1, 3, 3), np.stack([n0, m1, n1], 2).reshape(-1, 3, 3)]), np.concatenate([np.stack([uv(u0, l0), uv(u0, l1), uv(u1, l1)], 2).reshape(-1, 3, 2), np.stack([uv(u0, l0), uv(u1, l1), uv(u1, l0)], 2).reshape(-1, 3, 2)])); z0 = np.asarray(prof, float)[:, 1].min()-.02*R
    if out is not None: D = facing(D, lambda P: (P-np.array([0, 0, z0]))*(1 if out else -1))
    return clean(fixwind(D))
def subdiv(D, k):
    """каждый треугольник на k*k плоских: чтобы warp изгибал и большие грани"""
    T = []
    for i in range(k):
        for j in range(k-i):
            T.append([(i, j), (i+1, j), (i, j+1)])
            if i+j < k-1: T.append([(i+1, j), (i+1, j+1), (i, j+1)])
    B = np.array([[(1-(a+b)/k, a/k, b/k) for a, b in t] for t in T]); return {n: np.einsum('tvc,fcx->ftvx', B, v).reshape(-1, 3, v.shape[-1]) for n, v in D.items() if v is not None and n in ('P', 'N', 'uv')}
def refine(D, lmax, sel=None, it=6):
    """дробление длинных рёбер пополам без щелей: рёбра длиннее lmax (м или мм, как в D), sel(середины рёбер) -> где дробить"""
    D = {k: v for k, v in D.items() if v is not None}
    for _ in range(it):
        P = D['P']; E = np.linalg.norm(np.roll(P, -1, 1)-P, axis=2) > lmax
        if sel is not None: E &= sel(((np.roll(P, -1, 1)+P)/2).reshape(-1, 3)).reshape(-1, 3)
        n = E.sum(1)
        if not n.any(): break
        O = {k: [v[n == 0]] for k, v in D.items()}
        for c in (1, 2, 3):
            q = np.nonzero(n == c)[0]
            if not len(q): continue
            sh = np.argmax(E[q], 1) if c == 1 else (np.argmin(E[q], 1)+1) % 3 if c == 2 else np.zeros(len(q), int); ix = (np.arange(3)+sh[:, None]) % 3; r = np.arange(len(q))[:, None]
            for k, v in D.items():
                a, b, d = np.moveaxis(v[q][r, ix].astype(float), 1, 0); ab, bd, da = (a+b)/2, (b+d)/2, (d+a)/2; T = {1: [(a, ab, d), (ab, b, d)], 2: [(ab, b, bd), (a, ab, bd), (a, bd, d)], 3: [(a, ab, da), (ab, b, bd), (da, bd, d), (ab, bd, da)]}[c]; O[k] += [np.stack(t, 1) for t in T]
        D = {k: np.concatenate(v) for k, v in O.items()}
    return D
def clean(D, tol=1e-12):
    P = D['P']; k = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1) > tol; return {a: b[k] for a, b in D.items() if b is not None}
def surf(X, cu=False, cv=False, uv=None, flip=False):
    """гладкая поверхность по сетке точек X (n, m, 3)"""
    X = np.asarray(X, float); n, m = X.shape[:2]; g = lambda a, ax, c: (np.roll(a, -1, ax)-np.roll(a, 1, ax)) if c else np.gradient(a, axis=ax); N = unit(np.cross(g(X, 0, cu), g(X, 1, cv))); N = -N if flip else N
    if uv is None: a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=2).mean(1))]; b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=2).mean(0))]; a = np.r_[a, a[-1]+np.linalg.norm(X[0]-X[-1], axis=1).mean()]; b = np.r_[b, b[-1]+np.linalg.norm(X[:, 0]-X[:, -1], axis=1).mean()]; uv = np.stack(np.meshgrid(a, b, indexing='ij'), -1)
    elif uv.shape[0] == n: uv = np.pad(uv, ((0, 1), (0, 1), (0, 0)), mode='edge')
    i, j = np.meshgrid(np.arange(n if cu else n-1), np.arange(m if cv else m-1), indexing='ij'); i, j = i.ravel(), j.ravel(); i1, j1 = (i+1) % n, (j+1) % m; q = lambda A: np.concatenate([np.stack([A[i, j], A[i1, j], A[i1, j1]], 1), np.stack([A[i, j], A[i1, j1], A[i, j1]], 1)]); U = np.concatenate([np.stack([uv[i, j], uv[i+1, j], uv[i+1, j+1]], 1), np.stack([uv[i, j], uv[i+1, j+1], uv[i, j+1]], 1)]); return clean(fixwind(soup(q(X), q(N), U)))
def knurl(r, h, n=60, depth=.00025, ang=1., rows=None, k=6, bev=.0003):
    """кольцо с косой накаткой: ромбики на цилиндре"""
    a = np.arange(n*k)*2*np.pi/(n*k); m = max(9, int(h/(2*np.pi*r/n)*k)); z = np.linspace(0, h, m); A, Z = np.meshgrid(a, z, indexing='ij'); s = Z/(2*np.pi*r/n)*ang; t = A*n/(2*np.pi); f = lambda x: 1-np.abs(((x) % 1)-.5)*2; d = np.minimum(f(t+s), f(t-s)); e = np.clip(np.minimum(Z, h-Z)/bev, 0, 1); R = r-depth*(1-np.clip(d*1.6, 0, 1))-bev*(1-np.sqrt(np.clip(1-(1-e)**2, 0, 1))); return surf(np.stack([R*np.cos(A), R*np.sin(A), Z], -1), cu=True)

# ---- линии на поверхности
class Skin:
    """поверхность для посадки линий, швов и наклеек"""
    def __init__(s, *D): s.P = np.concatenate([d['P'] for d in D]); s.N = np.concatenate([d['N'] for d in D]); s.t = BVHTree.FromPolygons(s.P.reshape(-1, 3).tolist(), np.arange(len(s.P)*3).reshape(-1, 3).tolist(), all_triangles=True)
    def _n(s, i, p):
        a, b, c = s.P[i]; v0, v1, v2 = b-a, c-a, p-a; d00, d01, d11, d20, d21 = v0@v0, v0@v1, v1@v1, v2@v0, v2@v1; q = d00*d11-d01*d01
        if abs(q) < 1e-24: return unit(s.N[i].mean(0))
        v = (d11*d20-d01*d21)/q; w = (d00*d21-d01*d20)/q; return unit(s.N[i][0]*(1-v-w)+s.N[i][1]*v+s.N[i][2]*w)
    def ray(s, o, d):
        h, n, i, _ = s.t.ray_cast(Vector(o), Vector(unit(np.asarray(d, float))))
        return (None, None) if h is None else (np.array(h), s._n(i, np.array(h)))
    def near(s, X):
        P, N = [], []
        for x in np.atleast_2d(X): h, n, i, _ = s.t.find_nearest(Vector(x)); h = np.array(h); P.append(h); N.append(s._n(i, h))
        return np.array(P), np.array(N)
def resample(P, step, closed=False):
    P = np.asarray(P, float); Q = np.vstack([P, P[:1]]) if closed else P; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(2, int(round(L[-1]/step))+(0 if closed else 1)); t = np.linspace(0, L[-1], n, endpoint=not closed); return np.stack([np.interp(t, L, Q[:, i]) for i in range(Q.shape[1])], 1)
def dense(poly, step):
    """замкнутый контур с добавленными точками на длинных отрезках: после изгиба край идёт вместе с поверхностью"""
    p = np.asarray(poly, float); out = []
    for a, b in zip(p, np.roll(p, -1, 0)): k = max(1, int(np.ceil(np.linalg.norm(b-a)/step))); out.append(a+(b-a)*np.arange(k)[:, None]/k)
    return np.vstack(out)
def spline(P, n=200, closed=False, s=0.):
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); Q = np.vstack([P, P[:1]]) if closed else P; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1)**.5)]; return CubicSpline(L, Q, bc_type='periodic' if closed else 'natural')(np.linspace(0, L[-1], n, endpoint=not closed))
def onskin(P, sk, step=.004, off=0.):
    P = resample(P, step); Q, N = sk.near(P); return Q+N*off, N
def side(P, N, d, closed=False): return P+unit(np.cross(N, tangents(P, closed)))*d
def seam(P, N, w=.0075, lip=.0005, sharp=20., closed=False, gap=.0007):
    """шов кожи: два валика и канавка между ними"""
    a = np.array([-1, -.72, -.45, -.25, -.11, -.045, 0, .045, .11, .25, .45, .72, 1])*w/2; g = np.abs(a)/(w/2); h = lip*(np.clip((1-g)/.75, 0, 1)**.9); h = np.where(g < .2, lip*np.array([1., .92, .5, .0])[np.searchsorted([.02, .06, .15], g, side='right')*0+np.clip(((.2-g)/.2*3).round().astype(int), 0, 3)], h); h = h-.00008*(g > .95)+.00004; return sweep(P, np.c_[a, h][::-1], N, closed, False, False, sharp=70)
def seam2(P, N, w=.0125, lip=.0006, closed=False, g=.0016, bead=.0009):
    """кант: две канавки на расстоянии ±g и валик между ними"""
    a = np.array([-w/2, -w*.36, -w*.27, -g-.0011, -g-.00045, -g, -g+.00035, -bead*.75, -bead*.35, 0]); h = np.array([-.00006, lip*.55, lip*.95, lip*1.05, lip*.7, .00004, lip*.5, lip*1.15, lip*1.55, lip*1.65]); a = np.r_[a, -a[:-1][::-1]]; h = np.r_[h, h[:-1][::-1]]; return sweep(P, np.c_[a, h+.00004][::-1], N, closed, False, False, sharp=80)
def stitches(P, N, pitch=.0044, ln=.0033, r=.00036, lean=9., lift=.00012, closed=False, k=6, m=5):
    """строчка: отдельные стежки с наклоном, концы уходят в кожу"""
    P0 = np.asarray(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P0, P0[:1]]) if closed else P0, axis=0), axis=1))]; n = max(1, int(L[-1]/pitch)); t = (np.arange(n)+.5)*L[-1]/n; Q = np.vstack([P0, P0[:1]]) if closed else P0; M = np.vstack([N, N[:1]]) if closed else N; C = np.stack([np.interp(t, L, Q[:, i]) for i in range(3)], 1); Nn = unit(np.stack([np.interp(t, L, M[:, i]) for i in range(3)], 1)); e = np.minimum(t+pitch*.4, L[-1]); f = np.maximum(t-pitch*.4, 0); T = unit(np.stack([np.interp(e, L, Q[:, i])-np.interp(f, L, Q[:, i]) for i in range(3)], 1)); S = unit(np.cross(Nn, T)); q = np.radians(lean); T2 = T*np.cos(q)+S*np.sin(q); S2 = np.cross(Nn, T2)
    x = np.linspace(-1, 1, m); z = lift+r*.2-(r*1.5+lift)*np.abs(x)**3.2; rr = r*(1-.35*np.abs(x)**3); a = np.linspace(-.25*np.pi, 1.25*np.pi, k+1); X = C[:, None, None]+(x*ln/2)[None, :, None, None]*T2[:, None, None]+(rr[:, None]*np.cos(a))[None, ..., None]*S2[:, None, None]+(z[:, None]+rr[:, None]*np.sin(a)*.85)[None, ..., None]*Nn[:, None, None]; NN = np.cos(a)[None, None, :, None]*S2[:, None, None]+np.sin(a)[None, None, :, None]*Nn[:, None, None]; NN = np.broadcast_to(NN, X.shape)
    i, j = np.meshgrid(np.arange(m-1), np.arange(k), indexing='ij'); i, j = i.ravel(), j.ravel(); g = lambda A: np.concatenate([np.stack([A[:, i, j], A[:, i+1, j], A[:, i+1, j+1]], 2), np.stack([A[:, i, j], A[:, i+1, j+1], A[:, i, j+1]], 2)], 1).reshape(-1, 3, 3); P_ = g(X); return fixwind(soup(P_, g(NN), np.zeros((len(P_), 3, 2))))

# ---- резка, развёртка, контуры готовых деталей
def cut(D, ax, vals, d=None):
    """разрезать треугольники плоскостями: x[ax] = val (или x@d = val); для последующего изгиба"""
    P, N, U = D['P'], D['N'], D['uv']
    for c in vals:
        s = (P[..., ax] if d is None else P@np.asarray(d))-c; s = np.where(np.abs(s) < 1e-9, 0, s); hit = (s.min(1) < 0) & (s.max(1) > 0)
        if not hit.any(): continue
        p, n, u, q = P[hit], N[hit], U[hit], s[hit]; g = np.sign(q); g[g == 0] = 1; lone = np.where((g > 0).sum(1) == 1, (g > 0).argmax(1), (g < 0).argmax(1)); r = np.arange(len(p)); a, b, e = lone, (lone+1) % 3, (lone+2) % 3; t1 = (q[r, a]/(q[r, a]-q[r, b]))[:, None]; t2 = (q[r, a]/(q[r, a]-q[r, e]))[:, None]
        X = [];
        for A in (p, n, u): v0, v1, v2 = A[r, a], A[r, b], A[r, e]; m1 = v0+(v1-v0)*t1; m2 = v0+(v2-v0)*t2; X.append(np.concatenate([np.stack([v0, m1, m2], 1), np.stack([m1, v1, v2], 1), np.stack([m1, v2, m2], 1)]))
        P, N, U = np.concatenate([P[~hit], X[0]]), np.concatenate([N[~hit], unit(X[1])]), np.concatenate([U[~hit], X[2]])
    return clean(dict(P=P, N=N, uv=U), 1e-13)
def unwrap(D, along=(0, 1, 0), method='ANGLE_BASED'):
    """развёртка в метрах без искажения масштаба; along = направление, которое ляжет по горизонтали рисунка"""
    import bpy
    o = build('tmp_uv', dict(P=D['P'], N=None, A=None), None, np.zeros(D['P'].shape[:2]+(2,)), weldtol=2e-6); sc = bpy.context.scene
    for q in list(bpy.context.selected_objects): q.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method=method, margin=0); bpy.ops.object.mode_set(mode='OBJECT'); me = o.data; n = len(me.loops); uv = np.empty(n*2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2).astype(float); V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); I = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', I); P = V.reshape(-1, 3)[I].reshape(-1, 3, 3).astype(float); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    w, _ = weld(P, 1e-6); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k = connected_components(coo_matrix((np.ones(len(w)*2), (np.r_[w[:, 0], w[:, 0]], np.r_[w[:, 1], w[:, 2]])), shape=(w.max()+1,)*2), directed=False)[1][w[:, 0]]; a = np.asarray(along, float)
    for g in np.unique(k):
        m = k == g; p, q = P[m], uv[m]; A3 = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1); e1, e2 = q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]; d = e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]; s = np.sqrt(A3.sum()/max(np.abs(d).sum(), 1e-20)); q = q*s
        if d.sum() < 0: q[..., 0] *= -1
        c = np.c_[q.reshape(-1, 2), np.ones(q.size//2)]; G = np.linalg.lstsq(c, p.reshape(-1, 3)@a, rcond=None)[0][:2]; th = -np.arctan2(G[1], G[0]); R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]); uv[m] = q@R.T
    if len(uv) != len(D['P']): raise ValueError('развёртка: число треугольников изменилось')
    D = dict(D); D['uv'] = uv; return D
def borders(D, tol=2e-5, ang=None):
    """цепочки открытых краёв сетки: список (точки, нормали, замкнута)"""
    w, W = weld(D['P'], tol); a, b = w[:, [0, 1, 2]].ravel(), w[:, [1, 2, 0]].ravel(); key = np.minimum(a, b).astype(np.int64)*(w.max()+1)+np.maximum(a, b); u, inv, c = np.unique(key, return_inverse=True, return_counts=True); e = np.nonzero((c[inv.ravel()] == 1) & (a != b))[0]; Nv = np.zeros_like(W); np.add.at(Nv, w.ravel(), D['N'].reshape(-1, 3)); Nv = unit(Nv); nxt = {}
    for i in e: nxt.setdefault(a[i], []).append(b[i])
    out = []
    while nxt:
        inc = {y for l in nxt.values() for y in l}; s = next((k for k in nxt if k not in inc), next(iter(nxt))); ch = [s]
        while ch[-1] in nxt:
            l = nxt[ch[-1]]; y = l.pop(); 
            if not l: del nxt[ch[-1]]
            ch.append(y)
            if y == s: break
        cl = ch[0] == ch[-1] and len(ch) > 3; ch = ch[:-1] if cl else ch; out.append((W[ch], Nv[ch], cl))
    return sorted(out, key=lambda q: -len(q[0]))
def rndk(pts, r, k=10, m=8):
    """скруглённый контур с одинаковым числом точек при любых радиусах: k на угол, m на прямую (для протяжки между контурами)"""
    P = np.array(pts, float); n = len(P); r = [r]*n if np.isscalar(r) else r; arcs = []
    for i in range(n):
        p, a, b = P[i], P[i-1]-P[i], P[(i+1) % n]-P[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b); a, b = a/la, b/lb; ang = np.arccos(np.clip(a@b, -1, 1)); t = min(max(r[i], 1e-7)/np.tan(ang/2), .49*la, .49*lb); R = t*np.tan(ang/2); c = p+unit(a+b)*R/np.sin(ang/2); s, e = p+a*t-c, p+b*t-c; th = np.arccos(np.clip(s@e/(R*R), -1, 1)); q = np.linspace(0, 1, k)[:, None]; arcs.append(c+(np.sin((1-q)*th)*s+np.sin(q*th)*e)/np.sin(th))
    out = []
    for i in range(n): a, b = arcs[i], arcs[(i+1) % n]; q = np.linspace(0, 1, m+2)[1:-1, None]; out += [a, a[-1]*(1-q)+b[0]*q]
    return np.concatenate(out)
def loft(rows, soft=(), closed=True, flip=False):
    """поверхность между контурами rows (n точек каждый); soft = номера рядов, где грань сглажена"""
    X = np.asarray(rows, float); K, n, _ = X.shape; d = (np.roll(X, -1, 1)-np.roll(X, 1, 1)) if closed else np.gradient(X, axis=1); FN = [unit(np.cross(d[k]+d[k+1], X[k+1]-X[k])) for k in range(K-1)]; PP = []
    for k in range(K-1):
        a = unit(FN[k]+FN[k-1]) if k in soft and k > 0 else FN[k]; b = unit(FN[k]+FN[k+1]) if k+1 in soft and k+2 < K else FN[k]; i = np.arange(n if closed else n-1); j = (i+1) % n; q = lambda A, B: np.concatenate([np.stack([A[i], A[j], B[j]], 1), np.stack([A[i], B[j], B[i]], 1)]); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([X[k], X[k][:1]]), axis=0), axis=1))]; h = np.linalg.norm(X[k+1]-X[k], axis=1).mean(); u0, u1 = L_[i], L_[i+1]; z, o = np.zeros(len(i)), np.full(len(i), h); s = lambda x, y: np.stack([x, y], -1); U = np.concatenate([np.stack([s(u0, z), s(u1, z), s(u1, o)], 1), np.stack([s(u0, z), s(u1, o), s(u0, o)], 1)]); PP.append(soup(q(X[k], X[k+1]), q(a, b)*(-1 if flip else 1), U))
    return clean(fixwind(cat(*PP)))
def orient(D, c, out=True):
    """развернуть нормали наружу (или внутрь) от точки c"""
    s = np.sign(((D['P'].mean(1)-np.asarray(c))*D['N'].mean(1)).sum())*(1 if out else -1); D = dict(D); D['N'] = D['N']*s; return fixwind(D)

# ---- перфорация настоящими отверстиями
def perf(outline, pitch, rad, h=.0008, margin=.001, f=None, box=None, n=12, shape=None, stagger=True, bev=.00012):
    """пластина с отверстиями по шестиугольной сетке. outline: контур (n,2); rad: радиус числом или функция (x,y)->r (0 = без отверстия);
    f: (a,b)->(x,y) искажение сетки; shape: точки отверстия на единичной окружности (по умолчанию круг)"""
    from shapely.geometry import Polygon, MultiPolygon; from shapely.prepared import prep; from shapely.ops import polygonize, unary_union; from shapely.geometry import LineString
    O = ccw(np.asarray(outline, float)); poly = Polygon(O); inner = prep(poly.buffer(-margin)); f = f or (lambda P: P); lo, hi = box if box is not None else (O.min(0), O.max(0)); py = pitch*np.sqrt(3)/2; J = np.arange(int(np.floor(lo[1]/py))-1, int(np.ceil(hi[1]/py))+2); H = []
    for j in J: I = np.arange(int(np.floor(lo[0]/pitch))-1, int(np.ceil(hi[0]/pitch))+2); H.append(np.c_[(I+.5*(j % 2 if stagger else 0))*pitch, np.full(len(I), j*py)])
    C = np.concatenate(H); a = np.radians(30+60*np.arange(6)); R = pitch/np.sqrt(3); X = f((C[:, None]+np.stack([np.cos(a), np.sin(a)], -1)*R).reshape(-1, 2)).reshape(-1, 6, 2); c = f(C); ok = np.array([inner.contains(Polygon(x)) for x in X]); X, c = X[ok], c[ok]; r = np.full(len(c), rad, float) if np.isscalar(rad) else rad(c)
    if not len(c): return flat(O)
    t = np.arange(n)*2*np.pi/n; S = np.c_[np.cos(t), np.sin(t)] if shape is None else np.asarray(shape); n = len(S); P, N, U = [], [], []; up = np.array([0, 0, 1.])
    m = max(1, n//6); q = np.linspace(0, 1, m, endpoint=False)[:, None]; E = np.concatenate([X[:, k, None]*(1-q)+X[:, (k+1) % 6, None]*q for k in range(6)], 1); k = E.shape[1]    # точки шестиугольника
    has = r > 0; e, c1, r1 = E[has], c[has], r[has]; I = c1[:, None]+S[None]*r1[:, None, None]; off = np.argmin(((I-e[:, :1])**2).sum(-1), 1); I = np.take_along_axis(I, ((np.arange(n)[None]+off[:, None]) % n)[..., None], 1); z = lambda A, h_: np.concatenate([A, np.full(A.shape[:-1]+(1,), h_)], -1)
    if k == n:
        B = I+unit(I-c1[:, None])*bev; j, j1 = np.arange(n), (np.arange(n)+1) % n; add = lambda A, B_, C_, na, nb, nc: (P.append(np.stack([A, B_, C_], -2).reshape(-1, 3, 3)), N.append(np.stack([na, nb, nc], -2).reshape(-1, 3, 3))); e0, e1, b0, b1, i0, i1 = z(e[:, j], 0), z(e[:, j1], 0), z(B[:, j], 0), z(B[:, j1], 0), z(I[:, j], -bev), z(I[:, j1], -bev); u = np.broadcast_to(up, e0.shape); add(e0, e1, b1, u, u, u); add(e0, b1, b0, u, u, u); d0 = z(-unit(I[:, j]-c1[:, None]), 0); d1 = z(-unit(I[:, j1]-c1[:, None]), 0); g0, g1 = i0.copy(), i1.copy(); g0[..., 2] = g1[..., 2] = -h; add(b0, b1, i1, u, u, d1); add(b0, i1, i0, u, d1, d0); add(i0, i1, g1, d0, d1, d1); add(i0, g1, g0, d0, d1, d0)
    else: raise ValueError('число точек отверстия должно делиться на 6')
    s = E[~has]
    if len(s): v = z(s, 0); q0 = np.arange(1, k-1); P.append(np.stack([np.broadcast_to(v[:, :1], v[:, q0].shape), v[:, q0], v[:, q0+1]], 2).reshape(-1, 3, 3)); N.append(np.broadcast_to(up, P[-1].shape))
    # кайма между крайними ячейками и контуром
    A = X.reshape(-1, 2); w, W = weld(np.c_[A, np.zeros(len(A))], 1e-6); w = w.reshape(-1, 6); a_, b_ = w.ravel(), np.roll(w, -1, 1).ravel(); ky = np.minimum(a_, b_).astype(np.int64)*(w.max()+1)+np.maximum(a_, b_); _, inv, cnt = np.unique(ky, return_inverse=True, return_counts=True); e_ = np.nonzero(cnt[inv.ravel()] == 1)[0]
    ln = [LineString([W[a_[i]][:2]]+[W[a_[i]][:2]*(1-t_)+W[b_[i]][:2]*t_ for t_ in np.arange(1, m)/m]+[W[b_[i]][:2]]) for i in e_]; un = unary_union([g for g in polygonize(unary_union(ln)) if g.area > 0]); rest = poly.difference(un.buffer(0))
    for g in (rest.geoms if isinstance(rest, MultiPolygon) else [rest]):
        if g.area < 1e-10: continue
        V, T = tri(np.array(g.exterior.coords)[:-1], [np.array(h_.coords)[:-1] for h_ in g.interiors]); P.append(np.c_[V, np.zeros(len(V))][T]); N.append(np.broadcast_to(up, P[-1].shape))
    P = np.concatenate(P); return clean(fixwind(soup(P, np.concatenate(N), P[..., :2])))
def quick(g, D, n=110, pad=.02):
    """замена плавной g(x, y) бикубическим сплайном на прямоугольнике детали: для частых сеток в десятки раз быстрее"""
    from scipy.interpolate import RectBivariateSpline; P = D['P'].reshape(-1, 3); lo, hi = P[:, :2].min(0), P[:, :2].max(0); d = (hi-lo)*pad+1e-9; x, y = (np.linspace(lo[i]-d[i], hi[i]+d[i], n) for i in (0, 1)); return RectBivariateSpline(x, y, g(*np.meshgrid(x, y, indexing='ij')))
def drape(D, g, e=1e-4, fast=False):
    """положить плоскую деталь (x,y,h) на поверхность z = g(x,y) по нормали"""
    if fast:
        q = quick(g, D)
        def Q(P): x, y, h = P.T; n = unit(np.stack([-q.ev(x, y, 1, 0), -q.ev(x, y, 0, 1), np.ones(len(x))], -1)); return np.c_[x, y, q.ev(x, y)]+n*h[:, None]
        return warp(D, Q)
    def F_(P): x, y, h = P.T; z = g(x, y); n = unit(np.stack([-(g(x+e, y)-g(x-e, y))/(2*e), -(g(x, y+e)-g(x, y-e))/(2*e), np.ones(len(x))], -1)); return np.c_[x, y, z]+n*h[:, None]
    return warp(D, F_, max(1e-5, e*.1))
def stick(D, f, sk, lift=.00008, far=.05):
    """наклейка D (в плоскости рамки f) спроецирована вдоль -w на поверхность sk"""
    P = D['P']@f[1]+f[0]; w = f[1][2]; Q, inv = np.unique(P.reshape(-1, 3).round(7), axis=0, return_inverse=True); X, N = np.empty_like(Q), np.empty_like(Q); hit = np.ones(len(Q), bool)
    for i, q in enumerate(Q):
        h, n = sk.ray(q+w*far, -w)
        if h is None: hit[i] = False; X[i] = q; N[i] = w
        else: X[i] = h+n*lift; N[i] = n
    inv = inv.ravel(); ok = hit[inv].reshape(-1, 3).all(1); return dict(P=X[inv].reshape(-1, 3, 3)[ok], N=N[inv].reshape(-1, 3, 3)[ok], uv=D['uv'][ok])
def ondisplay(sk, f, w, h, n=(48, 20), lift=.0003, far=.05):
    """картинка w x h в рамке f, посаженная на стекло sk лучами вдоль нормали рамки; мимо стекла ячеек нет"""
    a, b = np.meshgrid(np.linspace(-.5, .5, n[0]+1), np.linspace(-.5, .5, n[1]+1), indexing='ij'); X = np.full(a.shape+(3,), np.nan); 
    for i in np.ndindex(a.shape):
        o = f[0]+f[1][0]*a[i]*w+f[1][1]*b[i]*h; p, q = sk.ray(o+f[1][2]*far, -f[1][2])
        if p is not None and np.linalg.norm(p-o) < far*.9: X[i] = p+f[1][2]*lift
    uv = np.stack([a+.5, b+.5], -1); i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing='ij'); i, j = i.ravel(), j.ravel(); q = lambda A: np.concatenate([np.stack([A[i, j], A[i+1, j], A[i+1, j+1]], 1), np.stack([A[i, j], A[i+1, j+1], A[i, j+1]], 1)]); P = q(X); ok = np.isfinite(P).all((1, 2)); P = P[ok]; N = unit(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])); return fixwind(soup(P, np.repeat(np.where((N@f[1][2])[:, None] < 0, -N, N)[:, None], 3, 1)*.3+f[1][2]*.7, q(uv)[ok]))

# ---- гладкие поверхности по рядам опорных точек
def autosmooth(D, ang=35., tol=2e-6):
    """нормали углов: средние по соседним граням, которые отклоняются не больше чем на ang"""
    P = D['P']; n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); ar = np.linalg.norm(n, axis=1); ok = ar > 1e-14; D = {k: v[ok] for k, v in D.items() if v is not None}; P = D['P']; n = n[ok]/ar[ok][:, None]; w, W = weld(P, tol); T = len(P)
    e1 = unit(np.roll(P, -1, 1)-P); e2 = unit(np.roll(P, 1, 1)-P); an = np.arccos(np.clip((e1*e2).sum(-1), -1, 1)); v = w.ravel(); f = np.repeat(np.arange(T), 3); o = np.argsort(v, kind='stable'); vs, fs, as_ = v[o], f[o], an.ravel()[o]; st = np.r_[0, np.nonzero(np.diff(vs))[0]+1]; cn = np.diff(np.r_[st, len(vs)]); N = np.zeros((T*3, 3)); c = np.cos(np.radians(ang)); mx = cn.max()
    for k in range(mx):     # k-я грань вершины против всех остальных
        gi = np.nonzero(cn > k)[0]; me = st[gi]+k; acc = np.zeros((len(gi), 3))
        for j in range(mx):
            h = cn[gi] > j; q = st[gi[h]]+j; good = (n[fs[me[h]]]*n[fs[q]]).sum(1) > c; acc[np.nonzero(h)[0][good]] += n[fs[q[good]]]*as_[q[good]][:, None]
        N[o[me]] = acc
    D['N'] = unit(N).reshape(-1, 3, 3); return D
def curve(P, n, closed=True, br=()):
    """кривая через опорные точки P: по n[i] отрезков между соседними точками; br = точки с изломом"""
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); S = len(P); br = sorted(br); out = []; ev = lambda cs, t0, t1, k: cs(t0+(t1-t0)*np.arange(k)/k)
    if closed and not br:
        Q = np.vstack([P, P[:1]]); t = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(Q, axis=0), axis=1), 1e-9)**.7)]; cs = CubicSpline(t, Q, bc_type='periodic'); return np.concatenate([ev(cs, t[i], t[i+1], n[i]) for i in range(S)])
    seq = np.arange(S+1) % S if closed else np.arange(S); st = br[0] if closed else 0; seq = (np.arange(S+1)+st) % S if closed else seq; cut_ = [0]+[i for i in range(1, len(seq)-1) if seq[i] in br]+[len(seq)-1]; res = {}
    for a, b in zip(cut_[:-1], cut_[1:]):
        Q = P[seq[a:b+1]]; t = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(Q, axis=0), axis=1), 1e-9)**.7)]; cs = CubicSpline(t, Q, bc_type='natural') if len(Q) > 2 else (lambda x, Q=Q, t=t: Q[0]+(Q[1]-Q[0])*(np.asarray(x)/t[1])[:, None])
        for i in range(a, b): res[seq[i]] = ev(cs, t[i-a], t[i-a+1], n[seq[i]])
    r = np.concatenate([res[i] for i in range(S if closed else S-1)]); return r if closed else np.vstack([r, P[-1:]])
def quilt(C, step=.001, m=4, closed=True, br={}, crease=(), ang=32., flip=False):
    """поверхность через ряды опорных точек C[ряд][станция]: гладко вдоль рядов (кроме изломов br[ряд]) и поперёк (кроме рядов crease)"""
    C = np.asarray(C, float); R, S, _ = C.shape; Q = np.concatenate([C, C[:, :1]], 1) if closed else C; ln = np.linalg.norm(np.diff(Q, axis=1), axis=2).max(0); n = np.maximum(1, np.ceil(ln/step).astype(int)); G = np.stack([curve(C[r], n, closed, br.get(r, ())) for r in range(R)]); k = [m]*(R-1) if np.isscalar(m) else list(m); H = np.stack([curve(G[:, j], k, False, crease) for j in range(G.shape[1])], 1)
    a, b = H.shape[:2]; X = np.concatenate([H, H[:, :1]], 1) if closed else H; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=2).mean(0))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=2).mean(1))]; U = np.stack(np.meshgrid(u, v), -1); q = lambda A: np.concatenate([np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:]], 2).reshape(-1, 3, A.shape[-1]), np.stack([A[:-1, :-1], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 3, A.shape[-1])])
    rr = np.concatenate([np.arange(k_)/k_+i for i, k_ in enumerate(k)]); ss = np.concatenate([np.arange(n_)/n_+i for i, n_ in enumerate(n)])[:b if closed else b-1]; J = np.stack(np.meshgrid(ss+.5/np.maximum(n[np.floor(ss).astype(int)], 1), rr+.01), -1).reshape(-1, 2)
    P = q(X); D = dict(P=P, N=P*0, uv=q(U), J=np.concatenate([J, J])); D = {k_: (v_[:, ::-1] if flip and k_ != 'J' else v_) for k_, v_ in D.items()}; return autosmooth(D, ang)
def gridfill(poly, holes=(), step=.002, z=0.):
    """плоская область, заполненная сеткой step (для посадки на кривую поверхность); края повторяют контуры точно"""
    from shapely.geometry import Polygon, box; from shapely.prepared import prep; from shapely.affinity import scale as _s
    A = Polygon(ccw(np.asarray(poly, float)), [np.asarray(h, float) for h in holes]); A = A if A.is_valid else A.buffer(0); Q = prep(A); x0, y0, x1, y1 = A.bounds; X = np.arange(np.floor(x0/step)*step, x1+step, step); Y = np.arange(np.floor(y0/step)*step, y1+step, step); T = []; full = []
    for i in range(len(X)-1):
        for j in range(len(Y)-1):
            b = box(X[i], Y[j], X[i+1], Y[j+1])
            if not Q.intersects(b): continue
            if Q.contains(b): full.append((X[i], Y[j], X[i+1], Y[j+1])); continue
            c = A.intersection(b)
            for g in (c.geoms if hasattr(c, 'geoms') else [c]):
                if g.geom_type != 'Polygon' or g.area < step*step*1e-7: continue
                V, t = tri(ccw(np.array(g.exterior.coords)[:-1]), [ccw(np.array(h.coords)[:-1])[::-1] for h in g.interiors]); T.append(V[t])
    f = np.array(full).reshape(-1, 4); a, b, c, d = f.T; full = np.concatenate([np.stack([np.c_[a, b], np.c_[c, b], np.c_[c, d]], 1), np.stack([np.c_[a, b], np.c_[c, d], np.c_[a, d]], 1)]); V = np.concatenate([full]+T); s = np.cross(np.c_[V[:, 1]-V[:, 0], np.zeros(len(V))], np.c_[V[:, 2]-V[:, 0], np.zeros(len(V))])[:, 2]; V = np.where((s < 0)[:, None, None], V[:, ::-1], V)[np.abs(s) > 1e-14]; X = np.concatenate([V, np.full(V.shape[:2]+(1,), z)], -1); return soup(X, np.broadcast_to([0, 0, 1.], X.shape), V)
def rim(poly, z1, z0, bev, seg=4, hole=False):
    """стенка и скругление кромки контура; возвращает деталь и внутренний контур для заполнения"""
    p = dedup(ccw(np.asarray(poly, float))); p = p[::-1] if hole else p; m, kk = vn2(p); bev = np.asarray(bev(p) if callable(bev) else np.full(len(p), float(bev))); kk = kk*bev; t = np.linspace(0, np.pi/2, seg+1); rows = [(p, np.full(len(p), z0), 0.)]+[(p-m*(kk*(1-np.cos(a)))[:, None], z1-bev+bev*np.sin(a), a) for a in t]; P, N, U = [], [], []; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1))]; h = 0; prev = None
    for q, z, a in rows:
        X = np.c_[q, z]; M = np.c_[m*np.cos(a), np.full(len(q), np.sin(a))]
        if prev is not None: h2 = h+np.linalg.norm((prev[0]-X)[0]); g = _strip(prev[0], X, prev[1], M, np.c_[s, np.full(len(s), h)], np.c_[s, np.full(len(s), h2)]); P.append(g[0]); N.append(g[1]); U.append(g[2]); h = h2
        prev = (X, M)
    return clean(soup(np.concatenate(P), np.concatenate(N), np.concatenate(U))), q
def plate(poly, z1=0., z0=-.005, bev=.0003, holes=(), hbev=None, step=.002, seg=4, hz0=None):
    """пластина с частой сеткой сверху, чтобы положить её на кривую поверхность (drape)"""
    a, q = rim(poly, z1, z0, bev, seg); R = [rim(h, z1, z0 if hz0 is None else hz0, bev if hbev is None else hbev, seg, True) for h in holes]; return cat([a]+[r[0] for r in R]+[gridfill(q, [r[1] for r in R], step, z1)])
def tps(P, s=0.):
    """гладкая высота через точки (x, y, z)"""
    from scipy.interpolate import RBFInterpolator; P = np.asarray(P, float); r = RBFInterpolator(P[:, :2], P[:, 2], kernel='thin_plate_spline', smoothing=s); return lambda x, y: r(np.c_[np.ravel(x), np.ravel(y)]).reshape(np.shape(x))
# --- перелофтовка: поверхность BMW режется плоскостями вдоль линии и собирается заново из ровных сечений ---
def cuts(D, o, n, tol=2e-5):
    """сечение треугольников плоскостью (точка o, нормаль n): список ломаных [k, 3], длинные первыми"""
    P = D['P']; h = (P-np.asarray(o))@np.asarray(n); h = np.where(np.abs(h) < 1e-9, 1e-9, h); s = h > 0; k = np.where(s.any(1) & ~s.all(1))[0]
    if not len(k): return []
    A = []
    for t in k:
        q = [P[t, a]+(P[t, b]-P[t, a])*(h[t, a]/(h[t, a]-h[t, b])) for a, b in ((0, 1), (1, 2), (2, 0)) if s[t, a] != s[t, b]]
        if len(q) == 2 and np.linalg.norm(q[0]-q[1]) > 1e-7: A.append(q)
    if not A: return []
    X = np.array(A).reshape(-1, 3); key = {}; ids = []
    for x in np.round(X/tol).astype(int):
        i = next((key[c] for c in (tuple(x+np.array(d)) for d in _NB) if c in key), None)
        if i is None: i = key[tuple(x)] = len(key)
        ids.append(i)
    V = np.zeros((len(key), 3)); V[ids] = X; nb = {}
    for a, b in zip(ids[::2], ids[1::2]):
        if a != b: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    out = []; left = {(min(a, b), max(a, b)) for a in nb for b in nb[a]}
    def walk(a):
        c = [a]
        while True:
            b = next((x for x in nb[c[-1]] if (min(x, c[-1]), max(x, c[-1])) in left), None)
            if b is None: return c
            left.discard((min(b, c[-1]), max(b, c[-1]))); c.append(b)
    for a in [a for a in nb if len(nb[a]) == 1]+list(nb):
        c = walk(a)
        if len(c) > 1: out.append(V[c])
    return sorted(out, key=lambda c: -np.linalg.norm(np.diff(c, axis=0), axis=1).sum())
_NB = [(0, 0, 0)]+[(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
def net(outline, a, b, hole, rad=.2, m=18, edge=.6, prof=((0, 0), (.22, -.05), (.55, -.42), (1, -1.0)), deep=1.7, o=(0, 0), k=1., rim_bev=.25):
    """сетка динамика: решётка из отверстий любой формы (hole, мм, углы против часовой) с шагами a и b; гребни перемычек лежат на средних линиях.
    prof: (доля от гребня к отверстию, высота); контур закрывает сплошная кайма с обрезанными отверстиями. Всё в мм, z=0 на гребнях"""
    from shapely.geometry import Polygon, MultiPolygon; from shapely.ops import unary_union; from shapely.prepared import prep
    a, b = np.array(a, float), np.array(b, float); h = resample(rnd(ccw(np.array(hole, float)), rad, 4), .02, True); q = resample(h, np.linalg.norm(h-np.roll(h, 1, 0), axis=1).sum()/m, True)[:m]; n, s = vn2(q); d = resample(h, .12, True); Q = np.concatenate([d+i*a+j*b for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) if (i, j) != (0, 0)]); v = Q[None]-q[:, None]; t = (v*n[:, None]).sum(-1); r = np.where(t > 1e-4, (v**2).sum(-1)/(2*np.maximum(t, 1e-4)), 9.).min(1); C = q+n*np.minimum(r, np.linalg.norm(a)*.45)[:, None]
    O = ccw(np.asarray(outline, float)); P = Polygon(O).buffer(0); I = prep(P.buffer(-.02)); lo, hi = O.min(0), O.max(0); M = np.linalg.inv(np.stack([a, b], 1)); c = np.array([[lo[0], lo[1]], [lo[0], hi[1]], [hi[0], lo[1]], [hi[0], hi[1]]])-o; g = (M@c.T).T; i0, i1 = np.floor(g.min(0)).astype(int)-2, np.ceil(g.max(0)).astype(int)+2; full, part = [], []; Pe = P.buffer(-edge); hp = prep(Pe); A0 = Polygon(q).area
    for i in range(i0[0], i1[0]+1):
        for j in range(i0[1], i1[1]+1):
            s = np.array(o)+i*a+j*b
            if I.contains(Polygon(C+s)): full.append(s)
            elif hp.intersects(Polygon(q+s)): z = Polygon(q+s).intersection(Pe).buffer(-.12).buffer(.12); part += [np.array(w.exterior.coords)[:-1] for w in (z.geoms if isinstance(z, MultiPolygon) else [z]) if not w.is_empty and w.area > .12*A0]
    S = np.array(full); R = [np.c_[C+(q-C)*f_, np.full(m, z_)] for f_, z_ in prof]; R.append(np.c_[q-n*.02, np.full(m, -deep)]); T = []; j = np.arange(m); j1 = (j+1) % m
    for A, B in zip(R[:-1], R[1:]): T += [np.stack([A[j], A[j1], B[j1]], 1), np.stack([A[j], B[j1], B[j]], 1)]
    T = np.concatenate(T); D1 = autosmooth(fixup(soup(T, T*0, T[..., :2])), 48.); s3 = np.c_[S, np.zeros(len(S))] if len(S) else np.zeros((0, 3)); X = (D1['P'][None]+s3[:, None, None]).reshape(-1, 3, 3); D = soup(X, np.broadcast_to(D1['N'], (len(S),)+D1['N'].shape).reshape(-1, 3, 3), X[..., :2]) if len(S) else None; un = unary_union([Polygon(C+s).buffer(1e-4) for s in full]); rest = P.difference(un); out = [D] if D is not None else []
    for w in (rest.geoms if isinstance(rest, MultiPolygon) else [rest]):
        if w.area < 1e-3: continue
        inn = [np.array(z.coords)[:-1] for z in w.interiors]; wb = prep(w.buffer(1e-3)); ph = [p for p in part if wb.contains(Polygon(p))]
        try: V, F_ = tri(ccw(np.array(w.exterior.coords)[:-1]), [ccw(z)[::-1] for z in inn+ph])
        except Exception: continue
        X = np.c_[V, np.zeros(len(V))][F_]; out.append(facing(soup(X, np.broadcast_to([0, 0, 1.], X.shape), X[..., :2]), (0, 0, 1)))
        for p in ph: p = ccw(p); k_ = len(p); e, e1 = np.arange(k_), (np.arange(k_)+1) % k_; A, B = np.c_[p, np.zeros(k_)], np.c_[p, np.full(k_, -deep)]; X = np.concatenate([np.stack([A[e], B[e1], A[e1]], 1), np.stack([A[e], B[e], B[e1]], 1)]); nn, _ = vn2(p); N = np.c_[-nn, np.zeros(k_)]; Z = np.concatenate([np.stack([N[e], N[e1], N[e1]], 1), np.stack([N[e], N[e], N[e1]], 1)]); out.append(fixwind(soup(X, Z, X[..., :2])))
    return cat(*out), len(full)
def fixup(D):
    """обход треугольников так, чтобы нормали смотрели вверх (+z) или в сторону от стенки"""
    P = D['P']; n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); f = n[:, 2] < -1e-9; D = dict(D); D['P'] = np.where(f[:, None, None], P[:, ::-1], P); D['uv'] = np.where(f[:, None, None], D['uv'][:, ::-1], D['uv']); return D
