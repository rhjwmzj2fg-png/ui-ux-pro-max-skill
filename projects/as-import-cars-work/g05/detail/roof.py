# Потолок: обшивка одной гладкой поверхностью (по лучам в деталь BMW 433, без её рваных ниш), козырьки, ручки, решётки микрофонов, задние лампы, рамка люка.
import numpy as np, lib as L, geo, shapely, ohc
from scipy import ndimage as nd
from scipy.interpolate import RectBivariateSpline, PchipInterpolator, RBFInterpolator
from shapely.geometry import Polygon, LineString
TAKES = (433,); DEPS = ('geo', 'ohc'); m = .001; R = L.rnd; A = lambda *p: np.array(p, float)
# местные оси: u = -y (влево), v = -x (вперёд), h = -z (вниз, к зрителю); всё в мм
RF = (np.zeros(3), np.array([[0, -1, 0], [-1, 0, 0], [0, 0, -1.]])); put = lambda D: L.put(dict(P=D['P']*m, N=D['N'], uv=D['uv']*m), RF); w2 = lambda x, y: np.stack([-np.asarray(y, float)*1e3, -np.asarray(x, float)*1e3], -1)
MASK = [(1.146, 1.43, .0, .112), (1.405, 1.662, .463, .578), (2.205, 2.512, .463, .585), (1.385, 1.45, .382, .446), (2.46, 2.99, .487, .537)]   # x0, x1, |y|0, |y|1: ниши и рваные места
VX0 = lambda y: np.interp(y, [0, .24, .30, .36, .44, .50, .58], [1.135, 1.15, 1.16, 1.17, 1.19, 1.20, 1.20]); VX1 = lambda y: np.interp(y, [0, .22, .28, .58], [1.39, 1.388, 1.364, 1.364])     # ниша козырька: перед и зад
def plate_fit(Z, W, mu, wx=None):
    """гладкая пластина по данным Z с весом W на сетке: пустоты затягиваются сами, края свободны; wx > 1: сильнее гладко вдоль x"""
    import scipy.sparse as sp; from pypardiso import spsolve
    n, k = Z.shape; wx = np.ones((n, k)) if wx is None else wx; d2 = lambda q: sp.diags([1., -2., 1.], [0, 1, 2], shape=(q-2, q)); d1 = lambda q: sp.diags([-1., 1.], [0, 1], shape=(q-1, q)); I = lambda q: sp.identity(q)
    a, b, c = sp.kron(d2(n), I(k)), sp.kron(I(n), d2(k)), sp.kron(d1(n), d1(k)); M = (a.T@sp.diags(wx[1:-1].ravel())@a+b.T@b+2*c.T@sp.diags(np.sqrt(wx[1:, 1:]).ravel())@c)*mu+sp.diags(W.ravel()+1e-9); return spsolve(sp.csr_matrix(M), (W*np.nan_to_num(Z)).ravel()).reshape(n, k)
def field(car, s=.005):
    """высота обшивки z(x, |y|) без ниш, мм"""
    sk, sr = L.Skin(car.smooth(433, k=4)), L.Skin(car.raw(433)); xs = np.arange(1.075, 3.3701, s); ys = np.arange(-.690, .6901, s); Z = np.full((len(xs), len(ys)), np.nan); h = len(ys)//2
    for i, x in enumerate(xs):
        for j, y in enumerate(ys[h:]):
            q = [(sr if .4425 < y < .515 and x > 1.42 else sk).ray(A(x, y*g, 1.25), A(0, 0, 1)) for g in (1, -1)]; q = [p[2]*1e3 for p, n in q if p is not None and n[2] < -.12]
            if q: Z[i, h+j] = Z[i, h-j] = np.mean(q)
    X, Y = np.meshgrid(xs, np.abs(ys), indexing='ij'); zs = np.roll(Z, 1, 1); zs[:, :h] = zs[:, :h:-1]; k = (X > 1.168) & (X < 1.392) & (Y > .572) & (Y < .625); Z = np.where(k, zs, Z); ok = np.isfinite(Z) & ~((X > 1.440) & (X < 2.609) & (Y < .388)) & ~((X > VX0(Y)) & (X < VX1(Y)) & (Y < .5725))
    for a, b, c, d in MASK: ok &= ~((X > a) & (X < b) & (Y > c) & (Y < d))
    ok = nd.binary_erosion(ok, iterations=1, border_value=1); W = ok*np.where(X > 2.62, .012, np.where((X < 1.42) | (Y > .43), .8, .04)); Z = np.where(ok, Z, 0)
    for a, b in ((1.400, 1.670), (2.195, 2.645)):         # вдоль ручек сечение обшивки почти постоянно
        i0, i1 = int(round((a-xs[0])/s)), int(round((b-xs[0])/s)); k = (Y[0] > .46) & (Y[0] < .60) & ok[i0] & ok[i1]
        for i in range(i0+1, i1): t = (i-i0)/(i1-i0); q = k & ~ok[i]; Z[i, q] = (Z[i0]*(1-t)+Z[i1]*t)[q]; W[i, q] = .02
    # обшивка подходит к консоли вровень с её краем (плоскость w = -6.5 рамки консоли); передняя кромка козырька снята по фото (4) и (8)
    c, q = ohc.OC[1][0:3], ohc.OC[0]; sa, ca = ohc.OC[1][2][0], -ohc.OC[1][2][2]; zc = q[2]+(sa*(X-q[0])+.0065)/ca; vc = (-ca*(X-q[0])-sa*(zc-q[2]))*1e3; E = Polygon(ohc.sym(ohc.OUT)); shapely.prepare(E); d = shapely.distance(E.exterior, shapely.points(Y*1e3, vc)); ins = shapely.contains_xy(E, Y*1e3, vc); k = np.where(ins, d < 7, d < 10)*np.clip((vc+110)/45, 0, 1); Z = np.where(k > 0, zc*1e3, Z); W = np.where(k > 0, k, W)
    k = (np.abs(X-1.215) < s*.6) & (Y > .15) & (Y < .50); Z = np.where(k, 1542.5, Z); W = np.where(k, .3, W); st = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); wx = 1+260*st((X-1.44)/.08)*st((3.02-X)/.10)*st((Y-.395)/.03)*st((.585-Y)/.02); G = plate_fit(Z, W, .45, wx); G = (G+G[:, ::-1])/2; return xs, ys, G
