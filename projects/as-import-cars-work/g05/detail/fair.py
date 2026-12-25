# Перетяжка детали BMW: ровная густая сетка и поверхность наименьшего изгиба, которая проходит через вершины BMW. Рёбра-швы остаются резкими.
import numpy as np, geo, lib as L
from scipy import sparse as sp
from scipy.spatial import cKDTree
def remesh(P, h, feat=25., it=8, tol=1e-6):
    """треугольники (t,3,3) в метрах -> ровная сетка V, F с шагом h; рёбра круче feat градусов и края сохраняются"""
    import pymeshlab as ml
    w, W = geo.weld(P, tol); ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2]); w = w[ok]; _, i = np.unique(np.sort(w, 1), axis=0, return_index=True); w = w[np.sort(i)]
    m = ml.MeshSet(verbose=False); m.add_mesh(ml.Mesh(W*1e3, w)); m.meshing_remove_unreferenced_vertices(); m.meshing_repair_non_manifold_edges(method='Split Vertices' if 0 else 'Remove Faces'); m.meshing_repair_non_manifold_vertices(vertdispratio=0.)
    m.meshing_isotropic_explicit_remeshing(iterations=it, targetlen=ml.PureValue(h*1e3), featuredeg=feat, checksurfdist=False); m.meshing_remove_unreferenced_vertices(); q = m.current_mesh(); return q.vertex_matrix()*1e-3, q.face_matrix().astype(int)
def fnormal(V, F): n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); return n
def vnormal(V, F, lock=None):
    n = fnormal(V, F); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return L.unit(N)
def edges(F):
    a = F[:, [0, 1, 2]].ravel(); b = F[:, [1, 2, 0]].ravel(); t = np.repeat(np.arange(len(F)), 3); lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo*(F.max()+1)+hi; u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True); o = np.argsort(inv, kind='stable'); st = np.r_[0, np.cumsum(cnt)[:-1]]; e1 = o[st]; e2 = o[st+np.minimum(cnt-1, 1)]; return lo[e1], hi[e1], t[e1], t[e2], cnt
def sharp(V, F, feat):
    """рёбра-изломы и края: (a, b, угол, выпуклость)"""
    a, b, s, t, c = edges(F); n = L.unit(fnormal(V, F)); an = np.degrees(np.arccos(np.clip((n[s]*n[t]).sum(1), -1, 1))); op = V[F[t]].mean(1)-V[F[s]].mean(1); cx = -np.sign((op*n[s]).sum(1)); k = (c != 2) | (an > feat); return a[k], b[k], np.where(c != 2, 180., an)[k], np.where(c != 2, 0, cx)[k]
def cot(V, F):
    I, J, W = [], [], []; n = len(V)
    for k in range(3):
        i, j, o = F[:, k], F[:, (k+1) % 3], F[:, (k+2) % 3]; a, b = V[i]-V[o], V[j]-V[o]; c = np.clip((a*b).sum(1)/np.maximum(np.linalg.norm(np.cross(a, b), axis=1), 1e-12), -20, 20)*.5; I += [i, j]; J += [j, i]; W += [c, c]
    A = sp.coo_matrix((np.concatenate(W), (np.concatenate(I), np.concatenate(J))), shape=(n, n)).tocsr(); ar = np.zeros(n); f = np.linalg.norm(fnormal(V, F), axis=1)/6
    for k in range(3): np.add.at(ar, F[:, k], f)
    return sp.diags(np.asarray(A.sum(1)).ravel())-A, ar
def solve(A, b):
    try: import pypardiso; return pypardiso.spsolve(A.tocsr(), b)
    except Exception: from scipy.sparse.linalg import splu; return splu(A.tocsc()).solve(b)
def relax(V, F, fix, dat=None, off=None, w=30., wn=3., rounds=2, flat=1.):
    """сдвиг вершин вдоль нормали: наименьший изгиб; fix = неподвижные вершины; dat = вершины, где поверхность BMW известна точно, off = нужный сдвиг в них, м"""
    V = V.copy()*1e3; free = ~fix; dat = np.zeros(0, int) if dat is None else dat; d0 = np.zeros(len(dat)) if off is None else off*1e3; V0 = V.copy(); N0 = vnormal(V, F); a, b, *_ = edges(F)
    for r in range(rounds):
        N = vnormal(V, F); C, ar = cot(V, F); R = sp.diags(np.where(free, 1/np.maximum(ar, 1e-6), 0)); K = (C.T@R@C).tocoo(); H = sp.coo_matrix((K.data*(N[K.row]*N[K.col]).sum(1), (K.row, K.col)), shape=K.shape).tocsr(); K = K.tocsr(); g = -(N*(K@V)).sum(1); n = len(V)
        rem = d0-((V[dat]-V0[dat])*N0[dat]).sum(1); D = np.zeros(n); np.add.at(D, dat, w); np.add.at(g, dat, w*rem); H = H+sp.diags(D+1e-7)
        if wn and len(dat):      # наклон в вершинах BMW держится: соседи двигаются вместе с ними
            m = np.zeros(n, bool); m[dat] = True; k = m[a] | m[b]; i, j = a[k], b[k]; q = wn*np.ones(len(i)); G = sp.coo_matrix((np.r_[q, q, -q, -q], (np.r_[i, j, i, j], np.r_[i, j, j, i])), shape=(n, n)); H = H+G.tocsr()
        ix = np.nonzero(free)[0]; u = np.zeros(n); u[ix] = solve(H[ix][:, ix], g[ix]); V = V+N*u[:, None]
    return V*1e-3
def fair(D, h=.006, feat=25., w=30., wn=3., k=5, it=8, crease=10., rounds=2, keep=None):
    """деталь BMW (треугольники с нормалями) -> гладкая сетка. Возвращает V, F, рёбра-изломы"""
    S = geo.tess(D, k, crease=crease); V, F = remesh(S['P'], h, feat, it); a, b, an, cx = sharp(V, F, feat); fix = np.zeros(len(V), bool); fix[a] = fix[b] = True
    Q, i = np.unique(np.round(D['P'].reshape(-1, 3), 5), axis=0, return_index=True); n0 = D['N'].reshape(-1, 3)[i]; N = vnormal(V, F); d, j = cKDTree(V).query(Q); ok = (d < h*1.2) & ~fix[j] & ((N[j]*n0).sum(1) > .7)
    if keep is not None: ok &= keep(Q)
    j, Q = j[ok], Q[ok]; off = ((Q-V[j])*N[j]).sum(1); return relax(V, F, fix, j, off, w, wn, rounds), F, (a, b, an, cx)
def soup(V, F, ang=28., scale=1.): D = L.autosmooth(L.soup(V[F], V[F]*0, V[F][..., :2]), ang); D['uv'] = None; return D
