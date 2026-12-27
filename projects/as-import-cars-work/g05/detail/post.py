"""Стойки между боковыми стёклами: глянцевые накладки, матовые полоски по краям, щель и полоска перед задним стеклом.
Все размеры в мм в координатах кузова. Накладки у BMW плоские поперёк и кубические по высоте (вершины файла сходятся до 0.1 мм).
Щель за задней накладкой в файле слита; ширина и глубина взяты по фото 28, 31, 32 (вид спереди и сзади)."""
import numpy as np
import lib as L
TAKES = (1, 56, 1020, 1025, 1088, 1116, 1091, 1119, 1092, 1120, 1093, 1121, 1094, 1122, 1095, 1123, 1098, 1126, 1097, 1125, 926, 938, 927, 939, 371, 389, 920, 922, 1067, 1069)
DEPS = ('front', 'uph', 'asm', 'top', 'doorin', 'jamb')
Z = np.array([1190, 1250, 1310, 1370, 1430, 1490, 1550, 1610.])
# кромки накладок на высотах Z: перед и зад
B1 = ((1668.5, 1686.4, 1704.6, 1723.1, 1741.9, 1760.9, 1780.1, 1799.6), (1763.5, 1777.1, 1790.6, 1804.4, 1818.4, 1832.6, 1847.1, 1861.8))
B2 = ((1768.2, 1781.7, 1795.4, 1809.2, 1823.1, 1837.3, 1851.9, 1866.7), (1878.1, 1885.7, 1893.1, 1900.7, 1908.1, 1915.6, 1923.0, 1930.7))
M = ((2442.3, 2449.6, 2456.9, 2464.3, 2471.8, 2479.3, 2486.9, 2494.5), (2465.7, 2473.4, 2480.7, 2488.0, 2495.4, 2502.9, 2510.5, 2518.1))
C = ((2808.6, 2784.4, 2759.2, 2733.4, 2707.0, 2680.2, 2652.8, 2625.0), (2844.2, 2819.1, 2793.8, 2767.9, 2741.6, 2714.9, 2687.5, 2659.5))
# высота |y| лица: u = -1..1 между прямыми (x на z = 1400, наклон), w = (z-1400)/200; степени w 0..5, затем u, u*w, u*w^2 (остаток на вершинах BMW до 0.1 мм)
FACE = dict(B1=((1732.5, .3085), (1810.9, .2565), (773.852, -79.024, -13.728, -.779, .066, .046), (-.047, .236, .259)), B2=((1816.1, .2565), (1904.3, .1265), (773.917, -78.852, -13.435, -.602, .055, .051), (-.138, .014, .041)),
    M=((2468.1, .1245), (2491.6, .1250), (764.891, -78.192, -13.277, -.662, -.093, .034), (-.386, .007, .002)), C=((2720.3, -.4447), (2754.8, -.4447), (753.928, -72.379, -13.685, -.495, -.130, -.083), (-.907, .217, .015)))
