"""Наружные ручки дверей и чаши под ними. Чаша: гладкая поверхность через вершины BMW с ровной эллиптической кромкой. Ручка одна на все двери (у BMW передняя и задняя совпадают с точностью 0,1 мм),
рёбра и лючок замка сняты с четырёх снимков. Оси, мм: x назад, z вверх, h наружу; строится левая сторона, правая = зеркало"""
import numpy as np, lib as L, uph, asm, solid as S
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Ro
from front import folded, ruled
from side import loc, out, two, sheet, smin, sp
R = lambda a, b: list(range(a, b+1))
TAKES = tuple(R(668, 805)+[923, 924, 935, 936, 1017, 1018, 1096, 1099, 1124, 1127, 1143, 1144, 1145, 1146]); DEPS = ('front', 'uph', 'side', 'solid', 'doorin', 'jamb', 'top', 'rig')
unit = lambda a: a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); ss = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
UP = lambda q: np.stack([0*q[:, 0], 0*q[:, 0], 1+0*q[:, 0]], -1)
# кромка чаши по вершинам BMW (x, z)
RIM = dict(f=[(1412.7, 996.8), (1417.6, 1011.1), (1442.9, 1031.3), (1479.3, 1045.6), (1529.4, 1056.), (1572.1, 1057.5), (1619.3, 1046.5), (1647.5, 1020.7), (1649.2, 1002.9), (1628.3, 985.7), (1625., 976.4), (1605., 969.9), (1570.2, 958.), (1541.8, 954.9), (1501.7, 955.7), (1467., 960.2), (1444.7, 967.3), (1431.1, 977.4), (1419.6, 982.4)],
           r=[(2523.1, 1065.7), (2534.2, 1053.2), (2537.9, 1046.2), (2572.9, 1033.2), (2608.8, 1029.8), (2673.8, 1031.), (2708.9, 1036.4), (2730.6, 1045.3), (2753.3, 1064.3), (2759.5, 1083.9), (2746.1, 1100.7), (2722.5, 1112.6), (2692.1, 1118.3), (2646.1, 1117.9), (2606.8, 1112.), (2578.5, 1104.9), (2553., 1094.5), (2528.5, 1077.7)])
