# Изнанка дверей: у BMW панель вокруг обивки порвана (дверь у них не открывается). Рельеф снимается лучами, разрывы зарастают,
# панель собирается одним гладким листом до кромки двери; сверху дверной уплотнитель и тёмный край обивки до уплотнителя.
import numpy as np, lib as L
from lib import unit
from scipy import ndimage as nd
A = np.array; H = 2.5; BOX = dict(f=(566., 1780., 306., 1182.), r=(1682., 2892., 324., 1182.))
TOP = dict(f=[(540, 290), (1800, 290), (1800, 1152), (1642, 1152), (1632, 1084), (752, 1084), (742, 1120), (704, 1112), (674, 1098), (642, 1038), (612, 1033), (540, 1028)], r=[(1650, 300), (2900, 300), (2900, 1166), (2716, 1166), (2690, 1084), (1800, 1084), (1790, 1114), (1650, 1114)])   # выше остаётся рамка окна BMW
BOWL = dict(f=(1396, 1668, 958, 1072), r=(2516, 2772, 1028, 1118))
def cast(T, x, z, y0, s):
    from mathutils import Vector; r = T.ray_cast(Vector((float(x), y0, float(z))), Vector((0, s, 0)))[0]; return np.nan if r is None else -r.y
def solve(E, w, beta, alpha=2e-4):
    """гладкая высота: данные E с весом w, разрывы (w = 0) зарастают без перегибов"""
    import scipy.sparse as sp, pypardiso; n, m = E.shape; I = np.arange(n*m).reshape(n, m); R = []
    def add(*t):
        k = t[0][0].size; r = np.arange(k); return sp.csr_matrix((np.concatenate([np.full(k, v) for _, v in t]), (np.tile(r, len(t)), np.concatenate([i.ravel() for i, _ in t]))), (k, n*m))
    Dx, Dz = add((I[1:], 1.), (I[:-1], -1.)), add((I[:, 1:], 1.), (I[:, :-1], -1.)); Xx, Zz, Xz = add((I[2:], 1.), (I[1:-1], -2.), (I[:-2], 1.)), add((I[:, 2:], 1.), (I[:, 1:-1], -2.), (I[:, :-2], 1.)), add((I[1:, 1:], 1.), (I[1:, :-1], -1.), (I[:-1, 1:], -1.), (I[:-1, :-1], 1.))
    M = beta*(Xx.T@Xx+Zz.T@Zz+2*Xz.T@Xz)+alpha*(Dx.T@Dx+Dz.T@Dz)+sp.diags(w.ravel()+1e-9); return pypardiso.spsolve(M.tocsr(), (w*np.nan_to_num(E)).ravel()+1e-9*np.nanmean(E)).reshape(n, m)