FRONT = ((3.2, -2.8), (.5, -2.2), (0, -.8), (-.6, -.3), (-2.0, -1.0), (-3.5, -1.95), (-4.3, -2.9), (-4.75, -4.2), (-5.05, -5.8))
REAR = ((-3.2, -2.8), (-.5, -2.2), (0, -.8), (.6, -.25), (1.6, -.95), (3.0, -2.5), (4.4, -4.1), (5.0, -5.0), (5.3, -6.0))
BFLOOR = ((-6.3, -13), (-5.6, -10), (-4.3, -7.6), (-2.2, -6.0), (0, -5.3), (2.2, -5.1), (5.4, -5.3))
BAND = ((6.9, -11), (6.95, -7.2), (7.25, -5.85), (8.6, -5.3), (13.2, -4.42), (14.3, -4.30), (15.2, -4.50), (18.6, -5.25), (22.2, -6.05), (23.1, -6.5), (23.5, -8.5))
# верхние серебряные рамки дверей: кромки лица U (верх) и D (низ) по вершинам BMW, остаток до 0.1-0.2 мм; углы нормалей у кромок, град
FR_F = dict(U=((622.0, 681.3, 740.7, 800.0, 859.3, 918.7, 978.0, 1037.3, 1096.7, 1156.0, 1215.3, 1274.7, 1334.0, 1393.3, 1452.7, 1512.0, 1571.3, 1630.7, 1690.0, 1749.3, 1808.7, 1868.0),
    (866.92, 847.96, 832.93, 817.87, 802.6, 787.09, 771.36, 755.54, 739.88, 724.76, 711.22, 700.1, 691.45, 684.88, 679.74, 675.57, 672.11, 669.1, 666.49, 664.3, 662.55, 661.25),
    (1049.44, 1133.3, 1189.53, 1241.32, 1289.86, 1335.93, 1380.17, 1422.52, 1462.15, 1498.07, 1528.8, 1553.39, 1572.29, 1586.61, 1597.87, 1607.01, 1614.47, 1620.64, 1625.74, 1629.94, 1633.4, 1636.26)),
    D=((636.0, 694.7, 753.3, 812.0, 870.7, 929.3, 988.0, 1046.7, 1105.3, 1164.0, 1222.7, 1281.3, 1340.0, 1398.7, 1457.3, 1516.0, 1574.7, 1633.3, 1692.0, 1750.7, 1809.3, 1868.0),
    (866.59, 850.81, 836.11, 821.27, 806.37, 791.41, 776.24, 760.77, 745.43, 730.88, 717.81, 706.88, 698.52, 692.22, 687.24, 683.19, 679.87, 677.12, 674.81, 672.84, 671.13, 669.58),
    (1056.23, 1121.68, 1178.21, 1229.5, 1277.07, 1322.14, 1365.52, 1407.81, 1447.9, 1483.92, 1514.46, 1539.05, 1557.71, 1571.8, 1582.96, 1592.07, 1599.44, 1605.4, 1610.25, 1614.28, 1617.79, 1621.08)),
    top=((620, 704, 773, 925, 1010, 1080, 1208, 1318, 1500, 1867), (19.5, 21, 21.5, 23, 25, 27.5, 32, 35, 36.7, 38)), low=((636, 801, 894, 1034, 1201, 1400, 1561, 1864), (8, 10, 12, 14.5, 17, 17.3, 18, 19)))
FR_B = dict(U=((1872.0, 1932.0, 1992.0, 2052.0, 2112.0, 2172.0, 2232.0, 2292.0, 2352.0, 2412.0, 2472.0, 2532.0, 2592.0, 2652.0),
    (661.16, 659.89, 658.87, 657.97, 657.08, 656.21, 655.4, 654.68, 654.04, 653.48, 652.99, 652.6, 652.32, 651.95), (1636.58, 1638.73, 1640.77, 1642.41, 1643.46, 1643.96, 1644.02, 1643.71, 1642.97, 1641.69, 1639.79, 1637.26, 1634.03, 1629.56)),
    D=((1868.0, 1928.9, 1989.8, 2050.8, 2111.7, 2172.6, 2233.5, 2294.5, 2355.4, 2416.3, 2477.2, 2538.2, 2599.1, 2660.0),
    (669.62, 668.55, 667.33, 666.22, 665.12, 664.25, 663.49, 662.77, 662.09, 661.48, 660.96, 660.55, 660.27, 660.04), (1620.91, 1623.34, 1625.19, 1626.57, 1627.58, 1628.17, 1628.3, 1627.93, 1627.04, 1625.66, 1623.74, 1621.14, 1617.71, 1613.63)),
    top=((1870, 2660), (38, 38)), low=((1870, 2660), (18.5, 18)))
