# Проёмы дверей: стойки и порог в цвет кузова, уплотнители, скобы, защёлки, петли, ограничители, торцы торпедо.
# Форма стоек = внутренняя поверхность дверей BMW минус зазор (эрозия шаром); сечение уплотнителя и скоба сняты с фото 10 и 14.
import numpy as np, lib as L, geo
from lib import unit
from scipy import ndimage as nd
from top import mm, faced
TAKES = (498, 499); DEPS = ('front', 'top', 'rig'); A = np.array
X0, X1, Z0, Z1, H = 574., 2886., 314., 1666., 4.
FD, RD = tuple(i for i in range(736, 771) if i not in (739, 740)), tuple(i for i in range(668, 702) if i not in (669, 670))
def ss(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def tree(D): from mathutils.bvhtree import BVHTree; P = np.asarray(D['P'], float)*1e3; return BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(P.size//3).reshape(-1, 3).tolist())
def hit(T, o, d): from mathutils import Vector; h = T.ray_cast(Vector(tuple(o)), Vector(tuple(d))); return None if h[0] is None else (A(h[0]), unit(A(h[1])))
def rays(T, X, Z, y0, s):
    """|y| первого попадания луча вдоль y"""
    from mathutils import Vector; d = Vector((0, s, 0)); R = np.full(X.shape, np.nan); f = T.ray_cast
    for i in np.ndindex(X.shape):
        h = f(Vector((X[i], y0, Z[i])), d)[0]
        if h is not None: R[i] = -h.y
    return R
def path(p, n, step=4., s=10.):
    """край проёма: ровный шаг, мягкие углы -> точки, нормаль полки, направление от центра проёма, касательная"""
    p = np.asarray(p, float)*1e3; Q = np.c_[p, n]; Q = np.vstack([Q, Q[:1]]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[:, :3], axis=0), axis=1))]; u = np.linspace(0, t[-1], int(t[-1]/step), endpoint=False); Q = np.stack([np.interp(u, t, Q[:, i]) for i in range(6)], 1); Q = nd.gaussian_filter1d(Q, s/step, axis=0, mode='wrap')
    P = Q[:, :3]; T = unit(np.roll(P, -1, 0)-np.roll(P, 1, 0)); N = unit(Q[:, 3:]); N = unit(N-T*(N*T).sum(1)[:, None]); B = np.cross(T, N); B = B if ((P-P.mean(0))*B).sum() > 0 else -B; return P, N, B, T
def loops(c):
    B = sorted(L.borders(c.raw(498), 1e-5), key=lambda b: -len(b[0])); r = [path(np.asarray(b[0]), np.asarray(b[1])) for b in B[1:3]]; return sorted(r, key=lambda q: q[0][:, 0].mean())