class Panel:
    def __init__(s, D, k, loop):
        from jamb import tree, rays; from shapely.geometry import Polygon; from shapely import contains_xy, distance, points, union_all
        s.k, b = k, BOX[k]; T = s.T = tree(D); s.x, s.z = np.arange(b[0], b[1], H), np.arange(b[2], b[3], H); X, Z = np.meshgrid(s.x, s.z, indexing='ij'); sh = X.shape; E = rays(T, X, Z, -560, -1); S = rays(T, X, Z, -1300, 1); s.b = b; fin = np.isfinite(S)
        s.out = s.outline(fin); s.top = Polygon(TOP[k]); s.loop = Polygon(loop[0][:, [0, 2]]).buffer(0); pt = points(X.ravel(), Z.ravel()); inside = contains_xy(s.out, X.ravel(), Z.ravel()).reshape(sh); s.de = distance(s.out.exterior, pt).reshape(sh)*np.where(inside, 1, -1); dl = distance(s.loop.exterior, pt).reshape(sh)*np.where(contains_xy(s.loop, X.ravel(), Z.ravel()).reshape(sh), -1, 1)
        j = nd.distance_transform_edt(~fin, return_distances=False, return_indices=True); s.S = nd.median_filter(S, 3)[tuple(j)] if fin.all() else np.where(fin, S, S[tuple(j)]); bx = BOWL[k]; bowl = (X > bx[0]) & (X < bx[1]) & (Z > bx[2]) & (Z < bx[3])
        V = np.isfinite(E) & (s.S-E > 9) & ~(bowl & (E > 905)); med = nd.median_filter(np.where(V, E, 2000.), 7); V &= np.abs(E-med) < 9; V &= ~nd.binary_dilation(~V & (dl > -14), iterations=1); V &= dl > -34
        w = V.astype(float); I = solve(np.where(V, E, 0), w, 16.); r = np.abs(I-E)[V]; print('изнанка', k, 'ячеек с данными', int(V.sum()), 'отход мм: сред. %.2f, 95%% %.2f, макс. %.1f' % (r.mean(), np.percentile(r, 95), r.max()))
        s.I = I; s.dl = dl; s.V = V; s.E = E
    def outline(s, fin):
        """точный контур двери сбоку: пересечения сетки уточняются делением пополам"""
        import contourpy; from shapely.geometry import Polygon; f = np.pad(fin.astype(float), 1); G = contourpy.contour_generator(z=f.T).lines(.5); q = max(G, key=len)-1; R = []
        for u, v in q[:-1]:
            a, b = (A([np.floor(u), v]), A([np.ceil(u), v])) if abs(u-round(u)) > 1e-6 else (A([u, np.floor(v)]), A([u, np.ceil(v)])); g = lambda p: (s.b[0]+p[0]*H, s.b[2]+p[1]*H); h = lambda p: np.isfinite(cast(s.T, *g(p), -1300, 1)); a, b = (a, b) if h(a) else (b, a)
            for _ in range(7): c = (a+b)/2; a, b = (c, b) if h(c) else (a, c)
            R.append(g((a+b)/2))
        p = A(R); return Polygon(p).buffer(0)
    def at(s, F, x, z): return nd.map_coordinates(F, [(np.ravel(x)-s.b[0])/H, (np.ravel(z)-s.b[2])/H], order=1, mode='nearest').reshape(np.shape(x))
    def height(s, r=2.6, lip=3.):
        """рельеф с мягкой наружной кромкой; не ближе lip мм к наружному листу"""
        e = np.clip(s.de-.4, 0, r); s.F = np.minimum(s.I+r-np.sqrt(np.maximum(r*r-(r-e)**2, 0)), s.S-lip); s.gx, s.gz = np.gradient(nd.gaussian_filter(s.F, .6), H); return s
    def y(s, x, z): return s.at(s.F, x, z)
    def n(s, x, z): return unit(np.stack([s.at(s.gx, x, z), np.ones(np.shape(x)), s.at(s.gz, x, z)], -1))   # в салон
    def drape(s, g, step, h=0.):
        """область g (x, z) на панели, на h мм ближе к салону"""
        D = L.gridfill(A(g.exterior.coords)[:-1], [A(q.coords)[:-1] for q in g.interiors], step); x, z = D['P'][..., 0], D['P'][..., 1]; N = s.n(x, z); P = np.stack([x, -s.y(x, z), z], -1)+N*h; return L.soup(P, N, P[..., [0, 2]])
    def region(s): return s.out.buffer(-.4).intersection(s.top.buffer(3.5))
    def sheet(s, hole=46.):
        g = s.region().difference(s.loop.buffer(-hole)); g = max(g.geoms, key=lambda q: q.area) if hasattr(g, 'geoms') else g; D = s.drape(g, 4.); p = A(g.exterior.coords)[:-1]; q = np.roll(p, -1, 0); e = s.out.exterior; from shapely import distance, points; k = (distance(e, points(p)) < 1.) & (distance(e, points(q)) < 1.); p, q = p[k], q[k]
        v = lambda a, d: np.stack([a[:, 0], -d, a[:, 1]], -1); t = q-p; n = unit(np.c_[t[:, 1], 0*t[:, 0], -t[:, 0]]); c = p+n[:, [0, 2]]*.5; from shapely import contains_xy; n *= np.where(contains_xy(s.out, p[:, 0]+n[:, 0]*2, p[:, 1]+n[:, 2]*2), -1, 1)[:, None]; yp, yq = s.y(p[:, 0], p[:, 1]), s.y(q[:, 0], q[:, 1]); sp, sq = s.at(s.S, p[:, 0], p[:, 1])-2.2, s.at(s.S, q[:, 0], q[:, 1])-2.2; a, b, c, d = v(p, yp), v(q, yq), v(q, sq), v(p, sp); P = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); N = np.concatenate([n, n])[:, None].repeat(3, 1); return L.cat(L.fixwind(D), L.fixwind(L.soup(P, N, P[..., [0, 2]])))
    def outer(s, D):
        """что остаётся от BMW: наружный лист с подгибом, чаша ручки, рамка окна"""
        bx = BOWL[s.k]; import uph
        def sel(P): c = P.mean(1)*1e3; k = s.at(s.S, c[:, 0], c[:, 2])+c[:, 1] > 4.6; return k & ~((c[:, 0] > bx[0]) & (c[:, 0] < bx[1]) & (c[:, 2] > bx[2]) & (c[:, 2] < bx[3]) & (-c[:, 1] > 905))
        n = len(D['P']); D = uph.punch(D, A(TOP[s.k])*1e-3, (0, 2), sel, .02); print('изнанка', s.k, 'треугольников BMW было', n, 'стало', len(D['P'])); return D