DEG = 4
class Bowl:
    """поверхность двери вокруг ручки: снаружи сетка двери, внутри эллипса чаша"""
    def __init__(s, c, skin, D, rim):
        from scipy.optimize import least_squares; q = np.array(rim, float); m = q.mean(0); g = least_squares(lambda p: s.rho(p, q[:, 0], q[:, 1])-1, [m[0], m[1], np.ptp(q[:, 0])/2, np.ptp(q[:, 1])/2, .07], x_scale=[1, 1, 1, 1, .02]).x; s.p = g; s.sk = L.Skin(D)
        d = c.raw(skin); P = loc(d['P']); f = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); a = np.linalg.norm(f, axis=1); f = f/np.maximum(a, 1e-9)[:, None]; V = np.unique(P[f[:, 2] > .35].reshape(-1, 3).round(1), axis=0); V = V[(np.abs(V[:, 0]-g[0]) < 130) & (np.abs(V[:, 1]-g[1]) < 60) & (V[:, 2] > 890)]; V = V[s.rho(g, V[:, 0], V[:, 1]) < .93]
        t = np.linspace(0, 2*np.pi, 72, endpoint=False); k = np.concatenate([s.at(t, e) for e in (8., 11., 15., 20., 27., 36.)]); s.K = L.tps(np.c_[k, s.ray(k)], 2.); e = s.at(t, 0.); V = V[V[:, 2] < s.K(V[:, 0], V[:, 1])-2]   # продолжение двери над чашей
        # чаша = дверь минус (1-ρ²)·q, q = гладкий многочлен: кромка точно на эллипсе, дно без волн
        u, v = s.uv(V[:, 0], V[:, 1]); y = s.K(V[:, 0], V[:, 1])-V[:, 2]; A = s.mono(u, v)*(1-u*u-v*v)[:, None]; w = np.ones(len(V))
        for _ in range(12): s.q = np.linalg.lstsq(np.r_[A*w[:, None], .25*np.eye(A.shape[1])*(np.arange(A.shape[1]) > 5)[:, None]], np.r_[y*w, np.zeros(A.shape[1])], rcond=None)[0]; r = A@s.q-y; w = 1/np.sqrt(1+(r/.6)**2)
        s.V, s.r = V, r; print('чаша: центр %.1f %.1f, полуоси %.1f %.1f, наклон %.1f°, вершин %d, отход от BMW мм: сред. %.2f, макс. %.2f' % (*g[:4], np.degrees(g[4]), len(V), np.abs(r).mean(), np.abs(r).max()))
    @staticmethod
    def rho(p, x, z): c, n = np.cos(p[4]), np.sin(p[4]); u, v = (x-p[0])*c+(z-p[1])*n, -(x-p[0])*n+(z-p[1])*c; return np.sqrt((u/p[2])**2+(v/p[3])**2+1e-12)
    def uv(s, x, z): p = s.p; c, n = np.cos(p[4]), np.sin(p[4]); return ((x-p[0])*c+(z-p[1])*n)/p[2], (-(x-p[0])*n+(z-p[1])*c)/p[3]
    @staticmethod
    def mono(u, v): return np.stack([u**i*v**(n-i) for n in range(DEG+1) for i in range(n+1)], -1)
    def B(s, x, z): u, v = s.uv(x, z); return s.K(x, z)-(1-u*u-v*v)*(s.mono(np.clip(u, -1.3, 1.3), np.clip(v, -1.3, 1.3))@s.q)
    def dist(s, x, z):
        """примерное расстояние до кромки, снаружи плюс"""
        p = s.p; c, n = np.cos(p[4]), np.sin(p[4]); u, v = (x-p[0])*c+(z-p[1])*n, -(x-p[0])*n+(z-p[1])*c; r = np.sqrt((u/p[2])**2+(v/p[3])**2+1e-12); return (r-1)*r/np.sqrt((u/p[2]**2)**2+(v/p[3]**2)**2+1e-12)
    def at(s, t, e):
        """точки контура со сдвигом наружу e"""
        p = s.p; c, n = np.cos(p[4]), np.sin(p[4]); q = np.c_[np.cos(t)*p[2], np.sin(t)*p[3]]; m = unit(np.c_[np.cos(t)/p[2], np.sin(t)/p[3]]); q = q+m*e; return np.c_[q[:, 0]*c-q[:, 1]*n+p[0], q[:, 0]*n+q[:, 1]*c+p[1]]
    def ray(s, q, nor=False):
        r = [s.sk.ray(np.array([a, b, 1200.]), np.array([0, 0, -1.])) for a, b in q]; h = np.array([v[0][2] for v in r]); return (h, np.array([v[1] for v in r])) if nor else h
    def soft(s, x, z, w=3.6):
        K, B = s.K(x, z), s.B(x, z); e = .2; g = lambda f: np.stack([(f(x+e, z)-f(x-e, z))/(2*e), (f(x, z+e)-f(x, z-e))/(2*e)], -1); D = K-B; G = np.maximum(np.linalg.norm(g(s.K)-g(s.B), axis=-1), .12); t = D/G; d = s.dist(x, z); q = np.where(t > w, t, np.where(t < -w, 0, (np.clip(t, -w, w)+w)**2/(4*w)))*G
        return K-np.where(d < -14, D, np.where(d > 9, 0, q))
    def __call__(s, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); sh = x.shape; x, z = x.ravel(), z.ravel(); h = s.soft(x, z); d = s.dist(x, z); k = d > 6; b = ss((d-6)/7)
        if k.any(): h[k] = h[k]*(1-b[k])+b[k]*s.ray(np.c_[x[k], z[k]])
        return h.reshape(sh)
    def patch(s):
        t = np.linspace(0, 2*np.pi, 260, endpoint=False); O = s.at(t, 14.); ring = [s.at(np.linspace(0, 2*np.pi, 200), e) for e in (9.5, 6.5, 3.4, 0., -3.4, -8.)]; S = sheet(O, s, (), ring, 5., 1.2, e=.12); P = S['P'].reshape(-1, 3); d = s.dist(P[:, 0], P[:, 1]); k = d > 6; n = S['N'].reshape(-1, 3).copy(); u, i = np.unique(P[k][:, :2].round(4), axis=0, return_inverse=True); m = s.ray(u, True)[1]; b = ss((d[k]-6)/7)[:, None]; n[k] = unit(n[k]*(1-b)+m[i.ravel()]*b); S['N'] = n.reshape(S['N'].shape); S['P'] = S['P']+np.array([0, 0, .012]); return S, s.at(np.linspace(0, 2*np.pi, 400, endpoint=False), 13.4)
