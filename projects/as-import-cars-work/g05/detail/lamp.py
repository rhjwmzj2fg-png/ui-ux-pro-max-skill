# Блок управления светом слева от руля: рамка, восемь клавиш и колёсико яркости. Раскладка и размеры по детали BMW 586.
import numpy as np, lib as L
m = .001; TAKES = (586, 620, 622, 631, 636, 640, 646, 648, 650, 652, 658); O0 = np.array([.9435, -.657, .945]); _u, _v = np.array([0, 1., 0]), L.unit(np.array([-.18, 0, .98])); _w = np.cross(_u, _v)
F = L.F(O0-_w*.15*m, _u+.05*_w, _v+.427*_w)                      # лицо рамки: плоскость, наклонённая к водителю
def T(P): """точки (u, v) в мм старой рамки -> координаты плоскости, м"""; P = np.asarray(P, float); X = O0+(P[:, :1]*_u+P[:, 1:2]*_v+(-.15+.05*P[:, :1]+.427*P[:, 1:2])*_w)*m; return ((X-F[0])@F[1].T)[:, :2]
def main(car, O, ic):
    from shapely.geometry import Polygon, LineString; A = lambda k, *D: O.add('Dash_LightSwitch', k, *[L.put(d, F) for d in D])
    o = L.ccw(L.rnd(T([(-72.6, 22.2), (70.8, 18.2), (59.5, -21.6), (20, -21.6), (-58.6, -18.6)]), [13*m, 11*m, 10*m, 60*m, 14*m], 12)); i = L.ccw(L.rnd(T([(-62.4, 15.0), (61.2, 12.1), (52.9, -14.8), (10, -14.6), (-53.9, -12.4)]), [5*m, 4*m, 3.5*m, 60*m, 4.5*m], 8)); n = len(o)
    from scipy.spatial import cKDTree; r = lambda a, b, t: a*(1-t)+b*t; k = 240; o, i = L.resample(o, 1e9, True) if 0 else L.rndk(T([(-72.6, 22.2), (70.8, 18.2), (59.5, -21.6), (-58.6, -18.6)])[::-1], np.array([14, 10, 11, 13])*m, 14, 14), L.rndk(T([(-62.4, 15.0), (61.2, 12.1), (52.9, -14.8), (-53.9, -12.4)])[::-1], np.array([4.5, 3.5, 4, 5])*m, 14, 14); z = lambda p, h: np.c_[p, np.full(len(p), h*m)]; d = L.unit(i-o); dd = np.linalg.norm(i-o, axis=1)[:, None]; q = lambda a, b: o+d*(a*m+b*dd)
    A('satin_dark', L.orient(L.loft([z(q(-.4, 0), -6), z(q(-.2, 0), -.9), z(q(.5, 0), .55), z(q(1.6, 0), .9), z(q(-1.2, 1), -.25), z(q(-.3, 1), -.9), z(q(0, 1), -2.0), z(q(0, 1), -7)], soft=(1, 2, 3, 4, 5, 6)), (0, 0, -1))); A('black', L.flat(L.ccw(i), -4.5*m))
    dome = lambda P: np.c_[P[:, :2], P[:, 2]+2.3*m*np.clip(1-((P[:, 0]-.002)/.053)**2, 0, 1)]; lay = lambda D: L.warp(D, dome); G = Polygon(L.ccw(i)/m).buffer(-.35); ln = lambda P, w: LineString(T(P)/m).buffer(w, cap_style=2)
    row = ln([(-75, 1.9), (-55, .9), (-38, -.6), (-10, -1.2), (17, -1.6), (19.2, -1.7)], .28); wall = ln([(27, 18), (15.2, -18)], .28); up = [ln([(-46, 18), (-38.6, -.6)], .28), ln([(-26.8, 18), (-22.6, -1)], .28), ln([(6.3, 18), (3.2, -1.4)], .28)]; dn = [ln([(-40, -.6), (-35.2, -18)], .28), ln([(-23.4, -1), (-18.2, -18)], .28), ln([(2.2, -1.4), (-1.2, -18)], .28)]
    side = Polygon(np.vstack([T([(-90, 1.9), (-55, .9), (-38, -.6), (-10, -1.2), (17, -1.6), (19.2, -1.7), (90, -1.7), (90, 60), (-90, 60)])/m])); R_ = G.difference(row).difference(wall); big = max(R_.geoms, key=lambda q: q.centroid.x); L_ = R_.difference(big.buffer(.01)); P = []
    for half, cuts in ((L_.intersection(side), up), (L_.difference(side), dn)):
        for w in cuts: half = half.difference(w)
        P += list(half.geoms)
    P = [big]+[q for q in P if q.area > 20]; print('клавиш', len(P), [round(q.area) for q in P])
    W = T([(34.6, 5.6), (43.0, 5.6), (39.4, -8.6), (31.0, -8.6)]); hole = L.ccw(L.rnd(W, .9*m, 4)); keys = P
    for g in keys:
        g = g.buffer(-.55).buffer(.55, quad_segs=5); g = max(g.geoms, key=lambda q: q.area) if hasattr(g, 'geoms') else g
        if g.area < 20: continue
        e = L.ccw(np.array(g.exterior.coords)[:-1])*m; big = Polygon(hole/m).within(g); D = L.slab(e, .5*m, -4*m, .55*m, 5, [hole] if big else []); A('button' if not big else 'plastic_smooth', lay(L.subdiv(D, 4)))
    c = W.mean(0); a = np.arctan2(*(W[0]-W[3])[::-1])-np.pi/2; kn = L.warp(L.knurl(9.5*m, 6.2*m, 26, .9*m, 0., k=8, bev=.5*m), lambda P: np.c_[P[:, 2]-3.1*m, P[:, 0], P[:, 1]]); R = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); A('satin_dark', L.put(L.facing(kn, lambda P: P*[0, 1, 1]), (np.r_[c, -6.2*m], R)))
    ff = L.F((0, 0, 0), (1, 0, 0), (0, 1, 0)); S = lambda nm, u, v, k=1.: O.add('Dash_Icons', 'icons', L.put(lay(ic(nm, ff, tuple(T([(u, v)])[0]), k, .56*m, 0, n=3)), F))
    for nm, u, v, k in (('fogf', -51.0, 7.6, .95), ('fogr', -46.6, -5.6, .95), ('park', -33.2, 7.0, .85), ('low', -28.8, -6.8, .95), ('autol', -9.8, 7.4, .95), ('led', -9.8, 1.6, .9), ('off0', -10.4, -7.2, .95), ('sunhi', 52.4, 5.0, .8), ('sunlo', 27.6, -9.6, .8)): S(nm, u, v, k)