def line(v, z): return np.poly1d(np.polyfit(Z-1400, v, 3))(np.asarray(z, float)-1400)
def H(k, x, z):
    """высота лица накладки; выше 1625 мм продолжается по касательной"""
    (a, s), (b, t), c, g = FACE[k]; z = np.asarray(z, float); q = z-1400; xa, xb = a+s*q, b+t*q; u = np.clip((x-(xa+xb)/2)/((xb-xa)/2), -1.6, 1.6); w = np.minimum(q, 225.)/200; f = np.poly1d(c[::-1]); return f(w)+f.deriv()(w)*np.maximum(q-225., 0)/200+u*(g[0]+w*(g[1]+w*g[2]))
def lay(k, x, z, d): return np.stack([x, -(H(k, x, z)+d), z], -1)
def loft(k, edge, K, z0, z1, kx=1., n=64, f=None):
    """профиль K (вдоль x от кромки, высота от лица) вдоль кромки накладки"""
    from front import ruled; from top import curve
    z = np.linspace(z0, z1, n); e = line(edge, z); K = np.repeat(np.asarray(K, float)[:, None], n, 1)*(kx, 1.)
    if f is not None: K = f(K, z)
    Y, V = curve(K, 4); h = -H(k, e, z); return L.facing(ruled(np.stack([e+Y[..., 0], h-Y[..., 1], 0*Y[..., 0]+z], -1), np.stack([V[..., 0], -V[..., 1], 0*V[..., 0]], -1)), (0, -1., .3))
def panel(k, E, lo, hi, bev=1.1, dep=5.):
    """накладка: контур по кромкам, скруглённый край, лицо по H"""
    z = np.linspace(lo[0][1], hi[0][1], 30); w = np.linspace(hi[1][1], lo[1][1], 30); a = np.c_[line(E[0], z), z]; b = np.c_[line(E[1], w), w]; p = np.r_[a, b]; r = np.zeros(len(p)); r[29] = r[30] = 1.6; p = L.ccw(L.rnd(p, list(r), 5)) if hasattr(L, 'ccw') else p
    return L.warp(L.plate(L.dense(p, 9.), 0., -dep, bev, step=9., seg=4), lambda q: lay(k, q[:, 0], q[:, 1], q[:, 2]), 1e-2)