class Field:
    """высота |y| окрашенной рамы над плоскостью (x, z): вплотную к дверям, у проёмов ровная полка под уплотнитель"""
    def __init__(s, c, lp):
        x, z = np.arange(X0, X1+.1, H), np.arange(Z0, Z1+.1, H); X, Z = np.meshgrid(x, z, indexing='ij'); s.door = tree(c.raw(*FD, *RD)); s.x, s.z = x, z
        E = np.nan_to_num(rays(s.door, X, Z, -500, -1), nan=1200.); Y4 = rays(tree(c.raw(498)), X, Z, -1200, 1); r = 10.5; k = int(r//H); pad = np.pad(E, k, mode='edge'); n, m = E.shape; F = np.full(E.shape, 1e4)
        for i in range(-k, k+1):
            for j in range(-k, k+1):
                q = r*r-(i*i+j*j)*H*H
                if q >= 0: F = np.minimum(F, pad[k+i:k+i+n, k+j:k+j+m]-np.sqrt(q))
        xf = np.interp(Z, [500, 600, 700, 800, 900, 1000, 1100], [1520, 1580, 1613, 1637, 1655, 1672, 1691]); cap = np.full(E.shape, 885.); cap = np.where((X > xf-30) & (X < xf+200) & (Z > 520) & (Z < 1130), 885-77*(1-ss(xf+68, xf+100, X))*ss(520, 580, Z)*(1-ss(1060, 1130, Z)), cap); cap = np.minimum(cap, 885-72*ss(2400, 2520, X)*ss(470, 600, Z)); cap = np.where(X < 760, np.minimum(cap, 876), cap)
        from shapely.geometry import Polygon; from shapely import contains_xy, distance, points; from scipy.spatial import cKDTree; T = points(X.ravel(), Z.ravel()); sh = E.shape; R = lambda q: np.reshape(q, sh)
        def far(g): e = R(distance(g.exterior, T)); return np.where(R(contains_xy(g, X.ravel(), Z.ravel())), -e, e)
        d = np.full(sh, 1e4)
        for P, *_ in lp: d = np.minimum(d, far(Polygon(P[:, [0, 2]]).buffer(0)))
        # наружный край листа: стенки идут вдоль y, поэтому поверхность проходит сквозь них на 7 мм и её край не виден; у кромки кузова она утоплена на 12 мм, угол скруглён
        o = max(L.borders(c.raw(498), 1e-5), key=lambda b: len(b[0]))[0]; o = L.resample(np.asarray(o)*1e3, 4., True); q = nd.gaussian_filter1d(o[:, 1], 3, mode='wrap'); w, i = cKDTree(o[:, [0, 2]]).query(np.c_[X.ravel(), Z.ravel()]); din = -far(Polygon(o[:, [0, 2]]).buffer(0)); lim = R(-q[i])-12+.6*np.maximum(din, 0)
        ok = np.isfinite(Y4); j = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); Y4 = Y4[tuple(j)]; F = np.minimum(np.minimum(F, cap), lim); F = np.where((X > 1690) & (X < 1860) & (Z > 1085), nd.maximum_filter1d(nd.minimum_filter1d(F, 37, axis=1), 37, axis=1), F); F = np.maximum(F, np.minimum(Y4+.6, lim)); F = nd.gaussian_filter(F, 1.6); e = np.clip(din, 0, 8.); F = F+8-np.sqrt(np.maximum(64-(8-e)**2, 0)); s.Y = Y4+.6+ss(25, 42, d)*(F-Y4-.6); s.ok = (d > 4) & (din > -7.5); s.S = nd.gaussian_filter(s.Y, .7)
        s.gx, s.gz = [np.gradient(np.where(s.ok, s.S, np.nan), H, axis=a) for a in (0, 1)]
        for q in (s.gx, s.gz): b = ~np.isfinite(q); i = nd.distance_transform_edt(b, return_distances=False, return_indices=True); q[b] = q[tuple(i)][b]
    def at(s, F, x, z): return nd.map_coordinates(F, [(np.ravel(x)-X0)/H, (np.ravel(z)-Z0)/H], order=1, mode='nearest').reshape(np.shape(x))
    def y(s, x, z): return s.at(s.S, x, z)
    def n(s, x, z): return unit(np.stack([-s.at(s.gx, x, z), -np.ones(np.shape(x)), -s.at(s.gz, x, z)], -1))
    def mesh(s, faces=46000):
        n, m = s.ok.shape; I = np.arange(n*m).reshape(n, m); a, b, c, d = I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]; k = s.ok[:-1, :-1] & s.ok[1:, :-1] & s.ok[1:, 1:] & s.ok[:-1, 1:]; F = np.concatenate([np.stack([a[k], b[k], c[k]], 1), np.stack([a[k], c[k], d[k]], 1)]); X, Z = np.meshgrid(s.x, s.z, indexing='ij'); V = np.stack([X, -s.S, Z], -1).reshape(-1, 3); u, F = np.unique(F, return_inverse=True); V = V[u]; F = F.reshape(-1, 3)
        import pymeshlab as ml; M = ml.MeshSet(verbose=False); M.add_mesh(ml.Mesh(V, F)); M.meshing_decimation_quadric_edge_collapse(targetfacenum=faces, qualitythr=.4, preserveboundary=True, boundaryweight=2., preservenormal=True, optimalplacement=True, planarquadric=True, planarweight=1e-4); q = M.current_mesh(); V, F = q.vertex_matrix().copy(), q.face_matrix().copy(); V[:, 1] = -s.y(V[:, 0], V[:, 2]); P = V[F]; N = s.n(P[..., 0], P[..., 2]); return L.fixwind(L.soup(P, N, P[..., [0, 2]]))
def both(O, name, mat, D, side='{}'):
    """левая деталь (мм) и её зеркальная правая; {} в имени = L или R"""
    D = mm(L.fixwind({k: np.asarray(D[k], float) for k in ('P', 'N', 'uv')})); O.add(name.format('L'), mat, D); O.add(name.format('R'), mat, L.mirror(D))
