# Геометрия без Blender-операторов: чтение деталей BMW, сглаживание по нормалям файла, сборка мешей.
import bpy, os, numpy as np
from mathutils import Matrix, Vector

def unit(a, axis=-1):
    n = np.linalg.norm(a, axis=axis, keepdims=True); return a / np.where(n < 1e-12, 1, n)

def read(o, world=True):
    """треугольники объекта: углы P(t,3,3), нормали N(t,3,3), затенение A(t,3), остров I(t)"""
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(np.float64)
    m = len(me.loop_triangles); L = np.empty(m*3, np.int32); me.loop_triangles.foreach_get('loops', L); V = np.empty(m*3, np.int32); me.loop_triangles.foreach_get('vertices', V); F = np.empty(m, np.int32); me.loop_triangles.foreach_get('polygon_index', F)
    N = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)[L].reshape(-1, 3, 3).astype(np.float64)
    ca = me.color_attributes.get('Color'); A = np.ones((m, 3))
    if ca:
        c = np.empty(len(ca.data)*4, np.float32); ca.data.foreach_get('color', c); c = c.reshape(-1, 4)[:, :3].mean(1); A = c[L if ca.domain == 'CORNER' else V].reshape(-1, 3)
    at = me.attributes.get('isl'); I = np.zeros(m, np.int32)
    if at: q = np.empty(len(at.data), np.int32); at.data.foreach_get('value', q); I = q[F]
    P = co[V].reshape(-1, 3, 3)
    if world:
        M = np.array(o.matrix_world); P = P @ M[:3, :3].T + M[:3, 3]; N = unit(N @ np.linalg.inv(M[:3, :3]))
    return dict(P=P, N=N, A=A, I=I)

def pick(D, isl): k = np.isin(D['I'], isl); return {a: b[k] for a, b in D.items()}
def join(L): return {k: np.concatenate([d[k] for d in L]) for k in L[0]}

def weld(P, tol=2e-5):
    """номера совпадающих точек"""
    q = np.round(P.reshape(-1, 3)/tol).astype(np.int64); _, f, w = np.unique(q, axis=0, return_index=True, return_inverse=True); return w.reshape(P.shape[:-1]), P.reshape(-1, 3)[f]

def patches(w, soft):
    """группы треугольников, соединённых гладкими рёбрами"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    a, b = soft; n = len(w); return connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)[1]

def orient(w, N, g, ar):
    """согласованная сторона граней: +1/-1 к направлению обхода; внутри связной части сторону решает большинство нормалей файла"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    T = len(w); a, b = w[:, [0, 1, 2]].ravel(), w[:, [1, 2, 0]].ravel(); t = np.repeat(np.arange(T), 3); key = np.minimum(a, b).astype(np.int64)*(w.max()+1)+np.maximum(a, b)
    u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True); o = np.argsort(inv.ravel(), kind='stable'); first = np.r_[0, np.cumsum(cnt)[:-1]][cnt == 2]; e1, e2 = o[first], o[first+1]; same = a[e1] == b[e2]; f, h = t[e1], t[e2]   # same: рёбра пройдены навстречу = обход согласован
    i = np.r_[f, f+T]; j = np.r_[np.where(same, h, h+T), np.where(same, h+T, h)]; n, l = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(2*T, 2*T)), directed=False)
    v = np.clip((g*N.sum(1)).sum(1), -1, 1)*ar; sc = np.bincount(l, np.r_[v, -v], n); return np.where(sc[l[:T]] >= sc[l[T:]], 1., -1.)
def slim(D, h=2.5e-4, tol=1e-5, passes=8, info=None):
    """вырожденные треугольники (средняя вершина лежит на длинной стороне) убираются, сосед через длинную сторону делится в этой вершине: после сглаживания на их месте не остаётся щели"""
    D = {k: v for k, v in D.items()}; tot = 0
    for _ in range(passes):
        P, N = D['P'], unit(D['N']); w, V = weld(P, tol); e = np.stack([P[:, (k+1) % 3]-P[:, k] for k in range(3)], 1); ln = np.linalg.norm(e, axis=2); k = ln.argmax(1); r = np.arange(len(P)); ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2])
        a, c, b = P[r, k], P[r, (k+1) % 3], P[r, (k+2) % 3]; L_ = np.maximum(ln[r, k], 1e-12); s = ((b-a)*(c-a)).sum(1)/L_**2; al = np.linalg.norm(b-a-(c-a)*s[:, None], axis=1); g = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); mn = unit(N.sum(1)); dv = np.abs((unit(g)*mn).sum(1)); tw = (al < 3e-3) & (dv < .87) & (np.einsum('ij,ikj->ik', mn, N).min(1) > .85); sl = np.nonzero(ok & ((al < h) | tw) & (s*L_ > np.maximum(5*h, 2*al)) & ((1-s)*L_ > np.maximum(5*h, 2*al)))[0]   # tw: грань вывернута относительно нормалей = диагональ проведена не там
        if not len(sl): break
        E = {}
        for t in np.nonzero(ok)[0]:
            for j in range(3): x, y = w[t, j], w[t, (j+1) % 3]; E.setdefault((x, y) if x < y else (y, x), []).append((t, j))
        dead, used, new = np.zeros(len(P), bool), set(), []; isl = set(sl.tolist())
        for t in sl[np.argsort(-L_[sl])]:
            if t in used: continue
            x, y = w[t, k[t]], w[t, (k[t]+1) % 3]; nb = [(u, j) for u, j in E[(x, y) if x < y else (y, x)] if u != t]
            if any(u in used for u, _ in nb): continue
            if len(nb) > 1: continue
            if len(nb) == 1:
                u, j = nb[0]; q = (j+1) % 3; z = (j+2) % 3; al2 = lambda x0, x1, x2: np.linalg.norm(np.cross(x1-x0, x2-x0))/max(np.linalg.norm(x1-x0), np.linalg.norm(x2-x0), np.linalg.norm(x2-x1), 1e-12)
                if min(al2(P[u, j], b[t], P[u, z]), al2(b[t], P[u, q], P[u, z])) < max(h, min(2*al[t], al[t]+1e-3)): continue
                if al[t] >= h:
                    q0, q1 = (k[t], (k[t]+1) % 3) if w[u, j] == x else ((k[t]+1) % 3, k[t]); fn = lambda x0, x1, x2, nn: abs(unit(np.cross(x1-x0, x2-x0))@unit(nn)); nb_ = N[t, (k[t]+2) % 3]
                    if N[u, j]@N[t, q0] < .93 or N[u, q]@N[t, q1] < .93 or min(fn(P[u, j], b[t], P[u, z], N[u, j]+nb_+N[u, z]), fn(b[t], P[u, q], P[u, z], nb_+N[u, q]+N[u, z])) < max(dv[t]+.03, .9): continue
                f = s[t] if w[u, j] == x else 1-s[t]; bp = P[t, (k[t]+2) % 3]; bn = N[u, j]*(1-f)+N[u, q]*f; own = N[t, (k[t]+2) % 3]; bn = unit(bn); bn = own if own@bn > .94 else bn; new.append((u, j, q, z, f, bp, bn)); used.add(u)
            dead[t] = True; used.add(t); tot += 1
        if not dead.any(): break
        add = {q_: [] for q_ in D}
        for u, j, q, z, f, bp, bn in new:
            for one in (0, 1):   # (j, b, z) и (b, q, z)
                for q_, v in D.items():
                    x = v[u].copy()
                    if v.ndim >= 2:
                        mid = bp if q_ == 'P' else bn if q_ == 'N' else v[u][j]*(1-f)+v[u][q]*f; x[q if one == 0 else j] = mid
                    add[q_].append(x)
            dead[u] = True
        D = {q_: np.concatenate([v[~dead], np.array(add[q_], v.dtype).reshape((-1,)+v.shape[1:])]) if add[q_] else v[~dead] for q_, v in D.items()}
    if info is not None: info.append(tot)
    return D