def frame(F, xs, cut0=(0., 0.), cut1=(0., 0.), r=.7):
    """серебряная рамка: ряды профиля поперёк пути; cut = (наклон торца, длина разгона) у начала и конца, край торца скруглён радиусом r"""
    from front import ruled; from scipy.interpolate import CubicSpline as CS; xs = np.asarray(xs, float)
    f = {k: (CS(F[k][0], F[k][1]), CS(F[k][0], F[k][2])) for k in 'UD'}; g = np.linspace(F['D'][0][0]-25, F['D'][0][-1]+25, 4000); gh, gz = f['D'][0](g), f['D'][1](g); dz = f['U'][1](xs, 1); q = np.sqrt(1+dz**2); tx, tz = 1/q, dz/q; O = np.stack([xs, -f['U'][0](xs), f['U'][1](xs)], -1); t = np.stack([tx, 0*xs, tz], -1); up = np.stack([-tz, 0*xs, tx], -1); y = np.array([0, -1., 0])
    al, bl = np.zeros(len(xs)), np.zeros(len(xs))
    for i in range(len(xs)): e = (g-xs[i])*tx[i]+(gz-O[i, 2])*tz[i]; j = np.nonzero((e[:-1] < 0) & (e[1:] >= 0))[0][0]; k = e[j]/(e[j]-e[j+1]); X, H_, Z_ = (v[j]*(1-k)+v[j+1]*k for v in (g, gh, gz)); al[i] = H_+O[i, 1]; bl[i] = -(X-xs[i])*tz[i]+(Z_-O[i, 2])*tx[i]
    A, B = (np.radians(np.interp(xs, *F[k])) for k in ('top', 'low')); n = lambda w: np.stack([np.cos(w), np.sin(w)], -1); d = lambda w: np.stack([np.sin(w), -np.cos(w)], -1); R = []; V = []      # d: касательная вниз по лицу
    def arc(c, r, a, b, m, skip=0):
        for u in np.linspace(0, 1, m)[skip:]: w = a+(b-a)*u; R.append(c+r*n(w)); V.append(d(w))
    P0 = 0*np.stack([al, bl], -1); c = P0-1.15*n(A); top = np.radians(122.)+0*xs; e = c+1.15*n(top); s = e-d(top)*2.7; c2 = s-.7*n(top); arc(c2, .7, np.radians(178.)+0*xs, top, 5); q0 = R[0]; R.insert(0, q0-d(np.radians(178.)+0*xs)*1.6); V.insert(0, V[0]); arc(c, 1.15, top, A, 8)
    P1 = np.stack([al, bl], -1); W = np.linalg.norm(P1, axis=1)[:, None]*1.02; T0, T1 = d(A)*W, d(B)*W
    for u in np.linspace(0, 1, 12)[1:]: h = (2*u**3-3*u*u+1, u**3-2*u*u+u, 3*u*u-2*u**3, u**3-u*u); R.append(P0*h[0]+T0*h[1]+P1*h[2]+T1*h[3]); V.append(T0*(3*u*u-4*u+1)+P1*(6*u-6*u*u)+T1*(3*u*u-2*u))
    m8, m1 = np.radians(-8.)+0*xs, np.radians(-100.)+0*xs; c3 = P1-3.*n(B); arc(c3, 3., B, m8, 5, 1); e = c3+3.*n(m8); c4 = e-.8*n(m8); arc(c4, .8, m8, m1, 9, 1); R.append(R[-1]+d(m1)*2.4); V.append(d(m1))
    R, V = np.stack(R), L.unit(np.stack(V)); N = np.stack([-V[..., 1], V[..., 0]], -1); s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; from top import sm
    w0, w1 = cut0[0]*(1-sm(s0/max(cut0[1], 1e-6))), cut1[0]*(1-sm((s0[-1]-s0)/max(cut1[1], 1e-6))); lift = lambda Q, i, sh: O[i]+y*Q[..., :1]+up[i]*Q[..., 1:]+t[i]*(Q[..., 1:]*(w0[i]+w1[i])[..., None]+sh); K = len(R); i = np.arange(len(xs)); X = lift(R, i, 0.); U = V[..., :1]*y+V[..., 1:]*up[i]+t[i]*(V[..., 1:]*(w0+w1)[..., None]); out = [L.facing(ruled(X, U), (0, -1., .2))]
    for i, sg in ((0, -1.), (-1, 1.)):       # торец: четверть круга и плоская крышка
        a = np.radians(np.linspace(0, 90, 6)); Q = np.stack([lift(R[:, i]+N[:, i]*(r*(np.cos(b)-1))*1., i, sg*r*np.sin(b)) for b in a], 1); nn = N[:, i, :1]*y+N[:, i, 1:]*up[i]; tt = t[i]*sg; M = np.stack([nn*np.cos(b)+tt*np.sin(b) for b in a], 1); k = np.arange(K-1); j = np.arange(5)[:, None]; q4 = lambda Z: np.concatenate([np.stack([Z[k, j], Z[k+1, j], Z[k+1, j+1]], 2), np.stack([Z[k, j], Z[k+1, j+1], Z[k, j+1]], 2)]).reshape(-1, 3, 3); out.append(L.fixwind(L.soup(q4(Q), L.unit(q4(M)), np.zeros((len(q4(Q)), 3, 2)))))
        E = Q[:, -1]; ct = E.mean(0); k2 = np.r_[1:K, 0]; T3 = np.stack([np.repeat(ct[None], K, 0), E, E[k2]], 1); out.append(L.fixwind(L.soup(T3, np.repeat(np.repeat(tt[None, None], 3, 1), K, 0), np.zeros((K, 3, 2)))))
    return out
def cross(D, o, t):
    """точки сечения сетки плоскостью (мм)"""
    P = D; d = (P-o)@t; r = []
    for i, j in ((0, 1), (1, 2), (2, 0)): m = (d[:, i] > 0) != (d[:, j] > 0); f = (d[m, i]/(d[m, i]-d[m, j]))[:, None]; r.append(P[m, i]*(1-f)+P[m, j]*f)
    return np.concatenate(r)
