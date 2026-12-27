# Изнанка дверей: у BMW панель вокруг обивки порвана (дверь у них не открывается). Рельеф снимается лучами, разрывы зарастают,
# панель собирается одним гладким листом до кромки двери; сверху дверной уплотнитель и тёмный край обивки до уплотнителя.
import numpy as np, lib as L
from lib import unit
from scipy import ndimage as nd
A = np.array; H = 2.5; BOX = dict(f=(566., 1780., 306., 1182.), r=(1682., 2892., 324., 1182.))
TOP = dict(f=[(540, 290), (1800, 290), (1800, 1152), (1700, 1152), (1684, 1136), (1650, 1100), (1632, 1084), (766, 1084), (760, 1118), (771, 1152), (784, 1174), (735, 1174), (712, 1153), (692, 1132), (676, 1114), (663.5, 1096), (654, 1078), (648, 1064), (642.5, 1055.5), (634, 1051.5), (622, 1051), (606, 1053), (540, 1056)], r=[(1650, 300), (2900, 300), (2900, 1200), (2782, 1200), (2768, 1180), (2756, 1166), (2729, 1130), (2690, 1084), (1848, 1084), (1852, 1137), (1650, 1137)])   # выше остаётся рамка окна BMW
CUT = dict(f=(1092, 1092), r=(1100, 1125)); END = dict(f=(1106, 1106), r=(1114, 1138))      # низ резины BMW и верх нового уплотнителя у передней и задней стойки
ADD = dict(f=[(735, 1174), (712, 1153), (692, 1132), (676, 1114), (663.5, 1096), (654, 1078), (648, 1064), (642.5, 1055.5), (634, 1051.5), (640, 1030), (720, 1030), (745, 1100)], r=[(1750, 1141), (1775, 1141), (1775, 1090), (1747.5, 1090)])      # здесь у BMW металла нет, только резина
OBST = dict(f=(1068, 1067, 1065, 1019), r=(919, 920))      # планки снаружи панели: панель проходит перед ними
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
    def __init__(s, D, k, loop, obst=None):
        from jamb import tree, rays; from shapely.geometry import Polygon; from shapely import contains_xy, distance, points, union_all
        s.k, b = k, BOX[k]; T = s.T = tree(D); s.x, s.z = np.arange(b[0], b[1], H), np.arange(b[2], b[3], H); X, Z = np.meshgrid(s.x, s.z, indexing='ij'); sh = X.shape; E = rays(T, X, Z, -560, -1); S = rays(T, X, Z, -1300, 1); s.b = b; fin = np.isfinite(S)
        s.out = union_all([s.outline(fin), Polygon(ADD[k]).buffer(3.6)]); s.out = max(s.out.geoms, key=lambda g: g.area) if hasattr(s.out, 'geoms') else s.out; s.out = Polygon(s.out.exterior); s.top = Polygon(TOP[k]); s.loop = Polygon(loop[0][:, [0, 2]]).buffer(0); pt = points(X.ravel(), Z.ravel()); inside = contains_xy(s.out, X.ravel(), Z.ravel()).reshape(sh); s.de = distance(s.out.exterior, pt).reshape(sh)*np.where(inside, 1, -1); dl = distance(s.loop.exterior, pt).reshape(sh)*np.where(contains_xy(s.loop, X.ravel(), Z.ravel()).reshape(sh), -1, 1)
        j = nd.distance_transform_edt(~fin, return_distances=False, return_indices=True); s.S = nd.median_filter(S, 3)[tuple(j)] if fin.all() else np.where(fin, S, S[tuple(j)]); bx = BOWL[k]; bowl = (X > bx[0]) & (X < bx[1]) & (Z > bx[2]) & (Z < bx[3])
        V = np.isfinite(E) & (s.S-E > 9) & ~(bowl & (E > 905)); med = nd.median_filter(np.where(V, E, 2000.), 7); V &= np.abs(E-med) < 9; V &= ~nd.binary_dilation(~V & (dl > -14), iterations=1); V &= dl > -34
        s.S0 = s.S.copy(); s.ob = s.fence(obst, X, Z, rays, tree); w = V.astype(float); dt = distance(s.top.exterior, pt).reshape(sh); w *= 1+60*np.where(Z > 1000, np.clip(1-dt/24, 0, 1)**2, 0); s.S = nd.gaussian_filter(s.S, 1.2); I = solve(np.where(V, E, 0), w, 16.); w[V & (np.abs(I-E) > 3.5) & (dt > 30)] = 0; I = nd.gaussian_filter(solve(np.where(V, E, 0), w, 16.), .7); r = np.abs(I-E)[V & (w > 0)]; print('изнанка', k, 'ячеек с данными', int(V.sum()), 'отход мм: сред. %.2f, 95%% %.2f, макс. %.1f' % (r.mean(), np.percentile(r, 95), r.max()))
        s.I = I; s.dl = dl; s.V = V; s.E = E
    def outline(s, fin):
        """точный контур двери сбоку: пересечения сетки уточняются делением пополам"""
        import contourpy; from shapely.geometry import Polygon; f = np.pad(fin.astype(float), 1); G = contourpy.contour_generator(z=f.T).lines(.5); q = max(G, key=len)-1; R = []
        for u, v in q[:-1]:
            a, b = (A([np.floor(u), v]), A([np.ceil(u), v])) if abs(u-round(u)) > 1e-6 else (A([u, np.floor(v)]), A([u, np.ceil(v)])); g = lambda p: (s.b[0]+p[0]*H, s.b[2]+p[1]*H); h = lambda p: np.isfinite(cast(s.T, *g(p), -1300, 1)); a, b = (a, b) if h(a) else (b, a)
            for _ in range(7): c = (a+b)/2; a, b = (c, b) if h(c) else (a, c)
            R.append(g((a+b)/2))
        p = A(R); return Polygon(p).buffer(0)
    def fence(s, obst, X, Z, rays, tree):
        """стекло и планки, которые лежат снаружи панели: панель проходит перед ними с запасом и плавно отходит обратно"""
        R = np.full(X.shape, 3000.)
        for D, gap in obst or ():
            O = rays(tree(D), X, Z, -560, -1); f = np.isfinite(O) & (Z > 1030)
            if f.any(): d, j = nd.distance_transform_edt(~f, return_indices=True); R = np.minimum(R, O[tuple(j)]-gap+.3*np.maximum(d-1, 0)*H)
        return R
    def at(s, F, x, z): return nd.map_coordinates(F, [(np.ravel(x)-s.b[0])/H, (np.ravel(z)-s.b[2])/H], order=1, mode='nearest').reshape(np.shape(x))
    def height(s, r=2.6, lip=3.):
        """рельеф с мягкой наружной кромкой; не ближе lip мм к наружному листу"""
        e = np.clip(s.de-.4, 0, r); s.F = -1.4*np.logaddexp(-(s.I+r-np.sqrt(np.maximum(r*r-(r-e)**2, 0)))/1.4, -(np.minimum(s.S-lip, nd.gaussian_filter(np.minimum(s.ob, s.S-lip), 1.6)))/1.4); s.gx, s.gz = np.gradient(nd.gaussian_filter(s.F, .6), H); return s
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
        def sel(P): c = P.mean(1)*1e3; d = s.at(s.S0, c[:, 0], c[:, 2])+c[:, 1]; k = (d > 4.6) | ((d > 1.5) & (s.at(s.de, c[:, 0], c[:, 2]) > 1.8)); return k & ~((c[:, 0] > bx[0]) & (c[:, 0] < bx[1]) & (c[:, 2] > bx[2]) & (c[:, 2] < bx[3]) & (-c[:, 1] > 905))
        n = len(D['P']); D = uph.punch(D, A(TOP[s.k])*1e-3, (0, 2), sel, .02); D = uph.punch(D, A([(2690, 1060), (2732, 1060), (2732, 1096), (2690, 1096)])*1e-3, (0, 2), lambda P: (P[..., 1].mean(1) > -.806) & (P[..., 1].mean(1) < -.770), .6) if s.k == 'r' else D; print('изнанка', s.k, 'треугольников BMW было', n, 'стало', len(D['P'])); return D