def holes(D, wide=4e-3, nmax=16, tol=1e-5, info=None):
    """узкие щели сетки (замкнутые цепочки свободных рёбер не шире wide) закрываются треугольниками; наружный край листа не трогается: у него обход обратный"""
    P, N = D['P'], unit(D['N']); w, V = weld(P, tol); q = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); ar = np.linalg.norm(q, axis=1)/2; ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2]) & (ar > 1e-14)
    s = np.ones(len(P)); s[ok] = orient(w[ok], N[ok], unit(q[ok]), ar[ok]); E = {}
    for t in np.nonzero(ok)[0]:
        c = (0, 1, 2) if s[t] > 0 else (2, 1, 0)
        for k in range(3): E.setdefault((w[t, c[k]], w[t, c[(k+1) % 3]]), []).append((t, c[k], c[(k+1) % 3]))
    fr = {}   # свободные рёбра: начало -> конец
    for (a, b), l in E.items():
        if (b, a) not in E and len(l) == 1: fr.setdefault(a, []).append(b)
    out, on, seen = [], [], set()
    for a0 in list(fr):
        for b0 in fr[a0]:
            if (a0, b0) in seen: continue
            lp = [a0]; a, b = a0, b0; good = False
            while len(lp) <= nmax:
                seen.add((a, b))
                if b == a0: good = True; break
                if b not in fr or b in lp: break
                lp.append(b); d = unit(V[b]-V[a]); nx = [x for x in fr[b] if (b, x) not in seen]
                if not nx: break
                a, b = b, max(nx, key=lambda x: unit(V[x]-V[b])@d) if len(nx) > 1 else nx[0]
            if not good or len(lp) < 3: continue
            nn = {}
            for i, v in enumerate(lp):
                e1, e2 = E[(lp[i-1], v)][0], E[(v, lp[(i+1) % len(lp)])][0]; n1, n2 = N[e1[0], e1[2]], N[e2[0], e2[1]]; nn[v] = unit(n1+n2) if n1@n2 > .2 else (n1 if ar[e1[0]] > ar[e2[0]] else n2)
            r = lp[::-1]; X = V[r]; nw = np.cross(X-X[0], np.roll(X, -1, 0)-X[0]).sum(0); dia = np.linalg.norm(X[:, None]-X[None], axis=2).max(); A2 = np.linalg.norm(nw); mn = np.mean([nn[v] for v in r], 0)
            n = len(r); C = np.full((n, n), np.inf); K = np.zeros((n, n), int); tri = lambda i, j, k: np.linalg.norm(np.cross(X[j]-X[i], X[k]-X[i]))/2   # триангуляция наименьшей площади
            for i in range(n-1): C[i, i+1] = 0
            for h in range(2, n):
                for i in range(n-h):
                    for j in range(i+1, i+h):
                        c = C[i, j]+C[j, i+h]+tri(i, j, i+h)
                        if c < C[i, i+h]: C[i, i+h] = c; K[i, i+h] = j
            if 2*C[0, n-1]/dia > wide or (nw@mn) < .15*A2: continue
            st = [(0, n-1)]
            while st:
                i, k = st.pop()
                if k-i < 2: continue
                j = K[i, k]; st += [(i, j), (j, k)]
                if tri(i, j, k) > 1e-12: out.append(X[[i, j, k]]); on.append([nn[r[z]] for z in (i, j, k)])
            if info is not None: info.append((len(r), round(dia*1e3, 1), round(2e3*C[0, n-1]/dia, 2), V[r].mean(0).round(3)))
    if not out: return D
    R = dict(P=np.concatenate([P, np.array(out)]), N=np.concatenate([D['N'], np.array(on)]))
    for k in D:
        if k not in R and D[k] is not None and len(D[k]) == len(P): R[k] = np.concatenate([D[k], np.zeros((len(out),)+D[k].shape[1:], D[k].dtype)])
    return R
REV = 4          # номер правил починки: входит в имя кеша сглаженных деталей
def twins(D, tol=2e-5):
    """сдвоенные грани (те же три вершины, часто лицом в разные стороны) дают тёмные пятна: из каждой группы остаётся одна, обход которой согласован с соседями"""
    P = D['P']; w, V = weld(P, tol); w = np.asarray(w).reshape(-1, 3); ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2]); s = np.sort(w, 1); key = (s[:, 0].astype(np.int64)*len(V)+s[:, 1])*len(V)+s[:, 2]; key = np.where(ok, key, -1-np.arange(len(w))); u, inv, c = np.unique(key, return_inverse=True, return_counts=True); inv = inv.ravel(); dup = c[inv] > 1
    if not dup.any(): return D
    E = {}; [E.__setitem__((a, b), E.get((a, b), 0)+1) for t in w[ok & ~dup] for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]; keep = np.ones(len(w), bool); gr = {}; [gr.setdefault(inv[i], []).append(i) for i in np.nonzero(dup)[0]]; g = unit(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])); vote = np.einsum('ikj,ij->i', D['N'], g)
    sc = lambda i: sum(E.get((b, a), 0)-E.get((a, b), 0) for a, b in ((w[i, 0], w[i, 1]), (w[i, 1], w[i, 2]), (w[i, 2], w[i, 0])))
    left = set(gr)
    while left:
        S = {q: max((sc(i), vote[i], -i) for i in gr[q]) for q in left}; now = [q for q in left if S[q][0] > 0] or [max(left, key=lambda q: S[q])]
        for q in now:
            b = max(gr[q], key=lambda i: (sc(i), vote[i], -i)); [keep.__setitem__(i, i == b) for i in gr[q]]; t = w[b]; left.discard(q)
            for a, d in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E[(a, d)] = E.get((a, d), 0)+1
    return {k: (v[keep] if isinstance(v, np.ndarray) and len(v) == len(keep) else v) for k, v in D.items()}
def mend(D, deg=72., fan=38., tol=2e-5, thick=2.5e-3, soft=None):
    """починка нормалей файла: в углах, где нормаль смотрит мимо грани (у BMW так бывает у стыков), она берётся у соседних граней той же гладкой поверхности"""
    P, N = D['P'], unit(D['N']); w, V = weld(P, tol); q = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); ar = np.linalg.norm(q, axis=1)/2; g = unit(q); lm = np.stack([np.linalg.norm(P[:, (k+1) % 3]-P[:, k], axis=1) for k in range(3)], 1).max(1); thin = 2*ar/np.maximum(lm, 1e-12) < thick   # узкие грани (стенки канавок, фаски) остаются как в файле: их затенение BMW сгладили намеренно
    ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2]) & (ar > 0); s = np.ones(len(P)); s[ok] = orient(w[ok], N[ok], g[ok], ar[ok]); g = g*s[:, None]; c = np.einsum('ij,ikj->ik', g, N); bad = (c < np.cos(np.radians(deg))) & (ok & ~thin)[:, None]
    o = np.argsort(w.ravel(), kind='stable'); st = np.searchsorted(w.ravel()[o], np.arange(w.max()+2)); cf = np.cos(np.radians(fan)); M = N.copy()
    if soft:   # строже: нормаль широкой грани не должна отходить больше чем на soft градусов от среднего направления широких соседей
        for t in np.nonzero(ok & ~thin)[0]:
            for k in range(3):
                f = o[st[w[t, k]]:st[w[t, k]+1]]//3; near = (g[f]@g[t] > cf) & ~thin[f]; v = (g[f][near]*ar[f][near, None]).sum(0); bad[t, k] |= N[t, k]@v < np.cos(np.radians(soft))*np.linalg.norm(v)
    if not bad.any(): return D
    for t, k in zip(*np.nonzero(bad)):
        r = o[st[w[t, k]]:st[w[t, k]+1]]; f, kk = r//3, r % 3; near = (g[f]@g[t] > cf) & ~thin[f]; good = near & ~bad[f, kk] & (N[f, kk]@g[t] > cf)
        if good.any(): M[t, k] = N[f, kk][good][np.argmax(N[f, kk][good]@g[t])]
        else: M[t, k] = (g[f][near]*ar[f][near, None]).sum(0)
    return dict(D, N=unit(M))