# ---- уплотнитель на полке: бархатный валик внутрь (накрывает край обивки) и резиновая трубка к двери; (от края проёма, над полкой), мм
LOBE = [(-2.5, -13), (-8, -13.6), (-12.8, -10.6), (-15.3, -4.5), (-14.6, 2.6), (-11, 8.6), (-5.6, 12), (-.6, 12.2), (2.2, 10), (3, 6.4)]
TUBE = [(3, 6.4), (3.6, 10.4), (6.2, 14.4), (10.6, 16.9), (15.2, 16.6), (19.4, 13.8), (22, 9.4), (22.8, 4.6), (22, .4), (21, -1.5)]
def strip(q, prof, n, r, out):
    P, N, B, _ = q; C = L.spline(A(prof, float), n); G = unit(np.gradient(C, axis=0)); X = P[None]+C[:, 0, None, None]*B[None]+C[:, 1, None, None]*N[None]; V = G[:, 0, None, None]*B[None]+G[:, 1, None, None]*N[None]; return faced(X, V, r, out(N, B), closed=True)
def seal(O, q, name): both(O, name, 'seal_soft', strip(q, LOBE, 19, 7, lambda n, b: -b)); both(O, name, 'rubber', strip(q, TUBE, 19, 8, lambda n, b: n))
# ---- скоба: пластина с двумя винтами и петля, u = вперёд к двери, v = вдоль стойки, w = наружу
PLATE = A([(-42, -7), (-31, -31), (-15, -37), (18, -37), (32, -26), (32, 26), (18, 37), (-15, 37), (-31, 31), (-42, 7)], float)
def screw(r=6.3, h=2.2):
    """головка винта со звёздочкой"""
    a = np.linspace(0, 2*np.pi, 49)[:-1]; star = np.c_[np.cos(a), np.sin(a)]*(2.35+.42*np.cos(6*a))[:, None]; D = L.plate(L.circle(r, 36), h, -.5, .7, [star], hbev=.25, step=2.2, hz0=.3); return [('steel', D), ('gap', L.plate(star*1.02, .35, .1, .02, step=2.))]
def striker(O, f, name):
    pl = L.rnd(PLATE, 6, 5); wells = [L.circle(8.6, 40, (0, v)) for v in (-22.6, 22.6)]; O_ = lambda mat, D: both(O, name, mat, L.put(D, f)); O_('steel', L.plate(pl, 4., -1., 1.1, wells, hbev=.8, step=5., hz0=1.4)); O_('steel', L.plate(L.circle(8.8, 36, (0, -22.6)), 1.6, .4, .1, step=3.)); O_('steel', L.plate(L.circle(8.8, 36, (0, 22.6)), 1.6, .4, .1, step=3.))
    for v in (-22.6, 22.6): [O_(m, L.put(D, L.F((0, v, 1.6), (1, 0, 0), (0, 1, 0)))) for m, D in screw()]
    w = L.rndk(A([(-25, .5), (-25, 21.5), (62, 21.5), (62, 6.8), (6, 6.8), (2, .5)], float), [0, 11, 7, 7, 8, 0]); O_('steel', L.tube(np.c_[w[:, 0], 0*w[:, 0], w[:, 1]], 4.6, 16, up=(0, 1, 0)))
def latch(O, h, n, dr, name):
    """защёлка на торце двери: чёрная накладка с прорезью, открытой к салону, и крючком"""
    n = n if n@dr < 0 else -n; u = unit(A([0, -1., 0])-n*(-n[1])); f = L.F(h+u*7, u, np.cross(n, u)); G = lambda mat, D: both(O, name, mat, L.put(D, f)); g = L.rnd([(-24, -41), (15, -41), (23, -30), (23, 30), (15, 41), (-24, 41)], 6, 5); slot = L.rnd([(-23.9, -8.5), (-2, -8.5), (10, -5.5), (13, 0), (10, 5.5), (-2, 8.5), (-23.9, 8.5)], [0, 3, 3, 3, 3, 3, 0], 4)
    from shapely.geometry import Polygon; p = Polygon(g).difference(Polygon(slot).union(Polygon([(-40, -8.5), (-20, -8.5), (-20, 8.5), (-40, 8.5)]))).buffer(0); p = max(p.geoms, key=lambda q: q.area) if hasattr(p, 'geoms') else p; G('plastic_smooth', L.plate(L.dedup(L.ccw(A(p.exterior.coords)[:-1]), 1e-3), 2.2, -1.2, .6, step=5.)); G('gap', L.plate(L.rnd([(-27, -9.5), (15, -9.5), (15, 9.5), (-27, 9.5)], 2, 3), .45, .1, .05, step=6.)); G('steel', L.plate(L.rnd([(2, -5), (9, -3.4), (11, 0), (9, 3.4), (2, 5), (-3, 3.6), (-1, 0), (-3, -3.6)], 1.2, 3), 1.7, .3, .5, step=2.))
    for a, b in ((-13, -29), (-13, 29), (13, -25)): [G(m, L.put(D, L.F((a, b, 2.1), (1, 0, 0), (0, 1, 0)))) for m, D in screw(4.8, 1.6)]