SEAL = [(-10.5, -2), (-10.8, 4), (-9, 8.4), (-4.6, 11.6), (.6, 12.2), (5.4, 10.4), (8.2, 6.8), (9.4, 3), (13.6, 2.2), (14.2, .6), (13.8, -2)]
def seal(s, q, t0=11.):
    """дверной уплотнитель вокруг обивки: ниже поясной линии, концы уходят под рамку окна"""
    from top import faced; P, N, B, T = q; x, z = P[:, 0]+B[:, 0]*t0, P[:, 2]+B[:, 2]*t0; k = z < np.where(x < P[:, 0].mean(), *END[s.k]); i = np.where(k & ~np.roll(k, 1))[0][0]; o = np.r_[i:len(z), 0:i]; o = o[k[o]]; p = np.c_[x[o], z[o]]; p = L.resample(p, 4.); p = np.c_[nd.gaussian_filter1d(p[:, 0], 3, mode='nearest'), nd.gaussian_filter1d(p[:, 1], 3, mode='nearest')]; n = s.n(p[:, 0], p[:, 1]); n = unit(nd.gaussian_filter1d(n, 5, axis=0, mode='nearest')); y = nd.gaussian_filter1d(s.y(p[:, 0], p[:, 1]), 3, mode='nearest'); X = np.c_[p[:, 0], -y, p[:, 1]]; t = unit(np.gradient(X, axis=0)); b = unit(np.cross(t, n)); c = A([P[:, 0].mean(), 0, P[:, 2].mean()]); b = b if ((X-c)*b).sum() > 0 else -b
    C = L.spline(A(SEAL, float), 30); G = unit(np.gradient(C, axis=0)); Y = X[None]+C[:, 0, None, None]*b[None]+C[:, 1, None, None]*n[None]; V = G[:, 0, None, None]*b[None]+G[:, 1, None, None]*n[None]; return faced(Y, V, 13, n)