# отдельные вершины загиба капота, у которых нормаль в файле взята с лицевой стороны: (точка мм, нормаль в файле, нормаль по соседям)
FIX = {431: [((-513.1, -796.3, 976.9), (-.32, -.28, .91), (.26, -.44, -.86)), ((-512.2, -796.2, 977.3), (-.26, -.80, .54), (.05, -.91, -.42)), ((-595.7, -785.0, 946.1), (-.43, -.69, .58), (-.03, -.90, -.44))]}
FIX[432] = [tuple((a, -b, c) for a, b, c in q) for q in FIX[431]]
# кромка двери багажника: вершины, чья нормаль уже ушла на загиб, продолжают лицевую поверхность (hemfix.py)
FIX[563] = [((3251.8, 568.3, 1633.1), (.100, .537, .838), (.139, .557, .819)), ((3258.6, -597.7, 1609.0), (-0.06, -0.72, 0.69), (0.14, -0.684, 0.716)), ((3260.3, -602.6, 1604.0), (-0.18, -0.77, 0.61), (0.14, -0.708, 0.692)), ((3262.6, -606.7, 1599.0), (-0.05, -0.77, 0.63), (0.142, -0.729, 0.669)), ((3267.5, -614.2, 1589.3), (-0.0, -0.83, 0.55), (0.141, -0.766, 0.627)), ((3272.8, -619.9, 1580.8), (-0.04, -0.85, 0.52), (0.141, -0.791, 0.595)), ((3277.1, -623.7, 1574.9), (-0.06, -0.88, 0.47), (0.141, -0.804, 0.577)), ((3279.8, -626.1, 1570.6), (-0.12, -0.91, 0.39), (0.142, -0.813, 0.564)), ((3285.7, -629.2, 1564.8), (-0.06, -0.91, 0.41), (0.142, -0.825, 0.547)), ((3289.6, -631.3, 1560.1), (-0.07, -0.93, 0.37), (0.146, -0.828, 0.541)), ((3297.7, -634.6, 1552.9), (0.03, -0.9, 0.43), (0.153, -0.833, 0.531)), ((3252.4, 574.3, 1628.9), (-0.06, 0.57, 0.82), (0.139, 0.569, 0.81)), ((3253.9, 580.3, 1624.3), (-0.07, 0.61, 0.79), (0.135, 0.587, 0.799)), ((3253.9, 580.3, 1624.3), (0.07, 0.6, 0.8), (0.135, 0.587, 0.799)), ((3254.6, 584.1, 1621.8), (0.06, 0.62, 0.78), (0.147, 0.606, 0.782)), ((3258.1, 597.0, 1609.9), (-0.0, 0.72, 0.7), (0.14, 0.678, 0.721)), ((3262.0, 606.1, 1599.9), (0.03, 0.75, 0.66), (0.146, 0.716, 0.682)), ((3264.7, 610.9, 1594.3), (-0.16, 0.76, 0.63), (0.141, 0.75, 0.647)), ((3271.3, 618.6, 1582.9), (-0.01, 0.79, 0.61), (0.15, 0.773, 0.616)), ((3276.6, 623.1, 1575.6), (-0.11, 0.89, 0.45), (0.144, 0.801, 0.581)), ((3280.3, 625.9, 1570.8), (-0.06, 0.9, 0.44), (0.146, 0.809, 0.569)), ((3290.1, 631.3, 1560.2), (0.04, 0.89, 0.46), (0.148, 0.837, 0.526)), ((3293.8, 633.1, 1556.7), (0.07, 0.88, 0.48), (0.153, 0.846, 0.511)), ((3304.0, 637.1, 1547.2), (0.03, 0.91, 0.41), (0.135, 0.852, 0.506))]
def byhand(D, i):
    if i not in FIX: return D
    N = np.array(D['N'], float)
    for p, n, m in FIX[i]: k = (np.abs(D['P']*1e3-p).max(-1) < .12) & (N@unit(np.array(n, float)) > .98); N[k] = unit(np.array(m, float))
    return dict(D, N=N)