def surface(car):
    import os, hashlib; import car as C
    k = hashlib.sha1((open(__file__).read().split('def surface')[0]).encode()).hexdigest()[:10]; f = os.path.join(C.X, 'cache', 'roofz-%s.npz' % k)
    if os.path.exists(f): z = np.load(f); a = z['x'], z['y'], z['z']
    else: a = field(car); np.savez(f, x=a[0], y=a[1], z=a[2])
    S = RectBivariateSpline(*a, kx=3, ky=3); h = lambda u, v: -S.ev(-np.asarray(v, float)*m, -np.asarray(u, float)*m); f = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
    def G(u, v):                                   # h(u, v), мм; вдоль люка две складки с полочкой между ними (фото 10)
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a, q, r = np.abs(u), np.sign(u), h(u, v); w = f((a-435)/5)*f((465-a)/5)*f((-v-1462)/50)*f((2960+v)/80)
        if not np.any(w > 0): return r
        b, c = h(437*q, v), h(463*q, v); return r+w*(b+(c-b)*(.5*f((a-440)/8)+.5*f((a-452.5)/8.5))-r)
    return G

sm = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); side = lambda P, g: L.ccw(np.asarray(P, float)*[g, 1]); buf = ohc.buf
def lay(D, g): return put(L.drape(D, g, 1e-2))
def pl(p, g, h=0., z0=-6., bev=.6, holes=(), step=2.4, seg=4, hb=None, hz0=None): return lay(L.plate(L.dense(L.ccw(p), min(step, 6.)), h, z0, bev, [L.dense(L.ccw(q), min(step, 6.)) for q in holes], hb, step, seg, hz0), g)
def spl(P, n): return L.spline(np.asarray(P, float), n)
# ---- козырёк слева: ниша и сама подушка (по фото 4, проверено по фото 8)
NI = A((126, -1168), (126, -1230), (126.5, -1290), (127, -1325), (129, -1345), (132, -1357), (137, -1366), (145, -1373), (156, -1377), (170, -1379), (191, -1379), (215, -1378), (241, -1376), (256, -1374), (268, -1372.8), (293, -1372.5), (318, -1373), (381, -1375.5), (444, -1379), (482, -1382.5), (508, -1386), (528, -1388.5), (543, -1385), (552, -1377), (558, -1366), (561, -1350), (562.5, -1330), (566, -1302), (571, -1272), (573, -1248), (570, -1222), (560, -1195), (545, -1177), (525, -1169), (500, -1168))
VI = A((136.3, -1246), (136.2, -1270), (136, -1300), (135.5, -1332), (137.5, -1351), (143.5, -1363), (154, -1370), (170, -1373), (220, -1374), (280, -1374), (347, -1373.5), (425, -1373.5), (490, -1375.5), (524, -1376), (541, -1372.5), (550, -1364), (554, -1351), (556, -1332), (559.5, -1304), (564, -1277), (564.5, -1264), (559, -1254.5), (549, -1250.5), (538, -1249), (530, -1243.5), (527, -1233.5), (520.5, -1224), (507, -1220), (470, -1218), (428, -1215.5), (383, -1212.8), (345, -1210.8), (300, -1209.3), (262, -1208.3), (248, -1210.5), (238, -1216), (233.8, -1223), (233, -1232), (229, -1237), (221, -1238), (201, -1238), (194.5, -1235.5), (192, -1229), (190.5, -1218.5), (185.5, -1211.5), (174, -1208.6), (160, -1208.6), (147.5, -1212.2), (139.5, -1220.5), (136.8, -1232))
Fv = lambda u, v: (lambda x, y: -(1544.7+134.3*x-50*y+96.9*y*y-104*x*x))(-np.asarray(v, float)*m-1.29, np.abs(np.asarray(u, float))*m-.35)      # лицо козырька: почти плоскость, снята по парам фото 4+9 и 4+8
def visor(O, G, g, n):
    p = spl(np.vstack([VI, VI[:1]]), 420)[:-1]; nt = lambda q: (np.abs(np.abs(q[:, 0])-213) < 27) & (q[:, 1] > -1246); fr = lambda q: q[:, 1] > -1250; bev = lambda q: np.where(nt(q), 2.4, np.where(fr(q), 5.5, np.where(q[:, 1] < -1335, 9.5, 7.5))); bev2 = lambda q: nd.gaussian_filter1d(bev(q), 5, mode='wrap')
    o = 'Visor_'+n; O.add(o, 'roof', lay(L.plate(side(p, g), 0, -14, bev2, (), None, 5, 6), Fv))
    F6 = lambda u, v: Fv(u, v)-6.4; ax = lambda a, b, r, k=14: L.sweep(np.c_[np.linspace(a, b, 6)*g, np.full(6, -1229.5), F6(np.linspace(a, b, 6)*g, np.full(6, -1229.5))], L.circle(r, k), (0, 0, 1)); O.add('Visor_Clip_'+n, 'plastic', put(ax(187, 238, 2.7)), put(ax(222.5, 238, 4.6)), put(ax(187, 197, 4.6)))
    t = np.radians(np.linspace(-20, 200, 26)); c = A(210*g, -1229.5); z = float(F6(*c)); ring = np.c_[np.full(26, c[0]), c[1]+np.cos(t)*5.6, z+np.sin(t)*6.4]; ring = np.vstack([[c[0], c[1]+6.2, z-14], ring, [c[0], c[1]-6.2, z-14]]); O.add('Visor_Clip_'+n, 'satin_silver', put(L.sweep(ring, L.rnd([(-.9, -5.5), (.9, -5.5), (.9, 5.5), (-.9, 5.5)], .7, 3), (g, 0, 0))))
    O.add('Visor_Clip_'+n, 'plastic', pl(side(L.rect(32, 26, 8, (543, -1231)), g), Fv, -9, -18, 2.5))