# --- ручка: система передней двери ---
CA, CB, POSE = np.array([1530, 1007, 955.]), np.array([2641, 1072, 945.]), np.array([.168827, -.039776, -.000737, .101472, -2.333995, -2.481534])
TURN = Ro.from_rotvec(POSE[:3]); rear = lambda X: TURN.inv().apply(X-CA-POSE[3:])+CB; front_ = lambda X: TURN.apply(X-CB)+CA+POSE[3:]
SEAT = [(1420, 999.5), (1421.3, 1003.5), (1424.3, 1007), (1428, 1009.4), (1432, 1011.3), (1440, 1014.3), (1448, 1016.4), (1456, 1018), (1464, 1019.3), (1480, 1021.4), (1500, 1023.6), (1530, 1026.5), (1560, 1029), (1580, 1030.7), (1595, 1031.6), (1604, 1031.7), (1612, 1031.1), (1620, 1029.7), (1628, 1027.4), (1634, 1024.6), (1638.4, 1021), (1640.5, 1017), (1640.8, 1013.5), (1639.7, 1009.8), (1637.2, 1006.2),
        (1633.6, 1003), (1628.5, 999.6), (1622, 995.7), (1612, 990.4), (1600, 984.8), (1585, 979), (1560, 972), (1500, 966), (1460, 968), (1444, 976), (1434, 983.2), (1427.6, 988), (1423.4, 992), (1420.9, 995.8)]   # контур в плане
CRV = dict(zc=[(1410, 998.6), (1420, 999.2), (1432, 1000.2), (1440, 1001.7), (1455, 1005.5), (1470, 1008.5), (1500, 1011), (1530, 1012.5), (1550, 1013.3), (1580, 1014.2), (1600, 1014.7), (1625, 1015.3), (1650, 1016)],     # главное ребро
           hc=[(1410, 944.), (1440, 953.), (1448, 955.1), (1456, 957), (1464, 958.7), (1480, 961.3), (1500, 964.1), (1530, 966.3), (1545, 966.6), (1560, 966.2), (1580, 964.7), (1590, 963.6), (1600, 962.1), (1610, 960.1), (1620, 957.6), (1632, 954), (1650, 948)],
           ku=[(1410, -.2), (1440, -.27), (1448, -.31), (1464, -.44), (1480, -.47), (1500, -.5), (1530, -.5), (1560, -.44), (1580, -.43), (1600, -.39), (1610, -.35), (1620, -.28), (1650, -.2)],                                  # наклон верхней грани
           kl=[(1410, -.12), (1448, -.1), (1464, -.04), (1480, .04), (1500, .08), (1530, .07), (1560, .06), (1580, .04), (1600, .01), (1650, 0)],                                                                              # наклон нижней грани
           zl=[(1410, 1001.6), (1420, 1000), (1430, 997.7), (1440, 995.2), (1450, 993.8), (1460, 993.2), (1470, 993.1), (1500, 994), (1530, 995.5), (1555, 997), (1600, 999.6), (1625, 1002.6), (1650, 1006.)],                                                                               # нижнее ребро
           ks=[(1410, 2.2), (1436, 2.), (1452, .8), (1470, .45), (1575, .45), (1600, 1.2), (1625, 3.), (1650, 3.)], re=[(1410, 7), (1422, 6.6), (1430, 5.4), (1438, 4.3), (1450, 3.5), (1600, 3.4), (1612, 4.), (1622, 5.5), (1634, 7.6), (1650, 8.)],
           hb=[(1410, 949), (1464, 949), (1480, 948.6), (1500, 948.6), (1530, 946.6), (1560, 944.3), (1580, 943.5), (1650, 943)], kb=[(1410, 0), (1470, 0), (1480, .05), (1500, .17), (1530, .45), (1560, .33), (1577, .2), (1650, .2)], zb=[(1410, 990), (1464, 990.2), (1480, 989.8), (1500, 990.6), (1530, 991.7), (1560, 992.8), (1580, 992.2), (1650, 992)])
