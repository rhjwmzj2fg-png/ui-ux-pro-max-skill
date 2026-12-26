"""Тела, заданные функцией f(x, y, z) < 0 внутри: сетка снимается по уровню ноль, вершины сажаются точно на поверхность, нормали берутся из градиента. Для литых деталей с мягкими переходами: ручки, зеркала"""
import numpy as np, threading
LOCK = threading.Lock()   # VTK и MeshLab не рассчитаны на несколько потоков
def smax(a, b, k): h = np.maximum(k-np.abs(a-b), 0); return np.maximum(a, b)+h*h/(4*np.maximum(k, 1e-9))
def smin(a, b, k): return -smax(-a, -b, k)
def rmax(a, b, r):
    """пересечение с круглым ребром радиуса r"""
    u, v = np.maximum(r+a, 0), np.maximum(r+b, 0); return np.minimum(-r, np.maximum(a, b))+np.sqrt(u*u+v*v)
def rmin(a, b, r): return -rmax(-a, -b, r)
def grad(f, X, e): return np.stack([(f(X+d)-f(X-d))/(2*e) for d in np.eye(3)*e], -1)
def sample(f, X, n=400000): return np.concatenate([f(X[i:i+n]) for i in range(0, len(X), n)])
def banded(f, ax, step, m=5, far=1.9):
    """значения f на сетке: точно только рядом с поверхностью (f близка к расстоянию), вдали хватает знака"""
    from scipy.ndimage import map_coordinates; n = [len(a) for a in ax]; c = [np.arange(0, k+m, m) for k in n]; X = np.stack(np.meshgrid(*[a[0]+i*step for a, i in zip(ax, c)], indexing='ij'), -1); W = sample(f, X.reshape(-1, 3)).reshape(X.shape[:3]); near = np.abs(W) < far*m*step
    from scipy.ndimage import maximum_filter; k = maximum_filter(near, size=2, origin=-1)|near; I = [np.minimum(np.arange(q)//m, len(b)-2) for q, b in zip(n, c)]; full = k[np.ix_(*I)]; V = W[np.ix_(*I)].copy(); J = np.argwhere(full); P = np.stack([ax[q][J[:, q]] for q in range(3)], -1); V[full] = sample(f, P); return V
def land(f, P, n, step, e):
    for _ in range(n): G = grad(f, P, e); d = f(P)[:, None]*G/np.maximum((G*G).sum(1), .04)[:, None]; m = np.linalg.norm(d, axis=1, keepdims=True); P = P-d*np.minimum(1, step/np.maximum(m, 1e-12))
    return P
def rough(f, lo, hi, step, e=.04, it=4, band=False):
    """густая сетка по уровню ноль, вершины на поверхности -> P, F"""
    import vtk; from vtk.util import numpy_support as ns
    ax = [np.arange(a, b+step*.5, step) for a, b in zip(lo, hi)]; V = banded(f, ax, step) if band else sample(f, np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)).reshape([len(a) for a in ax])
    with LOCK:
        g = vtk.vtkImageData(); g.SetDimensions(*V.shape); g.SetOrigin(*[float(a[0]) for a in ax]); g.SetSpacing(step, step, step); g.GetPointData().SetScalars(ns.numpy_to_vtk(V.ravel(order='F').copy(), deep=True))
        c = vtk.vtkFlyingEdges3D(); c.SetInputData(g); c.SetValue(0, 0.); c.ComputeNormalsOff(); c.ComputeGradientsOff(); c.ComputeScalarsOff(); c.Update(); o = c.GetOutput(); P = np.array(ns.vtk_to_numpy(o.GetPoints().GetData()), float); F = np.array(ns.vtk_to_numpy(o.GetPolys().GetConnectivityArray())).reshape(-1, 3).astype(int)
    return land(f, P, it, step, e), F
def finish(f, P, F, step, faces=None, e=.04, crease=None):
    """проредить до faces треугольников, посадить на поверхность, взять нормали из градиента"""
    if faces and faces < len(F):
        import pymeshlab as ml; m = ml.MeshSet(verbose=False); m.add_mesh(ml.Mesh(P, F)); m.meshing_merge_close_vertices(threshold=ml.PercentageValue(.004)) if hasattr(ml, 'PercentageValue') else None; m.meshing_decimation_quadric_edge_collapse(targetfacenum=int(faces), qualitythr=.45, preservenormal=True, optimalplacement=True, planarquadric=True, planarweight=2e-4); q = m.current_mesh(); P, F = q.vertex_matrix().copy(), q.face_matrix().copy(); P = land(f, P, 3, step, e)
    T = P[F]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = np.linalg.norm(n, axis=1); k = a > 1e-7; T, F, n = T[k], F[k], n[k]; G = grad(f, P, e); G = G/np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9); s = (n*G[F].mean(1)).sum(1) < 0; F[s] = F[s][:, ::-1]; T = P[F]; N = G[F]
    if crease is not None:   # острые рёбра: нормали с каждой стороны берутся чуть внутри своей грани
        Y = T+(T.mean(1, keepdims=True)-T)*crease; g = grad(f, land(f, Y.reshape(-1, 3), 1, step, e), e); N = (g/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)).reshape(T.shape)
    return dict(P=T, N=N)
def mesh(f, lo, hi, step, faces=None, e=.04, it=4, crease=None, band=False):
    """-> dict(P, N) по треугольникам; faces = сколько треугольников оставить; band = считать только полосу у поверхности"""
    return finish(f, *rough(f, lo, hi, step, e, it, band), step, faces, e, crease)
def meshes(jobs, e=.04, it=4, band=True, workers=4):
    """несколько тел: счёт сеток в потоках, прореживание (MeshLab) по очереди в главном потоке; jobs = [(f, lo, hi, step, faces)]"""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(workers) as E: R = list(E.map(lambda j: rough(*j[:4], e, it, band), jobs))
    return [finish(j[0], *r, j[3], j[4], e) for j, r in zip(jobs, R)]
