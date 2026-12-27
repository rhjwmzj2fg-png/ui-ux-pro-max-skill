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
SLEEK = (1.3, 9., .035, 4.)   # сила, угол ребра, наибольший шаг, поворот (град), меньше которого узкая игла сетки не считается деталью
STRIPS = int(os.environ.get('STRIPS', '1'))   # полоски скруглений лака как четырёхугольники
def sleek(D, k, c=.9, crease=9., lmax=.030, needle=4., wn=1., bend=22., turn=8.):
    """Спокойные блики на лаке: нормали сглаживаются тонкой пластиной с шагом, пропорциональным высоте треугольников BMW (мелкие скругления и рёбра остаются).
    Тугие скругления (кривизна больше bend рад/м, поворот больше turn градусов: загибы кромок, рёбра) в сглаживании не участвуют: иначе у края панели отражения закручиваются."""
    import scipy.sparse as S; from scipy.sparse.csgraph import connected_components as cc
    try: from pypardiso import spsolve
    except ImportError: from scipy.sparse.linalg import spsolve
    P, N = D['P'], unit(D['N'].astype(float)); T = len(P); w, W = weld(P, 2e-6); a, b = w[:, [0, 1, 2]].ravel(), w[:, [1, 2, 0]].ravel(); ca = np.arange(3*T); cb = (np.arange(T)[:, None]*3+[1, 2, 0]).ravel(); fl = a > b; ca, cb = np.where(fl, cb, ca), np.where(fl, ca, cb); key = np.minimum(a, b).astype(np.int64)*(w.max()+1)+np.maximum(a, b)
    o = np.argsort(key, kind='stable'); s = key[o]; q = np.nonzero(s[1:] == s[:-1])[0]; e1, e2 = o[q], o[q+1]; Nf = N.reshape(-1, 3); cs = np.cos(np.radians(crease)); ok = ((Nf[ca[e1]]*Nf[ca[e2]]).sum(1) > cs) & ((Nf[cb[e1]]*Nf[cb[e2]]).sum(1) > cs); e1, e2 = e1[ok], e2[ok]
    n, v = cc(S.coo_matrix((np.ones(2*len(e1)), (np.r_[ca[e1], cb[e1]], np.r_[ca[e2], cb[e2]])), (3*T, 3*T)), directed=False); F = v.reshape(T, 3)
    inner = np.zeros(3*T, bool); inner[e1] = inner[e2] = True; bd = np.zeros(n, bool); bd[v[ca[~inner]]] = bd[v[cb[~inner]]] = True
    E = [P[:, (i+2) % 3]-P[:, (i+1) % 3] for i in range(3)]; A2 = np.linalg.norm(np.cross(E[0], E[1]), axis=1)+1e-16; A = A2/2; L_ = np.stack([np.linalg.norm(e, axis=1) for e in E], 1); h = A2/L_.max(1)*k
    kv = np.stack([np.linalg.norm(N[:, (i+2) % 3]-N[:, (i+1) % 3], axis=1)/np.maximum(L_[:, i], 1e-6) for i in range(3)], 1).max(1); sh = kv > bend
    h = h*np.clip(np.minimum(needle*np.pi/180/np.maximum(kv*h, 1e-9), L_.max(1)*k/(3*h)), 1, 8)      # иглы почти без поворота нормали: не мелкая деталь, а случайность сетки; иначе в них собирается излом отражения
    if sh.any():   # сгустки тугих граней: шум без заметного поворота сглаживается, настоящие скругления закрепляются
        q = np.nonzero(sh)[0]; g = F[q]; nc, lb = cc(S.coo_matrix((np.ones(2*len(q)), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), (n, n)), directed=False); lb = lb[g[:, 0]]; mn = np.stack([np.bincount(lb, A[q]*N[q].mean(1)[:, i], nc) for i in range(3)], 1); mn = unit(mn); ang = np.arccos(np.clip((N[q]*mn[lb][:, None]).sum(2), -1, 1)).max(1); top = np.zeros(nc); np.maximum.at(top, lb, ang); sh[q] = top[lb] > np.radians(turn)
    fix = np.zeros(n, bool); fix[F[sh].ravel()] = True; bd |= fix; soft = ~sh
    I, J, V = [], [], []
    for i in range(3): ct = soft*np.clip(-(E[(i+1) % 3]*E[(i+2) % 3]).sum(1)/A2, 1e-3, 15.)/2; p, r = F[:, (i+1) % 3], F[:, (i+2) % 3]; I += [p, r, p, r]; J += [r, p, p, r]; V += [ct, ct, -ct, -ct]
    Lp = S.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (n, n)); m = np.bincount(F.ravel(), np.repeat(A/3, 3), n)+1e-12; hv = np.bincount(F.ravel(), np.repeat(A*h/3, 3), n)/m; G = abs(Lp-S.diags(Lp.diagonal())); g = np.array(G.sum(1)).ravel()+1e-12; hs = hv.copy()
    for _ in range(6): hs = np.minimum(hs, .5*hs+.5*(G@hs)/g)
    l4 = np.where(bd, 0., np.minimum(c*hs, lmax)**4); n0 = np.stack([np.bincount(F.ravel(), np.repeat(A, 3)*Nf[:, i], n) for i in range(3)], 1); n0 = unit(n0); wd = m*wn*np.where(fix, 1e4, 1.); K = (S.diags(wd)+Lp.T@S.diags(l4/m)@Lp).tocsr(); X = np.stack([spsolve(K, wd*n0[:, i]) for i in range(3)], 1); X = unit(X); R = dict(D); R['N'] = X[F].astype(np.float32); return R