SEAL = [(-10.5, -2), (-10.8, 4), (-9, 8.4), (-4.6, 11.6), (.6, 12.2), (5.4, 10.4), (8.2, 6.8), (9.4, 3), (13.6, 2.2), (14.2, .6), (13.8, -2)]
def seal(s, q, t0=11., ztop=1100.):
    """дверной уплотнитель вокруг обивки: ниже поясной линии, концы уходят под рамку окна"""
    from top import faced; P, N, B, T = q; x, z = P[:, 0]+B[:, 0]*t0, P[:, 2]+B[:, 2]*t0; k = z < ztop; i = np.where(k & ~np.roll(k, 1))[0][0]; o = np.r_[i:len(z), 0:i]; o = o[k[o]]; p = np.c_[x[o], z[o]]; p = L.resample(p, 4.); p = np.c_[nd.gaussian_filter1d(p[:, 0], 3, mode='nearest'), nd.gaussian_filter1d(p[:, 1], 3, mode='nearest')]; n = s.n(p[:, 0], p[:, 1]); n = unit(nd.gaussian_filter1d(n, 5, axis=0, mode='nearest')); y = nd.gaussian_filter1d(s.y(p[:, 0], p[:, 1]), 3, mode='nearest'); X = np.c_[p[:, 0], -y, p[:, 1]]; t = unit(np.gradient(X, axis=0)); b = unit(np.cross(t, n)); c = A([P[:, 0].mean(), 0, P[:, 2].mean()]); b = b if ((X-c)*b).sum() > 0 else -b
    C = L.spline(A(SEAL, float), 30); G = unit(np.gradient(C, axis=0)); Y = X[None]+C[:, 0, None, None]*b[None]+C[:, 1, None, None]*n[None]; V = G[:, 0, None, None]*b[None]+G[:, 1, None, None]*n[None]; return faced(Y, V, 13, n)
def trim(c, D, k):
    """убрать нижнюю петлю резины BMW: она угловатая, вместо неё ровный уплотнитель"""
    from jamb import loops; from shapely.geometry import LinearRing; from shapely import distance, points; g = np.asarray(D['P'], float).mean(1)*1e3; q = loops(c)[0 if k == 'f' else 1][0]; d = distance(LinearRing(q[:, [0, 2]]), points(g[:, 0], g[:, 2])); m = (g[:, 2] < 1092) & (d < 78); return {n: v[~m] for n, v in D.items() if v is not None}
def build(c, D, k):
    """-> (что остаётся от BMW, {материал: новые листы}) в метрах"""
    from jamb import loops; q = loops(c)[0 if k == 'f' else 1]; s = Panel(D, k, q).height(); m = lambda D: dict(D, P=D['P']*1e-3, uv=D['uv']*1e-3)
    ring = s.loop.buffer(4.).difference(s.loop.buffer(-46.)).intersection(s.region()); ring = max(ring.geoms, key=lambda g: g.area) if hasattr(ring, 'geoms') else ring
    return s.outer(D), {'paint_in': m(s.sheet()), 'dash_low': m(s.drape(ring, 8., 1.8)), 'rubber': m(seal(s, q))}