def pure(D): P = np.asarray(D['P'], float); return dict(P=P, N=np.asarray(D['N'], float), uv=np.asarray(D['uv'], float) if D.get('uv') is not None else np.zeros(P.shape[:2]+(2,)))
def trim(c, D, k, cut=None):
    """убрать рваный низ рамки BMW ровным срезом: ниже идёт новый уплотнитель. cut = высоты среза у передней и задней стойки"""
    import uph; from jamb import loops; from shapely.geometry import LinearRing, Polygon, box; from shapely import distance, points
    q = LinearRing(loops(c)[0 if k == 'f' else 1][0][:, [0, 2]]); a, b = cut or CUT[k]; xm = q.centroid.x; near = lambda P: distance(q, points(P.mean(1)[:, [0, 2]]*1e3)) < 78
    D = uph.punch(pure(D), A([(400, 200), (3100, 200), (3100, b), (xm, b), (xm, a), (400, a)])*1e-3, (0, 2), near, .6)
    if k == 'f': g = Polygon(TOP['f']).buffer(2.9).intersection(box(500, 1000, 722, 1180)); D = uph.punch(D, A(g.exterior.coords)[:-1]*1e-3, (0, 2), None, .006)      # зубцы под ножкой зеркала
    if k == 'r':      # обрывки у переднего и заднего верхних углов
        for b, y in (((1690, 1000, 1778, 1136), .84), ((2796, 1120, 2900, 1201), 0.)): g = box(*b); D = uph.punch(D, A(g.exterior.coords)[:-1]*1e-3, (0, 2), lambda P, y=y: -P[..., 1].mean(1) > y, .6)
    return D