def tess(D, n=3, crease=10., corner=42., tol=2e-5, clampdeg=55., strips=False):
    """Гладкая сетка из редкой: кривые треугольники по нормалям файла (PN), контуры и рёбра идут по дугам.
    n частей на ребро. Возвращает V, F, нормали углов, A, I, группу."""
    P, N, A, I = D['P'], unit(D['N']), D['A'], D['I']; T = len(P); w, W = weld(P, tol)
    ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2]); P, N, A, I, w = P[ok], N[ok], A[ok], I[ok], w[ok]; T = len(P)
    # рёбра: (треугольник, угол k -> k+1)
    a, b = w[:, [0, 1, 2]].ravel(), w[:, [1, 2, 0]].ravel(); t = np.repeat(np.arange(T), 3); c = np.tile([0, 1, 2], T); lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo.astype(np.int64)*(w.max()+1) + hi
    u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True); inv = inv.ravel(); E = len(u); nl = np.where((a == lo)[:, None], N[t, c], N[t, (c+1) % 3]); nh = np.where((a == lo)[:, None], N[t, (c+1) % 3], N[t, c])
    order = np.argsort(inv, kind='stable'); first = np.r_[0, np.cumsum(cnt)[:-1]]; e1 = order[first]; e2 = order[first + np.minimum(cnt-1, 1)]
    cosl = (nl[e1]*nl[e2]).sum(1); cosh = (nh[e1]*nh[e2]).sum(1); feat = (cnt != 2) | (np.minimum(cosl, cosh) < np.cos(np.radians(crease)))
    vlo, vhi = lo[e1], hi[e1]
    # полоски скруглений (загибы кромок, рёбра штамповки): поперёк нормаль поворачивается сильно, вдоль почти нет
    soft = np.zeros(E, bool); pair = None
    if strips:
        R = np.arange(T); ek = inv.reshape(T, 3); ev = np.roll(P, -1, 1)-P; ev = ev/(np.linalg.norm(ev, axis=2, keepdims=True)+1e-20); dn = np.arccos(np.clip((N*np.roll(N, -1, 1)).sum(2), -1, 1)); al = dn.argmin(1); o1, o2 = (al+1) % 3, (al+2) % 3; m = np.minimum(dn[R, o1], dn[R, o2])
        st = (m > np.radians(8)) & (dn[R, al] < .35*m); cs = lambda k: np.abs((ev[R, al]*ev[R, k]).sum(1)); dg = np.where(cs(o1) > cs(o2), o1, o2); soft[ek[R, al][st]] = True; soft &= ~feat; q = np.nonzero(st & ~feat[ek[R, dg]])[0]; q = q[np.argsort(ek[q, dg[q]], kind='stable')]; d = ek[q, dg[q]]; j = np.nonzero(d[1:] == d[:-1])[0]; pair = q[j], q[j+1], dg
    # касательные вдоль цепочек рёбер-контуров
    fe = np.nonzero(feat | soft)[0]; adj = {}
    for e in fe: adj.setdefault(vlo[e], []).append((e, vhi[e])); adj.setdefault(vhi[e], []).append((e, vlo[e]))
    tan = {}  # (ребро, вершина) -> направление от вершины вдоль ребра
    cc = np.cos(np.radians(corner))
    for v, L in adj.items():
        dirs = [W[x]-W[v] for _, x in L]; ln = [np.linalg.norm(d) for d in dirs]; used = set()
        pairs = sorted(((-(dirs[i]@dirs[j])/(ln[i]*ln[j]+1e-20), i, j) for i in range(len(L)) for j in range(i)), reverse=True)
        for cs, i, j in pairs:
            if cs < cc or i in used or j in used: continue
            d1, d2 = -dirs[j], dirs[i]; T_ = d1/(ln[j]**2+1e-20) + d2/(ln[i]**2+1e-20); T_ = T_/(np.linalg.norm(T_)+1e-20); tan[(L[i][0], v)] = T_; tan[(L[j][0], v)] = -T_; used |= {i, j}
    Pl, Ph = W[vlo], W[vhi]; ch = Ph-Pl; L_ = np.linalg.norm(ch, axis=1)
    c1 = np.empty((E, 3)); c2 = np.empty((E, 3))   # опорные точки у lo и у hi
    pn = lambda p, q, nn: (2*p+q-((q-p)*nn).sum(1, keepdims=True)*nn)/3
    sl = np.where((cosl < .99985)[:, None] & feat[:, None], 0, 1.); c1 = pn(Pl, Ph, nl[e1]); c2 = pn(Ph, Pl, nh[e1])
    two = feat & (cnt >= 2); c1[two] = Pl[two]+ch[two]/3; c2[two] = Ph[two]-ch[two]/3
    lim = np.cos(np.radians(clampdeg))
    for e in fe:
        for v, s in ((vlo[e], 1), (vhi[e], -1)):
            T_ = tan.get((e, v))
            if T_ is None: continue
            if cnt[e] == 1 or soft[e]: nn = nl[e1[e]] if s == 1 else nh[e1[e]]; T_ = T_-(T_@nn)*nn; T_ /= np.linalg.norm(T_)+1e-20
            ca = np.clip(T_@(ch[e]*s)/(L_[e]+1e-20), -1, 1)
            if ca < lim: continue
            h = L_[e]/(3*np.cos(np.arccos(ca)/2)**2)
            if s == 1: c1[e] = Pl[e]+T_*h
            else: c2[e] = Ph[e]+T_*h
    # защита: опорная точка не должна уводить ребро слишком круто
    for cx, p, d in ((c1, Pl, ch), (c2, Ph, -ch)):
        v = cx-p; cs = (v*d).sum(1)/(np.linalg.norm(v, axis=1)*L_+1e-20); bad = cs < lim; cx[bad] = p[bad]+d[bad]/3
    # защита от испорченных нормалей файла: у настоящей дуги стрелка по обоим концам ребра близка, у узких полос и длинных граней она мала
    Lm = np.linalg.norm(np.roll(P, -1, 1)-P, axis=2).max(1); hm = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1)/(Lm+1e-20); thin = np.zeros(E, bool); np.logical_or.at(thin, inv, np.repeat((hm < .004) & (Lm > .04), 3))
    d1, d2 = c1-Pl-ch/3, c2-Ph+ch/3; u_ = ch/(L_[:, None]+1e-20); m1, m2 = (np.linalg.norm(q-(q*u_).sum(1, keepdims=True)*u_, axis=1)*.75 for q in (d1, d2)); mn = np.minimum(m1, m2); same = (d1*d2).sum(1) > 0
    cap = np.where(same & (np.maximum(m1, m2) <= 2.2*mn), np.minimum(.16*L_, .003), np.where(same, 2.2*mn, 0)+.00025+.002*L_); cap = np.where(thin, np.minimum(cap, np.minimum(.0003+.006*L_, .0015)), np.minimum(cap, .003))
    c1 = Pl+ch/3+d1*np.minimum(1, cap/(m1+1e-20))[:, None]; c2 = Ph-ch/3+d2*np.minimum(1, cap/(m2+1e-20))[:, None]
    # опорные точки треугольников
    fl = (a == lo)[:, None]; near = np.where(fl, c1[inv], c2[inv]).reshape(T, 3, 3); far = np.where(fl, c2[inv], c1[inv]).reshape(T, 3, 3)  # near[k] у вершины k на ребре k->k+1; far[k] у вершины k+1
    S = P.sum(1)/3; Em = (near.sum(1)+far.sum(1))/6; mid = Em+(Em-S)/2
    ij = [(i, j) for i in range(n+1) for j in range(n+1-i)]; idx = {q: k for k, q in enumerate(ij)}; B = np.array([(1-(i+j)/n, i/n, j/n) for i, j in ij]); r, s, q = B.T   # r у вершины 0, s у 1, q у 2
    X = (r**3)[None, :, None]*P[:, 0, None] + (s**3)[None, :, None]*P[:, 1, None] + (q**3)[None, :, None]*P[:, 2, None]
    for k, (x, y) in enumerate(((r, s), (s, q), (q, r))): X = X + (3*x*x*y)[None, :, None]*near[:, k, None] + (3*x*y*y)[None, :, None]*far[:, k, None]
    X = X + (6*r*s*q)[None, :, None]*mid[:, None]
    # нормали: квадратичные
    Y = (r*r)[None, :, None]*N[:, 0, None] + (s*s)[None, :, None]*N[:, 1, None] + (q*q)[None, :, None]*N[:, 2, None]
    for k, (x, y, i0, i1) in enumerate(((r, s, 0, 1), (s, q, 1, 2), (q, r, 2, 0))):
        d = P[:, i1]-P[:, i0]; ss = N[:, i0]+N[:, i1]; v = 2*(d*ss).sum(1, keepdims=True)/((d*d).sum(1, keepdims=True)+1e-20); h = unit(ss-v*d); bad = (h*ss).sum(1) < .3; h[bad] = unit(ss[bad]); Y = Y + (2*x*y)[None, :, None]*h[:, None]
    Y = unit(Y); a_ = A@B.T
    if pair is not None and len(pair[0]): coons(X, Y, P, N, w, pair, ij, idx, n)
    f = [];
    for i in range(n):
        for j in range(n-i):
            f.append((idx[(i, j)], idx[(i+1, j)], idx[(i, j+1)]))
            if i+j < n-1: f.append((idx[(i+1, j)], idx[(i+1, j+1)], idx[(i, j+1)]))
    f = np.array(f); K = len(ij); F = (np.arange(T)[:, None, None]*K+f[None]).reshape(-1, 3); X = X.reshape(-1, 3); Y = Y.reshape(-1, 3); a_ = a_.reshape(-1)
    fid = np.repeat(np.arange(T), n*n); so = ~feat; g = patches(w, (t[e1[so]], t[e2[so]]))
    return dict(P=X[F], N=Y[F], A=a_[F], I=I[fid], G=g[fid], T=fid)