# ---- ручки: h вдоль нормали к обшивке; ниша глубокая у верхней кромки и сходит на нет к двери
HR = dict(top=A((534, -2463), (504, -2462), (484, -2455.5), (474, -2445), (468, -2422), (465.5, -2398), (465, -2361), (465, -2325), (465.5, -2289), (467, -2272), (469.5, -2258), (475, -2244), (485, -2234.5), (502, -2229), (534, -2227)), y0=-2452, y1=-2241, e=4)
HF = dict(top=A((536, -1636), (506, -1629), (487, -1621), (476, -1606), (471.5, -1589), (468.5, -1553), (467.5, -1515), (469.5, -1476), (476, -1447), (489, -1429), (508, -1419), (536, -1414)), y0=-1621, y1=-1431, e=3)
def niche(H, deep=23.):
    top = spl(H['top'], 160); ln = LineString(top); P = Polygon(top); shapely.prepare(P); lo = H['top'][0][0]
    def d(u, v): u, v = np.abs(np.asarray(u, float)), np.asarray(v, float); q = shapely.points(u, v); return deep*sm((lo-u)/52)*sm(shapely.distance(ln, q)/9.5)*shapely.intersects(P, q)
    return top, d
def handle(O, G, H, g, n):
    v0, v1 = H['y0'], H['y1']; w = 32.; vm = (v0+v1)/2
    out = spl([(520, v0), (510, v0+.2), (500, v0+.8), (490, v0+3.6), (481, v0+9.5), (474, v0+19), (470.3, v0+34), (468.8, v0+58), (468.4, vm), (468.8, v1-58), (470, v1-33), (473.2, v1-18), (480, v1-8.4), (490, v1-3), (501, v1-.7), (512, v1), (523, v1)], 400); inn = np.vstack([R(A((519, v0+w), (497, v0+w+4.5), (484.5, v0+w+13), (482.6, vm), (484.8, v1-w-14), (498, v1-w-5), (522, v1-w)), [0, 9, 13, 200, 13, 9, 0], 14)])
    N = 170; q = np.linspace(0, 1, N); a = lambda P, K: (lambda e: np.c_[np.interp(K, e, P[:, 0]), np.interp(K, e, P[:, 1])])(np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/np.linalg.norm(np.diff(P, axis=0), axis=1).sum())
    lo, li = np.linalg.norm(np.diff(out, axis=0), axis=1).sum(), np.linalg.norm(np.diff(inn, axis=0), axis=1).sum(); so = np.interp(q, [0, .2, .8, 1], [0, 66/lo, 1-66/lo, 1]); si = np.interp(q, [0, .2, .8, 1], [0, 40/li, 1-40/li, 1]); k = 21; ker = lambda t: np.convolve(np.pad(t, k//2, mode='reflect', reflect_type='odd'), np.ones(k)/k, 'valid'); Po, Pi = a(out, ker(so)), a(inn, ker(si)); d = Pi-Po; wd = np.linalg.norm(d, axis=1); d /= wd[:, None]
    fade = sm((q-.13)/.10)*sm((.87-q)/.10); lin = np.minimum(np.arange(N), N-1-np.arange(N))*1.; e = np.minimum(np.r_[0, np.cumsum(np.linalg.norm(np.diff((Po+Pi)/2, axis=0), axis=1))], 1e9); e = np.minimum(e, e[-1]-e); drop = np.where(e < 2.2, 2.2-np.sqrt(np.maximum(2.2**2-(2.2-np.minimum(e, 2.2))**2, 0)), 0); X = []
    for t, h, gr in ((0, -17, 0), (0, -5.5, 0), (.25, -3.4, 0), (.9, -1.7, 0), (2., -.1, 0), (3.2, 1.2, 0), (3.9, 1.9, 0), (4.35, 2.3, -.35), (4.7, 2.5, -1.5), (5.3, 2.8, -2.7), (6.0, 3.1, -2.7), (6.6, 3.3, -1.5), (7.0, 3.5, -.35), (7.6, 3.8, 0), (.4, 4.1, 0), (.7, 4.1, 0), (-2.6, 3.9, 0), (-1.5, 3.4, 0), (-.7, 2.5, 0), (-.2, 1.2, 0), (0-1e-6, -.6, 0), (0-1e-6, -15, 0)):
        t = np.full(N, t) if t == 0 or t >= .75 else (7.6+(wd-10.2)*(t/1.0) if t > 0 and t in (.4, .7) else (wd+t if t < 0 else np.full(N, t))); hh = h+gr*fade if h > -12 else np.full(N, h*1.); foot = (1-fade)*np.clip((h+3)/6, 0, 1)*1.6; X.append(np.c_[Po+d*np.minimum(t, wd)[:, None], np.maximum(hh-foot-drop*(h > -12), -17)])
    X = np.array(X); c = X.copy(); X = np.concatenate([np.dstack([c[:, :1, :2], np.minimum(c[:, :1, 2:], -16)]), c, np.dstack([c[:, -1:, :2], np.minimum(c[:, -1:, 2:], -16)])], 1); X[..., 0] *= g
    D = L.facing(L.autosmooth(L.subdiv(L.surf(X), 1), 38.), lambda q: q-[495*g, vm, -30]); O.add('Handle_'+n, 'grip', lay(D, G))
def hook(O, G, dep, g, n):
    Gn = lambda u, v: G(u, v)-dep(u, v); c = A(499, -2300.5); O.add('Handle_'+n, 'grip', pl(side(R([(c[0]-6, c[1]-5.4), (c[0]+7, c[1]-4.2), (c[0]+7, c[1]+4.2), (c[0]-6, c[1]+5.4)], [4, 1.6, 1.6, 4], 5), g), Gn, 9, -2, 1.4, step=1.)); O.add('Handle_'+n, 'grip', pl(side(L.rect(4.4, 11.5, 1.8, (c[0]+7.6, c[1])), g), Gn, 11.5, 4, 1.2, step=1.))
# ---- микрофоны спереди: серебристый корпус со щелями
MB = A((414.5, -1435.7), (425.5, -1437), (432.5, -1403), (429, -1398.5), (413.5, -1397.5), (409.5, -1402), (412, -1431))
def mic(O, G, g, n):
    top = A((434, -1444), (424, -1444), (409, -1443), (405, -1438), (403, -1420), (401, -1402), (403.5, -1393.5), (409, -1391), (434, -1390.5)); ln = LineString(top); P = Polygon(top); shapely.prepare(P)
    dep = lambda u, v: (lambda a, q: 8.5*sm((433-a)/30)*sm(shapely.distance(ln, q)/4.5)*shapely.intersects(P, q))(np.abs(np.asarray(u, float)), shapely.points(np.abs(np.asarray(u, float)), np.asarray(v, float)))
    F = lambda u, v: G(u, v)-np.interp(np.abs(u), [409, 432], [4.6, -.8]); o = 'Mic_'+n; b = R(MB, [4, 3, 0, 5, 5, 0, 4], 6); i0 = np.array(Polygon(b).buffer(-1.5).exterior.coords)[:-1]; i1 = R(A((415.3, -1429.5), (423, -1430), (426.3, -1404.5), (414.8, -1404)), 1.6, 5); i1 = np.array(Polygon(i1).exterior.coords)[:-1]
    sl = [L.ccw(R([(416.4+d, v-.6), (423.6+d*-2., v-.6), (423.6+d*-2., v+.6), (416.4+d, v+.6)], .55, 4)) for v, d in [(-1426.2+2.2*i, -.1*i) for i in range(9)]]
    a0 = L.resample(np.vstack([L.ccw(i0), L.ccw(i0)[:1]]), .8)[:-1]; k = np.argmin(np.linalg.norm(a0-L.ccw(i1).mean(0)-[0, 16], axis=1)); a0 = np.roll(a0, -k, 0); q = L.ccw(i1); q = L.resample(np.vstack([q, q[:1]]), .4)[:-1]; q = np.roll(q, -np.argmin(np.linalg.norm(q-q.mean(0)-[0, 14], axis=1)), 0); a1 = np.array([q[int(round(t*len(q))) % len(q)] for t in np.linspace(0, 1, len(a0), endpoint=False)])
    rows = [np.c_[(a0*(1-t)+a1*t)*[g, 1], np.full(len(a0), h)] for t, h in ((0, 0), (.06, -.12), (.25, -.75), (.8, -3.1), (1, -4.0))]; D = L.facing(L.surf(np.array(rows), cv=True), (0, 0, 1)); O.add(o, 'satin_silver', lay(D, F))
    O.add(o, 'satin_silver', pl(side(b, g), F, 0, -9, .9, [side(i0, g)], 1.2, hb=.001)); O.add(o, 'satin_silver', pl(side(np.array(Polygon(i1).buffer(.6).exterior.coords)[:-1], g), F, -4.0, -5, .001, [side(q, g) for q in sl], 1.0, hb=.2)); O.add(o, 'black', pl(side(np.array(Polygon(i1).buffer(.8).exterior.coords)[:-1], g), F, -7.5, -9, .3, step=4)); O.add(o, 'satin_silver', pl(side([(419.2, -1428.5), (420.4, -1428.5), (421.0, -1405.5), (419.8, -1405.5)], g), F, -4.0, -6, .2, step=2)); return np.array(P.exterior.coords)[:-1], dep, np.array(Polygon(b).buffer(-.6).exterior.coords)[:-1]
# ---- задние лампы для чтения
LH = []
def lamp(O, G, g, n):
    c, a = A(501.2, -2552.5), np.radians(3.2); e = A(np.sin(a), np.cos(a)); f = A(np.cos(a), -np.sin(a)); M = lambda P: side(c+np.asarray(P, float)[:, :1]*f+np.asarray(P, float)[:, 1:]*e, g); F = lambda u, v: G(u, v)+np.interp(np.abs(u), [486, 516], [-2.6, 2.6]); o = 'Lamp_R'+n
    fr = R([(-14.2, -44), (-9, -50), (14.2, -48.5), (13.6, 46), (8.5, 49.5), (-11, 49.5), (-14.2, 44)], [6, 6, 5, 5, 3, 3, 6], 6); wi = R([(-10.6, -41.5), (9.8, -41.5), (9.8, 42), (-10.6, 42)], [4, 4, 4, 4], 5)
    LH.append(M(np.array(Polygon(fr).buffer(.7).exterior.coords)[:-1])); O.add(o, 'grip', pl(M(fr), F, 0, -12, 1.5, [M(wi)], 1.6, hb=.9)); O.add(o, 'black', pl(M(L.rect(26, 88, 3)), F, -5.5, -7, .3, step=6))
    for y0, y1, k in ((-41, -26.3, -1), (25.6, 41.5, 1)): O.add(o, 'plastic', pl(M(R([(-10, y0), (9.2, y0), (9.2, y1), (-10, y1)], [3.4 if k < 0 else .5, 3.4 if k < 0 else .5, .5 if k < 0 else 3.4, .5 if k < 0 else 3.4], 5)), F, -1.4, -6, .7, step=2))
    for y in (-25.3, 24.6): O.add(o, 'satin_silver', pl(M(L.rect(19.6, 1.1, 0, (-.4, y))), F, -.9, -5, .3, step=2))
    O.add(o, 'lamp_lens', pl(M(L.rect(19.4, 47.6, 1.2, (-.4, -.35))), F, -2.0, -6, .8, step=2)); [O.add(o, 'lamp_hot', pl(M(L.rect(11.5, 13.5, 3.4, (-.4, y))), F, -1.85, -4, .3, step=2)) for y in (-11.8, 11.2)]
    for y, S in ((-33.6, ohc.RAY), (33.4, ohc.CAB)):
        S2 = [(np.asarray(p)*.95, w) for p, w in S]; q = shapely.unary_union([LineString(-np.asarray(p)).buffer(w/2, quad_segs=5) if w else Polygon(-np.asarray(p)) for p, w in S2]); q = q.geoms if hasattr(q, 'geoms') else [q]
        for s in q: O.add(o, 'print', lay(L.flat(M(np.array(s.exterior.coords)[:-1]+[0, y]), -1.25, [M(np.array(h.coords)[:-1]+[0, y]) for h in s.interiors]), F))
# ---- проём люка
def pano(O, G, OP):
    """стенки проёма: спереди и сзади ткань и уплотнитель, по бокам серебристая полоса и направляющие"""
    p = L.resample(np.vstack([OP, OP[:1]]), 6.)[:-1]; o = 'Roof_Liner_Pano'
    for sg in (-1, 1):
        c = p[p[:, 1] < -2540] if sg < 0 else p[p[:, 1] > -1510]; c = c[np.argsort(np.arctan2(c[:, 0], sg*(c[:, 1]+(2500 if sg < 0 else 1550))))]; T = L.unit(np.gradient(c, axis=0)); nn = np.c_[-T[:, 1], T[:, 0]]; nn *= np.sign((nn*(c-[0, -2025])).sum(1))[:, None]; z = G(c[:, 0], c[:, 1])
        e = 1.; Gn = L.unit(np.c_[-(G(c[:, 0]+e, c[:, 1])-G(c[:, 0]-e, c[:, 1]))/2, -(G(c[:, 0], c[:, 1]+e)-G(c[:, 0], c[:, 1]-e))/2, np.ones(len(c))]); b0 = np.c_[c, z]; X2 = b0-Gn*12.5; wf = sm((sg*(c[:, 1]+(2580 if sg < 0 else 1487)))/36); wall = lambda R, mat, k=slice(None), soft=False: O.add(o, mat, put(L.facing(L.surf(np.array([r[k] for r in R]), cv=False), lambda q: np.c_[-q[:, 0], -2025-q[:, 1], 0*q[:, 0]])))
        at = lambda a, h, s=6.: X2+np.c_[nn*(a+s*(1-wf))[:, None], np.full(len(c), 12.5-h)]; roll = [b0-Gn*5., b0-Gn*9., X2]
        if sg < 0: k = np.abs(c[:, 0]) < 357; full = roll+[at(.8, 22), at(2.2, 36), at(4, 50), at(7, 64)]; wall(full, 'roof', k); k1 = c[:, 0] < -352; k2 = c[:, 0] > 352; [wall(full, 'plastic', q) for q in (k1, k2)]
        else:
            wall(roll+[at(.3, 14), at(4, 15.5)], 'roof'); wall([at(4, 15.5), at(9, 16.5), at(9, 31), at(5.5, 31.6)], 'black')
            t = np.radians(np.linspace(-70, 70, 9)); wall([at(6, 31)]+[at(5.6-3.0*np.cos(x)**.6, 43+12.2*np.sin(x)/np.sin(np.radians(70))) for x in t]+[at(6, 55.4)], 'plastic'); wall([at(6, 55.4), at(8, 56), at(8, 60), at(3.5, 60.5), at(3.5, 73)], 'black')
    v = np.linspace(-1452, -2599, 90); z = G(np.full(90, 381.), v); z = np.polyval(np.polyfit(v, z, 4), v)
    for g in (1, -1):
        def strip(pts, mat, soft=()):
            Q = np.array([np.c_[np.full(90, (381+a)*g), v, z-h] for a, h in pts]); O.add(o, mat, put(L.facing(L.loft(Q, soft, closed=False), lambda q: np.c_[-q[:, 0], 0*q[:, 0], np.full(len(q), 120.)])))
        strip([(4, .9), (-1.3, 1.0), (-2.0, 1.6), (-2.0, 4.1), (-1.5, 4.7), (.3, 4.8)], 'satin_silver', (1, 2, 3, 4)); strip([(.3, 4.8), (.6, 5.0), (.3, 5.3)], 'black'); strip([(.3, 5.3), (-1.2, 5.4), (-1.5, 5.8), (-.4, 9.4), (0, 9.8), (2.5, 9.9)], 'satin_graphite', (1, 2, 3, 4)); strip([(2.5, 9.9), (5, 10), (5, 11.4), (1, 11.5)], 'black')
        strip([(1, 11.5), (-1.4, 11.7), (-2.1, 12.4), (-2.0, 14.6), (-1.2, 15.3), (2, 15.5)], 'plastic_smooth', (1, 2, 3, 4)); strip([(2, 15.5), (5, 15.8), (5, 18.4), (1, 18.6)], 'black')
        strip([(1, 18.6), (-1, 18.9), (-2.2, 20.2), (-2.8, 24), (-2.4, 30), (-.8, 36), (.4, 39.2), (3, 40)], 'plastic', (1, 2, 3, 4, 5, 6)); strip([(3, 40), (6, 40.4), (6, 45), (3, 45.4)], 'black'); strip([(3, 45.4), (1.4, 46), (1.0, 47.4), (1.6, 52), (3, 53), (7, 53.4)], 'plastic', (1, 2, 3, 4)); strip([(7, 53.4), (9, 54), (9, 74)], 'black')
def label(O, G):
    c = A((-301.8, -1311.5), (-398, -1313.6), (-401.2, -1231.5), (-305.8, -1229.6)); n = 22; a = np.linspace(0, 1, n); A_, B_ = np.meshgrid(a, a, indexing='ij'); q = ((1-A_)*(1-B_))[..., None]*c[0]+(A_*(1-B_))[..., None]*c[1]+(A_*B_)[..., None]*c[2]+((1-A_)*B_)[..., None]*c[3]; X = np.dstack([q, Fv(q[..., 0], q[..., 1])+.25]); D = L.facing(L.surf(X, uv=np.dstack([A_, 1-B_])), (0, 0, 1)); D['uv'] = D['uv']/m; O.add('Visor_R', 'label', put(D))
def corner(car, O, G, ed):
    """обшивка у верха передней стойки доходит до накладки 837 и уходит под неё"""
    b = max(L.borders(car.raw(837)), key=lambda q: len(q[0])); P = b[0]; i = np.argmin(np.linalg.norm(P-A(1.114, -.6145, 1.5248), axis=1)); P = np.roll(P, -i, 0); j = np.argmin(np.linalg.norm(P-A(1.2143, -.6619, 1.4675), axis=1)); P = P[:j+1] if j < len(P)/2 else P[j:][::-1]; T = L.resample(L.spline(L.resample(P, .006, False), 160), .003, False)
    h = lambda uv: np.c_[-uv[:, 1]*m, -uv[:, 0]*m, -G(uv[:, 0], uv[:, 1])*m]; e = L.resample(np.array(Polygon(ed).buffer(-9.).exterior.coords)[:-1], 2., True); e = e[(e[:, 0] > 480) & (e[:, 1] < -1090) & (e[:, 1] > -1260)]; E3 = h(e); k = np.array([np.argmin(np.linalg.norm(E3-p, axis=1)) for p in T]); E = nd.gaussian_filter1d(E3[k], 6, axis=0, mode='nearest'); uv = np.c_[-E[:, 1], -E[:, 0]]/m; E = h(uv); s = .5
    nr = L.unit(np.c_[(G(uv[:, 0], uv[:, 1]+s)-G(uv[:, 0], uv[:, 1]-s))/(2*s), (G(uv[:, 0]+s, uv[:, 1])-G(uv[:, 0]-s, uv[:, 1]))/(2*s), -np.ones(len(uv))]); nr = np.where((nr[:, 2] > 0)[:, None], -nr, nr); tn = L.unit(np.gradient(T, axis=0)); w = L.unit(T-E); w = L.unit(w-nr*(w*nr).sum(1)[:, None]); d = np.array([.57, .25, .78]); d = L.unit(d-tn*(tn@d)[:, None]); q = L.unit(np.cross(tn, d)); q = q*np.sign((q*(A(1.6, 0, 1.1)-T)).sum(1))[:, None]     # d: торец накладки смотрит в сторону потолка, q: лицом в салон
    A0, B0 = E+nr*.00012, T-d*.011-q*.0011; ln = np.linalg.norm(B0-A0, axis=1)[:, None]; t = np.linspace(0, 1, 14)[:, None, None]; X = (2*t**3-3*t**2+1)*A0+(t**3-2*t**2+t)*w*ln+(-2*t**3+3*t**2)*B0-(t**3-t**2)*d*ln*.8; X = nd.gaussian_filter1d(X, 2., axis=1, mode='nearest'); D = L.facing(L.surf(X), A(1.6, 0, 1.1)-T.mean(0)); O.add('Roof_Liner', 'roof', dict(D, uv=D['P'][..., :2])); F = L.mirror(dict(P=D['P'], N=D['N'], uv=D['P'][..., :2])); O.add('Roof_Liner', 'roof', F)
def main(car, O, ic):
    G = surface(car); B = sorted(L.borders(car.raw(433)), key=lambda q: -np.linalg.norm(np.diff(q[0], axis=0), axis=1).sum()); ed = Polygon(w2(*B[0][0][:, :2].T)).buffer(0); ed = max(ed.geoms, key=lambda q: q.area) if hasattr(ed, 'geoms') else ed; ed = np.array(ed.buffer(-2.5).buffer(2.5, quad_segs=4).exterior.coords)[:-1]; OP = np.array(Polygon(L.ccw(w2(*B[1][0][:, :2].T))).buffer(-36, join_style=2).buffer(36, quad_segs=9).exterior.coords)[:-1]; OP = L.ccw(L.dedup(OP) if hasattr(L, 'dedup') else OP)
    E = buf(ohc.sym(ohc.OUT), .6); W = (np.c_[E, np.full(len(E), -6.5)]*m)@ohc.OC[1]+ohc.OC[0]; con = w2(W[:, 0], W[:, 1]); H1 = np.array(Polygon(OP).buffer(28, quad_segs=6).exterior.coords)[:-1]; ni = spl(np.vstack([NI, NI[:1]]), 300)[:-1]; pat, holes = [], [side(ni, 1), side(ni, -1), con, H1]
    for g, n in ((1, 'L'), (-1, 'R')):
        visor(O, G, g, n); lamp(O, G, g, n); q, dep, cut = mic(O, G, g, n); pat.append((side(q, g), dep, 1.6, [side(cut, g)]))
        for H, k in ((HF, 'F'), (HR, 'R')): top, dep = niche(H); pat.append((side(top, g), dep, 2.6, ())); handle(O, G, H, g, k+n); H is HR and hook(O, G, dep, g, k+n)
    pat += [(L.ccw(A((434*g, -1462), (434*g, -2962), (464*g, -2962), (464*g, -1462))), lambda u, v: 0*np.asarray(u, float), 1.6, ()) for g in (1, -1)]; holes += [p[0] for p in pat]+LH; LH.clear()
    def hb(p):
        c = p.mean(0)
        if np.linalg.norm(c-con.mean(0)) < 30: return np.full(len(p), 4.)
        if c[1] > -1330 and c[1] < -1240 and abs(c[0]) > 200: return nd.gaussian_filter1d(np.interp(p[:, 1], [-1240, -1185], [5.5, 8.6]), 6, mode='wrap')
        if c[1] < -2495 and c[1] > -2610: return np.full(len(p), 2.2)
        return np.full(len(p), .001)
    O.add('Roof_Liner', 'roof', pl(ed, G, 0, -14, 4.5, holes, 9., 5, hb, -9)); [O.add('Roof_Liner', 'roof', lay(L.gridfill(L.dense(L.ccw(p), 6.), hl, st) if len(p) > 4 else L.facing(L.surf(np.dstack(np.broadcast_arrays(np.linspace(434, 464, 25)[:, None]*np.sign(p[0, 0]), np.linspace(-1462, -2962, 251)[None], 0.))), (0, 0, 1)), (lambda d: lambda u, v: G(u, v)-d(u, v))(dep))) for p, dep, st, hl in pat]
    corner(car, O, G, ed)
    for g in (1, -1):          # дно ниши и стенки отвесно от скруглённой кромки до дна
        O.add('Roof_Liner', 'roof', lay(L.gridfill(side(buf(ni, 5), g), (), 12., -26.), Fv)); q = L.resample(np.vstack([side(ni, g), side(ni, g)[:1]]), 5.)[:-1]; b = np.where(np.abs(q[:, 0]) > 540, 4.5, 6.)*np.where(q[:, 1] > -1200, 1.3, 1.); e = .5; gu, gv = (G(q[:, 0]+e, q[:, 1])-G(q[:, 0]-e, q[:, 1]))/(2*e), (G(q[:, 0], q[:, 1]+e)-G(q[:, 0], q[:, 1]-e))/(2*e); nn = L.unit(np.c_[-gu, -gv, np.ones(len(q))]); r0 = np.c_[q, G(*q.T)]-nn*b[:, None]
        r1 = r0.copy(); r1[:, 2] = np.minimum(r0[:, 2]-2, Fv(q[:, 0], q[:, 1])-28); O.add('Roof_Liner', 'roof', put(L.facing(L.surf(np.array([r0+nn*1.5, r0*(1-.3)+r1*.3, r1]), cv=True), lambda P: np.c_[345*g-P[:, 0], -1275-P[:, 1], 0*P[:, 0]])))
    O.add('Roof_Liner_Pano', 'roof', pl(H1, G, 0, -1, .001, [OP], 8., 5, 7., -13)); pano(O, G, OP); O.add('Roof_Liner_Solid', 'roof', lay(L.gridfill(L.dense(L.ccw(H1), 6.), (), 10.), G)); label(O, G)