# ---- петли и ограничители
def prism(poly, z0, z1, bev=1.4): return L.put(L.slab(L.ccw(L.rnd(poly, 3., 4)), z1, z0, bev, 3, back=True), (np.zeros(3), A([[1, 0, 0], [0, 1, 0], [0, 0, 1.]])))
def flatz(D): """(x, |y|, z) -> координаты машины""" ; D = dict(D); D['P'] = D['P']*(1, -1, 1); D['N'] = D['N']*(1, -1, 1); return L.fixwind(D)
def hinge(O, F, ax, z, base, arm, door, name, dn, r=8., h=26.):
    """r = радиус петли у оси: ось BMW лежит в 4-15 мм от наружной обшивки, петля не должна её протыкать"""
    y = float(F.y(A([base]), A([z]))[0]); pl = L.put(L.plate(L.rnd(L.rect(42, 56), 9, 5), 7, -2, 1.6, step=6.), L.F((base, -y, z), (1, 0, 0), (0, 0, 1))); hn = 'Hinge_%s_{}' % name; both(O, hn, 'paint_in', pl); o = A([ax[0], -ax[1], z]); pin = r*.58
    for v in (-16, 16): [both(O, hn, m, L.put(D, L.F((base+(0 if name[0] == 'F' else 6), -y-7, z+v), (1, 0, 0), (0, 0, 1)))) for m, D in screw(6.6, 3.4)]
    a = np.vstack([A([(base-15, y+3), (base+9, y+3)], float), A(arm, float), A(ax)+r*np.c_[np.cos(np.radians([20, 60, 100, 140, 180])), np.sin(np.radians([20, 60, 100, 140, 180]))]]); both(O, hn, 'paint_in', flatz(prism(a, z-9, z+9))); knob = lambda q, k: L.put(L.revolve([(pin, -k), (r-1, -k), (r, 1-k), (r, k-1), (r-1, k), (pin, k)], 32), (o+(0, 0, q), np.eye(3)))
    both(O, hn, 'steel', L.put(L.revolve([(0, -h), (pin-.6, -h), (pin, .8-h), (pin, h-.8), (pin-.6, h), (0, h)], 28), (o, np.eye(3)))); both(O, hn, 'paint_in', knob(0, 9))
    for s in (-1, 1): both(O, dn, 'paint_in', flatz(prism(A(door, float), z+min(s*10, s*(h-4)), z+max(s*10, s*(h-4))))); both(O, dn, 'paint_in', knob(s*16, 6))
def stay(O, P, name):
    """ограничитель: плоская тяга от стойки в дверь; поворачивается вокруг P к щели двери (rig.AIM)"""
    from rig import AIM; P = A(P, float); b = L.put(L.slab(L.rnd(L.rect(196, 15, 0, (92, 0)), 5, 4), 2.4, -2.4, .9, 3, back=True), L.F((P[0], -P[1], P[2]), (1, 0, 0), (0, 0, 1))); both(O, 'Stay_%s_{}' % name, 'plastic_smooth', b); O.piv['Stay_%s_L' % name] = tuple(P*(1e-3, -1e-3, 1e-3)); O.piv['Stay_%s_R' % name] = tuple(P*1e-3)
    g = [L.put(L.slab(L.rnd(L.rect(30, 30, 0, (0, 0)), 5, 4), s*9, s*6, .8, 3, back=True) if s > 0 else L.slab(L.rnd(L.rect(30, 30, 0, (0, 0)), 5, 4), -6, -9, .8, 3, back=True), (A([P[0], -P[1], P[2]]), np.eye(3))) for s in (-1, 1)]; [both(O, 'Hinge_%s_{}' % name, 'steel', q) for q in g]; both(O, 'Hinge_%s_{}' % name, 'steel', L.put(L.revolve([(0, -11), (4, -11), (4, 11), (0, 11)], 20), (A([P[0], -P[1], P[2]]), np.eye(3))))