class Grip:
    def __init__(s):
        import shapely; from shapely.geometry import Polygon; from scipy.interpolate import RectBivariateSpline
        s.c = {k: PchipInterpolator(*np.array(v, float).T) if k in ('ks', 're', 'kb') else sp(v, .12 if k[0] in 'zh' else .008) for k, v in CRV.items()}; q = s.loop(SEAT); s.out = q; A = Polygon(q); shapely.prepare(A)
        x, z = np.arange(1400, 1661, .5), np.arange(955, 1046, .5); X, Z = np.meshgrid(x, z, indexing='ij'); d = shapely.distance(shapely.points(X, Z), A.exterior)*np.where(shapely.contains_xy(A, X, Z), -1, 1); s.d = RectBivariateSpline(x, z, d, s=0)
    @staticmethod
    def loop(p, n=900):
        from scipy.interpolate import splprep, splev; p = np.array(p, float); p = np.vstack([p, p[:1]]); t, _ = splprep(p.T, s=len(p)*.03, per=1, k=3); return np.array(splev(np.linspace(0, 1, n, endpoint=False), t)).T
    def face(s, x, z):
        """лицевая высота: верхняя грань, нижняя грань, нижний скос"""
        g = {k: s.c[k](x) for k in ('zc', 'hc', 'ku', 'kl', 'zl', 'ks')}; t = z-g['zc']; h = S.smin(g['hc']+g['ku']*t, g['hc']+g['kl']*t, g['ks']); hl = g['hc']+g['kl']*(g['zl']-g['zc']); t = g['zl']-z; fl = hl-1.1*t-np.where(t > 0, .11*t*t, 0); return S.smin(h, fl, 1.2)
    def shell(s, X, grow=0.):
        x, z, h = X[:, 0], X[:, 1], X[:, 2]; e = .05; F = s.face(x, z); m = np.sqrt(1+((s.face(x+e, z)-F)/e)**2+((s.face(x, z+e)-F)/e)**2); return S.rmax((h-F)/m-grow, s.d.ev(np.clip(x, 1400, 1660), np.clip(z, 955, 1045))-grow, s.c['re'](x))
    def back(s, X):
        x, z, h = X[:, 0], X[:, 1], X[:, 2]; B = s.c['hb'](x)+s.c['kb'](x)*np.maximum(1010-z, 0); b = S.smax(B-h, s.c['zb'](x)-z, 1.); return S.smin(S.smin(b, x-1463.4+.35*(h-938), 6.), 1577.6-x+.35*(h-938), 6.)
    def __call__(s, X): return S.rmax(s.shell(X), s.back(X), 1.5)
    def foot(s, X): return S.rmax(s.shell(X, .5), np.minimum(X[:, 0]-1463.4, 1577.6-X[:, 0])-.5, 2.)
def handle(faces=26000):
    g = Grip(); D = S.mesh(g, (1416, 976, 914), (1645, 1036, 970), .8, faces); return g, D
def seal(b, g, to, box):
    """чёрная прокладка под лапами: тонкий слой над чашей, чуть шире лапы; строится в осях своей двери"""
    from scipy.interpolate import RectBivariateSpline
    lo, hi = box; x, z = np.arange(lo[0]-1, hi[0]+2, 1.), np.arange(lo[1]-1, hi[1]+2, 1.); X, Z = np.meshgrid(x, z, indexing='ij'); H = RectBivariateSpline(x, z, b(X, Z), s=0)
    def f(P):
        q = to(P); t = q[:, 1]-g.c['zc'](q[:, 0]); a = np.where(q[:, 0] < 1530, 4., 8.); th = 2.6*(1-ss((t-a)/8))-.6; u, v = np.clip(P[:, 0], x[0], x[-1]), np.clip(P[:, 1], z[0], z[-1]); m = np.sqrt(1+H.ev(u, v, dx=1)**2+H.ev(u, v, dy=1)**2); w = (P[:, 2]-H.ev(u, v))/m; return S.rmax(g.foot(q), np.maximum(w-th, -1.8-w), .5)
    return S.mesh(f, lo, hi, .8, 9000)
