"""Крыша снаружи: рейлинги на чёрной подложке, люк с уплотнителями, сплошная крыша. Всё в мм кузова, левая сторона (y < 0), правая зеркальна"""
import numpy as np, lib as L
from scipy.interpolate import CubicSpline as CS
DEPS = ('front', 'uph', 'side', 'roof')
TAKES = (373, 391, 409, 418, 1032, 1033, 1034, 1035, 1149, 1152, 1160, 1161, 1214, 1215, 508, 509, 1269, 1270, 408, 415, 578)
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
sm = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def mm(D): return dict(D, P=D['P']*1e-3, uv=D['uv']*1e-3)
def two(O, name, mat, D): D = mm(L.fixwind(D)); O.add(name+'_L', mat, D); O.add(name+'_R', mat, L.mirror(D))
def corner(p, r, seg=4, fix=False):
    """ломаная (n,2) со скруглениями -> точки и касательные; прямые участки остаются прямыми"""
    p = np.asarray(p, float); Q, T = [p[0]], [unit(p[1]-p[0])]
    for i in range(1, len(p)-1):
        u, v = p[i-1]-p[i], p[i+1]-p[i]; a, b = np.linalg.norm(u), np.linalg.norm(v); u, v = u/a, v/b; h = np.arccos(np.clip(u@v, -1, 1))/2; d = min(r[i]/np.tan(h), .48*a, .48*b); R = d*np.tan(h); c = p[i]+unit(u+v)*R/np.sin(h); f = np.pi-2*h; n = seg if fix else max(1, int(np.ceil(np.degrees(f)/90*seg*1.6)))
        e = unit(p[i]+u*d-c); g = np.sign(u[0]*v[1]-u[1]*v[0]); w = np.array([e[1], -e[0]])*(1 if g > 0 else -1); w = w if w@(-u) > 0 else -w
        for k in range(n+1): t = f*k/n; Q.append(c+(e*np.cos(t)+w*np.sin(t))*R); T.append(-e*np.sin(t)+w*np.cos(t))
    return np.array(Q+[p[-1]]), np.array(T+[unit(p[-1]-p[-2])])
# --- рейлинг: один профиль (a внутрь машины, b вверх) вдоль плавного хода; числа подогнаны по 337 вершинам файла BMW, медиана 0.07 мм
KX = [1218, 1240, 1265, 1300, 1350, 1420, 1520, 1680, 1860, 2040, 2220, 2400, 2580, 2760, 2920, 3030, 3100, 3150, 3195, 3245]
KY = [-623.14, -619.66, -615.49, -609.56, -602.76, -595.33, -587.11, -577.11, -568.49, -561.34, -555.71, -550.64, -546.43, -542.53, -539.78, -537.8, -537.07, -536.96, -537.26, -539.05]
KZ = [1596.18, 1609.69, 1623.46, 1639.75, 1659.47, 1679.64, 1695.98, 1711.83, 1722.7, 1728.04, 1729.35, 1727.55, 1722.41, 1713.77, 1703.75, 1693.88, 1683.92, 1672.92, 1659.25, 1638.05]
KR = [5.52, 5.95, 5.18, 2.88, 2.37, 1.7, .97, .69, .7, .6, .6, .45, .4, .4, .4, .25, .18, .16, .1, .1]
PROF = [(-28.8, -41), (-23.15, -17.), (-19.3, -13.9), (-17.55, -11.2), (-17.45, -10.), (-19.2, -9.4), (-21.3, -8.9), (-22.7, -7.4), (-23.35, -5.), (-22.9, -3.), (-21.4, -2.), (-11, -.6), (-3.6, .35), (-.6, .4), (.9, -.6), (1.75, -2.6), (.9, -4.7), (-.6, -6.9), (-2.6, -10.8), (-3.15, -14.3), (-1.4, -41)]
RAD = [0, .7, 3., .8, .6, 1., 1.2, 1.2, 1.2, 1., 1., 30, 3, 1.5, 1.2, 1.2, 3, 4, 4, 3, 0]
KB = [1208, 1230, 1260, 1295, 1340, 1390, 1450, 1540, 1700, 1900, 2150, 2400, 2650, 2850, 2990, 3070, 3130, 3180, 3220, 3246]
# верхние кромки подложки (наружная, внутренняя) и край краски рядом с ними: y, z
OUTB = [(-649.01, 1586.22), (-645.78, 1595.7), (-641.63, 1607.01), (-637.15, 1618.33), (-631.89, 1630.53), (-626.65, 1641.6), (-621.09, 1652.21), (-613.99, 1664.3), (-604.09, 1679.24), (-594.96, 1690.33), (-586.26, 1695.49), (-579.03, 1693.52), (-573.08, 1685.55), (-569.21, 1674.6), (-566.83, 1664.02), (-565.53, 1656.67), (-564.54, 1650.46), (-563.7, 1644.77), (-563.02, 1639.87), (-562.55, 1636.5)]
INB = [(-621.24, 1592.36), (-617.96, 1601.7), (-613.76, 1612.72), (-609.23, 1623.7), (-603.93, 1635.56), (-598.66, 1646.36), (-593.09, 1656.76), (-585.99, 1668.69), (-576.13, 1683.53), (-567.05, 1694.59), (-558.32, 1699.71), (-551.0, 1697.65), (-545.01, 1689.63), (-541.21, 1678.71), (-538.91, 1668.18), (-537.65, 1660.88), (-536.7, 1654.69), (-535.89, 1649.04), (-535.22, 1644.15), (-534.77, 1640.8)]
E8 = [(-652.84, 1583.88), (-649.54, 1593.68), (-645.33, 1605.41), (-640.8, 1617.07), (-635.52, 1629.43), (-630.29, 1640.5), (-624.77, 1651.11), (-617.74, 1663.41), (-607.91, 1678.68), (-598.74, 1689.82), (-589.94, 1694.96), (-582.67, 1693.07), (-576.77, 1685.15), (-572.98, 1674.09), (-570.64, 1663.34), (-569.33, 1655.86), (-568.33, 1649.54), (-567.46, 1643.76), (-566.73, 1638.78), (-566.24, 1635.36)]
E9 = [(-616.27, 1586.18), (-612.74, 1597.71), (-608.31, 1609.89), (-603.63, 1621.12), (-598.3, 1633.01), (-593.13, 1643.74), (-587.77, 1653.99), (-581.02, 1665.68), (-571.5, 1680.34), (-562.39, 1691.59), (-553.51, 1697.21), (-546.21, 1695.68), (-540.25, 1688.16), (-536.32, 1677.7), (-533.86, 1667.56), (-532.48, 1660.51), (-531.44, 1654.55), (-530.55, 1649.09), (-529.82, 1644.38), (-529.33, 1641.14)]
line = lambda T: (lambda s: lambda x: np.concatenate([np.asarray(x, float)[..., None], s(x)], -1))(CS(KB, np.array(T)))
def axes(x):
    """оси сечения поперёк хода рейлинга: начало, a (внутрь), b (вверх)"""
    y, z, r = (CS(KX, v, bc_type='natural') for v in (KY, KZ, KR)); o = np.stack([x, y(x), z(x)], -1); t = unit(np.stack([np.ones_like(x), y(x, 1), z(x, 1)], -1)); a = unit(np.array([0, 1., 0])-t*t[..., 1:2]); b = np.cross(t, a); f = np.radians(r(x))[..., None]; return o, a*np.cos(f)+b*np.sin(f), b*np.cos(f)-a*np.sin(f)