# ---- боковая крышка торпедо
REAR = A([(764, 747.5), (779.5, 772), (798.5, 806), (837.5, 878), (863.5, 929), (876.5, 959), (891.5, 993), (898.5, 1013), (906, 1028), (915, 1041), (913, 1058), (893, 1082), (868, 1100), (860, 1121)], float)
from scipy.interpolate import PchipInterpolator
CY = PchipInterpolator([700, 747, 806, 878, 929, 959, 993, 1013, 1028, 1050, 1076, 1100, 1130], [756.5, 757.2, 762.4, 765.4, 766.2, 765.4, 763.4, 760, 755, 745, 736, 732, 730.5])
def endcap(O, q):
    P, N, B, _ = q; e = P-4.*B; k = (e[:, 0] < 900) & (e[:, 2] > 739) & (e[:, 2] < 1122); f = e[k][:, [0, 2]]; f = f[np.argsort(f[:, 1])]; g = np.vstack([REAR-(0, 0), [(838, 1127), (812, 1127)], f[::-1], [(750, 739.5)]]); g = L.ccw(L.dedup(g, .5)); from shapely.geometry import LineString; from shapely import distance, points; F = LineString(f); D = L.plate(L.dense(g, 6.), 0., -2.2, .8, step=5.); u, v, w = [D['P'][..., i] for i in range(3)]
    def y(u, v): d = distance(F, points(np.ravel(u), np.ravel(v))).reshape(np.shape(u)); return CY(np.clip(v, 700, 1130))+(1-ss(0, 15, d))*np.maximum(np.interp(v, [735, 1000, 1060, 1122], [776, 772, 764, 752])-CY(np.clip(v, 700, 1130)), 0)
    r = lambda P: np.stack([P[..., 0], -y(P[..., 0], P[..., 1])-P[..., 2], P[..., 1]], -1); J = L.warp(D, r, 1e-2); J = L.facing(J, (0, -1, 0)); both(O, 'Dash_End_{}', 'dash_low', dict(J, uv=J['P'][..., [0, 2]]))
def main(c, O, ic):
    lp = loops(c); F = Field(c, lp); both(O, 'Jamb_{}', 'paint_in', F.mesh()); D = c.smooth(498, k=4); D = dict(D, P=D['P']*1e3); both(O, 'Jamb_{}', 'paint_in', dict(D, uv=D['P'][..., [0, 2]])); [seal(O, q, n) for q, n in zip(lp, ('Seal_DoorF_{}', 'Seal_DoorB_{}'))]; endcap(O, lp[0])
    for ce, dr, n, dn in (((1692, 843), (-.965, .26), 'Striker_F_{}', 'DoorF_{}_Latch'), ((2676, 846), (-.785, .62), 'Striker_B_{}', 'DoorB_{}_Latch')):
        x, z = ce; o = A([x, -float(F.y(A([x]), A([z]))[0]), z]); w = F.n(A([x]), A([z]))[0]; d = unit(A([dr[0], 0, dr[1]])); f = L.F(o, d, np.cross(w, d)); striker(O, f, n); h = hit(F.door, o+f[1][2]*14.5, d); print(n, 'скоба', np.round(o, 1), 'нормаль', np.round(w, 2), 'торец двери', None if h is None else np.round(h[0], 1), 'до торца %.0f' % (np.linalg.norm(h[0]-o) if h else 0)); latch(O, h[0], h[1], d, dn) if h else None
    from rig import PARTS, AIM; ax = lambda p: (PARTS[p][0][0]*1e3, abs(PARTS[p][0][1])*1e3); a, b = ax('DoorF_L'), ax('DoorB_L')
    for z in (580., 878.): hinge(O, F, a, z, 626., [(627, 932)], [(599, 947), (599, 931), (644, 929), (650, 886), (666, 886), (666, 947)], 'F', 'DoorF_{}_Hinge', 7.)
    for z, r in ((545., 5.6), (870., 8.)): hinge(O, F, b, z, 1757., [(1754, 940)], [(1721, 957), (1721, 940), (1756, 938), (1764, 902), (1782, 902), (1782, 940), (1770, 957)], 'B', 'DoorB_{}_Hinge', r)
    [stay(O, A(AIM['Stay_%s_L' % n][1])*(1e3, -1e3, 1e3), n) for n in ('F', 'B')]