CAP = (1615., 1017., 14.6, 7.9, 1.5)   # центр, полуоси, наклон в градусах
def cap(g, H):
    """лючок замка на передней двери: крышка заподлицо с тонким зазором; -> ручка с вырезом, крышка, чёрное дно"""
    x0, z0, a, b, t = CAP; q = np.linspace(0, 2*np.pi, 160, endpoint=False); n, m = np.cos(np.radians(t)), np.sin(np.radians(t)); e = lambda k: np.c_[x0+np.cos(q)*(a+k)*n-np.sin(q)*(b+k)*m, z0+np.cos(q)*(a+k)*m+np.sin(q)*(b+k)*n]; F = lambda x, z: g.face(np.asarray(x, float), np.asarray(z, float))
    h = {k: v*1e-3 if k == 'P' else v for k, v in H.items()}; h = uph.punch(h, e(.55)*1e-3, (0, 1), lambda P: P[..., 2].mean(1) > .952, .0008); h['P'] = h['P']*1e3
    def rim(k0, s, d0=1.6):   # закруглённая кромка: s=+1 крышка (наружу от центра), -1 ручка
        X, V = [], []
        for f in np.linspace(0, np.pi/2, 6): p = e(k0-s*.35*(1-np.sin(f))); X.append(np.c_[p, F(*p.T)-.35*(1-np.cos(f))]); 
        p = e(k0); X.append(np.c_[p, F(*p.T)-d0]); X = np.stack(X); return X
    def band(X, s):
        c0 = np.r_[x0, z0, 940.]; V = np.gradient(X, axis=0); D = ruled(X, unit(V), True); return L.facing(D, lambda P: np.stack([s*(P[..., 0]-x0)/a**2, s*(P[..., 1]-z0)/b**2, .02+0*P[..., 0]], -1)) if s > 0 else L.facing(D, lambda P: np.stack([-(P[..., 0]-x0)/a**2, -(P[..., 1]-z0)/b**2, .02+0*P[..., 0]], -1))
    lid = L.cat(sheet(e(-.35), F, (), (), .6, 1., e=.05), band(rim(0., 1), 1)); edge = band(rim(.55, -1), -1); fl = sheet(e(1.2), lambda x, z: F(x, z)-1.5, (), (), 3., 1., e=.05); return h, lid, edge, fl
def main(c, O, ic):
    g, H = handle(); mv = lambda D, f, r=None: dict(P=f(D['P'].reshape(-1, 3)).reshape(D['P'].shape), N=(D['N'] if r is None else r.apply(D['N'].reshape(-1, 3)).reshape(D['N'].shape)))
    for k, skin, ids, obj in (('f', 737, R(736, 770), 'DoorF'), ('r', 668, R(668, 701), 'DoorB')):
        D = asm.smooth(c, ids, 4, True); D = {q: D[q] for q in ('P', 'N')}; E = dict(P=loc(D['P']), N=np.stack([D['N'][..., 0], D['N'][..., 2], -D['N'][..., 1]], -1)); n0 = np.array(RIM[k]).mean(0); m = E['P'].mean(1); near = (np.abs(m[:, 0]-n0[0]) < 190) & (np.abs(m[:, 1]-n0[1]) < 110) & (E['N'].mean(1)[:, 2] > .2) & (m[:, 2] > 850)
        b = Bowl(c, skin, {q: v[near] for q, v in E.items()}, RIM[k]); T, cut = b.patch(); Q = uph.punch(D, cut*1e-3, (0, 2), lambda P: -P[..., 1].mean(1) > .85); import doorin; Q, IN = doorin.build(c, L.cat(*({q: np.asarray(d[q], float) for q in ('P', 'N', 'uv')} for d in ({'uv': np.zeros(np.shape(Q['P'])[:2]+(2,)), **{q: v for q, v in Q.items() if v is not None}},))), k, D); two_(O, f'{obj}_%s_Paint', 'paint', Q, out(T)); [two_(O, f'{obj}_%s_'+('Paint' if a == 'paint_in' else 'Seal_In'), a, d) for a, d in IN.items()]
        f = k == 'f'; h = H if f else mv(H, rear, TURN.inv()); q = b.p; w = seal(b, g, (lambda P: P) if f else front_, ((q[0]-124, q[1]-52, 905), (q[0]+124, q[1]+52, 965)))
        if f: h, lid, edge, fl = cap(g, h); two_(O, f'{obj}_%s_Pull', 'paint', *(out(dict(P=q['P'], N=q['N'], uv=q['P'][..., :2])) for q in (h, lid, edge))); two_(O, f'{obj}_%s_Pull', 'lamp_seal', out(dict(P=fl['P'], N=fl['N'], uv=fl['P'][..., :2])))
        else: two_(O, f'{obj}_%s_Pull', 'paint', out(dict(h, uv=h['P'][..., :2])))
        two_(O, f'{obj}_%s_Pull', 'lamp_seal', out(dict(w, uv=w['P'][..., :2])))
def two_(O, name, mat, *D):
    Z = {q: np.concatenate([d[q] for d in D]) for q in ('P', 'N')}; Z['uv'] = Z['P'][..., (0, 2)].copy(); O.add(name % 'L', mat, Z); O.add(name % 'R', mat, L.mirror(Z))
