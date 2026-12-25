# Геометрия без Blender-операторов: чтение деталей BMW, сглаживание по нормалям файла, сборка мешей.
import bpy, numpy as np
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
def tess(D, n=3, crease=10., corner=42., tol=2e-5, clampdeg=55.):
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
    # касательные вдоль цепочек рёбер-контуров
    fe = np.nonzero(feat)[0]; adj = {}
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
            if cnt[e] == 1: nn = nl[e1[e]] if s == 1 else nh[e1[e]]; T_ = T_-(T_@nn)*nn; T_ /= np.linalg.norm(T_)+1e-20
            ca = np.clip(T_@(ch[e]*s)/(L_[e]+1e-20), -1, 1)
            if ca < lim: continue
            h = L_[e]/(3*np.cos(np.arccos(ca)/2)**2)
            if s == 1: c1[e] = Pl[e]+T_*h
            else: c2[e] = Ph[e]+T_*h
    # защита: опорная точка не должна уводить ребро слишком круто
    for cx, p, d in ((c1, Pl, ch), (c2, Ph, -ch)):
        v = cx-p; cs = (v*d).sum(1)/(np.linalg.norm(v, axis=1)*L_+1e-20); bad = cs < lim; cx[bad] = p[bad]+d[bad]/3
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
    f = [];
    for i in range(n):
        for j in range(n-i):
            f.append((idx[(i, j)], idx[(i+1, j)], idx[(i, j+1)]))
            if i+j < n-1: f.append((idx[(i+1, j)], idx[(i+1, j+1)], idx[(i, j+1)]))
    f = np.array(f); K = len(ij); F = (np.arange(T)[:, None, None]*K+f[None]).reshape(-1, 3); X = X.reshape(-1, 3); Y = Y.reshape(-1, 3); a_ = a_.reshape(-1)
    fid = np.repeat(np.arange(T), n*n); so = ~feat; g = patches(w, (t[e1[so]], t[e2[so]]))
    return dict(P=X[F], N=Y[F], A=a_[F], I=I[fid], G=g[fid], T=fid)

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