def upper(F, S, xs):
    """губка над рамкой двери: корень у верхней кромки рамки F, кончик у подгиба крыши S (вершины сеток, мм) -> R, T (n, 3)"""
    from scipy.ndimage import gaussian_filter1d as gf; T = []
    for x in xs: p = cross(F, np.array([x, 0, 0.]), np.array([1., 0, 0])); T.append(p[p[:, 2].argmax()])
    T = gf(np.array(T), 1., axis=0, mode='nearest'); T[:, 0] = xs; d = np.gradient(T, axis=0); d[:, 1] = 0; d = L.unit(d); up = np.stack([-d[:, 2], 0*xs, d[:, 0]], -1); E = []
    for o, t, u in zip(T, d, up): p = cross(S, o, t); a = -(p[:, 1]-o[1]); b = (p-o)@u; m = (np.abs(a) < 25) & (b > 2) & (b < 30); E.append((a[m][b[m].argmin()], b[m].min()) if m.any() else (np.nan, np.nan))
    E = np.array(E); k = np.isfinite(E[:, 0]); E = np.stack([np.interp(xs, xs[k], E[k, j]) for j in (0, 1)], -1); E = gf(E, 1.5, axis=0, mode='nearest'); y = np.array([0, -1., 0]); return T+up*-2.4+y*-3.4, T+up*(E[:, 1:]-1.0)+y*(E[:, :1]-1.0)
def strip(R, T, r=.75):
    """резиновая губка между линией корня R и линией кончика T: скруглённый край, толщина 2 мм, закрытые торцы"""
    from top import faced; e = T-R; W = np.linalg.norm(e, axis=1); e = e/W[:, None]; g = L.unit(np.gradient((R+T)/2, axis=0)); n = L.unit(np.cross(g, e)); n = n*np.where(n[:, 1:2] > 0, -1., 1.)
    f = np.radians(np.arange(0, 151, 25.)); K = [(0*W, 0*W), (.35*W, 0*W-.16), (.7*W, 0*W-.10)]+[(W-r+r*np.sin(q), 0*W-r+r*np.cos(q)) for q in f]+[(W-2.2, 0*W-1.75), (.3*W, 0*W-1.95), (0*W, 0*W-2.0)]
    X = np.stack([R+e*u[:, None]+n*v[:, None] for u, v in K]); D = [faced(X, np.gradient(X, axis=0), 1, n)]; caps = []
    for k, s in ((0, -1), (-1, 1)): q = X[:, k]; m = q.mean(0); i = np.arange(len(q)); P = np.stack([np.repeat(m[None], len(q), 0), q[i], q[(i+1) % len(q)]], 1); N = np.repeat(np.repeat((g[k]*s)[None, None], 3, 1), len(q), 0); caps.append(L.fixwind(L.soup(P, N, np.zeros((len(q), 3, 2)))))
    return D+caps
def fillet(A, d, B, e, r, n=9):
    """скругление угла между прямыми A+s*d и B+t*e на плоскости x, z"""
    s = np.linalg.solve(np.stack([d, -e], 1), B-A)[0]; X = A+s*d; t = np.arccos(np.clip(d@e, -1, 1)); l = r*np.tan(t/2); c = X+L.unit(e-d)*r/np.cos(t/2); u = np.linspace(0, 1, n)[:, None]; p = (X-d*l)*(1-u)**2+2*X*u*(1-u)+(X+e*l)*u**2; return c+L.unit(p-c)*r