def coons(X, Y, P, N, w, pair, ij, idx, n):
    """два треугольника полоски = один четырёхугольник A B C D (диагональ AC): внутренность натягивается на его четыре кривые стороны, поэтому блик вдоль скругления не идёт волной"""
    t1, t2, dg = pair; Q = np.arange(len(t1)); k1, k2 = dg[t1], dg[t2]; a1, c1, b1 = k1, (k1+1) % 3, (k1+2) % 3; sw = w[t2, k2] == w[t1, c1]; a2, c2, d2 = np.where(sw, (k2+1) % 3, k2), np.where(sw, k2, (k2+1) % 3), (k2+2) % 3
    W = np.array([(n-i-j, i, j) for i, j in ij]); m = np.arange(n+1); E = np.zeros((3, 3, n+1), int)
    for x in range(3):
        for y in range(3):
            if x != y:
                for q in m: v = [0, 0, 0]; v[x] = n-q; v[y] = q; E[x, y, q] = idx[(v[1], v[2])]
    for Z, V in ((X, P), (Y, N)):
        side = lambda t, x, y: Z[t[:, None], E[x, y]]; AB, BC, AD, DC = side(t1, a1, b1), side(t1, b1, c1), side(t2, a2, d2), side(t2, d2, c2); u = (m/n)[None, :, None, None]; v = (m/n)[None, None, :, None]; A, B, C, D = (V[t, k][:, None, None] for t, k in ((t1, a1), (t1, b1), (t1, c1), (t2, d2)))
        S = (1-v)*AB[:, :, None]+v*DC[:, :, None]+(1-u)*AD[:, None]+u*BC[:, None]-((1-u)*(1-v)*A+u*(1-v)*B+u*v*C+(1-u)*v*D)
        for t, c, o, f in ((t1, c1, b1, 1), (t2, c2, d2, 0)):
            wc, wo = W[:, c].T, W[:, o].T; i, j = (wc+wo, wc) if f else (wc, wc+wo); Z[t] = S[Q[:, None], i, j]
    Y[:] = unit(Y)
def build(name, D, mat=None, uv=None, coll=None, weldtol=1e-6, uv2=None):
    """меш Blender из углов: точки сшиты, нормали и развёртка хранятся по углам"""
    P = D['P']; w, V = weld(P, weldtol); ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2]); w = w[ok]; T = len(w)
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(T*3); me.loops.foreach_set('vertex_index', w.astype(np.int32).ravel()); me.polygons.add(T); me.polygons.foreach_set('loop_start', np.arange(T, dtype=np.int32)*3); me.polygons.foreach_set('loop_total', np.full(T, 3, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(T, bool)); me.update(calc_edges=True)
    if uv is not None: l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv)[ok].astype(np.float32).ravel())
    if uv2 is not None: l = me.uv_layers.new(name='UV2'); l.data.foreach_set('uv', np.asarray(uv2)[ok].astype(np.float32).ravel())
    if D.get('A') is not None: c = me.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); q = np.ones((T*3, 4), np.float32); q[:, :3] = D['A'][ok].reshape(-1, 1); c.data.foreach_set('color', q.ravel())
    if D.get('N') is not None: me.normals_split_custom_set(D['N'][ok].reshape(-1, 3).astype(np.float32))
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o)
    if mat: me.materials.append(mat)
    return o

def boxuv(D, scale=1., group='G'):
    """развёртка в метрах по главной оси каждой гладкой группы: рисунок одинакового масштаба везде"""
    P, N = D['P'], D['N']; fn = unit(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])); ax = np.abs(fn).argmax(1); uv = np.empty((len(P), 3, 2))
    for k, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))): m = ax == k; uv[m] = P[m][:, :, [i, j]]
    return uv*scale


def fair(D, lines, r=.012, fall=.004, tol=2e-5, far=None):
    """разгладить чужой рельеф вокруг линий: в полосе шириной r по обе стороны поверхность натягивается заново (бигармоническая, края полосы и их наклон сохраняются). lines: список ломаных (n, 3); r: число или список чисел"""
    import scipy.sparse as sp
    from scipy.sparse.linalg import spsolve
    from scipy.spatial import cKDTree
    P = np.asarray(D['P'], float); w, V = weld(P, tol); n = len(V); dist = np.full(n, 9.)
    for i, l in enumerate(lines):
        l = np.asarray(l, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]); t = np.linspace(0, s[-1], max(2, int(s[-1]/.0008))); q = np.stack([np.interp(t, s, l[:, k]) for k in range(3)], 1); dist = np.minimum(dist, cKDTree(q).query(V)[0]/(r[i] if np.ndim(r) else r))
    e = np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]); key = np.sort(e, 1); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); rim = np.zeros(n, bool); rim[key[cnt[inv.ravel()] == 1].ravel()] = True
    free = (dist < 1) & ~rim
    if not free.any(): return D
    # котангенсные веса, отрицательные обрезаны
    a, b, c = V[w[:, 0]], V[w[:, 1]], V[w[:, 2]]; ar2 = np.linalg.norm(np.cross(b-a, c-a), axis=1); g = ar2 > 1e-14; cot = lambda o, p, q: np.clip(((p-o)*(q-o)).sum(1)/np.maximum(ar2, 1e-14), .02, 6.)*g
    I = np.concatenate([w[:, 1], w[:, 2], w[:, 0]]); J = np.concatenate([w[:, 2], w[:, 0], w[:, 1]]); C = np.concatenate([cot(a, b, c), cot(b, c, a), cot(c, a, b)])/2
    M = sp.coo_matrix((np.concatenate([C, C]), (np.concatenate([I, J]), np.concatenate([J, I]))), (n, n)).tocsr(); A = np.bincount(w.ravel(), np.repeat(ar2/6, 3), n)+1e-12; K = sp.diags(np.asarray(M.sum(1)).ravel())-M
    B = (K@sp.diags(1/A)@K).tocsr(); f = np.nonzero(free)[0]; h = np.nonzero(~free)[0]; X = V.copy(); X[f] = spsolve(B[f][:, f].tocsc(), -(B[f][:, h]@V[h]))
    F = X[w]; fn = np.cross(F[:, 1]-F[:, 0], F[:, 2]-F[:, 0]); vn = np.stack([np.bincount(w.ravel(), np.repeat(fn[:, k], 3), n) for k in range(3)], 1); vn = unit(vn); N = np.asarray(D['N'], float).copy(); sg = np.sign((vn[w]*N).sum(2)); sg = np.where(np.abs(sg.sum(1)) > 0, np.sign(sg.sum(1)), 1)[:, None, None]
    k = np.clip((1.25-dist[w])/.25, 0, 1)[..., None]*(~rim[w])[..., None]; N = unit(N*(1-k)+vn[w]*sg*k); return dict(D, P=F, N=N)
def uncross(P, N, far=.0015, C=(1.4, 0, .75), E=(2.5, 1., .9)):
    """маска: False у треугольников внутреннего слоя загиба, которые после сглаживания вылезли сквозь наружный (слои смотрят друг на друга ближе far). Снаружи кузова наружу = от середины машины C с полуосями E"""
    from mathutils.bvhtree import BVHTree as T; from mathutils import Vector as V
    P, keep = np.asarray(P, float), np.ones(len(P), bool)
    if not len(P): return keep
    w, W = weld(P, 2e-6); b = T.FromPolygons(W.tolist(), w.tolist(), epsilon=0.); A = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1); n = unit(np.asarray(N, float).mean(1)); m = P.mean(1)
    for i in np.nonzero((((m-np.array(C))/np.array(E)**2*n).sum(1) < 0) & (A > 2e-9))[0]:
        d = V(n[i])
        for q in (m[i], *(m[i]+(P[i]-m[i])*.9)):
            p, g, j, _ = b.ray_cast(V(q)+d*1e-5, d, far)
            if p is not None and j != i and g.dot(d) < -.5 and n[j]@n[i] < -.5: keep[i] = False; break
    return keep