# задняя кромка двери над аркой: плоская резиновая губка; ось по высоте y (мм) через каждые 32 мм от верхнего угла
ARCH = [831.5, 847.6, 867.8, 889.4, 900.6, 909.8, 918.6, 928, 937.6, 947.4, 953.6, 954.6, 954.6, 954.8, 954.2, 953.2, 952.2, 951.4, 950.8, 950, 949.3, 948.4, 947.2, 945.4, 943, 941, 939, 936.8, 933.6, 932.6]
LIPS = [(0, -1.9), (.2, -.7), (1.6, 0), (9, .4), (18, .6), (27, .4), (33, -.4), (36.6, -2.2), (38.2, -5), (38.2, -8.6), (36.9, -10.6), (35.4, -9.4), (34.6, -6.4), (31, -4.4), (18, -3), (6, -2.6)]
def arch(s):
    from top import faced; from shapely import contains_xy; p = A(s.out.exterior.coords)[:-1]; near = lambda x, z: int(np.argmin(np.hypot(p[:, 0]-x, p[:, 1]-z))); i, j = near(2850, 1170), near(2400, 400); q = min((np.roll(p, -i, 0)[:(j-i) % len(p)+1], np.roll(p, -j, 0)[:(i-j) % len(p)+1][::-1]), key=len); q = L.resample(q, 4.); G = lambda v, r: np.c_[[nd.gaussian_filter1d(c, r, mode='nearest') for c in np.asarray(v).T]].T
    q = G(q, 3); t = unit(np.gradient(q, axis=0)); n = np.c_[t[:, 1], -t[:, 0]]; m = len(q)//2; n = n if contains_xy(s.out, *(q[m]+n[m]*5)) else -n; k = np.arange(len(q)); c = q+n*np.interp(k, [0, 70, 84, 94, 106, 400], [29, 27.5, 33, 37, 28.5, 27.5])[:, None]; c = G(c, 7)[1:236]; y = nd.gaussian_filter1d(np.interp(k, np.arange(len(ARCH))*8, ARCH), 4, mode='nearest')[1:236]; v = unit(G(n, 7))[1:236]; f = np.min([s.y(c[:, 0]+v[:, 0]*d, c[:, 1]+v[:, 1]*d) for d in (-6, 0, 8, 14, 19)], 0)+.6; f = nd.minimum_filter1d(f, 5); y = nd.gaussian_filter1d(np.minimum(y, f), 5, mode='nearest'); y = np.minimum(y, f+.5)
    X = np.c_[c[:, 0], -y, c[:, 1]]; t = unit(np.gradient(X, axis=0)); g = np.gradient(y); w = np.array([0, 1., 0]); b = unit(np.cross(t, w)); b = b if (b[m][[0, 2]]*n[m]).sum() < 0 else -b; w = unit(np.cross(b, t)); w = w if w[m, 1] > 0 else -w      # b наружу, w в салон
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; e = np.clip(np.minimum(l, l[-1]-l)/13, 0, 1); e = np.sqrt(np.maximum(1-(1-e)**2, 1e-4)); C = L.spline(np.r_[A(LIPS, float), A(LIPS[:1], float)], 60); T = unit(np.roll(C[:-1], -1, 0)-np.roll(C[:-1], 1, 0)); T = np.r_[T, T[:1]]; u = (C[:, 0]-19)[:, None]*e; h = (C[:, 1])[:, None]*(.25+.75*e)
    Y = X[None]+u[..., None]*b[None]+h[..., None]*w[None]; V = T[:, 0, None, None]*b[None]+T[:, 1, None, None]*w[None]; return faced(Y, V, int(np.argmin(np.hypot(C[:, 0]-18, C[:, 1]-.6))), w)
def build(c, D, k, full):
    """D: листы двери с вырезом под ручку, full: они же без выреза (по ним снимается рельеф) -> (что остаётся от BMW, {материал: новые листы}) в метрах"""
    from jamb import loops; q = loops(c)[0 if k == 'f' else 1]; J = lambda ids: {n: np.concatenate([np.asarray(c.raw(i)[n], float) for i in ids]) for n in ('P', 'N')}; g = [i for i in range(1194, 1198) if (m_ := c.raw(i)['P'].mean((0, 1)))[1] < 0 and (m_[0] < 1.75) == (k == 'f')]; o = [(J(OBST[k]), 2.4), (J(g), 4.)]; print('стекло двери', k, g); s = Panel(full, k, q, o).height(); m = lambda D: dict(D, P=D['P']*1e-3, uv=D['uv']*1e-3)
    ring = s.loop.buffer(4.).difference(s.loop.buffer(-46.)).intersection(s.region()); ring = max(ring.geoms, key=lambda g: g.area) if hasattr(ring, 'geoms') else ring
    return s.outer(D), {'paint_in': m(s.sheet(4.)), 'dash_low': m(L.fixwind(s.drape(ring, 6., 2.))), 'rubber': m(L.cat(*(L.fixwind(d) for d in ([seal(s, q)]+([arch(s)] if k == 'r' else [])))))}