def main(c, O, ic):
    import asm; from top import mm, sm; from front import ruled; mir = {'DoorF_L': 'DoorF_R', 'DoorB_L': 'DoorB_R', 'Glass_Quarter_L': 'Glass_Quarter_R', 'Gap_Pillar_L': 'Gap_Pillar_R'}
    def out(ob, name, mat, D):
        for D in (D if isinstance(D, list) else [D]): D = L.fixwind(D); O.add(ob+name, mat, D); O.add(mir.get(ob, ob)+name, mat, L.mirror(D))
    for ob, k, E, lo, hi in (('DoorF_L', 'B1', B1, ((0, 1141.), (0, 1148.)), ((0, 1613.9), (0, 1618.2))), ('DoorB_L', 'B2', B2, ((0, 1148.), (0, 1158.)), ((0, 1619.2), (0, 1620.6))), ('DoorB_L', 'M', M, ((0, 1183.), (0, 1183.)), ((0, 1620.7), (0, 1620.7))), ('DoorB_L', 'C', C, ((0, 1206.), (0, 1212.)), ((0, 1612.6), (0, 1610.9)))): out(ob, '_Plastic', 'gloss', mm(panel(k, E, lo, hi)))
    out('DoorF_L', '_Lip', 'lip', mm(loft('B1', B1[0], FRONT, 1088., 1617.)))
    for k, e, K, a, b, kx in (('B2', B2[1], REAR, 1150., 1620., 1.), ('M', M[0], FRONT, 1184., 1621., 1.), ('M', M[1], REAR, 1186., 1620., .85), ('C', C[0], FRONT, 1204., 1613., 1.3)): out('DoorB_L', '_Lip', 'lip', mm(loft(k, e, K, a, b, kx)))
    def end(K, z):       # верхний задний угол полоски скруглён (по фото 32: сдвиг края от прямой, мм)
        from scipy.interpolate import PchipInterpolator as PI; g = 1-PI([1590, 1599.5, 1601.5, 1603, 1605, 1607, 1608.6], [0, 0, .6, 1.6, 2.9, 4.6, 6.8])(np.clip(z, 1590, 1608.6))/9.1; q = K.copy(); k = q[..., 0]; q[..., 0] = np.where(k > 14.4, 14.4+(k-14.4)*g, k); return q
    z = np.r_[np.linspace(1216, 1597, 44), np.linspace(1599, 1608.6, 12)]
    from top import curve
    K = end(np.repeat(np.asarray(BAND, float)[:, None], len(z), 1), z); Y, V = curve(K, 4); e = line(C[1], z); out('Glass_Quarter_L', '_Band', 'strip', mm(L.facing(ruled(np.stack([e+Y[..., 0], -H('C', e, z)-Y[..., 1], 0*Y[..., 0]+z], -1), np.stack([V[..., 0], -V[..., 1], 0*V[..., 0]], -1)), (0, -1., .3))))
    # дно щели средней стойки и чёрное дно за задней накладкой
    out('DoorB_L', '_Seal_Out', 'rubber', mm(loft('B1', B1[1], BFLOOR, 1140., 1642.)))
    z = np.linspace(1206, 1642, 40); X = np.stack([lay('C', x, z, -12.) for x in (line(C[1], z)-7., line(C[1], z), line(C[1], z)+6., line(C[1], z)+13.)]); out('Gap_Pillar_L', '', 'gap', mm(L.facing(ruled(X, np.gradient(X, axis=0)), (0, -1., .3))))
    for ob, k, E, a, b in (('DoorF_L', 'B1', B1, 1613.9, 1618.2), ('DoorB_L', 'B2', B2, 1619.2, 1620.6), ('DoorB_L', 'M', M, 1620.7, 1620.7), ('DoorB_L', 'C', C, 1612.6, 1610.9)):      # тёмная линия между накладкой и серебряной рамкой
        t = np.linspace(.01, .99, 6); q = a+(b-a)*t; X = np.stack([lay(k, line(E[0], q+d)*(1-t)+line(E[1], q+d)*t, q+d, -2.4) for d in (-4., 1., 6.)]); out(ob, '_Gap', 'gap', mm(L.facing(ruled(X, np.gradient(X, axis=0)), (0, -1., .3))))
    # торцы рамок: у машины между ними щель около 5 мм, у BMW они сомкнуты
    get = lambda i, k=4, sl=True: (lambda D: dict(P=np.asarray(D['P'], float), N=np.asarray(D['N'], float), uv=np.zeros(np.shape(D['P'])[:-1]+(2,))))(asm.smooth(c, (i,), k, sl)); mv = lambda f: (lambda p: p+np.stack([f(p*1e3)*1e-3, 0*p[:, 0], 0*p[:, 0]], -1))
    out('Trim_Satin', '', 'satin_silver', L.warp(get(371), mv(lambda p: np.where(p[:, 2] > 1500, 6.5*(1-sm((p[:, 0]-2655)/60.)), 0.))))
    f = frame(FR_F, np.r_[621:1840:21., 1850, 1862, 1866.4], cut1=(.30, 60.)); r = frame(FR_B, np.r_[1873.4, 1878, 1890:2630:23., 2636, 2648.6], cut0=(.29, 60.), cut1=(-.55, 90.)); out('DoorF_L', '_Chrome', 'satin_silver', [mm(D) for D in f]); out('DoorB_L', '_Chrome', 'satin_silver', [mm(D) for D in r])
    out('DoorF_L', '_Seal_Out', 'lip', L.facing(get(927), (0, -1., .3)))      # планка под рамкой: в файле BMW вывернута
    # губка над рамками; у задней двери она заворачивает за угол и идёт вниз вдоль задней накладки
    S = get(408)['P']*1e3; S = S[S[:, 0, 2] > 1040]; R, T = upper(f[0]['P'], S, np.r_[640:1851:22., 1857, 1865.6]); out('DoorF_L', '_Seal_Out', 'lip', [mm(D) for D in strip(R, T)])
    R, T = upper(r[0]['P'], S, np.r_[1874.2, 1880, 1890:2619:27., 2630]); z = np.r_[1621., 1612, 1600, np.linspace(1580, 1226, 16)]; x = line(C[1], z)-1.2; A = np.stack([x, -H('C', x, z)+1.95, z], -1); g = np.gradient(A, axis=0); g[:, 1] = 0; g = L.unit(g); B = A+np.stack([-g[:, 2], 0*z, g[:, 0]], -1)*6.9; B[:, 1] = -H('C', x, B[:, 2])+3.35; xz = [0, 2]; G = []
    for U, V, rad in ((R, A, 1.8), (T, B, 6.)):
        d, e = L.unit(U[-1]-U[-3])[xz], L.unit(V[2]-V[0])[xz]; f = fillet(U[-1][xz], d/np.linalg.norm(d), V[0][xz], e/np.linalg.norm(e), rad); Q = np.r_[U[:, xz], f, V[:, xz]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; k = np.r_[0:len(U), len(U)+len(f):len(Q)]; from scipy.interpolate import PchipInterpolator as PI; G.append(np.stack([Q[:, 0], PI(s[k], np.r_[U[:, 1], V[:, 1]])(s), Q[:, 1]], -1))
    out('DoorB_L', '_Seal_Out', 'lip', [mm(D) for D in strip(*G)])
    # внутренняя рамка BMW без вывернутой губки у задней стойки и без зубцов над накладкой
    import uph; D = get(1, 2, False); z = np.linspace(1226, 1646, 24); y = lambda P: -P[:, :, 1].mean(1)*1e3; m = lambda P, d: y(P) > H('C', P[:, :, 0].mean(1)*1e3, P[:, :, 2].mean(1)*1e3)-d
    for p, d in ((np.r_[np.c_[line(C[1], z)-2.5, z], np.c_[line(C[1], z)+14, z][::-1]], 11.), (np.array([(2606, 1598), (2668, 1598), (2668, 1622), (2606, 1622.)]), 2.6)): D = uph.punch(D, p*1e-3, (0, 2), lambda P, d=d: m(P, d), .003)
    from doorin import trim; out('DoorB_L', '_Frame', 'plastic', trim(c, D, 'r', (1100, 1112)))
