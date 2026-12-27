# Обивка: из гладкой поверхности BMW вырезается грубый рельеф швов, на его место вшиваются настоящие швы (канавка, валики, строчка),
# участки кожи получают свою развёртку в метрах, перфорацию и простёжку. Размеры сняты с выпрямленных фото.
import numpy as np, lib as L, geo
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as gf
from mathutils import Vector
from mathutils.bvhtree import BVHTree
m = .001
# половина сечения шва: (расстояние от канавки, высота), мм
HALF = {
 'row': ([0, .22, .55, 1.1, 2.0, 3.0, 3.8, 4.25, 4.7, 5.5, 6.8, 8.4, 10], [-1.9, -1.25, -.30, .34, .55, .30, -.10, -.26, -.12, .16, .20, .08, 0]),       # валик, ряд строчки на 4,25 мм
 'row6': ([0, .22, .55, 1.1, 2.1, 3.3, 4.7, 5.4, 5.9, 6.4, 7.2, 8.6, 10], [-1.7, -1.15, -.28, .34, .60, .52, .10, -.14, -.24, -.12, .12, .08, 0]),       # широкий двойной шов подголовников, ряды на 5,9 мм
 'bead': ([0, .45, .9, 1.5, 2.3, 3.4, 5, 10], [.42, .34, .10, -.16, -.13, -.04, 0, 0]),       # тонкий рубчик на гладкой коже
 'roll': ([0, .22, .55, 1.1, 2.0, 3.2, 4.6, 6.4, 8.2, 10], [-1.9, -1.2, -.15, .55, .80, .62, .34, .14, .04, 0]),                                          # подвёрнутый край без строчки
 'gapa': ([0, .35, .5, .8, 1.4, 2.4, 4, 7, 10], [-3.2, -3.2, -1.0, -.35, -.05, 0, 0, 0, 0]), 'gapb': ([0, .35, .5, .8, 1.4, 2.4, 4, 7, 10], [-3.2, -3.2, -2.0, -1.55, -1.35, -1.25, -1.05, -.45, 0]),   # стык двух пластиковых деталей: верхняя и утопленная нижняя
 'flat': ([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [0]*11),   # без шва: канавка BMW заглажена плавной поверхностью
 'fold': ([0, .3, .8, 1.6, 2.8, 4.4, 6.2, 8.2, 10], None)}                                                                                              # мягкая складка
def smooth(C, rms, step=.0025):
    """сглаживающий сплайн: линия отходит от точек в среднем не более чем на rms, мм"""
    from scipy.interpolate import UnivariateSpline
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; w = np.ones(len(C)); w[[0, -1]] = 4; t = np.linspace(0, l[-1], max(4, int(l[-1]/step)+1)); return np.stack([UnivariateSpline(l, C[:, i], w, k=3, s=len(C)*(rms*m)**2/2)(t) for i in range(3)], 1)
def half(kind, w, dep, more=False):
    d, h = HALF[kind]; d = np.array(d, float)
    if more: e = np.unique(np.r_[d, np.linspace(5, 10, 9)]); h = None if h is None else np.interp(e, d, h); d = e
    if h is None: return d*w/10, -dep*(1-d/10)**2.5
    return np.where(d > 5, 5+(d-5)*(w-5)/5, d), np.array(h, float)*dep
def skirt(D, sel, r=7., ang=100., tail=10., seg=6, sm=3., tol=1e-5, which=0):
    """открытый край подворачивается: поверхность продолжается дугой радиуса r (мм) вниз и прямым хвостом; sel(точки) выбирает часть края"""
    P, N, cl = L.borders(D, tol)[which]; k = sel(P) & (N[:, 2] > -.3)
    if cl and k.all(): idx = [np.arange(len(P))]; ring = True
    else:
        ring = False
        if cl: a = np.nonzero(~k)[0][0]; P, N, k = np.roll(P, -a, 0), np.roll(N, -a, 0), np.roll(k, -a)
        j = np.nonzero(k)[0]; idx = [g for g in np.split(j, np.nonzero(np.diff(j) > 1)[0]+1) if len(g) > 2]
    out = [D]; th = np.radians(np.linspace(0, ang, seg+1))
    for g in idx:
        p, n = P[g], N[g]; q = lambda X: gf(X, sm, axis=0, mode='wrap' if ring else 'nearest'); T = L.tangents(p, ring); n = L.unit(q(n)); e = L.unit(q(L.unit(np.cross(T, n)))); e = L.unit(e-n*(e*n).sum(1)[:, None]); R, M = [], []
        for t in th: R.append(p+e*(r*m*np.sin(t))-n*(r*m*(1-np.cos(t)))); M.append(n*np.cos(t)+e*np.sin(t))
        t = th[-1]; R.append(R[-1]+(e*np.cos(t)-n*np.sin(t))*tail*m); M.append(M[-1]); R[0] = p; M[0] = N[g]; X, Y = np.stack(R, 1), np.stack(M, 1)
        if ring: X, Y = np.concatenate([X, X[:1]]), np.concatenate([Y, Y[:1]])
        f = lambda Z: np.stack([np.stack([Z[:-1, :-1], Z[1:, :-1], Z[1:, 1:]], 2), np.stack([Z[:-1, :-1], Z[1:, 1:], Z[:-1, 1:]], 2)], 2).reshape(-1, 3, 3); out.append(L.fixwind(dict(P=f(X), N=f(Y), uv=np.zeros((2*(X.shape[0]-1)*(X.shape[1]-1), 3, 2)))))
    return dict(P=np.concatenate([d['P'] for d in out]), N=np.concatenate([d['N'] for d in out]))
def plug(D, *boxes):
    """убрать из сетки BMW мелкую деталь, лежащую целиком в коробке (x0, x1, y0, y1, z0, z1), и закрыть отверстие ровной кожей"""
    D = {a: b for a, b in D.items() if isinstance(b, np.ndarray) and len(b) == len(D['P'])}
    for x0, x1, y0, y1, z0, z1 in boxes:
        q = lambda X: (X[..., 0] > x0) & (X[..., 0] < x1) & (X[..., 1] > y0) & (X[..., 1] < y1) & (X[..., 2] > z0) & (X[..., 2] < z1); k = ~q(D['P']).all(1); E = {a: b[k] for a, b in D.items()}; add = []
        for P, N, cl in L.borders(E, 1e-5):
            if cl and q(P).all() and len(P) < 40:
                P, N = P[::-1], N[::-1]; n = len(P); add.append((np.stack([np.stack([P[0], P[i], P[i+1]]) for i in range(1, n-1)]), np.stack([np.stack([N[0], N[i], N[i+1]]) for i in range(1, n-1)])))
        for p, n in add: E = {a: np.concatenate([b, p if a == 'P' else n if a == 'N' else np.repeat(b[:1], len(p), 0)]) for a, b in E.items()}
        D = E
    return D
def liner(D, x, y, deep=11., step=.004, sg=2., low=0):
    """подкладка в глубине складок: повторяет верх деталей D на deep мм ниже, чтобы в щели между подушками была видна кожа, а не пустота"""
    from scipy.ndimage import gaussian_filter as g2, distance_transform_edt as edt, grey_erosion, binary_closing, binary_erosion
    sk = [L.Skin(d) for d in D]; X, Y = np.arange(x[0], x[1]+1e-9, step), np.arange(y[0], y[1]+1e-9, step); Z = np.full((len(X), len(Y)), np.nan)
    for i, a in enumerate(X):
        for j, b in enumerate(Y): h = [q[2] for s_ in sk if (q := s_.ray((a, b, 1.6), (0, 0, -1))[0]) is not None]; Z[i, j] = max(h) if h else np.nan
    b = np.isnan(Z); k = edt(b, return_distances=False, return_indices=True); Z = Z[tuple(k)]; Z = grey_erosion(Z, size=(2*low+1,)*2) if low else Z; Z = g2(Z, sg)-deep*m; G = np.stack([*np.meshgrid(X, Y, indexing='ij'), Z], -1); D = L.surf(G); D = D[0] if isinstance(D, tuple) else D; q = D['P'].mean(1); on = binary_closing(np.pad(~b, 8), iterations=4)[8:-8, 8:-8]; on = binary_erosion(on, iterations=1, border_value=1); i = on[np.clip(np.round((q[:, 0]-x[0])/step).astype(int), 0, len(X)-1), np.clip(np.round((q[:, 1]-y[0])/step).astype(int), 0, len(Y)-1)]; return L.facing({k: v[i] for k, v in D.items() if v is not None}, (0, 0, 1))
def cluster(P, tol):
    """сшить точки ближе tol: в отличие от округления по сетке не оставляет почти совпадающих пар"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    w, V = geo.weld(P, 1e-9)
    for _ in range(2):
        e = cKDTree(V).query_pairs(tol, output_type='ndarray')
        if not len(e): break
        g = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),)*2), directed=False)[1]; _, f = np.unique(g, return_index=True); V = V[f]; w = g[w]
    return w, V
def depth_(X, Q):
    """расстояние по поверхности от внешней кромки полосы шва (X: сетка сечений) до точек Q"""
    n, k = X.shape[:2]; sg = np.linalg.norm(np.diff(X, axis=1), axis=2); al = np.concatenate([np.cumsum(sg[:, ::-1], 1)[:, ::-1], np.zeros((n, 1))], 1).ravel(); V = X.reshape(-1, 3); i = (np.arange(n-1)[:, None]*k+np.arange(k-1)[None]).ravel(); F = np.concatenate([np.stack([i, i+k, i+k+1], 1), np.stack([i, i+k+1, i+1], 1)]); b = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True)
    U, inv = np.unique(np.round(Q.reshape(-1, 3), 7), axis=0, return_inverse=True); f = np.zeros(len(U), int); p = np.zeros((len(U), 3))
    for a, x in enumerate(U): h, _, t, _ = b.find_nearest(Vector(x)); f[a] = t; p[a] = h
    A, B, C = (V[F[f, c]] for c in range(3)); e1, e2, w = B-A, C-A, p-A; d11, d12, d22 = (e1*e1).sum(1), (e1*e2).sum(1), (e2*e2).sum(1); r1, r2 = (w*e1).sum(1), (w*e2).sum(1); D = d11*d22-d12*d12; D = np.where(np.abs(D) < 1e-20, 1, D); b1, b2 = (d22*r1-d12*r2)/D, (d11*r2-d12*r1)/D; r = al[F[f, 0]]*(1-b1-b2)+al[F[f, 1]]*b1+al[F[f, 2]]*b2; o = np.linalg.norm(U-p, axis=1); r = np.where((r < 2e-4) & (o > 1e-4), -o, r); return r[inv.ravel()].reshape(Q.shape[:-1])   # за кромкой рисунок продолжается
class Cloth:
    def __init__(s, *D, fine=.010):
        P = np.concatenate([d['P'] for d in D]); N = np.concatenate([d['N'] for d in D]); s.P, s.N = P, N; s.isl = np.concatenate([np.full(len(d['P']), i) for i, d in enumerate(D)]); s.refine(fine); s.T = np.zeros(len(s.P), int); s.S = []; s.R = []
    def refine(s, e):
        """делить рёбра длиннее e пополам (вершины на прямых рёбрах: щелей нет)"""
        for _ in range(6):
            l = np.linalg.norm(s.P-np.roll(s.P, -1, 1), axis=2); k = l.argmax(1); b = l.max(1) > e
            if not b.any(): break
            i = np.nonzero(b)[0]; a, c, o = k[i], (k[i]+1) % 3, (k[i]+2) % 3; r = {}
            for nm in 'PN':
                X = getattr(s, nm); A, B, C = X[i, a], X[i, c], X[i, o]; M = (A+B)/2; M = L.unit(M) if nm == 'N' else M; r[nm] = np.concatenate([X[~b], np.stack([A, M, C], 1), np.stack([M, B, C], 1)])
            s.isl = np.concatenate([s.isl[~b], s.isl[i], s.isl[i]]); s.P, s.N = r['P'], r['N']
    def tuck(s, o, u, r=3., ang=95., tail=7., near=.016, seg=6, dot=.45, clear=0):
        """конец шва у точки o: открытые торцы полос, смотрящие вдоль u, заворачиваются внутрь дугой радиуса r мм; вместо обрезанной кромки получается подвёрнутая кожа"""
        o, u = np.array(o, float), L.unit(np.array(u, float)); th = np.radians(np.linspace(0, ang, seg+1))
        if clear: q = s.P.mean(1)-o; a = q@u; lat = np.linalg.norm(q-a[:, None]*u, axis=1); z = (s.T == 0) & (np.abs(a) < 1.6*near) & (lat < clear*m); s.P, s.N, s.T, s.isl = s.P[~z], s.N[~z], s.T[~z], s.isl[~z]   # остатки прежней сетки под полосой
        n0 = len(s.P)
        for g in np.unique(s.T[(np.linalg.norm(s.P-o, axis=2).min(1) < near) & (s.T != 0)]):
            k = (s.T == g) & (np.linalg.norm(s.P-o, axis=2).min(1) < 3*near)
            for p, n, cl in L.borders(dict(P=s.P[k], N=s.N[k]), 1e-5):
                if len(p) < 4: continue
                T = L.tangents(p, cl); e = L.unit(np.cross(T, n)); j = np.nonzero((np.linalg.norm(p-o, axis=1) < near) & (e@u > dot))[0]
                for c in np.split(j, np.nonzero(np.diff(j) > 1)[0]+1):
                    if len(c) < 3: continue
                    c = np.arange(max(0, c[0]-1), min(len(p), c[-1]+2)); q, m_ = p[c], n[c]; v = L.unit(gf(np.tile(u, (len(c), 1))-m_*(m_@u)[:, None], 2, axis=0, mode='nearest')); w = L.unit(gf(m_, 1.5, axis=0, mode='nearest')); R = [q+v*(r*m*np.sin(t))-w*(r*m*(1-np.cos(t))) for t in th]; M = [w*np.cos(t)+v*np.sin(t) for t in th]; R.append(R[-1]+(v*np.cos(th[-1])-w*np.sin(th[-1]))*tail*m); M.append(M[-1]); M[0] = m_; X, Y = np.stack(R, 1), np.stack(M, 1); f = lambda Z: np.stack([np.stack([Z[:-1, :-1], Z[1:, :-1], Z[1:, 1:]], 2), np.stack([Z[:-1, :-1], Z[1:, 1:], Z[:-1, 1:]], 2)], 2).reshape(-1, 3, 3); D = L.fixwind(dict(P=f(X), N=f(Y), uv=np.zeros((2*(X.shape[0]-1)*(X.shape[1]-1), 3, 2)))); i = np.nonzero(k)[0][0]; s.P = np.concatenate([s.P, D['P']]); s.N = np.concatenate([s.N, D['N']]); s.T = np.concatenate([s.T, np.full(len(D['P']), g)]); s.isl = np.concatenate([s.isl, np.full(len(D['P']), s.isl[i])])
        return len(s.P)-n0
    def skin(s, isl=None):
        q = L.Skin.__new__(L.Skin); k = np.ones(len(s.P), bool) if isl is None else np.isin(s.isl, isl); q.P, q.N = s.P[k], s.N[k]; q.t = BVHTree.FromPolygons(q.P.reshape(-1, 3).tolist(), np.arange(len(q.P)*3).reshape(-1, 3).tolist(), all_triangles=True); return q
    def center(s, sk, C, closed, step, r, fold, cap, sg=.022):
        """сдвинуть линию на середину рельефа, который BMW нарисовали вдоль шва (r: полуширина поиска, мм)"""
        q = lambda X, a: gf(X, a, axis=0, mode='wrap' if closed else 'nearest')
        for it in range(3):
            T = L.tangents(C, closed); _, N = sk.near(C); N = L.unit(q(N, 6)); S = L.unit(np.cross(N, T)); N = np.cross(T, S); e = np.linspace(-r-4, r+4, 61)*m; j = np.arange(0, len(C), max(1, int(.004/step))); sh = np.full(len(j), np.nan); wt = np.zeros(len(j))
            for a, i in enumerate(j):
                h = np.array([np.nan if (p := sk.ray(C[i]+S[i]*x+N[i]*cap, -N[i])[0]) is None else (p-C[i])@N[i] for x in e]); ok = ~np.isnan(h) & (np.abs(h) < .02)
                if ok.sum() < 45: continue
                o = ok & (np.abs(e) > (r-2.5)*m)
                if o.sum() < 6: continue
                if fold: b = np.polyfit(e[o], h[o], 1); d = np.where(ok, h-np.polyval(b, e), 0); k = np.nanargmin(d); w = np.where(np.abs(e-e[k]) < 1.2*m, np.maximum(-d, 0), 0); sh[a] = (w*e).sum()/max(w.sum(), 1e-12); wt[a] = min(w.max()/m, 3)
                else: b = np.polyfit(e[o], h[o], 2); d = np.where(ok & (np.abs(e) < r*m), np.abs(h-np.polyval(b, e)), 0); d = np.maximum(d-.08*m, 0); sh[a] = (d*e).sum()/max(d.sum(), 1e-12); wt[a] = min(d.max()/m, 1.5)
            g = ~np.isnan(sh) & (wt > .15)
            if g.sum() < 4: return C
            md = np.median(sh[g]); x = j[g]*step; W = np.exp(-.5*((np.arange(len(C))*step)[:, None]-x[None])**2/sg**2)*wt[g][None]; v = np.clip(sh[g], -7*m, 7*m); d = (W*v).sum(1)/np.maximum(W.sum(1), 1e-9); d = np.where(W.sum(1) < 1e-6, md, d); C = C+S*d[:, None]; C = L.resample(C, step, closed)
        return C
    # ---- шов
    def seam(s, name, pts, left='row', right='row', w=10., dep=1., ext=(0, 0), step=.0025, sm=5., hmax=.024, isl=0, rows=None, pitch=5.6, closed=False, thread='stitch', r=.00042, cap=.03, n=0, hs=8., wl=None, wr=None, snap=11., pad=4., over=6., wide=None, deep=None, tip=(0, 0)):
        """вшить шов по линии pts. left/right: вид края слева и справа по ходу; w: полуширина замены, мм; ext: продлить концы, мм; rows: смещения рядов строчки, мм; wide(C) -> (kl, kr): во сколько раз полоса замены шире слева и справа в точках линии; deep: на какую глубину (мм) убирать скрытые слои BMW под полосой"""
        w = w*m; wl = w if wl is None else wl*m; wr = w if wr is None else wr*m; sk = s.skin(isl); pts = np.array(pts, float); C = L.resample(L.spline(pts, n or max(60, 12*len(pts)), closed), step, closed)
        q = lambda X, sg: gf(X, sg, axis=0, mode='wrap' if closed else 'nearest')
        if sm and not closed: C = np.vstack([C[:1], q(np.vstack([2*C[0]-C[1:int(3*sm)+1][::-1], C, 2*C[-1]-C[-int(3*sm)-1:-1][::-1]]), sm)[int(3*sm):-int(3*sm) or None][1:-1], C[-1:]])
        elif sm: C = q(C, sm)
        if not closed:
            for k, e in enumerate(ext):
                if e > 0: t = L.unit(C[0]-C[3]) if k == 0 else L.unit(C[-1]-C[-4]); a = np.arange(step, e*m+1e-9, step)[:, None]; X = (C[0] if k == 0 else C[-1])+a*t; C = np.vstack([X[::-1], C]) if k == 0 else np.vstack([C, X])
                if e < 0: j = int(-e*m/step); C = C[j:] if k == 0 else C[:len(C)-j]
        if snap: C = s.center(sk, C, closed, step, snap, fold=left == 'fold' and right == 'fold', cap=cap)
        T = L.tangents(C, closed); n_ = len(C); _, N = sk.near(C); N = L.unit(q(N, 3))
        kw = lambda: tuple(np.asarray(k_, float) for k_ in wide(C)) if wide else (np.ones(len(C)), np.ones(len(C)))
        KL, KR = kw()
        for it in range(3):
            S = L.unit(np.cross(N, T)); A = np.full((n_, 2, 3), np.nan); M = np.full((n_, 2, 3), np.nan)
            for i in range(n_):
                for j, e in enumerate((-wr*KR[i], wl*KL[i])):
                    o = C[i]+S[i]*e+N[i]*cap; h, nn = sk.ray(o, -N[i])
                    if h is not None and nn@N[i] > .05 and abs((h-C[i])@N[i]) < hmax: A[i, j] = h; M[i, j] = nn
            ok = ~np.isnan(A[:, :, 0]).any(1)
            if ok.sum() < 5: raise ValueError(f'шов {name}: линия не лежит на поверхности ({ok.sum()} из {n_})')
            # пропуски внутри закрыть, пропуски на концах отрезать
            i0, i1 = np.nonzero(ok)[0][[0, -1]]; x = np.arange(n_); j0, j1 = max(0, i0-int(over*m/step)), min(n_-1, i1+int(over*m/step))
            for X in (A, M):
                for j in (0, 1):
                    for c in range(3): X[:, j, c] = np.interp(x, x[ok], X[ok, j, c])
            if it < 2: N = L.unit(q(L.unit(L.unit(M[:, 0])+L.unit(M[:, 1])), sm+1)); N = L.unit(N-T*(N*T).sum(1)[:, None])
        cut0, cut1 = (pad*m if i0 > 0 else 0, pad*m if i1 < n_-1 else 0) if not closed else (0, 0)
        if not closed: k = slice(j0, j1+1); C, T, N, S, A, M = C[k], T[k], N[k], S[k], A[k], M[k]; n_ = len(C); KL, KR = KL[k], KR[k]
        # гладкие кромки: высота и наклон кромки фильтруются вдоль шва
        h = q(((A-C[:, None])*N[:, None]).sum(2), hs*.4/(step/m)/1.); M = L.unit(q(M, hs*.5/(step/m))); E = np.array([-wr, wl]); EE = np.stack([-wr*KR, wl*KL], 1); A = C[:, None]+S[:, None]*EE[..., None]+N[:, None]*h[..., None]; big = max((wl*KL).max(), (wr*KR).max())
        T2 = L.unit(np.gradient(A, axis=0)) if not closed else L.unit(np.roll(A, -1, 0)-np.roll(A, 1, 0)); M = L.unit(M-T2*(M*T2).sum(2)[..., None])
        # вырезать полосу
        tr, dd = cKDTree(C), None; c0 = s.P.mean(1); near = np.isin(s.isl, isl) & (tr.query(c0)[0] < big+.045); idx = np.nonzero(near)[0]; X = s.P[idx]; _, i = tr.query(X); 
        def loc(X, i):
            a = ((X-C[i])*T[i]).sum(-1); ds = L.unit(T[i]); i2 = i+np.sign(a).astype(int); i2 = i2 % n_ if closed else np.clip(i2, 0, n_-1); g = np.abs(((C[i2]-C[i])*T[i]).sum(-1)); f = np.where(g > 1e-9, np.clip(np.abs(a)/np.maximum(g, 1e-9), 0, 1), 0)[..., None]; mix = lambda Y: Y[i]*(1-f)+Y[i2]*f; c = mix(C); S_, N_ = L.unit(mix(S)), L.unit(mix(N)); v = X-c; out = np.where(i2 == i, np.maximum(np.abs(a)-np.where(i == 0, cut0, cut1), 0), 0) if not closed else np.zeros(a.shape); return (v*S_).sum(-1), (v*N_).sum(-1), out, i+f[..., 0]*np.sign(i2-i) if not closed else i+f[..., 0]*np.sign(a)
        lat, hh, out, pos = loc(X, i); lim = big*3.2; good = (np.abs(lat) < lim).all(1) & (hh < hmax*1.3).all(1) & (hh > -(hmax if deep is None else deep*m)*1.3).all(1) & (out < .030).all(1); idx = idx[good]; lat = lat/np.where(lat > 0, np.interp(pos, np.arange(n_), KL), np.interp(pos, np.arange(n_), KR)); lat, hh, out = lat[good], hh[good], out[good]
        W = dict(P=s.P[idx], N=s.N[idx], lat=lat[..., None], out=out[..., None], h=hh[..., None]); tg = np.stack([s.T[idx], s.isl[idx]], 1); keep = np.ones(len(s.P), bool); keep[idx] = False
        for key, val in (('lat', wl), ('lat', -wr), ('lat', 0.), ('out', 1e-6)): W, tg = split(W, tg, key, val)
        cl, co, ch = W['lat'][..., 0].mean(1), W['out'][..., 0].mean(1), W['h'][..., 0].mean(1); rem = (cl < wl) & (cl > -wr) & (co < 1e-6) & (ch < hmax) & (ch > -(hmax if deep is None else deep*m)); P, N_ = W['P'][~rem], W['N'][~rem]; la, ou = W['lat'][~rem][..., 0], W['out'][~rem][..., 0]; tg = tg[~rem]
        # кромка разреза садится на гладкую линию
        for j, e in enumerate(E):
            b = (np.abs(la-e) < 2e-6) & (ou < 2e-6)
            if b.any(): x = P[b]; _, i = cKDTree(A[:, j]).query(x); a = ((x-A[i, j])*T2[i, j]).sum(1); i2 = i+np.sign(a).astype(int); i2 = i2 % n_ if closed else np.clip(i2, 0, n_-1); g = np.linalg.norm(A[i2, j]-A[i, j], axis=1); f = np.where(g > 1e-9, np.clip(np.abs(a)/np.maximum(g, 1e-9), 0, 1), 0)[:, None]; P[b] = A[i, j]*(1-f)+A[i2, j]*f; N_[b] = L.unit(M[i, j]*(1-f)+M[i2, j]*f)
        s.P = np.concatenate([s.P[keep], P]); s.N = np.concatenate([s.N[keep], N_]); s.T = np.concatenate([s.T[keep], tg[:, 0]]); s.isl = np.concatenate([s.isl[keep], tg[:, 1]])
        # сечение: плавный мост между кромками + рельеф шва
        k = len(s.S); half_ = [None, None]; chord = np.linalg.norm(A[:, 1]-A[:, 0], axis=1)[:, None]; tan = L.unit(np.cross(M, T2)); d0 = np.sign((tan[:, 0]*S).sum(1).mean()); tan = tan*d0; t0, t1 = tan[:, 0]*chord, tan[:, 1]*chord
        def her(e): u = ((e-EE[:, 0])/(EE[:, 1]-EE[:, 0]))[:, None]; return (2*u**3-3*u*u+1)*A[:, 0]+(u**3-2*u*u+u)*t0+(3*u*u-2*u**3)*A[:, 1]+(u**3-u*u)*t1
        G = []
        for sd, kind, wd in ((1, left, wl), (-1, right, wr)):
            d, h_ = half(kind, wd/m, dep, wide is not None); K_ = KL if sd > 0 else KR; at = lambda q_: sd*m*(q_+(K_-1)*wd/m*np.clip((q_*m/wd-.45)/.55, 0, 1)**1.5); X = np.stack([her(at(e)) for e in d], 1); e = 2e-5; dX = np.stack([(her(np.minimum(at(q_)+e, EE[:, 1]))-her(np.maximum(at(q_)-e, EE[:, 0]))) for q_ in d], 1); nb = L.unit(np.cross(T[:, None], dX)); nb = nb*np.sign((nb*N[:, None]).sum(2))[..., None]; X = X+nb*(h_*m)[None, :, None]; G.append(X)
        for sd, X, tagj in ((1, G[0], 0), (-1, G[1], 1)):
            gu = np.gradient(X, axis=0) if not closed else np.roll(X, -1, 0)-np.roll(X, 1, 0); gv = np.empty_like(X); gv[:, 1:-1] = X[:, 2:]-X[:, :-2]; gv[:, 0] = X[:, 1]-X[:, 0]; gv[:, -1] = X[:, -1]-X[:, -2]; nn = L.unit(np.cross(gu, gv)); nn = nn*np.sign((nn*N[:, None]).sum(2, keepdims=True)); nn[:, -1] = M[:, 1 if sd > 0 else 0]
            X2 = np.concatenate([X, X[:1]]) if closed else X; N2 = np.concatenate([nn, nn[:1]]) if closed else nn; f = lambda Y: np.stack([np.stack([Y[:-1, :-1], Y[1:, :-1], Y[1:, 1:]], 2), np.stack([Y[:-1, :-1], Y[1:, 1:], Y[:-1, 1:]], 2)], 2).reshape(-1, 3, 3); D = L.fixwind(dict(P=f(X2), N=f(N2), uv=None)); st = np.repeat(np.arange(len(X2)-1), (X.shape[1]-1)*2); half_[tagj] = dict(X=X2, N=N2, d=half(left if sd > 0 else right, (wl if sd > 0 else wr)/m, dep, wide is not None)[0], side=sd)
            s.P = np.concatenate([s.P, D['P']]); s.N = np.concatenate([s.N, D['N']]); s.T = np.concatenate([s.T, np.full(len(D['P']), 2*k+1+tagj)]); s.isl = np.concatenate([s.isl, np.full(len(D['P']), isl if np.isscalar(isl) else isl[0])])
        # язычок под соседнюю кожу: сквозь волосяные щели сетки BMW видна кожа, а не пустота
        own = s.P[s.T == 0]; near = BVHTree.FromPolygons(own.reshape(-1, 3).tolist(), np.arange(len(own)*3).reshape(-1, 3).tolist(), all_triangles=True)
        for sd, j, tagj in ((1, 1, 0), (-1, 0, 1)):
            o = tan[:, j]*sd; X = np.stack([A[:, j]-M[:, j]*4e-5, A[:, j]+o*.0014-M[:, j]*.00035, A[:, j]+o*.0034-M[:, j]*.0013], 1); nn = np.repeat(M[:, j][:, None], 3, 1)
            lie = np.array([near.find_nearest(Vector(v))[3] or 0 for v in A[:, j]+o*.0030]) < .0016; X[~lie] = A[~lie, j][:, None]
            if closed: X, nn = np.concatenate([X, X[:1]]), np.concatenate([nn, nn[:1]])
            f = lambda Y: np.stack([np.stack([Y[:-1, :-1], Y[1:, :-1], Y[1:, 1:]], 2), np.stack([Y[:-1, :-1], Y[1:, 1:], Y[:-1, 1:]], 2)], 2).reshape(-1, 3, 3); D = L.fixwind(dict(P=f(X), N=f(nn), uv=None)); s.P = np.concatenate([s.P, D['P']]); s.N = np.concatenate([s.N, D['N']]); s.T = np.concatenate([s.T, np.full(len(D['P']), 2*k+1+tagj)]); s.isl = np.concatenate([s.isl, np.full(len(D['P']), isl if np.isscalar(isl) else isl[0])])
        for a_, ln in enumerate(tip if not closed else ()):   # такой же язычок на конце шва
            if not ln: continue
            i = 0 if a_ == 0 else -1; t = T[i]*(-1 if a_ == 0 else 1)
            for tagj in (0, 1):
                Y, nn = half_[tagj]['X'][i], half_[tagj]['N'][i]; X = np.stack([Y-N[i]*4e-5, Y+t*ln*m*.4-N[i]*.0005, Y+t*ln*m-N[i]*.0016], 1); nn = np.repeat(nn[:, None], 3, 1); f = lambda Y: np.stack([np.stack([Y[:-1, :-1], Y[1:, :-1], Y[1:, 1:]], 2), np.stack([Y[:-1, :-1], Y[1:, 1:], Y[:-1, 1:]], 2)], 2).reshape(-1, 3, 3); D = L.fixwind(dict(P=f(X), N=f(nn), uv=None))
                s.P = np.concatenate([s.P, D['P']]); s.N = np.concatenate([s.N, D['N']]); s.T = np.concatenate([s.T, np.full(len(D['P']), 2*k+1+tagj)]); s.isl = np.concatenate([s.isl, np.full(len(D['P']), isl if np.isscalar(isl) else isl[0])])
        rows = [g*(1 if j == 0 else -1) for j, kd in enumerate((left, right)) if kd == 'row' for g in (4.25,)] if rows is None else rows
        s.S.append(dict(name=name, C=C, N=N, S=S, T=T, A=A, M=M, half=half_, rows=rows, pitch=pitch, closed=closed, thread=thread, r=r, w=(wr, wl), dep=dep)); return s
    def mid(s, pts, y0, fold=False, rms=1.0, snap=11., step=.0025, isl=0, cap=.03):
        """линия шва, усреднённая по левой и правой стороне кресла и сглаженная"""
        fl = np.array([1, -1, 1.]); off = np.array([0, 2*y0, 0]); mir = lambda X: X*fl+off; C = L.resample(L.spline(np.array(pts, float), max(60, 12*len(pts))), step)
        if snap: sk = s.skin(isl); A = s.center(sk, C, False, step, snap, fold, cap); B = mir(s.center(sk, mir(C), False, step, snap, fold, cap)); d, i = cKDTree(B).query(A); C = np.where((d < .008)[:, None], (A+B[i])/2, A)
        return smooth(C, rms, step), mir
    def seam2(s, name, pts, y0, rms=1.0, snap=11., **k):
        """тот же шов и его отражение относительно y = y0 (левый и правый край меняются местами); линия = среднее двух сторон"""
        fold = k.get('left', 'row') == 'fold' and k.get('right', 'row') == 'fold'; C, mir = s.mid(pts, y0, fold, rms, snap, k.get('step', .0025), k.get('isl', 0), k.get('cap', .03)); s.seam(name+'+', C, snap=0, **k); k = dict(k); k['left'], k['right'] = k.get('right', 'row'), k.get('left', 'row'); k['wl'], k['wr'] = k.get('wr'), k.get('wl')
        if k.get('rows') is not None: k['rows'] = [-g for g in k['rows']]
        return s.seam(name+'-', mir(C), snap=0, **k)
    def loop2(s, name, pts, y0, rms=1.0, snap=11., **k):
        """один шов через ось кресла: половина pts (кончается на оси) и её отражение"""
        C, mir = s.mid(pts, y0, True, rms, snap, k.get('step', .0025), k.get('isl', 0), k.get('cap', .03)); C[-1, 1] = y0; return s.seam(name, np.vstack([C, mir(C)[::-1][1:]]), snap=0, **k)
    def ring2(s, name, pts, y0, rms=1.0, snap=11., **k):
        """замкнутый шов: половина pts идёт от оси до оси, вторая = отражение"""
        C, mir = s.mid(pts, y0, True, rms, snap, k.get('step', .0025), k.get('isl', 0), k.get('cap', .03)); C[[0, -1], 1] = y0; return s.seam(name, np.vstack([C, mir(C)[::-1][1:-1]]), snap=0, closed=True, **k)
    # ---- участки
    def panels(s):
        """связные участки кожи между швами"""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        i = np.nonzero(s.T == 0)[0]; w, V = cluster(s.P[i], 8e-6); bad = (w[:, 0] == w[:, 1]) | (w[:, 1] == w[:, 2]) | (w[:, 0] == w[:, 2]); k = np.sort(w, 1); _, f = np.unique(k, axis=0, return_index=True); dup = np.ones(len(w), bool); dup[f] = False; bad |= dup; s.P[i] = V[w]; keep = np.ones(len(s.P), bool); keep[i[bad]] = False; s.P, s.N, s.T, s.isl = s.P[keep], s.N[keep], s.T[keep], s.isl[keep]; i = np.nonzero(s.T == 0)[0]; w, V = geo.weld(s.P[i], 1e-9); g = connected_components(coo_matrix((np.ones(len(w)*2), (np.r_[w[:, 0], w[:, 0]], np.r_[w[:, 1], w[:, 2]])), shape=(len(V),)*2), directed=False)[1][w[:, 0]]; s.pi = i; s.pg = g; a = np.linalg.norm(np.cross(s.P[i][:, 1]-s.P[i][:, 0], s.P[i][:, 2]-s.P[i][:, 0]), axis=1)/2; s.parea = np.bincount(g, a); return s
    def info(s, mn=5.):
        for g in np.argsort(-s.parea):
            if s.parea[g]*1e4 < mn: break
            X = s.P[s.pi[s.pg == g]].reshape(-1, 3); c = X.mean(0); print('  участок', g, 'см2 %.0f' % (s.parea[g]*1e4), 'центр', c.round(3), 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % tuple(np.stack([X.min(0), X.max(0)], 1).ravel()))
    def at(s, p):
        """участок под точкой p"""
        c = s.P[s.pi].mean(1); ok = s.parea[s.pg] > 2e-4; j = np.nonzero(ok)[0]; return s.pg[j[cKDTree(c[j]).query(p)[1]]]
    def finish(s, O, obj, seeds, base='leather', along=(0, 1, 0), mn=2e-4):
        """материалы и развёртка: seeds = [(точка, материал, направление горизонтали рисунка)]; половины швов продолжают развёртку соседнего участка"""
        s.panels(); mat = {}; al = {}
        for p, k, a in seeds: g = s.at(p); mat[g] = k; al[g] = a if a is not None else along
        U = np.zeros(s.P.shape[:2]+(2,)); K = np.empty(len(s.P), object); K[:] = base
        for g in np.unique(s.pg):
            i = s.pi[s.pg == g]; D = dict(P=s.P[i], N=s.N[i], uv=np.zeros((len(i), 3, 2)))
            if s.parea[g] < mn: U[i] = geo.boxuv(D, 1.); continue
            U[i] = L.unwrap(D, al.get(g, along))['uv']; K[i] = mat.get(g, base)
            if g not in mat:   # участок огибает объём и развёртка сильно растянута: фактура кладётся по трём осям
                gu, gv = jac(D['P'], U[i]); a_ = np.linalg.norm(np.cross(D['P'][:, 1]-D['P'][:, 0], D['P'][:, 2]-D['P'][:, 0]), axis=1); e_ = (gu*gu).sum(1)+(gv*gv).sum(1); d_ = np.linalg.norm(np.cross(gu, gv), axis=1); q_ = np.sqrt(np.maximum(e_*e_/4-d_*d_, 0)); s1, s2 = np.sqrt(e_/2+q_), np.sqrt(np.maximum(e_/2-q_, 1e-9)); bad = (s1 > 1.35) | (s2 < .74)
                if (a_*bad).sum() > .12*a_.sum(): U[i] = geo.boxuv(D, 1.)
        s.U, s.K = U, K; s.halves(); s.mat = mat; s.free = np.ones(len(s.P), bool); return s
    def emit(s, O, obj):
        """отдать участки, которые не забрала простёжка"""
        for k in sorted(set(s.K)):
            j = (s.K == k) & s.free
            if j.any(): O.add(obj, k, L.soup(s.P[j], s.N[j], s.U[j]))
        return s
    def crop(s, p, at, mat='leather', up=True, row=0.):
        """перфорация участка под точкой p заканчивается ровной строкой развёртки на высоте точки at (выше неё материал mat)"""
        i = s.group(p); c = s.P[i].mean(1); t = i[cKDTree(c).query(at)[1]]; gu, gv = jac(s.P[t][None], s.U[t][None]); v0 = s.U[t][0, 1]+gv[0]@(np.array(at)-s.P[t][0]); v0 = (round(v0/row-.5)+.5)*row if row else v0
        W = dict(P=s.P[i], N=s.N[i], U=s.U[i], v=s.U[i][..., 1:]); tg = np.arange(len(i))[:, None]; W, tg = split(W, tg, 'v', v0); hi = (W['v'][..., 0].mean(1) > v0) == up; j = i[tg[:, 0]]; keep = np.ones(len(s.P), bool); keep[i] = False; q = lambda a, b: np.concatenate([a[keep], b]); K = s.K[j].copy(); K[hi] = mat; T, isl = s.T[j], s.isl[j]; s.P, s.N, s.U, s.K, s.T, s.isl, s.free = q(s.P, W['P']), q(s.N, W['N']), q(s.U, W['U']), q(s.K, K), q(s.T, T), q(s.isl, isl), np.ones(keep.sum()+len(j), bool); s.reindex(); return s
    def reindex(s):
        s.panels(); s.hp = {}
        for k, q in enumerate(s.S):
            for j, sd in ((0, 1), (1, -1)):
                i = np.nonzero(s.T == 2*k+1+j)[0]
                if len(i): A = q['A'][:, 1 if sd > 0 else 0]; big = np.nonzero(s.parea[s.pg] >= 2e-4)[0]; pc = s.P[s.pi[big]].reshape(-1, 3); d, n = cKDTree(pc).query(A); st = cKDTree(q['C']).query(s.P[i].mean(1))[1]; ok = np.nonzero(d < 3e-3)[0]; st = ok[cKDTree(ok[:, None]).query(st[:, None])[1]] if len(ok) else st; s.hp[(k, j)] = (i, s.pg[big[n[st]//3]])
    def group(s, p, *names):
        """треугольники участка под точкой p вместе с половинами швов, которые к нему примыкают"""
        g = s.at(p); r = [s.pi[s.pg == g]]
        for (k, j), (i, c) in s.hp.items():
            if not names or any(s.S[k]['name'] == n for n in names): r.append(i[c == g])
        i = np.unique(np.concatenate(r)); return i[s.free[i]]
    def field(s, O, obj, p, Q=None, mat='leather_perf', thread='stitch', amp=2.5, fade=7., edge=4.5, zg={}, names=(), **kw):
        """простёжка целого участка по его развёртке; p = точка, от которой отсчитывается рисунок"""
        i = s.group(p, *names) if names else s.pi[s.pg == s.at(p)]; X, U = s.P[i], s.U[i]; t = cKDTree(X.mean(1)).query(p)[1]; gu, gv = jac(X[t][None], U[t][None]); w = np.array(p)-X[t][0]; o = U[t][0]+[gu[0]@w, gv[0]@w]; U = U-o; u = U.reshape(-1, 2)*1e3; Q = Q or Quilt(zig((u[:, 0].min(), u[:, 0].max(), u[:, 1].min(), u[:, 1].max()), **{**dict(r=2.6, flat=7.), **zg}), amp, 4.2)
        if kw.pop('show', 0): print('  развёртка простёжки, мм', u.min(0).round(1), u.max(0).round(1), 'линий', len(Q.lines))
        bd = np.concatenate([L.resample(q['C'], .002) for q in s.S if q['name'] in names]) if names else np.concatenate([L.resample(b[0], .002) for b in L.borders(dict(P=X, N=s.N[i], uv=U), 1e-6) if len(b[0]) > 8]); T = cKDTree(bd); d = T.query(X)[0]; f = np.clip(d/(fade*m), 0, 1); f = f*f*(3-2*f); D = displace(dict(P=X, N=s.N[i]), U, Q, f); s.free[i] = False; O.add(obj, mat, D); F = Lift(D); ln = []
        for l in Q.lines:
            q = L.resample(l, .5); P, N, ok = F(q*m, 6e-4 if names else 2e-5); ok &= T.query(P)[0] > edge*m; j = np.nonzero(ok)[0]; ln += [q[g] for g in np.split(j, np.nonzero(np.diff(j) > 1)[0]+1) if len(g) > 5]
        if ln: O.add(obj, thread, sewn(D, ln, **{**(dict(far=6e-4) if names else {}), **kw}))
        return D
    def strip(s, O, obj, p, a, b, W=72., mat='leather_perf', thread='stitch', v0=0., amp=2.5, fade=5., Q=None, box=None, **kw):
        """простёжка полосы между складками a и b: ширина приводится к W мм, вторая координата = длина вдоль полосы"""
        A, B = [next(q for q in s.S if q['name'] == n) for n in (a, b)]; i = s.group(p, a, b); X = s.P[i]
        def pr(q): C, T = q['C'], q['T']; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; d, k = cKDTree(C).query(X); t = ((X-C[k])*T[k]).sum(2); return np.sqrt(np.maximum(d*d-t*t, 0)), l[k]+t
        (da, sa), (db, sb) = pr(A), pr(B); t = da/np.maximum(da+db, 1e-9); U = np.stack([(t-.5)*W*m, (sa+sb)/2-v0*m], -1); f = np.clip(np.minimum(da, db)/(fade*m), 0, 1); f = f*f*(3-2*f); v = U[..., 1]*1e3; Q = Q or Quilt(zig(box or (-W/2, W/2, v.min(), v.max()), r=2.6, flat=7.), amp, 4.2); D = displace(dict(P=X, N=s.N[i]), U, Q, f); s.free[i] = False; O.add(obj, mat, D); ln = [c for l in Q.lines for c in clip(l, 0, -W/2+1.2, W/2-1.2)]; O.add(obj, thread, sewn(D, ln, **kw)); return D
    def halves(s):
        big = np.nonzero(s.parea[s.pg] >= 2e-4)[0]; pi, pg = s.pi[big], s.pg[big]; sk = BVHTree.FromPolygons(s.P[pi].reshape(-1, 3).tolist(), np.arange(len(pi)*3).reshape(-1, 3).tolist(), all_triangles=True); s.hp = {}
        for k, q in enumerate(s.S):
            for j, sd in ((0, 1), (1, -1)):
                i = np.nonzero(s.T == 2*k+1+j)[0]
                if not len(i): continue
                A = q['A'][:, 1 if sd > 0 else 0]; dr = L.unit(q['C']-A); W = q['w'][1 if sd > 0 else 0]; u0 = np.zeros((len(A), 2)); g_ = np.zeros((len(A), 2)); GU = np.zeros((len(A), 2, 3)); cp = np.zeros(len(A), int); far = np.zeros(len(A))
                for a, x in enumerate(A):
                    h, _, t, d = sk.find_nearest(Vector(x)); t = pi[t]; gu, gv = jac(s.P[t][None], s.U[t][None]); w0 = np.array(h)-s.P[t][0]; u0[a] = s.U[t][0]+[gu[0]@w0, gv[0]@w0]; n = L.unit(s.N[t].mean(0)); e = L.unit(dr[a]-n*(dr[a]@n)); g_[a] = [gu[0]@e, gv[0]@e]; GU[a] = [gu[0], gv[0]]; cp[a] = s.pg[np.searchsorted(s.pi, t)]; far[a] = d
                # участки кромки, где соседа нет (пересечение швов), берут ближайшего соседа вдоль шва
                ok = far < 2.5e-3
                if ok.any(): near = cKDTree(np.nonzero(ok)[0][:, None]).query(np.arange(len(A))[:, None])[1]; b = np.nonzero(ok)[0][near]; cp = cp[b]; g_ = g_[b]; u0 = np.where(ok[:, None], u0, u0[b]+np.einsum('nij,nj->ni', GU[b], A-A[b]))
                for c in np.unique(cp):
                    z = cp == c
                    if z.sum() > 8: g_[z] = gf(g_[z], 3, axis=0, mode='nearest')
                X = s.P[i]; _, st = cKDTree(q['C']).query(X.mean(1)); c = cp[st]; tr = cKDTree(q['C']); _, st3 = tr.query(X); same = cp[st3] == c[:, None]; st3 = np.where(same, st3, st[:, None]); v = X-A[st3]; dl = depth_(q['half'][j]['X'], X); tx = (v*q['T'][st3]).sum(2); tu = np.stack([np.gradient(u0[:, b_]) for b_ in (0, 1)], -1)/np.maximum(np.linalg.norm(np.gradient(A, axis=0), axis=1), 1e-9)[:, None]; bad = np.linalg.norm(tu, axis=1) > 1.6; tu[bad] = 0; s.U[i] = u0[st3]+g_[st3]*dl[..., None]+tu[st3]*tx[..., None]; s.K[i] = np.array([s.K[s.pi[np.argmax(s.pg == a)]] if a >= 0 else 'leather' for a in cp], object)[st]; s.hp[(k, j)] = (i, c)
    def threads(s, O, obj, base='stitch', cut=()):
        """строчка всех швов; стежки, попавшие в полосу более позднего шва, убираются"""
        for k, q in enumerate(s.S):
            for g in q['rows']:
                hf = q['half'][0 if g > 0 else 1]; d = hf['d']; j = np.clip(np.searchsorted(d, abs(g)), 1, len(d)-1); f = (abs(g)-d[j-1])/(d[j]-d[j-1]); P = hf['X'][:, j-1]*(1-f)+hf['X'][:, j]*f; N = L.unit(hf['N'][:, j-1]*(1-f)+hf['N'][:, j]*f)
                if q['closed']: P, N = P[:-1], N[:-1]
                D = L.stitches(P, N, q['pitch']*m, q['pitch']*m*.80, q['r'], lift=.00010, closed=q['closed'], lean=7.); c = D['P'].reshape(-1, 48, 3, 3).mean((1, 2)) if len(D['P']) % 48 == 0 else None
                if c is not None:
                    bad = np.zeros(len(c), bool)
                    for r in s.S[k+1:]:
                        dd, i = cKDTree(r['C']).query(c); v = c-r['C'][i]; la = (v*r['S'][i]).sum(1); al = np.abs((v*r['T'][i]).sum(1)); hh = np.abs((v*r['N'][i]).sum(1)); bad |= (la < r['w'][1]) & (la > -r['w'][0]) & (al < .003) & (hh < .02)
                    kp = np.repeat(~bad, 48); D = {a: b[kp] for a, b in D.items()}
                O.add(obj, base if q['thread'] == 'stitch' else q['thread'], D)
def jac(P, U):
    """градиенты u и v на треугольниках (векторы в пространстве)"""
    e1, e2 = P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]; n = np.cross(e1, e2); q = np.maximum((n*n).sum(1), 1e-30)[:, None]; g1, g2 = np.cross(e2, n)/q, np.cross(n, e1)/q; d1, d2 = U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]; return g1*d1[:, :1]+g2*d2[:, :1], g1*d1[:, 1:]+g2*d2[:, 1:]
def zig(box, P=36., H=28.5, G=5.5, flat=6., r=5., ph=9., dv=0.):
    """линии простёжки Merino (мм): зигзаги с плоскими вершинами, соседние почти касаются и образуют вытянутые соты; шаг снят с выпрямленного фото подушки"""
    u0, u1, v0, v1 = box; out = []
    for k in range(int(np.floor(v0/(H+G)))-1, int(np.ceil(v1/(H+G)))+2):
        s0 = 0 if k % 2 == 0 else P/2; a = []
        for n in range(int((u0-ph)/P)-2, int((u1-ph)/P)+3): c = ph+s0+n*P; a += [(c-flat/2, H/2), (c+flat/2, H/2), (c+P/2-flat/2, -H/2), (c+P/2+flat/2, -H/2)]
        a = np.array(a)+[0, k*(H+G)+dv]; out.append(rounded(a, r))
    return out
def rounded(p, r, n=6):
    q = [p[0]]
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
        x, y = L.unit(a-b), L.unit(c-b); t = min(r, .45*np.linalg.norm(a-b), .45*np.linalg.norm(c-b)); w = np.linspace(0, 1, n)[:, None]; A, B = b+x*t, b+y*t; q += list((1-w)**2*A+2*w*(1-w)*b+w*w*B)
    return np.array(q+[p[-1]])
def clip(l, ax, a, b, st=.4):
    """куски линии, у которых координата ax лежит между a и b"""
    q = L.resample(l, st); j = np.nonzero((q[:, ax] > a) & (q[:, ax] < b))[0]; return [q[g] for g in np.split(j, np.nonzero(np.diff(j) > 1)[0]+1) if len(g) > 3]
class Quilt:
    """простёжка: линии строчки в мм развёртки и высота подушечек между ними"""
    def __init__(s, lines, amp=2.0, lam=4.6): s.lines = lines; s.t = cKDTree(np.concatenate([L.resample(l, .35) for l in lines])); s.amp, s.lam = amp, lam
    def h(s, U): d = s.t.query(U.reshape(-1, 2), workers=-1)[0].reshape(U.shape[:-1]); return s.amp*(1-np.exp(-(d/s.lam)**1.15))-.35*np.exp(-(d/.8)**2)
def displace(D, U, Q, fade=None, fine=.0023):
    """рельеф простёжки по развёртке U (м): вершины сдвигаются по нормали, нормали поворачиваются по градиенту"""
    c = Cloth.__new__(Cloth); c.P, c.N, c.isl = D['P'], D['N'], np.zeros(len(D['P']), int); X = np.concatenate([U, (fade if fade is not None else np.ones(U.shape[:2]))[..., None]], -1)
    for _ in range(8):
        l = np.linalg.norm(c.P-np.roll(c.P, -1, 1), axis=2); k = l.argmax(1); b = l.max(1) > fine
        if not b.any(): break
        i = np.nonzero(b)[0]; a, e, o = k[i], (k[i]+1) % 3, (k[i]+2) % 3; R = []
        for Y, nm in ((c.P, 0), (c.N, 1), (X, 0)):
            A, B, C = Y[i, a], Y[i, e], Y[i, o]; M = (A+B)/2; M = L.unit(M) if nm else M; R.append(np.concatenate([Y[~b], np.stack([A, M, C], 1), np.stack([M, B, C], 1)]))
        c.P, c.N, X = R
    P, N, U, f = c.P, c.N, X[..., :2], X[..., 2]; u = U*1e3; e = .15; h = Q.h(u); hu = (Q.h(u+[e, 0])-Q.h(u-[e, 0]))/(2*e); hv = (Q.h(u+[0, e])-Q.h(u-[0, e]))/(2*e); gu, gv = jac(P, U); w, _ = geo.weld(P, 2e-6); n = w.max()+1
    def av(g): R = np.zeros((n, 3)); np.add.at(R, w.ravel(), np.repeat(g, 3, 0)); c_ = np.bincount(w.ravel(), minlength=n); return (R/c_[:, None])[w]
    ar = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1) > 1e-12; gu[~ar] = 0; gv[~ar] = 0; gu, gv = av(gu), av(gv); return dict(P=P+N*(h*f*m)[..., None], N=L.unit(N-(hu*f)[..., None]*gu-(hv*f)[..., None]*gv), uv=U)
class Pleat:
    """мягкие складки, собранные у шва: вертикальные волны с шагом p мм, сильнее у боковых краёв (half = полуширина участка, мм)"""
    lines = ()
    def __init__(s, half=70., p=12., amp=1.1, mid=.22, v=(-90, 90)): s.w, s.p, s.a, s.m, s.v = half, p, amp, mid, v
    def h(s, U):
        u, v = U[..., 0], U[..., 1]; q = np.abs(u)/s.w; e = s.m+(1-s.m)*np.clip((q-.25)/.5, 0, 1)**1.3; f = u+2.2*np.sin(v/31+.7)+1.4*np.sin(v/17+u/23); k = np.cos(2*np.pi*f/s.p); w = .72+.28*np.sin(f/s.p*1.7+1.1); t = np.clip((v-s.v[0])/(s.v[1]-s.v[0]), 0, 1); return s.a*e*w*(np.sign(k)*np.abs(k)**.8)*(.65+.35*np.cos(2*np.pi*t))
class Lift:
    """перенос точек развёртки на поверхность"""
    def __init__(s, D): s.D = D; U = np.concatenate([D['uv'], np.zeros(D['uv'].shape[:2]+(1,))], -1); s.U = D['uv']; s.t = BVHTree.FromPolygons(U.reshape(-1, 3).tolist(), np.arange(len(U)*3).reshape(-1, 3).tolist(), all_triangles=True)
    def __call__(s, U, far=2e-5):
        P, N, ok = [], [], []
        for u in U:
            h, _, i, d = s.t.find_nearest(Vector((u[0], u[1], 0))); a, b, c = s.U[i]; v0, v1, v2 = b-a, c-a, np.array(h)[:2]-a; q = v0[0]*v1[1]-v0[1]*v1[0]; v = (v2[0]*v1[1]-v2[1]*v1[0])/q if abs(q) > 1e-18 else 0; w = (v0[0]*v2[1]-v0[1]*v2[0])/q if abs(q) > 1e-18 else 0; P.append(s.D['P'][i][0]*(1-v-w)+s.D['P'][i][1]*v+s.D['P'][i][2]*w); N.append(L.unit(s.D['N'][i][0]*(1-v-w)+s.D['N'][i][1]*v+s.D['N'][i][2]*w)); ok.append(d < far)
        return np.array(P), np.array(N), np.array(ok)
def punch(D, poly, ax=(0, 1), sel=None, step=.0016):
    """вырезать из D область внутри контура poly (плоскость ax): треугольники у края дробятся и режутся по расстоянию до контура"""
    import shapely; from shapely.geometry import Polygon
    p = L.resample(np.vstack([poly, poly[:1]]), .0004); T = cKDTree(p); Q = Polygon(p); Q = Q if Q.is_valid else Q.buffer(0); shapely.prepare(Q); sd = lambda X: T.query(X)[0]*np.where(shapely.contains_xy(Q, X[:, 0], X[:, 1]), -1., 1.); ax = list(ax); P = D['P']; c = P.mean(1); r = np.linalg.norm(P-c[:, None], axis=2).max(1); near = np.abs(sd(c[:, ax])) < r+1e-4; near &= np.ones(len(P), bool) if sel is None else sel(P)
    ins = ~near & (sd(c[:, ax]) < 0) & (np.ones(len(P), bool) if sel is None else sel(P)); keep = {k: v[~near & ~ins] for k, v in D.items() if v is not None}; E = {k: v[near] for k, v in D.items() if v is not None}; F = {k: v.astype(float) if v.ndim == 3 else v[..., None].astype(float) for k, v in E.items()}
    k = max(1, int(np.ceil(np.max([np.linalg.norm(F['P'][:, i]-F['P'][:, (i+1) % 3], axis=1).max() for i in range(3)])/step))) if near.any() else 1; k = min(k, 8)
    if k > 1:
        T_ = [t for i in range(k) for j in range(k-i) for t in ([(i, j), (i+1, j), (i, j+1)], [(i+1, j), (i+1, j+1), (i, j+1)])[:2 if i+j < k-1 else 1]]; B = np.array([[(1-(a+b)/k, a/k, b/k) for a, b in t] for t in T_]); F = {n: np.einsum('tvc,fcx->ftvx', B, v).reshape(-1, 3, v.shape[-1]) for n, v in F.items()}
    F['_d'] = sd(F['P'].reshape(-1, 3)[:, ax]).reshape(-1, 3, 1); F, _ = split(F, np.zeros(len(F['P']), int), '_d', 0.); ok = F['_d'][..., 0].mean(1) > 0; F = {n: (v[ok] if D[n].ndim == 3 else v[ok][..., 0]) for n, v in F.items() if n != '_d'}
    return {n: np.concatenate([keep[n], F[n]]) for n in keep}
def apron(D, ax, at, side, dz, out=.034, zlim=(-9, 9), sel=None, sink=.004, sg=6.):
    """отрезать кромку детали плоскостью x[ax]=at (side=+1: остаётся всё, что больше at) и вытянуть срез наружу лентой шириной out со сдвигом dz по высоте: шов после этого доходит до края и за него. Лента прячется под соседней деталью. sel(P) -> какие треугольники трогать"""
    F = {k: np.asarray(D[k], float) for k in ('P', 'N')}; c = F['P'].mean(1); ok = (F['P'][..., 2].min(1) > zlim[0]) & (F['P'][..., 2].max(1) < zlim[1]); ok &= np.ones(len(c), bool) if sel is None else sel(F['P'])
    E = {k: v[ok] for k, v in F.items()}; E['_d'] = ((E['P'][..., ax]-at)*side)[..., None]; E, _ = split(E, np.zeros(len(E['P']), int), '_d', 0.); k = E['_d'][..., 0].mean(1) > 0; E = {n: v[k] for n, v in E.items()}
    q = np.abs(E['_d'][..., 0]) < 1e-9; A, B, NA, NB = [], [], [], []
    for i, j in ((0, 1), (1, 2), (2, 0)): h = q[:, i] & q[:, j]; A.append(E['P'][h, i]); B.append(E['P'][h, j]); NA.append(E['N'][h, i]); NB.append(E['N'][h, j])
    A, B, NA, NB = (np.concatenate(v) for v in (A, B, NA, NB)); Q = np.concatenate([A, B]); z = np.arange(Q[:, 2].min()-.05, Q[:, 2].max()+.05, .001); b = np.round((Q[:, 2]-z[0])/.001).astype(int); x = np.full(len(z), np.nan)
    for i in np.unique(b): x[i] = np.quantile(Q[b == i, 0], .12)   # лицевая сторона, без дна канавок
    g = ~np.isnan(x); f = gf(np.interp(z, z[g], x[g]), sg/1., mode='nearest'); o = 3-ax-2 if ax < 2 else 0
    def mv(X): v = np.zeros(3); v[ax] = -side*out; Y = X+v; Y[:, 2] += dz; Y[:, 0] += np.interp(X[:, 2]+dz, z, f)-np.interp(X[:, 2], z, f)+sink; return Y
    A2, B2 = mv(A), mv(B); t = L.unit(A2-A); fl = lambda n: L.unit(n-t*(n*t).sum(1)[:, None]); NA, NB = fl(NA), fl(NB); G = L.fixwind(dict(P=np.concatenate([np.stack([A, B, B2], 1), np.stack([A, B2, A2], 1)]), N=np.concatenate([np.stack([NA, NB, NB], 1), np.stack([NA, NB, NA], 1)])))
    return {k: np.concatenate([F[k][~ok], E[k], G[k]]) for k in ('P', 'N')}
def sewn(D, lines, pitch=3.7, ln=2.8, r=.00034, lift=.00010, far=2e-5):
    """стежки вдоль линий развёртки (мм), лежащих на поверхности D"""
    F = Lift(D); out = []
    for l in lines:
        q = L.resample(l, .9)*m; P, N, ok = F(q, far); j = np.nonzero(ok)[0]
        for g in np.split(j, np.nonzero(np.diff(j) > 1)[0]+1):
            if len(g) > 6: out.append(L.stitches(P[g], N[g], pitch*m, ln*m, r, lift=lift, lean=0.))
    return L.cat(*out) if out else None
def split(W, tg, key, val):
    """разрезать треугольники по уровню val поля key"""
    f = W[key][..., 0]-val; f = np.where(np.abs(f) < 1e-7, 0, f); hit = (f.min(1) < 0) & (f.max(1) > 0)
    if not hit.any(): return W, tg
    q = f[hit]; g = np.sign(q); g[g == 0] = 1; lone = np.where((g > 0).sum(1) == 1, (g > 0).argmax(1), (g < 0).argmax(1)); r = np.arange(len(q)); a, b, e = lone, (lone+1) % 3, (lone+2) % 3; t1 = (q[r, a]/(q[r, a]-q[r, b]))[:, None]; t2 = (q[r, a]/(q[r, a]-q[r, e]))[:, None]; R = {}
    for k, X in W.items():
        x = X[hit]; v0, v1, v2 = x[r, a], x[r, b], x[r, e]; m1 = v0+(v1-v0)*t1; m2 = v0+(v2-v0)*t2
        if k == key: m1 = np.full_like(m1, val); m2 = np.full_like(m2, val)
        if k == 'N': m1, m2 = L.unit(m1), L.unit(m2)
        R[k] = np.concatenate([X[~hit], np.stack([v0, m1, m2], 1), np.stack([m1, v1, v2], 1), np.stack([m1, v2, m2], 1)])
    tg = np.concatenate([tg[~hit], tg[hit], tg[hit], tg[hit]]); P = R['P']; ar = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1); ok = ar > 1e-13; return {k: v[ok] for k, v in R.items()}, tg[ok]