def rail(O):
    from front import ruled
    x0, x1 = 1219.6, 3237.2; xs = np.r_[np.arange(x0, 1300, 5.), np.arange(1300, 1480, 9.), np.arange(1480, 3020, 26.), np.arange(3020, 3150, 9.), np.arange(3150, x1-3, 5.), x1]; p, tg = corner(PROF, RAD); q = np.linspace(0, np.pi/2, 5); r = .7
    e = lambda d: r*(1-np.sin(np.arccos(np.clip(1-d/r, 0, 1)))); ends = r*(1-np.cos(q)); xs = np.unique(np.r_[x0+ends, xs[(xs > x0+1.5) & (xs < x1-1.5)], x1-ends]); ins = e(np.minimum(xs-x0, x1-xs)); K, n = len(p), len(xs)
    a, b = p[:, :1]-0*xs, p[:, 1:]-0*xs; a = a+tg[:, 1:]*ins; b = b-tg[:, :1]*ins                      # торцы слегка скруглены: профиль ужимается по своей нормали
    X = xs+(-(a+8))*.22*sm((1290-xs)/70); o, A, B = axes(X); oB, iB = line(OUTB), line(INB)
    # низ ножек уходит под подложку: граница на 2.5 мм ниже её верха
    c1, c2 = oB(xs), iB(xs); o_, A_, B_ = axes(xs); l1 = np.stack([((c1-o_)*A_).sum(-1), ((c1-o_)*B_).sum(-1)]); l2 = np.stack([((c2-o_)*A_).sum(-1), ((c2-o_)*B_).sum(-1)]); k = (l2[1]-l1[1])/(l2[0]-l1[0]); low = lambda a: l1[1]+k*(a-l1[0])-2.5
    for i, j in ((0, 1), (K-1, K-2)): s = np.clip((low(a[j])-b[j])/(b[i]-b[j]-k*(a[i]-a[j])), 0, 1); a[i], b[i] = a[j]+(a[i]-a[j])*s, b[j]+(b[i]-b[j])*s
    b = np.maximum(b, low(a)); P = o+A*a[..., None]+B*b[..., None]; V = A*tg[:, None, :1]+B*tg[:, None, 1:]; D = ruled(P, V); caps = []
    for i, s in ((0, -1), (n-1, 1)):
        w = P[:, i]; c = w.mean(0); u = unit(w[len(w)//2]-c); nn = unit(np.cross(A[len(w)//2, i], B[len(w)//2, i])); nn = nn*np.sign(nn[0])*s; import mapbox_earcut as me; Q = np.c_[a[:, i], b[:, i]]; keep = np.r_[True, np.linalg.norm(np.diff(Q, axis=0), axis=1) > 1e-4]; Q, w = Q[keep], w[keep]; T = me.triangulate_float64(Q, np.array([len(Q)], np.uint32)).reshape(-1, 3); caps.append(L.soup(w[T], np.broadcast_to(nn, (len(T), 3, 3)), Q[T]))
    two(O, 'Rail', 'satin_silver', L.cat(D, *caps))
def base(O):
    """чёрная подложка: губа от края краски боковины, верх, губа к краске крыши; торцы срезаны наискось, как у BMW"""
    from front import ruled
    x0, x1 = 1214., 3241.5; xs = np.unique(np.r_[np.arange(x0, 1300, 6.), np.arange(1300, 1480, 9.), np.arange(1480, 3020, 26.), np.arange(3020, 3150, 9.), np.arange(3150, x1, 6.), x1]); C1, C2, F8, F9 = (line(T) for T in (OUTB, INB, E8, E9))
    c1, c2, e8, e9 = (f(xs) for f in (C1, C2, F8, F9)); t = unit(np.gradient((c1+c2)/2, axis=0)); u = unit(c2-c1); u = unit(u-t*(u*t).sum(1)[:, None]); w = np.cross(t, u); w *= np.sign(w[:, 2:]); d = lambda P: np.stack([((P-c1)*u).sum(1), ((P-c1)*w).sum(1)], -1); e8, e9, W = d(e8), d(e9), d(c2)[:, 0]; R, G = [], []
    for i in range(len(xs)): p, g = corner([e8[i]+(2.9, -4.4), e8[i]+(2.5, -2.4), (-.5, -1.3), (0, 0), (W[i], 0), (W[i]+.6, -1.4), e9[i]+(.2, -2.6), e9[i]+(1.2, -4.6)], [0, .8, .4, .7, .7, .4, .8, 0], 3, True); R.append(p); G.append(g)
    R, G = np.array(R).swapaxes(0, 1), np.array(G).swapaxes(0, 1); s = (R[..., 0]-W/2); k = sm((1300-xs)/80); X = xs-s*.373*k; f = lambda T: (lambda q: q(X))(T); c1 = C1(X); t = np.broadcast_to(t, X.shape+(3,)); P = c1+u*R[..., :1]+w*R[..., 1:]; V = u*G[..., :1]+w*G[..., 1:]; D = ruled(P, V); E = []
    for i, sg in ((0, -1), (-1, 1)):                                                                    # торцы вниз
        r0 = P[:, i]; h = unit(np.gradient(r0, axis=0)); a = r0+t[0, i]*sg*1.2-w[i]*1.; b = a+t[0, i]*sg*1.-w[i]*9; Z = np.stack([r0, a, b]); E.append(L.facing(ruled(Z, np.gradient(Z, axis=0)), t[0, i]*sg+w[i]*.3))
    two(O, 'Rail_Base', 'gap', L.cat(D, *E))
# --- люк: контур проёма в краске (половина, x и |y|), зазоры и стёкла; радиусы и ширины по снимку сверху w12k
OPEN = [(1349.9, 0), (1350.3, 51), (1352.1, 124.5), (1355.2, 193.9), (1359.2, 254), (1364.1, 305.4), (1369.8, 350.1), (1375.4, 385), (1379.9, 405.2), (1384.0, 416.6), (1388.8, 425.6), (1395, 433.8), (1402.4, 441), (1410.7, 446.8), (1419.8, 451.4), (1429.8, 454.5), (1441.1, 456.3), (1457, 456.8), (1475, 456.8), (1540, 456.8), (1700, 456.8), (2000, 456.8), (2300, 456.8), (2500, 456.8), (2562, 456.8),
        (2580.7, 456.8), (2594.2, 456.1), (2605.6, 454.2), (2615.7, 451), (2624.8, 446.5), (2633.4, 440.5), (2640.2, 433.9), (2645.3, 427.3), (2649.6, 419.6), (2652.8, 412.6), (2655.3, 404.6), (2657.2, 393.6), (2657.9, 378.1), (2658, 360), (2658, 300), (2658, 150), (2658, 0)]
JOINT = 1860.5; GAPF, RIM = 12.1, 9.2; XF, XR = 1852.2, (1868.8, 2646.1); YR = 429.7
def closed(h): h = np.array(h, float); return np.r_[h, h[-2:0:-1]*(1, -1)]
def ring(p, step):
    """гладкий замкнутый контур с шагом step"""
    p = np.r_[p, p[:1]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; f = CS(s, p, bc_type='periodic'); u = np.linspace(0, s[-1], 6000); q = f(u); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(round(l[-1]/step)); return f(np.interp(np.arange(n)*l[-1]/n, l, u))
def outn(p):
    """наружная нормаль замкнутого контура"""
    t = unit(np.roll(p, -1, 0)-np.roll(p, 1, 0)); n = np.stack([t[:, 1], -t[:, 0]], -1); return n*np.sign((n*(p-p.mean(0))).sum())
def even(p, step, far=26.):
    """точки контура: step в поворотах, far на прямых"""
    from shapely.geometry import LinearRing
    r = LinearRing(p); q = np.array([r.interpolate(d).coords[0] for d in np.arange(0, r.length, .5)]); t = unit(np.roll(q, -4, 0)-np.roll(q, 4, 0)); k = np.linalg.norm(np.roll(t, -4, 0)-np.roll(t, 4, 0), axis=1)/4.; w = np.clip(.10/np.maximum(np.sqrt(k*6), 1e-9), step, far)
    from scipy.ndimage import minimum_filter1d as mf; w = mf(w, 41, mode='wrap'); s = np.r_[0, np.cumsum(.5/w)]; n = int(np.ceil(s[-1])); return q[np.searchsorted(s, np.arange(n)*s[-1]/n).clip(0, len(q)-1)]
def glasses():
    """контуры переднего и заднего стёкол"""
    from shapely.geometry import Polygon, box
    W = Polygon(ring(closed(OPEN), 2.)); A = W.buffer(-GAPF, join_style=1, quad_segs=24).intersection(box(0, -999, XF, 999)).buffer(-5, join_style=2).buffer(5, quad_segs=10)
    t = np.linspace(0, 1, 22)[:, None]; P = [np.array(v) for v in ((2589.5, YR), (2629.6, YR), (XR[1], 406.6), (XR[1], 374.4))]; c = (1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]; h = np.r_[[(XR[0], 0), (XR[0], YR)], c, [(XR[1], 0)]]; B = Polygon(closed(h)).buffer(-4.6, join_style=2).buffer(4.6, quad_segs=10)
    return W, [np.array(L.ccw(np.array(g.exterior.coords)[:-1])) for g in (A, B)]
def crown(c, n):
    """верх стекла BMW: многочлен, отклонение до 0.1 мм"""
    from numpy.polynomial import chebyshev as Ch
    P = np.asarray(c.raw(n)['P'], float)*1e3; F = unit(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])); q = np.unique(np.round(P[np.abs(F[:, 2]) > .9].reshape(-1, 3), 2), axis=0); B = lambda x, y: np.stack([a*b for a in Ch.chebvander((x-2005)/645., 4).T for b in Ch.chebvander(y/450., 4).T[::2]], -1); M = B(q[:, 0], q[:, 1]); w = np.ones(len(q))
    for _ in range(20): k = np.linalg.lstsq(M*w[:, None], q[:, 2]*w, rcond=None)[0]; w = 1/np.sqrt(1+((q[:, 2]-M@k)/.05)**2)
    return lambda x, y: (B(np.ravel(x), np.ravel(y))@k).reshape(np.shape(x))
def lay(g, h, step, z, e=.05):
    """плоская область, посаженная на высоту z(x, y)"""
    D = L.gridfill(g*1e-3, step=step*1e-3); P = np.asarray(D['P'], float)*1e3; x, y = P[..., 0], P[..., 1]; X = np.stack([x, y, z(x, y)+h], -1); N = unit(np.stack([-(z(x+e, y)-z(x-e, y))/(2*e), -(z(x, y+e)-z(x, y-e))/(2*e), np.ones_like(x)], -1)); return L.soup(X, N, X[..., :2])
def faced(X, V, r, out, closed=False):
    """лента лицом наружу: знак берётся по ряду r, где наружное направление out известно (у завёрнутого профиля средняя нормаль обманывает)"""
    from front import ruled
    X, V = np.asarray(X, float), np.asarray(V, float); D = L.fixwind(ruled(X, V, closed)); t = np.roll(X[r], -1, 0)-np.roll(X[r], 1, 0); t = t if closed else np.gradient(X[r], axis=0); s = (np.cross(t, V[r])*out).sum()
    return D if s > 0 else dict(D, P=D['P'][:, ::-1], N=-D['N'][:, ::-1], uv=D['uv'][:, ::-1])
def pane(O, name, g, z):
    from front import ruled; from shapely.geometry import Polygon
    r = 1.2; g = even(g, 2.5); n = outn(g); i = g-n*r; Z = lambda p: z(p[:, 0], p[:, 1]); f = np.linspace(0, np.pi/2, 5); X = [np.c_[i+n*r*np.sin(a), Z(i+n*r*np.sin(a))-r*(1-np.cos(a))] for a in f]+[np.c_[g, Z(g)-4.4]]; V = [np.c_[n*np.cos(a), np.full(len(g), -np.sin(a))] for a in f]+[np.tile((0, 0, -1.), (len(g), 1))]
    O.add(name, 'glass_roof', mm(L.fixwind(L.cat(lay(i, 0, 34., z), faced(X, V, -1, np.c_[n, 0*n[:, :1]], True)))))
def curve(K, sub=3):
    """гладкий профиль через точки (s, h): значения и касательные; K (рядов, станций, 2)"""
    K = np.asarray(K, float); u = np.arange(len(K)); f = CS(u, K, axis=0); w = np.linspace(0, len(K)-1, (len(K)-1)*sub+1); return f(w), f(w, 1)
def seal(O, W, G, z, zp):
    """чёрная рамка вокруг стекла и щель 8.8 мм до краски: у переднего стекла в ней резина, у заднего открытая канавка"""
    from front import ruled; from shapely.geometry import Polygon, box, LineString, Point; from scipy.ndimage import gaussian_filter1d
    B = Polygon(W); from shapely.geometry import LinearRing
    for k, (g, f) in enumerate(zip(G, z)):
        A = B.intersection(box(0, -999, JOINT, 999) if k == 0 else box(JOINT, -999, 9999, 999)).exterior; g = even(g, 2.5, 20.); n = outn(g); d = np.array([min((Point(p).distance(q) for q in (lambda a: getattr(a, 'geoms', [a]))(A.intersection(LineString([p, p+u*60])))), default=30.) for p, u in zip(g, n)]); e = g+n*d[:, None]; on = np.abs(e[:, 0]-JOINT) < .6
        z0 = f(g[:, 0], g[:, 1]); z1 = np.where(on, f(np.minimum(e[:, 0], XF) if k == 0 else np.maximum(e[:, 0], XR[0]), e[:, 1]), zp(e)); t = np.linspace(0, 1, 5); one = np.ones(len(g))
        q = np.minimum(1., d/8.); w = np.maximum(d-8.8, 3.5); w = np.minimum(gaussian_filter1d(w, 2.2, mode='wrap'), np.maximum(d-8.6, 3.5)); s2 = np.minimum(1.1, .3*w); F0 = [(-.7*one, -2.8*one), (.05*one, -1.25*one), (.42*one, -.5*one), (s2, -.28*one), (.55*w, -.35*one), (w-np.minimum(2.6, .28*w), -.7*one), (w-np.minimum(.8, .12*w), -1.7*one), (w-.1, -3.2*one)]      # рамка вровень со стеклом, как у BMW
        if k == 0: J = [(w-.1, -3.2*one), (w+.7, -3.9*one), (w+2.2, -4.0*one), (w+.55*(d-w), -3.7*one), (w+.8*(d-w), -4.1*one), (d+.5, -5.6*one), (d+.7, -11*one)]          # переднее: резина прижата к краске
        else: J = [(w-.1, -3.2*one), (w, -8.8*one), (w+.9, -9.4*one), (np.maximum(d+1.2, w+1.2), -9.6*one)]                                                     # заднее: открытая канавка, видна стенка проёма
        lift = lambda Y: np.concatenate([g+n*Y[..., :1], (z0+(z1-z0)*np.clip(Y[..., 0]/d, 0, 1.2)+Y[..., 1])[..., None]], -1); side = lambda T: np.concatenate([n*T[..., :1], (T[..., 1]+(z1-z0)/d*T[..., 0])[..., None]], -1)
        F0, J = (np.array([np.stack(v, -1) for v in K]) for K in (F0, J)); Y, T = curve(F0); O.add('Roof_Panorama_Seal', 'strip', mm(faced(lift(Y), side(T), len(Y)//2, (0, 0, 1.), True)))
        if k == 0: Y, T = curve(J); O.add('Roof_Panorama_Seal', 'rubber', mm(faced(lift(Y), side(T), len(Y)//2, (0, 0, 1.), True)))
        else: X = lift(J); O.add('Roof_Panorama_Gap', 'gap', mm(L.facing(ruled(X, np.gradient(X, axis=0), True), (0, 0, 1.))))
# --- стык с лобовым стеклом: |y|, передняя стенка крыши x, верх кромки краски z, верх кромки стекла z (сечения BMW)
BROW = np.array([(0, 1126.6, 1607.6, 1603.9), (80, 1127.7, 1607.3, 1603.6), (160, 1131.1, 1606.3, 1602.6), (240, 1136.8, 1604.7, 1600.9), (320, 1145.1, 1602.3, 1598.5), (400, 1156.3, 1599.0, 1595.2), (480, 1170.9, 1594.9, 1591.1),
        (510, 1177.5, 1593.0, 1589.2), (540, 1184.6, 1591.0, 1587.1), (560, 1189.8, 1590.1, 1585.6), (575, 1194.0, 1589.8, 1584.4), (590, 1198.3, 1589.5, 1583.2), (600, 1201.4, 1588.8, 1582.3), (614, 1205.8, 1587.5, 1581.0), (624, 1209.0, 1586.4, 1580.1)])
def brow(D, O, up=1.1):
    """у BMW передняя стенка крыши покрашена; у машины под закруглением видна чёрная резина до кромки стекла (фото 27: линия 3.5 мм, у углов 6-8)"""
    import uph; from scipy.interpolate import PchipInterpolator as PI
    f = [PI(np.r_[-BROW[:0:-1, 0], BROW[:, 0]], np.r_[BROW[:0:-1, k], BROW[:, k]]) for k in (1, 2, 3)]; y = np.linspace(-619, 619, 156); cut = np.r_[np.c_[y, f[1](y)-up], [(619, 1500), (-619, 1500)]]*1e-3
    wall = lambda P: ((P[:, :, 0]*1e3 < f[0](np.clip(P[:, :, 1]*1e3, -624, 624))+3.2).all(1))&(P[:, :, 0] < 1.216).all(1); D = uph.punch(D, cut, (1, 2), wall, .012)
    y = np.linspace(-622.5, 622.5, 140); x, zt, zg = (g(y) for g in f); s = np.gradient(x, y); n = np.stack([1+0*y, -s], -1)/np.hypot(1, s)[:, None]; m = (zt-up-1.7+zg-1.3)/2
    K = [(2.6, zt-up-.15), (1.9, zt-up-.55), (1.35, zt-up-1.2), (.4, zt-up-1.9), (-1.4, m-.1), (-3.0, zg-1.3), (-4.4, zg-2.9), (-8., zg-6.6)]; Y, G = curve(np.array([np.stack([a+0*y, b], -1) for a, b in K]))
    lift = lambda q: np.stack([n[:, 0]*q[..., 0], n[:, 1]*q[..., 0], q[..., 1]], -1); O.add('Roof_Front_Seal', 'rubber', mm(faced(lift(Y)+np.stack([x, y, 0*y], -1), lift(G), len(Y)//2, (0, 0, 1.)))); return D
def skin(c, O):
    """краска 409+418: вокруг люка BMW остаётся как есть, рамка проёма и сплошная крыша свои и взаимозаменяемы"""
    import asm, uph; from front import ruled; from scipy.ndimage import gaussian_filter1d as gf; from scipy.interpolate import RectBivariateSpline; from roof import plate_fit; from shapely.geometry import Polygon; import shapely
    D = asm.smooth(c, (409, 418), 4, True); P = np.asarray(D['P'], float); D = dict(P=P, N=np.asarray(D['N'], float), uv=P[..., :2].copy()); sk = L.Skin(D); W, G = glasses(); w = even(np.array(W.exterior.coords)[:-1], 2.5, 20.); w = np.array(L.ccw(w)); n = outn(w)
    def ray(p): h = [sk.ray(np.array([x*1e-3, y*1e-3, 1.9]), np.array([0, 0, -1.])) for x, y in p]; return np.array([a[2]*1e3 if a is not None else np.nan for a, _ in h])
    dd = (4.6, 6.5, 9.2, 13., 17.); Z = np.array([ray(w+n*d) for d in dd]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[w, w[:1]], axis=0), axis=1))]; u = np.arange(0, s[-1], 2.); S = lambda v, g=6.: np.interp(s[:-1], u, gf(np.interp(u, s, np.r_[v, v[0]]), g/2, mode='wrap'))
    co = np.polyfit(np.array(dd)-RIM, Z, 2, w=(.6, 1, 1.5, 1, .5)); a2, a1, a0 = (S(v) for v in co); skin.log = np.abs(Z-(co[2]+co[1]*(np.array(dd)-RIM)[:, None]+co[0]*(np.array(dd)-RIM)[:, None]**2)).max(1), np.abs(a0-co[2]).max(); zd = lambda d: a0+a1*(d-RIM)+a2*(d-RIM)**2; sl = lambda d: a1+2*a2*(d-RIM)
    cut = (w+n*(RIM-.6))*1e-3; D = brow(D, O); O.add('Body', 'paint', uph.punch(D, cut, (0, 1)))
    # рамка проёма: полка, скругление 3.4, стенка
    R = 3.4; X, V = [], []
    for d in (RIM, 7.4, 5.4, R): X.append(np.c_[w+n*d, zd(d)-.03]); V.append(unit(np.c_[-n, -sl(d)]))
    ti = V[-1]; dn = unit(np.array([0, 0, -1.])-ti*(-ti[:, 2:])); p0 = X[-1]
    for f in np.linspace(0, np.pi/2, 7)[1:]: X.append(p0+R*(np.sin(f)*ti+(1-np.cos(f))*dn)); V.append(np.cos(f)*ti+np.sin(f)*dn)
    X.append(X[-1]+dn*8.); V.append(dn); O.add('Roof_Panorama_Rim', 'paint', mm(L.fixwind(ruled(np.array(X), np.array(V), True))))
    # высота краски у стенки проёма для уплотнителей
    from scipy.spatial import cKDTree; T = cKDTree(w); ze = zd(R)-R*.25; zp = lambda e: ze[T.query(e)[1]]
    fz = [crown(c, 1215), crown(c, 1214)]; pane(O, 'Roof_Panorama_F', G[0], fz[0]); pane(O, 'Roof_Panorama_R', G[1], fz[1]); seal(O, w, G, fz, zp)
    # сплошная крыша: пластина через краску вокруг и свод стёкол, у выреза совпадает с BMW по высоте и наклону
    h = 10.; xs, ys = np.arange(1270, 2741, h), np.arange(-520, 521, h); XX, YY = np.meshgrid(xs, ys, indexing='ij'); Q = Polygon(w+n*RIM); inn = shapely.contains_xy(Q.buffer(3.), XX, YY); Zg, Wg = np.zeros_like(XX), np.zeros_like(XX); oz = ray(np.c_[XX[~inn], YY[~inn]]); Zg[~inn] = np.nan_to_num(oz); Wg[~inn] = np.isfinite(oz)*(np.abs(YY[~inn]) < 512)
    for q, f in zip(G, fz): k = shapely.contains_xy(Polygon(q).buffer(-60), XX, YY); Zg[k] = f(XX[k], YY[k])+.9; Wg[k] = .0006
    Zs = plate_fit(Zg, Wg, .02); Zs = (Zs+Zs[:, ::-1])/2; F = RectBivariateSpline(xs, ys, Zs); q = np.array(L.ccw(w+n*RIM)); e0 = zd(RIM)-F.ev(*(w+n*RIM).T); e1 = sl(RIM)-(F.ev(*(w+n*(RIM+.5)).T)-F.ev(*(w+n*(RIM-.5)).T)); T2 = cKDTree(w+n*RIM); skin.log += (np.abs(e0).max(), np.abs(e1).max())
    def zs(x, y): p = np.c_[np.ravel(x), np.ravel(y)]; d, i = T2.query(p); fade = np.exp(-(d/26.)**2); return (F.ev(p[:, 0], p[:, 1])+(S(e0)[i]-S(e1)[i]*d)*fade).reshape(np.shape(x))
    O.add('Roof_Solid', 'paint', mm(lay(q, -.03, 18., zs, .5)))
# --- заднее боковое стекло: в файле BMW край краски за x = 2872 просто обрезан, загиба нет; резина вокруг рамки своя
# лючок бака: углы (x, z), радиусы, прогиб сторон (низ, зад, верх, перед); подогнано по вершинам BMW 578 и проёма в 415
FLAP = [(3011.65, 976.0, 23.9, -1.4), (3249.2, 987.7, 22.5, 1.5), (3249.3, 1137.6, 21.8, .8), (3011.1, 1126.6, 21.8, 1.2)]
def bowed(T, k=14, m=20):
    """контур из четырёх слегка выгнутых сторон со скруглёнными углами"""
    c = np.array([t[:2] for t in T], float); A, q = [], []
    for i, (_, _, r, _) in enumerate(T):
        o = c[i]; a, e = (unit(v-o) for v in (c[i-1], c[(i+1) % 4])); h = np.arccos(np.clip(a@e, -1, 1))/2; C = o+unit(a+e)*r/np.sin(h); s, f = (o+v*r/np.tan(h)-C for v in (a, e)); g = np.arctan2(s[1], s[0]); d = (np.arctan2(f[1], f[0])-g+np.pi) % (2*np.pi)-np.pi; w = g+d*np.arange(k+1)/k; A.append(C+r*np.stack([np.cos(w), np.sin(w)], -1))
    for i in range(4): u, v = A[i][-1], A[(i+1) % 4][0]; s = np.linspace(0, 1, m)[1:-1, None]; n = unit(np.array([(v-u)[1], -(v-u)[0]])); q += [A[i], u+(v-u)*s+n*T[i][3]*4*s*(1-s)]
    return np.vstack(q)
def inner(D, poly, ax=(0, 2), step=.005):
    """часть поверхности D внутри контура poly (обратное к uph.punch)"""
    import uph, shapely; from shapely.geometry import Polygon; from scipy.spatial import cKDTree
    p = L.resample(np.vstack([poly, poly[:1]]), .0004); T = cKDTree(p); Q = Polygon(p); shapely.prepare(Q); ax = list(ax); P = D['P'][..., ax]; ok = ((P.max(1) > p.min(0)) & (P.min(1) < p.max(0))).all(1); E = L.refine({k: D[k][ok] for k in ('P', 'N', 'uv')}, step)
    X = E['P'].reshape(-1, 3)[:, ax]; E['_d'] = (T.query(X)[0]*np.where(shapely.contains_xy(Q, X[:, 0], X[:, 1]), -1., 1.)).reshape(-1, 3, 1); E, _ = uph.split(E, np.zeros(len(E['P']), int), '_d', 0.); k = E['_d'][..., 0].mean(1) < 0; return {n: v[k] for n, v in E.items() if n != '_d'}
def flap(O, S, gap=3.2, ra=2.2, rb=2.6, ri=2.4):
    """лючок бака: створка вырезана из гладкой поверхности борта S, скруглённые края створки и проёма, чёрное дно щели"""
    import uph; p = L.resample(L.ccw(bowed(FLAP)), 2.5, True); n = L.vn2(p)[0]; sk = L.Skin(dict(S)); w = np.radians(np.linspace(0, 90, 7))
    def base(d):
        q = p+n*d; R = [sk.ray((a*1e-3, 1.2, b*1e-3), (0, -1., 0)) for a, b in q]; B = np.array([r[0] for r in R], float)*1e3; N = unit(np.array([r[1] for r in R], float)); N = N*np.sign(N[:, 1:2]); T = unit(np.roll(B, -1, 0)-np.roll(B, 1, 0)); o = unit(np.cross(N, T)); return q, B, N, o*np.sign((o[:, [0, 2]]*n).sum())
    def edge(B, N, o, s, a, h, low): X = [B-o*s*.8-N*.02]+[B+o*s*a*np.sin(t)-N*h*(1-np.cos(t)) for t in w]; V = [o*s]+[o*s*a*np.cos(t)-N*h*np.sin(t) for t in w]; return mm(faced(np.array(X+[X[-1]-N*low]), np.array(V+[-N]), 1, N, True))
    q, B, N, o = base(gap+ra); O.add('Body', 'paint', edge(B, N, o, -1, ra, rb, 6.4)); O.add('Body', 'paint', uph.punch(S, q*1e-3, (0, 2), None, .004)); O.add('Gap_Flap', 'gap', mm(faced(np.array([B-N*8.5, B-o*11-N*8.5]), np.array([-o, -o]), 0, N, True)))
    q, B, N, o = base(-ri); O.add('Flap', 'paint', edge(B, N, o, 1, ri, ri, 3.)); O.add('Flap', 'paint', inner(S, q*1e-3))
def quarter(c, O, R=4.3, lap=50.):
    import asm; from front import ruled; from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
    D = asm.smooth(c, (408,), 4, True); D = dict(P=np.asarray(D['P'], float), N=np.asarray(D['N'], float)); b = sorted(L.borders(D, 2e-5), key=lambda q: -len(q[0]))[0]; P, N = np.asarray(b[0])*1e3, unit(np.asarray(b[1], float)); P, N = (P[:-1], N[:-1]) if np.linalg.norm(P[0]-P[-1]) < 1e-3 else (P, N)
    near = lambda q: np.linalg.norm(P-np.array(q), axis=1).argmin(); a, m0, e = near((2658, -647, 1631)), near((2872.2, -646.2, 1619.2)), near((2850, -833.5, 1198.3)); s = 1 if (m0-a) % len(P) < len(P)/2 else -1; seq = lambda i, j: [(i+s*k) % len(P) for k in range((s*(j-i)) % len(P)+1)]; cen = np.array([2980., -720, 1420])
    # правый борт = отражённый левый (у BMW правая панель разбита иначе: лишняя полка 28 мм, вмятина у рейлинга, грубая сетка вокруг лючка бака)
    import uph; D = dict(D, uv=np.zeros(D['P'].shape[:-1]+(2,))); O.add('Body', 'paint', D); flap(O, L.mirror(D))
    # загиб: первый ряд совпадает с вершинами края, дальше дуга внутрь
    i = seq(m0, e); E, M = P[i], N[i]; M = M*np.sign(-M[:, 1:2]); T = unit(np.gradient(E, axis=0)); k = np.linalg.norm(np.diff(E, axis=0), axis=1); u = np.r_[0, np.cumsum(k)]; kr = (.82+.18*sm(u/70.))[:, None]; w = np.arange(0, u[-1], 2.); S = lambda v, g: np.stack([np.interp(u, w, gf(np.interp(w, u, v[:, j]), g/2)) for j in range(3)], -1); T = unit(S(T, 5.)); g = np.cross(T, M); g *= np.sign((g*(cen-E)).sum(1).mean()); g = unit(g-M*(g*M).sum(1)[:, None]); r2 = 1.5; f1 = np.radians(lap); X, V = [], []
    for f in np.linspace(0, f1, 6): X.append(E+kr*R*(np.sin(f)*g-(1-np.cos(f))*M)); V.append(np.cos(f)*g-np.sin(f)*M)
    o = X[-1]-kr*r2*(np.sin(f1)*g-(1-np.cos(f1))*M)
    for f in np.linspace(f1, np.radians(165), 6)[1:]: X.append(o+kr*r2*(np.sin(f)*g-(1-np.cos(f))*M)); V.append(np.cos(f)*g-np.sin(f)*M)
    X.append(X[-1]+V[-1]*3.); V.append(V[-1]); X, V = np.array(X), np.array(V); X = np.concatenate([X[:, :1]-T[0]*5-M[0]*.12, X], 1); V = np.concatenate([V[:, :1], V], 1); H = mm(faced(X, V, 1, np.r_[M[:1], M])); O.add('Body', 'paint', H); O.add('Body', 'paint', L.mirror(H))
    # резина между загибом и рамкой 371: ширина канала по лучам
    j = seq(a, m0)[:-1]; ed = np.r_[P[j], X[6][1:]]; ed = L.resample(ed*1e-3, .005)*1e3; e0 = unit(ed[0]-ed[2]); ed = np.r_[ed[0]+e0*np.array([15., 10, 5])[:, None], ed]; w = np.exp(-(np.linalg.norm(ed-P[m0], axis=1)/45.)**2)[:, None]; ed = ed*(1-w)+gf(ed, 5., axis=0)*w; T = unit(np.gradient(ed, axis=0)); from scipy.spatial import cKDTree; q = cKDTree(P[i]).query(ed)[1]; n = M[q]; far = ed[:, 0]; n = unit(gf(n-T*(n*T).sum(1)[:, None], 4, axis=0)); d = np.cross(T, n); d *= np.sign((d*(cen-ed)).sum(1).mean()); fr = L.Skin(c.smooth(371, k=3)); x = np.arange(0, 20., .25); W = np.full(len(ed), np.nan)
    for l, (p, nn, dd) in enumerate(zip(ed, n, d)):
        h = np.array([(lambda r: -99. if r is None else (np.asarray(r)*1e3-p)@nn)(fr.ray((p+nn*30+dd*y)*1e-3, -nn)[0]) for y in x]); k = np.where(h > -4.2)[0]; W[l] = x[k[0]] if len(k) else np.nan
    ok = np.isfinite(W); I = np.arange(len(W)); W = gf(mf(np.interp(I, I[ok], W[ok]), 7), 2.5); quarter.log = np.c_[ed, W]; z = np.clip((6.5-W)/3.5, 0, 1); K = [(-.18, -9., -9.), (.05, -8.4, -9.), (.16, -5.6, -8.4), (.27, -4.1, -7.6), (.52, -3.2, -7.), (.84, -3.7, -7.), (1.15, -5.2, -8.)]
    K = np.array([np.stack([q*W, h1*(1-z)+h2*z], -1) for q, h1, h2 in K]); Y, G = curve(K); X = ed+d*Y[..., :1]+n*Y[..., 1:]; two(O, 'Glass_Quarter_Seal', 'rubber', faced(X, d*G[..., :1]+n*G[..., 1:], len(X)//2, n))
    # стекло и чёрная подложка BMW заходят в канал: срезать их по кромке рамки
    import uph; cutp = np.r_[ed+d*(W[:, None]+1.2), (ed-d*16.)[::-1]][:, [0, 2]]*1e-3
    for i, k, ob, mat in ((1269, 4, 'Glass_Quarter', 'glass_rear'), (508, 2, 'Hidden', 'black')): D = asm.smooth(c, (i,), k, True); D = dict(P=np.asarray(D['P'], float), N=np.asarray(D['N'], float), uv=np.zeros(np.shape(D['P'])[:-1]+(2,))); D = uph.punch(D, cutp, (0, 2), None, .003); O.add(ob, mat, D); O.add(ob, mat, L.mirror(D))
REND = [(505., 3241.7), (520, 3241.7), (535, 3241.7), (548, 3241.8), (558, 3242.2), (566, 3242.9), (572, 3243.6), (577, 3244.3), (582, 3245.6)]      # задняя кромка крыши у угла двери: (|y|, x)
def bridge(c, O, x0=3231.6, ra=1.4, rb=2.4):
    """крашеная перемычка за концом рейлинга: канал подложки закрыт кузовом, зазор двери огибает угол тонкой линией (снимок x28 и чёрная 45e)"""
    import asm; from front import ruled; from scipy.interpolate import PchipInterpolator as PC
    K = L.Skin(*[dict(P=np.asarray(D['P']), N=np.asarray(D['N'])) for D in (asm.smooth(c, (409, 418), 4, True), asm.smooth(c, (408,), 4, True))]); Q = [(x, a, K.ray((x*1e-3, -a*1e-3, 1.8), (0, 0, -1.))[0]) for x in np.arange(3196., 3236, 4) for a in np.r_[np.arange(500., 527.5, 3), np.arange(570., 593, 3)]]
    q = np.array([(x, a, p[2]*1e3) for x, a, p in Q if p is not None]); f = lambda x, a: np.stack([np.ones_like(x), x, a, x*a, a*a, a**3, x*x, x*a*a, a**4], -1); w = lambda x, a: f((x-3220)/20, (a-545)/45); k = np.linalg.lstsq(w(q[:, 0], q[:, 1]), q[:, 2], rcond=None)[0]; e = w(q[:, 0], q[:, 1])@k-q[:, 2]; assert np.abs(e).max() < .8, np.abs(e).max()
    h = lambda x, a: w(np.asarray(x, float), np.asarray(a, float))@k; a = np.arange(523.5, 579.6, 1.75); xr = PC(*np.array(REND).T)(a); sk = .03+.9*sm((a-570.5)/8)+.9*sm((526.5-a)/3); P = lambda x: np.c_[x, -a, h(x, a)-sk]; d = .01; N = lambda x: unit(np.c_[-(h(x+d, a)-h(x-d, a))/(2*d), (h(x, a+d)-h(x, a-d))/(2*d), np.ones_like(a)]); X, V = [], []
    o = np.broadcast_to([1., 0, 0], (len(a), 3)); c0 = np.full(len(a), x0+ra); B, M = P(c0), N(c0); u = unit(o-M*(o*M).sum(1)[:, None]); X.append(B-u*ra-M*8); V.append(M)
    for s in np.radians(np.linspace(90, 0, 5)): X.append(B-u*ra*np.sin(s)-M*ra*(1-np.cos(s))); V.append(u*np.cos(s)+M*np.sin(s))
    c1 = xr-rb; X.append(P((c0+c1)/2)); m = N((c0+c1)/2); V.append(unit(o-m*(o*m).sum(1)[:, None])); B, M = P(c1), N(c1); g = np.gradient(xr, -a); o = unit(np.c_[np.ones_like(a), -g, 0*a]); u = unit(o-M*(o*M).sum(1)[:, None])
    for s in np.radians(np.linspace(0, 90, 7)): X.append(B+u*rb*np.sin(s)-M*rb*(1-np.cos(s))); V.append(u*np.cos(s)-M*np.sin(s))
    X.append(X[-1]-M*20); V.append(-M); D = mm(L.fixwind(faced(np.array(X), np.array(V), 6, N((c0+c1)/2)))); O.add('Body', 'paint', D); O.add('Body', 'paint', L.mirror(D))
    # чёрное дно зазора вокруг угла
    b = np.arange(503., 592, 3); xa, xt = PC(*np.array(REND+[(592, 3248.5)]).T, extrapolate=True)(np.maximum(b, 505)), PC(*np.array([(470., 3248), (520, 3248), (540, 3248.6), (556, 3249), (566, 3250), (576, 3251.4), (586, 3254), (592, 3255.6)]).T)(b); T = asm.smooth(c, (563,), 4, True); T = L.Skin(dict(P=np.asarray(T['P']), N=np.asarray(T['N'])))
    zt = np.array([(lambda p: np.nan if p is None else p[2]*1e3)(T.ray(((x+2.5)*1e-3, -y*1e-3, 1.8), (0, 0, -1.))[0]) for x, y in zip(xt, b)]); zt = np.interp(b, b[np.isfinite(zt)], zt[np.isfinite(zt)]); za = h(xa-rb, b)-rb; X = np.array([np.c_[xa-1.2, -b, za-.4], np.c_[(xa+xt)/2, -b, (za+zt-1.)/2-1.6], np.c_[xt+3.5, -b, zt-3.2]]); D = mm(L.fixwind(faced(X, np.gradient(X, axis=0), 1, np.broadcast_to([.2, 0, 1.], (len(b), 3))))); O.add('Gap_Gate_Rail_L', 'gap', D); O.add('Gap_Gate_Rail_R', 'gap', L.mirror(D))
def main(c, O, ic): rail(O); base(O); skin(c, O); quarter(c, O); bridge(c, O)