def glue(P, N, e=4e-6, c=2e-3):
    """Общие вершины: w одинаков у углов в одной точке, v ещё и с одной нормалью. Две сетки округления со сдвигом на полклетки: пара у границы клетки не расходится."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    def two(key):
        n = len(key(0.)); r = []; k = n
        for o in (0., .5): _, i = np.unique(key(o), return_inverse=True); r.append(i+k); k += i.max()+1
        g = np.arange(n); return np.unique(cc(coo_matrix((np.ones(2*n, bool), (np.r_[g, g], np.r_[r[0], r[1]])), (k, k)), directed=False)[1][:n], return_index=True, return_inverse=True)
    pack = lambda q, b: (q[:, 0] << 2*b)+(q[:, 1] << b)+q[:, 2]; _, _, w = two(lambda o: pack(np.floor((P+[2., 3., 1.])/e+o).astype(np.int64), 21)); _, f, v = two(lambda o: (w.astype(np.int64) << 33)+pack(np.floor((N+1.01)/c+o).astype(np.int64), 11)); return w, v, f
def fine(T, tol=.015, lmin=.009, passes=2, info=None):
    """Плавные отражения вблизи: внутри треугольника нормаль меняется линейно, и край отражения выходит ломаной.
    Ребро делится пополам, если нормаль в его середине по кубической кривой отличается от линейной больше чем на tol градусов (короче lmin не трогается).
    T: список массивов (n, 3, k): точки, нормали, остальное (uv, затенение) интерполируется линейно. Соседние треугольники получают одинаковые точки, щелей нет."""
    T = [np.asarray(a, np.float64) for a in T]; T[1] = unit(T[1])
    for step in range(passes):
        P, N = T[:2]; n = len(P); w, v, f = glue(P.reshape(-1, 3), N.reshape(-1, 3))
        nx = np.arange(3*n).reshape(n, 3)[:, [1, 2, 0]].ravel(); e = P.reshape(-1, 3)[nx]-P.reshape(-1, 3); dn = N.reshape(-1, 3)[nx]-N.reshape(-1, 3); L2 = (e*e).sum(1); k = len(f)
        if not (np.sqrt(L2) > lmin).any(): break
        M = np.empty((k, 3, 3)); B = np.empty((k, 3, 3))
        for i in range(3):
            for j in range(3):
                ee, de = e[:, i]*e[:, j], dn[:, i]*e[:, j]; B[:, i, j] = np.bincount(v, de, k)+np.bincount(v[nx], de, k)
                if j >= i: M[:, i, j] = M[:, j, i] = np.bincount(v, ee, k)+np.bincount(v[nx], ee, k)
        tr = np.trace(M, axis1=1, axis2=2)+1e-18; n0 = N.reshape(-1, 3)[f]; M += (n0[:, :, None]*n0[:, None])*tr[:, None, None]+np.eye(3)*(1e-3*tr)[:, None, None]; G = np.linalg.solve(M, B.transpose(0, 2, 1)).transpose(0, 2, 1)      # производная нормали в вершине по всем соседям
        lim = .6*np.linalg.norm(dn, axis=1)+.0015; cl = lambda d: d*np.minimum(1, lim/(np.linalg.norm(d, axis=1)+1e-12))[:, None]; d = (cl(np.einsum('nij,nj->ni', G[v], e)-dn)-cl(np.einsum('nij,nj->ni', G[v[nx]], e)-dn))/8
        bad = (np.linalg.norm(d, axis=1) > np.radians(tol)) & (L2 > lmin*lmin); a, b = w, w[nx]; key = (np.minimum(a, b).astype(np.int64) << 32)+np.maximum(a, b); _, u = np.unique(key, return_inverse=True); bad = (np.bincount(u, bad) > 0)[u]
        if info is not None: info.append((n, int(bad.sum())))
        if not bad.any(): break
        n1, n2 = N.reshape(-1, 3), N.reshape(-1, 3)[nx]; pm = P.reshape(-1, 3)+e/2+((e*n2).sum(1)[:, None]*n2-(e*n1).sum(1)[:, None]*n1)/8; c = np.bincount(u); pm = np.stack([np.bincount(u, pm[:, i])/c for i in range(3)], 1)[u]          # общая середина ребра для обеих сторон
        mid = [pm.reshape(n, 3, 3), unit((n1+n2)/2+d).reshape(n, 3, 3)]+[(a_+a_[:, [1, 2, 0]])/2 for a_ in T[2:]]; E = bad.reshape(n, 3); ns = E.sum(1); out = [[a_[ns == 0]] for a_ in T]
        for c_ in (1, 2, 3):
            q = np.nonzero(ns == c_)[0]
            if not len(q): continue
            sh = np.argmax(E[q], 1) if c_ == 1 else (np.argmin(E[q], 1)+1) % 3 if c_ == 2 else np.zeros(len(q), int); ix = (np.arange(3)+sh[:, None]) % 3; r = np.arange(len(q))[:, None]
            for o, a_, m_ in zip(out, T, mid):
                A, B_, D_ = np.moveaxis(a_[q][r, ix], 1, 0); ab, bd, da = np.moveaxis(m_[q][r, ix], 1, 0); o += [np.stack(t, 1) for t in {1: [(A, ab, D_), (ab, B_, D_)], 2: [(ab, B_, bd), (A, ab, bd), (A, bd, D_)], 3: [(A, ab, da), (ab, B_, bd), (da, bd, D_), (ab, bd, da)]}[c_]]
        T = [np.concatenate(o) for o in out]
    return T

FINE = {'paint', 'gloss', 'glass', 'glass_rear', 'glass_roof', 'lens', 'lens_red', 'alu', 'piano'}   # материалы, у которых видна ломаная кромка отражения (FINE=1: дробить при сборке)
def fair3(D, k, crease=9., K=((12, .2, .5, 0), (12, .2, .6, 8.), (12, .3, .8, 4.), (8, .5, 1.2, 0), (12, 1., 2.5, 5.)), sh=4e-5, sn=1.2e-3, bend=22., turn=3., big=5e-3, cmax=44, eps=.25, pwr=1.5, info=None, loo=False, calm=.25):
    """Нормали лака по точным данным BMW: в каждой точке мелкой сетки строится кубическая поверхность (взвешенный МНК) по высотам и нормалям ближайших вершин исходной сетки.
    Исходные вершины лежат на гладкой поверхности с точностью 0,01 мм и 0,05 градуса, поэтому отражения выходят плавными, а рёбра и тугие скругления не размываются (там остаётся PN).
    k: дробление; K: ступени (сколько соседей держит радиус, при каком остатке нормалей в градусах доверие полное и нулевое, предел угла к нормали точки или 0): где широкая опора захватывает рельеф, берутся соседи с близкой нормалью, потом узкая; calm: сглаживание перехода между расчётом и PN там, где доверие меняется от точки к точке; sh, sn: ожидаемая погрешность высоты (м) и нормали (рад)."""
    import scipy.sparse as S; from scipy.sparse.csgraph import connected_components as cc
    P, N = D['P'].astype(float), unit(D['N'].astype(float)); T = len(P); kk = k*k; nb = T//kk; w, W = weld(P, 2e-6); a, b = w.ravel(), w[:, [1, 2, 0]].ravel(); ca = np.arange(3*T); cb = (np.arange(T)[:, None]*3+[1, 2, 0]).ravel(); fl = a > b; ca, cb = np.where(fl, cb, ca), np.where(fl, ca, cb); key = np.minimum(a, b).astype(np.int64)*(w.max()+1)+np.maximum(a, b)
    o = np.argsort(key, kind='stable'); s = key[o]; q = np.nonzero(s[1:] == s[:-1])[0]; e1, e2 = o[q], o[q+1]; Nf = N.reshape(-1, 3); cs = np.cos(np.radians(crease)); ok = ((Nf[ca[e1]]*Nf[ca[e2]]).sum(1) > cs) & ((Nf[cb[e1]]*Nf[cb[e2]]).sum(1) > cs); e1, e2 = e1[ok], e2[ok]
    n, v = cc(S.coo_matrix((np.ones(2*len(e1)), (np.r_[ca[e1], cb[e1]], np.r_[ca[e2], cb[e2]])), (3*T, 3*T)), directed=False); F = v.reshape(T, 3); E = np.stack([P[:, (i+2) % 3]-P[:, (i+1) % 3] for i in range(3)], 1)
    # барицентрические координаты точек внутри исходного треугольника: одинаковы для всех
    fl_ = tess(dict(P=np.array([[[0, 0, 0], [1., 0, 0], [0, 1., 0]]]), N=np.tile([0, 0, 1.], (1, 3, 1)), A=np.ones((1, 3)), G=np.zeros(1, int), I=np.zeros(1, int)), k)['P'][..., :2]; ba = np.concatenate([1-fl_.sum(2, keepdims=True), fl_], 2); at = [np.unravel_index(np.argmax(ba[..., i]), (kk, 3)) for i in range(3)]
    CF = np.stack([F.reshape(nb, kk, 3)[:, i, j] for i, j in at], 1); CP = np.stack([P.reshape(nb, kk, 3, 3)[:, i, j] for i, j in at], 1); CN = np.stack([N.reshape(nb, kk, 3, 3)[:, i, j] for i, j in at], 1); u, f, ci = np.unique(CF.ravel(), return_index=True, return_inverse=True); ci = ci.reshape(nb, 3); m = len(u); X = CP.reshape(-1, 3)[f]; Y = CN.reshape(-1, 3)[f]
    ce = np.stack([CP[:, (i+2) % 3]-CP[:, (i+1) % 3] for i in range(3)], 1); cl = np.linalg.norm(ce, axis=2); nf = unit(np.cross(ce[:, 0], ce[:, 1])); gr = np.einsum('nij,nik->njk', CN, np.cross(nf[:, None], ce))/(np.linalg.norm(np.cross(ce[:, 0], ce[:, 1]), axis=1)+1e-14)[:, None, None]; trn = np.stack([(CN[:, i]*CN[:, (i+1) % 3]).sum(1) for i in range(3)], 1).min(1); tight = (np.sqrt((gr*gr).sum((1, 2))) > bend) & (trn < np.cos(np.radians(turn)))          # тугие скругления и загибы: по градиенту нормали поперёк, даже если все рёбра треугольника длинные
    S_ = np.einsum('nij,nik->njk', ce, ce)/2; ar = np.linalg.norm(np.cross(ce[:, 0], ce[:, 1]), axis=1); h = ar/cl.max(1); fl2 = np.maximum(h, .12*cl.max(1)); tv = np.cross(nf, unit(ce[np.arange(nb), cl.argmax(1)])); S_ += (fl2**2-h**2)[:, None, None]*tv[:, :, None]*tv[:, None]          # иглы: не уже 12 % длины
    M_ = np.linalg.inv(S_+nf[:, :, None]*nf[:, None]*(np.trace(S_, axis1=1, axis2=2)/2)[:, None, None]+np.eye(3)*1e-10); cn = np.bincount(ci.ravel(), minlength=m); lift = lambda t: np.stack([np.bincount(ci.ravel(), np.repeat(t[:, a_, b_], 3), m)/cn for a_ in range(3) for b_ in range(3)], 1).reshape(m, 3, 3); Mv = lift(M_); Mv = .5*Mv+.5*lift(Mv[ci].mean(1))
    cc3 = ci[~tight]; i0, i1 = np.r_[cc3[:, 0], cc3[:, 1], cc3[:, 2]], np.r_[cc3[:, 1], cc3[:, 2], cc3[:, 0]]          # через тугие рёбра соседей не ищем
    Ad = S.csr_matrix((np.ones(2*len(i0)+m), (np.r_[i0, i1, np.arange(m)], np.r_[i1, i0, np.arange(m)])), (m, m)); R2 = (Ad@Ad).tocsr(); R2.data[:] = 1; R3 = (R2@Ad).tocsr(); R3.data[:] = 1
    r = np.repeat(np.arange(m), np.diff(R3.indptr)); d_ = X[R3.indices]-X[r]; ds = np.sqrt(np.einsum('ni,nij,nj->n', d_, Mv[r], d_)); ds = np.where((Y[r]*Y[R3.indices]).sum(1) < .85, 9e9, ds); oo = np.lexsort((ds, r)); pos = np.arange(len(r))-R3.indptr[r]; oo_, pos_ = oo, pos; ct = np.bincount(r, ds < 9e8, m).astype(int); Rs = []
    for K_, *_ in K: tk = np.minimum(K_, np.maximum(ct-1, 0)); Rv = np.maximum(ds[oo][R3.indptr[:-1]+tk], 1e-3)*1.25; Rv = np.where(Rv > 1e8, 1., Rv); Rs.append(.5*Rv+.5*np.bincount(ci.ravel(), np.repeat(Rv[ci].mean(1), 3), m)/cn)
    sel = np.nonzero(~tight & (cl.max(1) > big))[0]; out = np.zeros((n, 3)); ow = np.zeros(n); os_ = np.zeros(n)
    Tm = S.csr_matrix((np.ones(3*len(sel)), (np.repeat(np.arange(len(sel)), 3), ci[sel].ravel())), (len(sel), m)); C = (Tm@R3).tocsr(); r = np.repeat(np.arange(len(sel)), np.diff(C.indptr)); ctr = CP[sel].mean(1); d_ = X[C.indices]-ctr[r]; Mt = Mv[ci[sel]].mean(1); ds = np.einsum('ni,nij,nj->n', d_, Mt[r], d_); oo = np.lexsort((ds, r)); pos = np.arange(len(r))-C.indptr[r]; keep = pos < cmax; cand = np.full((len(sel), cmax), -1); cand[r[keep], pos[keep]] = C.indices[oo][keep]
    ub = np.unique(np.round(ba.reshape(-1, 3)*k).astype(int), axis=0); idx = np.array([np.argmin(np.abs(ba.reshape(-1, 3)*k-t).sum(1)) for t in ub]); pw = [(0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2), (3, 0), (2, 1), (1, 2), (0, 3)]
    def fit(p, nn, Mi, cd, bad, Rt):
        """p, nn: точки и их нормали PN; Mi: метрика; cd, bad: номера соседей и пустые места; Rt: радиусы ступеней. Возвращает сумму нормалей с весами, остаток веса для PN и остатки по ступеням."""
        Xc, Yc = X[cd], Y[cd]; mm = cd.shape[1]; d3 = Xc-p[:, None]; dq = np.einsum('nci,nij,ncj->nc', d3, Mi, d3); co = (Yc*nn[:, None]).sum(2); cw = np.clip((co-.86)/.08, 0, 1)*~bad
        t1 = unit(np.cross(nn, np.where(np.abs(nn[:, :1]) < .7, [[1., 0, 0]], [[0, 1., 0]]))); t2 = np.cross(nn, t1); x0, y0, z = (d3*t1[:, None]).sum(2), (d3*t2[:, None]).sum(2), (d3*nn[:, None]).sum(2); cc_ = np.maximum(co, .5); gx, gy = -(Yc*t1[:, None]).sum(2)/cc_, -(Yc*t2[:, None]).sum(2)/cc_; mx = np.zeros_like(nn); left = np.ones(len(nn)); log = []
        for (K_, r0, r1, lim), Rv in zip(K, Rt):
            u = np.arange(len(nn)) if loo else np.nonzero(left > .02)[0]          # следующая ступень только там, где доверия ещё не хватает
            if not len(u): break
            dm = dq[u]/Rv[u, None]**2; wg = np.clip(1-dm, 0, 1)**3*cw[u]*(eps*eps/(dm+eps*eps))**pwr; X0, Y0, n_ = x0[u], y0[u], nn[u]
            if lim: wg = wg*np.clip(1-(1-co[u])/(1-np.cos(np.radians(lim))), 0, 1)**2
            sc = np.sqrt((wg*(X0*X0+Y0*Y0)).sum(1)/(wg.sum(1)+1e-12)/2)+1e-4; x, y = X0/sc[:, None], Y0/sc[:, None]
            px, py = [np.ones_like(x), x, x*x, x**3], [np.ones_like(y), y, y*y, y**3]; B0 = np.stack([px[a_]*py[b_] for a_, b_ in pw], 2); Bx = np.stack([a_*px[max(a_-1, 0)]*py[b_] for a_, b_ in pw], 2)/sc[:, None, None]; By = np.stack([b_*px[a_]*py[max(b_-1, 0)] for a_, b_ in pw], 2)/sc[:, None, None]
            G = np.concatenate([B0/sh, Bx/sn, By/sn], 1); q = np.concatenate([z[u]/sh, gx[u]/sn, gy[u]/sn], 1); ww = np.concatenate([wg, wg, wg], 1); Gw = G*ww[..., None]; H = Gw.transpose(0, 2, 1)@G; tr = np.trace(H, axis1=1, axis2=2)+1e-9; rg = np.array([1e-9]*3+[1e-7]*3+[1e-5]*4); H += np.eye(10)*(tr[:, None]*rg)[:, None]; cf = np.linalg.solve(H, (Gw*q[..., None]).sum(1)[..., None])[..., 0]
            e = (G@cf[..., None])[..., 0]-q; rs = np.degrees(np.sqrt((wg*(e[:, mm:2*mm]**2+e[:, 2*mm:]**2)).sum(1)/(wg.sum(1)+1e-12))*sn); nw = unit(n_-(cf[:, 1]/sc)[:, None]*t1[u]-(cf[:, 2]/sc)[:, None]*t2[u]); dv = np.degrees(np.arccos(np.clip((nw*n_).sum(1), -1, 1))); be = np.clip((r1-rs)/(r1-r0), 0, 1)*np.clip(((wg > .004).sum(1)-4)/3., 0, 1)*np.clip(2-dv/1.5, 0, 1); mx[u] += (left[u]*be)[:, None]*nw; left[u] = left[u]*(1-be); log.append((nw, rs, be))
        return mx, left, log
    if loo:          # проверка: каждая исходная вершина предсказывается по соседям без неё самой
        g = np.nonzero((np.diff(R3.indptr) > 8) & np.isin(np.arange(m), ci[sel]) & ~np.isin(np.arange(m), ci[tight]))[0]; r = np.repeat(np.arange(m), np.diff(R3.indptr)); ps = pos_-1; kp = (ps >= 0) & (ps < cmax); cd = np.full((m, cmax), -1); cd[r[kp], ps[kp]] = R3.indices[oo_][kp]; cd = cd[g]; bad = cd < 0; cd = np.where(bad, 0, cd); w6 = np.arange(cmax)[None] < 6
        nn = unit((Y[cd]*(w6 & ~bad)[..., None]).sum(1)); nn = np.where(((nn*Y[g]).sum(1) > np.cos(np.radians(4.)))[:, None], nn, Y[g]); _, _, log = fit(X[g], nn, Mv[g], cd, bad, [q[g] for q in Rs]); return X[g], Y[g], log
    for st in range(0, len(sel), 3000):
        t = sel[st:st+3000]; cd = cand[st:st+3000]; bad = cd < 0; cd = np.where(bad, 0, cd)
        for j, bb in zip(idx, ub/k):
            p = P.reshape(nb, -1, 3)[t, j]; nn = N.reshape(nb, -1, 3)[t, j]; ids = F.reshape(nb, -1)[t, j]; mx, left, log = fit(p, nn, np.einsum('i,nijk->njk', bb, Mv[ci[t]]), cd, bad, [(q[ci[t]]*bb).sum(1) for q in Rs])
            if info is not None: info.append((log[0][1], 1-left, np.degrees(np.arccos(np.clip((unit(mx+left[:, None]*nn)*nn).sum(1), -1, 1))), p))
            np.add.at(out, ids, mx-(1-left)[:, None]*nn); np.add.at(ow, ids, 1-left); np.add.at(os_, ids, 1)
    # разница с PN: где доверия нет, разносится по соседям; исходные вершины и тугие места держат ноль
    X_ = unit(np.stack([np.bincount(F.ravel(), Nf[:, i], n) for i in range(3)], 1)); g = os_ > 0; t = np.where(g, ow/np.maximum(os_, 1), 1.); dd = np.where(g[:, None], out/np.maximum(ow, 1e-6)[:, None], 0.); core = np.zeros(n, bool); core[CF.ravel()] = True; add = np.where(core, .3*(1-t), 0.)+.01; wt = t+add; rhs = t[:, None]*dd
    if calm:
        ij = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); L_ = S.csr_matrix((np.full(2*len(ij), calm), (np.r_[ij[:, 0], ij[:, 1]], np.r_[ij[:, 1], ij[:, 0]])), (n, n)); dg = wt+np.asarray(L_.sum(1)).ravel(); q = rhs/dg[:, None]; r_ = rhs-(dg[:, None]*q-L_@q); z_ = r_/dg[:, None]; pp = z_.copy(); rz = (r_*z_).sum(0)
        for _ in range(120):
            Ap = dg[:, None]*pp-L_@pp; al = rz/((pp*Ap).sum(0)+1e-30); q += al*pp; r_ -= al*Ap
            if np.abs(r_/dg[:, None]).max() < 2e-6: break
            z_ = r_/dg[:, None]; rn = (r_*z_).sum(0); pp = z_+rn/(rz+1e-30)*pp; rz = rn
        dd = q
    else: dd = rhs/wt[:, None]
    X_ = np.where(g[:, None], unit(X_+dd), X_); R = dict(D); R['N'] = X_[F].astype(np.float32); return R

SLEEK = ('fair3', 7)   # способ расчёта отражений лака и его версия: входит в имя кеша
STRIPS = int(os.environ.get('STRIPS', '1'))   # полоски скруглений лака как четырёхугольники
