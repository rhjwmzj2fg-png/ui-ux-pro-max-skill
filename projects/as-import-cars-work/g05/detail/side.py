# Бок кузова xLine: серебристая накладка порога с выемками, чёрный пластик порога с углублениями под ними.
# Местные оси в мм: x назад, z вверх, h = |y| наружу. Строится левая сторона, правая зеркальна.
import numpy as np, lib as L, geo, uph
from scipy.interpolate import UnivariateSpline, PchipInterpolator, RectBivariateSpline
F1 = (np.zeros(3), np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]]))
TAKES = (410, 411, 812, 821, 822)
DEPS = ('front', 'uph')
unit = L.unit
def loc(P): return np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)*1e3
def out(D): D = dict(D); D['P'] = D['P']*1e-3; D['uv'] = D['uv']*1e-3; return L.put(D, F1)
def grain(D): D = out(D); D['uv'] = geo.boxuv(D); return D
def two(O, name, mat, D, one=False):
    """левая деталь и её зеркало (one: обе стороны в одном объекте)"""
    O.add(name+('' if one else '_L'), mat, D); O.add(name+('' if one else '_R'), mat, L.mirror(D))
def smin(a, b, k): return np.minimum(a, b)-np.maximum(k-np.abs(a-b), 0)**2/(4*k)
def sp(P, s):
    """сглаживающая кривая через точки (x, значение), s = разброс замеров"""
    P = np.asarray(P, float); P = P[P[:, 0].argsort()]; return UnivariateSpline(P[:, 0], P[:, 1], k=3, s=len(P)*s*s, ext=0)
def sheet(poly, g, holes=(), lines=(), area=14., ax=1., q=22, e=.01, end=.3):
    """поверхность h = g(x, z) внутри контура; сетка идёт вдоль линий lines (рёбра и границы скруглений), нормали у ребра свои с каждой стороны"""
    import triangle; from shapely.geometry import Polygon, LineString; from shapely.ops import unary_union
    A = Polygon(poly, holes); A = A if A.is_valid else A.buffer(0); V, S, n = [], [], 0
    for r in [A.exterior]+list(A.interiors): p = L.dedup(np.array(r.coords)[:-1], 2e-3); i = np.arange(len(p)); V.append(p); S.append(np.c_[i, np.roll(i, -1)]+n); n += len(p)
    B = A.buffer(-end) if end else A; M = [LineString(l).intersection(B) for l in lines]; M = unary_union([m for m in M if not m.is_empty]) if M else None
    if M is not None and not M.is_empty:
        G = [np.array(m.coords)[:, :2] for m in (M.geoms if hasattr(M, 'geoms') else [M]) if m.geom_type == 'LineString']; P = np.concatenate(G); u, k = np.unique(P.round(5), axis=0, return_inverse=True); k = k.ravel(); a = 0
        for m in G: i = k[a:a+len(m)]; a += len(m); S.append(np.c_[i[:-1], i[1:]][i[:-1] != i[1:]]+n)
        V.append(u)
    V = np.concatenate(V); d = dict(vertices=V/(ax, 1), segments=np.concatenate(S)); H = [np.array(Polygon(h).representative_point().coords[0])/(ax, 1) for h in A.interiors]
    if H: d['holes'] = np.array(H)
    t = triangle.triangulate(d, f'pq{q}a{area/ax:.4f}'); X = (t['vertices']*(ax, 1))[t['triangles']]; Y = X+(X.mean(1, keepdims=True)-X)*.05; f = lambda x, z: np.asarray(g(x.ravel(), z.ravel())).reshape(x.shape)
    N = unit(np.stack([-(f(Y[..., 0]+e, Y[..., 1])-f(Y[..., 0]-e, Y[..., 1]))/(2*e), -(f(Y[..., 0], Y[..., 1]+e)-f(Y[..., 0], Y[..., 1]-e))/(2*e), np.ones(X.shape[:2])], -1)); return L.soup(np.concatenate([X, f(X[..., 0], X[..., 1])[..., None]], -1), N, X)
# --- накладка порога: линии сняты с четырёх снимков (два спереди, два сзади), глубина из параллакса ---
# верхняя кромка: x, z, h
TOP = [(584, 308.8, 914.), (600, 309.3, 913.6), (620, 309.8, 913.4), (740, 312.7, 913.), (820, 314.9, 913.6), (900, 317.1, 915.), (980, 318.8, 915.3), (1060, 321., 916.1), (1140, 322.7, 916.4), (1220, 324.9, 916.8), (1300, 326.5, 916.6), (1380, 328.5, 916.8), (1460, 330.3, 916.4), (1540, 332., 916.1), (1620, 334.1, 916.1), (1700, 336.1, 916.1), (1780, 337.7, 915.7),
       (1860, 339.5, 915.4), (1940, 341.4, 916.2), (1980, 342.5, 917.6), (2020, 343.3, 919.6), (2060, 343.9, 921.8), (2100, 344.7, 924.3), (2140, 345.3, 926.9), (2180, 345.6, 929.2), (2220, 345.9, 931.6), (2260, 346., 933.8), (2300, 345.8, 935.9), (2340, 345.6, 938.3), (2380, 345.4, 941.), (2420, 345., 943.6)]
# ребро между верхней фаской и лицевой гранью
RIDGE = [(584, 305.6, 916.8), (592, 305.3, 919.), (600, 305.1, 920.8), (612, 304.9, 922.9), (625, 304.8, 924.5), (640, 304.8, 925.6), (680, 304.9, 926.8), (720, 305.2, 927.4), (800, 306.9, 928.1), (880, 309.2, 928.9), (960, 311., 929.1), (1040, 312.8, 929.4), (1120, 314.8, 930.2), (1200, 316.5, 930.4), (1280, 318.5, 930.8), (1360, 320.2, 930.8),
         (1440, 321.9, 930.7), (1520, 323.6, 930.6), (1600, 325.3, 930.6), (1680, 327.2, 930.9), (1760, 328.9, 930.7), (1840, 330.6, 930.5), (1920, 332.6, 930.6), (2000, 334.6, 931.4), (2080, 336.9, 933.8), (2160, 339., 937.), (2240, 340.6, 940.), (2320, 341.4, 942.6), (2380, 341.5, 944.6), (2420, 341.3, 945.8)]
CREASE = [(584, 260.), (610, 262.6), (625, 265.6), (640, 269.), (660, 273.6), (680, 277.3), (700, 280.3), (720, 282.8), (745, 285.), (800, 286.6), (960, 290.4), (1120, 294.5), (1200, 296.7), (1280, 298.7), (1360, 300.6), (1600, 306.3), (1680, 308.3), (1760, 310.3), (1840, 312.1), (2080, 317.9), (2160, 320.), (2200, 321.), (2300, 323.6), (2420, 326.6)]   # излом лицевой грани к нижней полосе
LOW = [(606, 266.6), (640, 265.2), (700, 264.7), (740, 264.7), (800, 265.7), (850, 267.2), (1088, 271.9), (1135, 273.), (1235, 275.7), (1335, 278.), (1354, 278.4), (1586, 283.4), (1655, 285.), (1735, 286.8), (1835, 289.), (1846, 289.2), (2078, 295.3), (2105, 296.7), (2145, 298.4), (2205, 301.1), (2265, 304.4), (2325, 307.8), (2385, 311.9), (2420, 314.4)]   # нижняя кромка
KM = [(584, .46), (600, .5), (640, .53), (700, .5), (800, .48), (1120, .48), (1360, .43), (1600, .41), (1840, .4), (2080, .4), (2160, .37), (2240, .35), (2320, .34), (2420, .33)]   # наклон лицевой грани dh/dz
KL = [(584, .87), (2160, .87), (2200, .82), (2260, .6), (2310, .42), (2350, .36), (2420, .34)]                                                       # наклон нижней полосы: сзади сходит на нет
NOTCH = [(853., 875., 1051., 1088., 246.), (1354., 1376., 1556., 1586., 252.5), (1845.5, 1864.5, 2048.5, 2077.5, 258.5)]                              # низ-верх спереди, верх-низ сзади, нижняя граница углубления
class Strip:
    def __init__(s):
        s.zt, s.ht = sp([q[:2] for q in TOP], .25), sp([(q[0], q[2]) for q in TOP], .35); s.zr, s.hr = sp([q[:2] for q in RIDGE], .2), sp([(q[0], q[2]) for q in RIDGE], .25)
        s.zc, s.zb, s.km, s.kl = (PchipInterpolator(*np.array(q, float).T, extrapolate=True) for q in (CREASE, LOW, KM, KL)); s.zc = sp(CREASE, .15); s.zb = sp(LOW, .2)
    def __call__(s, x, z):
        zr, hr, zc = s.zr(x), s.hr(x), s.zc(x); m = hr+s.km(x)*(z-zr); t = hr-(hr-s.ht(x))/np.maximum(s.zt(x)-zr, 1.5)*(z-zr); b = hr+s.km(x)*(zc-zr)-s.kl(x)*(zc-z); return smin(smin(t, m, 2.6), b, .5)
    def outline(s):
        """контур в плане (x, z) против часовой: низ с выемками, задний торец, верх, носик"""
        p, r = [(607., s.zb(607))], [8.]
        def low(a, b, n): [(p.append((x, float(s.zb(x)))), r.append(0)) for x in np.linspace(a, b, n+2)[1:-1]]
        x0 = 620.
        for a, b, c, d, _ in NOTCH:
            low(x0, a-8, 9); x0 = d+8; p.append((a, float(s.zb(a)))); r.append(3.2); up = lambda x: float(s.zc(x))-4.6
            p.append((b, up(b))); r.append(6.5); [(p.append((x, up(x))), r.append(0)) for x in np.linspace(b+10, c-10, 9)]; p.append((c, up(c))); r.append(6.5); p.append((d, float(s.zb(d)))); r.append(3.2)
        low(x0, 2392, 12); p += [(2411.8, float(s.zb(2411.8))), (2418.6, float(s.zt(2418.6)))]; r += [9., 6.]; [(p.append((x, float(s.zt(x)))), r.append(0)) for x in np.linspace(2404, 604, 46)]; p.append((581.8, float(s.zt(584))+.1)); r.append(4.6); return L.dedup(L.rnd(np.array(p), r, 8), 1e-3)
def ringz(P, lines, step):
    """контур с шагом step и узлами на пересечениях с линиями"""
    from shapely.geometry import LineString
    p = L.dense(P, step); q = np.vstack([p, p[:1]]); g = LineString(q); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = list(s[:-1])
    for l in lines:
        c = g.intersection(LineString(l)); t += [g.project(k) for k in (c.geoms if hasattr(c, 'geoms') else [c]) if k.geom_type == 'Point']
    t = np.unique(np.round(t, 4)); t = t[np.r_[True, np.diff(t) > .05]]; return np.stack([np.interp(t, s, q[:, i]) for i in (0, 1)], -1)
def sill(c, O, ic=None):
    import asm; from front import folded, ruled; from shapely.geometry import Polygon; from shapely.ops import unary_union
    st = Strip(); xs = np.arange(575., 2430.1, 5.); lr = [np.c_[xs, st.zr(xs)+d] for d in (-1.05, -.5, 0, .5, 1.05)]; lc = [np.c_[xs, st.zc(xs)+d] for d in (-1.15, -.55, 0, .55, 1.15)]; at = lambda P, f, d=0.: np.c_[P, f(P[:, 0], P[:, 1])+d]
    P = ringz(st.outline(), lr+lc, 3.); D = asm.smooth(c, (812,), 3); D = {k: D[k][D['P'][..., 1].mean(1) < 0].astype(float) for k in ('P', 'N')}
    # пластик порога у xLine утоплен глубже чертежа: поле сдвига по замерам у накладки, к арке, концу порога и низу сходит на нет
    z0 = lambda q: (q[:, 0] > .45) & (q[:, 0] < 2.47) & (q[:, 1] < -.84) & (q[:, 2] > .2) & (q[:, 2] < .37); sc = np.array([.18, 1., 1.]); D = L.refine(dict(D, P=D['P']*sc), .012, lambda q: z0(q/sc), 7); D['P'] = D['P']/sc; k0 = L.Skin(D); cad = lambda x, z: next((-r[1]*1e3 for d in (0, -2, -4, -7) for r in [k0.ray((x*1e-3, -1.06, (z+d)*1e-3), (0, 1., 0))[0]] if r is not None), np.nan); W = []
    for x in np.r_[np.arange(590., 2400., 60.), 2412]: W += [(x, float(st.zt(x))+1.5, cad(x, st.zt(x)+1.5)-float(st.ht(x))-1.), (x, float(st.zt(x))+9, cad(x, st.zt(x)+9)-float(st.ht(x))-1.2), (x, float(st.zb(x))-1.5, cad(x, st.zb(x)-1.5)-float(st(x, st.zb(x)))-.6), (x, 228., 0), (x, 205., 0)]
    W = [(x, z, np.clip(d, 0, 9)) for x, z, d in W if np.isfinite(d)]+[(x, z, 0.) for x in (455., 480., 2440., 2465.) for z in (205., 235., 265., 295., 320., 350.)]; dl = L.tps(np.array(W), 30.); X = loc(D['P']); m = z0((D['P'].mean(1)))
    def move(Q): R = np.array(Q, float); q = loc(R); w = np.clip((q[:, 0]-455)/40, 0, 1)*np.clip((2465-q[:, 0])/30, 0, 1)*np.clip((q[:, 1]-205)/25, 0, 1)*(q[:, 2] > 840)*(q[:, 1] < 372); d = np.zeros(len(R)); i = w > 0; d[i] = np.maximum(dl(q[i, 0], q[i, 1]), 0)*w[i]; R[:, 1] += d*1e-3; return R
    A = {k: v[m] for k, v in D.items()}; B = {k: v[~m] for k, v in D.items()}; A = L.warp(dict(A, uv=np.zeros(A['P'].shape[:2]+(2,))), move, 2e-4); k1 = L.Skin(A)
    gx, gz = np.arange(560., 2446., 12.), np.arange(236., 372., 3.); G = np.full((len(gx), len(gz)), np.nan)
    for i, x in enumerate(gx):
        for j, z in enumerate(gz): r = k1.ray((x*1e-3, -1.06, z*1e-3), (0, 1., 0))[0]; G[i, j] = np.nan if r is None or -r[1] < .88 else -r[1]*1e3
        ok = np.isfinite(G[i]); G[i] = np.interp(gz, gz[ok], G[i, ok])
    cl = RectBivariateSpline(gx, gz, G, kx=3, ky=2, s=len(gx)*len(gz)*.02**2).ev
    # углубления под выемками: пологий треугольный заход спереди, плоское дно, ступенька сзади
    Q, ln, rec = [], [], []
    for a, b, cc, d, zl in NOTCH:
        zf, ze = float(st.zb(a)), float(st.zb(d)); Fp, Gp, Hp, Kp = np.array([a, zf]), np.array([a+1.17*(zf-zl), zl]), np.array([d+4.5-.53*(ze-zl-1), zl+1]), np.array([d+4.5, ze]); u = Kp-Hp; nn = unit(np.array([-u[1], u[0]])); Mp = np.array([a+28., zf]); up = (Mp-Gp)/np.linalg.norm(Mp-Gp); up2, uf = unit(u), unit(Fp-Gp)
        rec.append((Fp, Gp, Hp, Kp, nn, zl)); H1, K1 = Hp+nn*1.5, Kp+nn*1.5; Q.append(Polygon([Fp+uf*14-(1.2, 0), Gp-(1., 1.2), Hp+(1.2, -1.2), Kp+up2*3+(1.4, 0)])); ln += [np.array([Fp+uf*14, Gp]), np.array([Gp+up*(zf+20-zl), Gp]), np.array([Gp, Hp]), np.array([Hp, Kp+up2*3]), np.array([H1, K1+up2*3])]
    def deep(x, z):
        """глубина углубления под поверхностью пластика"""
        y = np.zeros(np.shape(x))
        for Fp, Gp, Hp, Kp, nn, zl in rec:
            zz = zl+(x-Gp[0])/(Hp[0]-Gp[0])*(Hp[1]-Gp[1]); D0 = (6.2-1.6*np.clip((x-Fp[0])/(Kp[0]-Fp[0]), 0, 1))*(z-zz)/(Fp[1]-zl); xf = Fp[0]+(Fp[1]-z)*(Gp[0]-Fp[0])/(Fp[1]-zl); D1 = 6.2/28.*(x-xf); w = ((x-Kp[0])*nn[0]+(z-Kp[1])*nn[1])/1.5; w = np.clip(w, 0, 1); y = np.maximum(y, np.maximum(np.minimum(D0, D1), 0)*w)
        return y
    cv = lambda x, z: cl(x, z)-deep(x, z); gap = 1.3; H0 = L.inset(P, -gap); H1 = L.inset(P, -gap-1.5)
    U = unary_union([Polygon(P).buffer(gap+3.2)]+Q); U = np.array(U.exterior.coords)[:-1]; U = L.ccw(U); a = uph.punch(A, L.inset(U, .15)*1e-3, (0, 2), lambda p: p[..., 1].max(1) < -.88)
    # накладка: лицо по трём граням, кромка со скруглением, стенка до пластика
    b = at(P, st); I = L.inset(P, 1.7); w = b.copy(); w[:, 2] = np.minimum(b[:, 2]-3., cv(H0[:, 0], H0[:, 1])-5.5); X_, V_ = folded([[at(I, st), b], [b, w]], [np.full((len(P), 1), 1.15)], 5); R = L.facing(ruled(X_, V_, True), lambda q: np.stack([0*q[:, 0], 0*q[:, 0], 1+0*q[:, 0]], -1)); S = sheet(I, st, (), lr+lc, 9., 4.)
    two(O, 'Sill_Strip', 'satin_silver', out(L.cat(S, R)))
    # пластик вокруг накладки: кромка отверстия, углубления, чёрное дно зазора
    b2 = at(H0, cv); w2 = b2.copy(); w2[:, 2] -= 7.; X2, V2 = folded([[at(H1, cv), b2], [b2, w2]], [np.full((len(P), 1), .8)], 4); R2 = L.facing(ruled(X2, V2, True), lambda q: np.stack([0*q[:, 0], 0*q[:, 0], 1+0*q[:, 0]], -1)); C2 = sheet(U, cv, [H1], ln, 14., 1.5)
    f = np.stack([np.c_[L.inset(P, 1.2), b2[:, 2]-5.], np.c_[L.inset(P, -gap-.2), b2[:, 2]-5.]]); fl = L.facing(ruled(f, np.broadcast_to(unit(np.c_[f[1, :, :2]-f[0, :, :2], np.zeros(len(P))]), f.shape), True), (0, 0, 1))
    box = lambda D: dict(P=D['P'], N=D['N'], uv=geo.boxuv(D)); two(O, 'Cladding_Sill', 'plastic_ext', L.cat(box(a), box(B), grain(L.cat(C2, R2)))); two(O, 'Cladding_Sill', 'black', out(fl))
# --- воздуховод за передним колесом: серебристая рамка вокруг щели, сзади передней стойки глубокая стенка ---
# высоты лицевой стороны по вершинам BMW: передняя стойка с нижней площадкой и утопленная задняя
FRO = [(421.5, 653.2, 966.9), (428.2, 651.7, 967.1), (440., 616.9, 965.9), (449.8, 610.3, 965.8), (458., 582.8, 964.3), (475.1, 562.5, 963.1), (476.4, 548.2, 961.9), (490.2, 511.7, 958.3), (507.6, 502.3, 957.5), (509.4, 487.4, 955.7), (516.1, 464.3, 952.3), (528.8, 462.1, 952.2), (536.8, 439.4, 948.2), (551.3, 434.8, 945.4), (536., 429.4, 946.2), (421., 666.3, 966.4), (440., 667., 966.2), (463.8, 664.3, 965.3), (480., 652., 964.), (505., 610., 962.)]
REA = [(543.7, 496.1, 948.), (540.4, 526.3, 950.7), (551.7, 517.8, 950.9), (554.3, 503.7, 949.6), (548.4, 541.1, 952.8), (536.6, 564.5, 954.8), (518.8, 577.3, 954.8), (521.5, 560.2, 952.5), (493.1, 614.2, 957.1), (513.5, 611.4, 958.7), (475.1, 644.8, 959.8), (486.9, 654.1, 962.4), (541.3, 459.5, 944.3), (557.5, 446.6, 945.)]
def poly2(P):
    """квадратичная поверхность через точки (x, z, h)"""
    P = np.array(P, float); B = lambda x, z: np.stack([1+0*x, x, z, x*x, x*z, z*z], -1); u = lambda x: (np.asarray(x, float)-490)/60; v = lambda z: (np.asarray(z, float)-545)/100; k = np.linalg.lstsq(B(u(P[:, 0]), v(P[:, 1])), P[:, 2], rcond=None)[0]; return lambda x, z: B(u(x), v(z))@k
def breather(c, O, ic=None):
    from front import folded, ruled; from scipy.interpolate import splprep, splev, CubicSpline
    b = [loc(q[0]) for q in L.borders(c.raw(410))]; b = max((q for q in b if q[:, 0].min() > 380 and q[:, 0].max() < 600 and q[:, 1].min() > 400), key=len); q = L.dedup(b[:, :2], .3); q = L.ccw(q); t = splprep(np.vstack([q, q[:1]]).T, s=len(q)*.12**2, per=True)[0]; H = L.resample(np.stack(splev(np.linspace(0, 1, 1200, endpoint=False), t), -1), 2.2, True)
    # щель: задняя кромка, верх, передняя кромка, острый низ
    zr = np.array([459.5, 495.1, 514.6, 532.8, 540.6, 560.2, 614.2, 644.8]); fr = CubicSpline(zr, np.array([541.3, 538.7, 536.8, 533.3, 530.5, 521.5, 493.1, 475.1])-3.5); zf = np.array([457., 494.3, 540.9, 576.2, 652.1]); ff = CubicSpline(zf, np.array([536.8, 516.2, 490.8, 471.9, 432.1])-3.3, bc_type='natural')
    zz = np.linspace(462, 640, 24); p = [(float(fr(z)), z) for z in zz]+[(465.4, 660.1), (424.6, 660.)]+[(float(ff(z)), z) for z in np.linspace(646, 462, 24)]+[(537.4, 451.5)]; r = [0.]*24+[15., 4.5]+[0.]*24+[2.2]; J = L.dense(L.rnd(np.array(p), r, 8), 2.2)
    hp, hr = poly2(FRO), poly2(REA); ss = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); zL = lambda x: 444.1+.04*(x-539.7); zU = lambda x: np.maximum(454-(x-537.7)*.5636, zL(x)+3.5); xL = lambda z: 537.2+(455-z)*.2
    def h(x, z):
        a, b_ = ff(np.clip(z, 455, 672)), fr(np.clip(z, 455, 668)); b_ = b_+40*ss((z-645)/16); T = np.where(z > 455, ss((x-a)/np.maximum(b_-a, .5)), np.clip((z-zL(x))/(zU(x)-zL(x)), 0, 1)*np.clip((x-xL(z))/.7+.5, 0, 1)); return hp(x, z)+(hr(x, z)-hp(x, z))*T
    at = lambda P, d=0.: np.c_[P, h(P[:, 0], P[:, 1])+d]; up = lambda q: np.stack([0*q[:, 0], 0*q[:, 0], 1+0*q[:, 0]], -1)
    # наружная кромка: спереди узкое скругление, сзади широкая фаска
    A = L.inset(H, 2.3); m, _ = L.vn2(A); w = 1.6+2.*ss((m[:, 0]+.1)/.7)*ss((A[:, 1]-428)/26); I0 = A-m*(1.9*w)[:, None]; b0 = at(A); b0[:, 2] = h(I0[:, 0], I0[:, 1])-.45*w; X, V = folded([[at(I0), b0], [b0, b0-(0, 0, 6.)]], [(w*1.5)[:, None]], 6); R1 = L.facing(ruled(X, V, True), up)
    # щель: спереди скругление 3 мм и стенка 10 мм, сзади мелкая кромка
    J = L.ccw(J); n, _ = L.vn2(J); fw = ss((-n[:, 0]-.1)/.5)*ss((J[:, 1]-450)/14.); rr = 1.+1.6*fw; K = J+n*(rr*1.8)[:, None]; e = at(J); e[:, 2] = h(K[:, 0], K[:, 1])-.35*fw; g = e.copy(); g[:, 2] -= 4.5+6.*fw; g[:, 0] += 1.2*fw; X, V = folded([[at(K), e], [e, g]], [rr[:, None]*1.1], 6); R2 = L.facing(ruled(X, V, True), up)
    ln = [np.c_[np.linspace(539.6, 557, 12), zL(np.linspace(539.6, 557, 12))], np.c_[np.linspace(537.7, 554.6, 12), zU(np.linspace(537.7, 554.6, 12))], np.array([(xL(455.)-.35, 455.), (xL(444.)-.35, 444.)]), np.array([(xL(455.)+.35, 455.), (xL(444.)+.35, 444.)])]
    S = sheet(I0, h, [K], ln, 6., 1., end=.15); two(O, 'Breather', 'satin_silver', out(L.cat(S, R1, R2)))
    F0_, F1_ = b0-(0, 0, 3.4), np.c_[A+m*3.2, b0[:, 2]-3.4]; two(O, 'Breather', 'black', out(L.facing(ruled(np.stack([F0_, F1_]), np.stack([np.c_[m, 0*w]]*2), True), up)))
    k = fw > .02; g2 = g.copy(); g2[:, 2] -= 16*np.maximum(fw, .02); B = ruled(np.stack([g, g2]), np.broadcast_to([0, 0, -1.], (2, len(g), 3)), True); ce = J.mean(0); B = L.facing(B, lambda q: np.c_[ce-q[:, :2], 0*q[:, 0]]); two(O, 'Breather', 'black', out(B))
# --- щели дверей: на всех снимках это чистая чёрная линия, поэтому в 2,2 мм под лаком лежит матовая чёрная лента (при открытой двери её можно скрыть) ---
SEAM = dict(A=((408, 410, 413, 371, 1034), range(736, 771), (336, 1064), [(330, 605), (685, 594), (800, 588), (900, 589), (1000, 594), (1064, 613)]),
            B=(range(736, 771), range(668, 702), (358, 1132), [(350, 1721), (500, 1705), (650, 1718), (800, 1708), (900, 1707), (1021, 1719), (1060, 1728), (1132, 1750)]),
            C=(range(668, 702), (408, 410, 413, 371, 1034), (908, 1192), [(900, 2832), (960, 2846), (1010, 2857), (1060, 2865), (1110, 2867), (1192, 2849)]))
GAPA = 1.6   # щель крыла и двери у BMW 6,2 мм, на трёх снимках она такая же, как между дверями (4,6 мм): кромка крыла сдвинута назад
def seams(c):
    """края щелей: лучи снаружи; -> {щель: (z, xa, ha, xb, hb)}"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; T = {}
    def bv(ids):
        k = tuple(ids)
        if k not in T: P = np.concatenate([loc(np.asarray(c.raw(i)['P'])) for i in k]); T[k] = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(P.size//3).reshape(-1, 3).tolist())
        return T[k]
    R = {}
    for k, (a, b, (z0, z1), g) in SEAM.items():
        ta, tb, f, o = bv(a), bv(b), PchipInterpolator(*np.array(g, float).T), []
        for z in np.linspace(z0, z1, int((z1-z0)/9)+1):
            x = np.arange(float(f(z))-24, float(f(z))+24, .2); H = np.full((2, len(x)), -1e9)
            for i, t in enumerate((ta, tb)):
                for j, u in enumerate(x):
                    q = t.ray_cast(Vector((u, z, 1300.)), Vector((0, 0, -1.)))[0]
                    if q is not None: H[i, j] = q[2]
            m = max(np.median(H[0][:20]), np.median(H[1][-20:])); p, q = np.where(H[0] > m-3)[0], np.where(H[1] > m-3)[0]
            if len(p) and len(q) and 2 < x[q[0]]-x[p[-1]] < 9: o.append((z, x[p[-1]], H[0][p[-1]], x[q[0]], H[1][q[0]]))
        o = np.array(o); R[k] = [sp(np.c_[o[:, 0], o[:, i]], .35) for i in range(1, 5)]+[(z0, z1)]
    return R
def gaps(c, O):
    from front import ruled; up = np.array([0, 0, 1.])
    Q = seams(c)
    for k, (xa, ha, xb, hb, (z0, z1)) in Q.items():
        z = np.linspace(z0-(8 if k != 'C' else 0), z1+4, 140); d = GAPA if k == 'A' else 0; w = 2.2; X = np.stack([np.c_[xa(z)-5., z, ha(z)-w-.6], np.c_[xa(z)+d+.2, z, ha(z)-w], np.c_[xb(z)+.6, z, hb(z)-w]]); two(O, {'A': 'Gap_Fender', 'B': 'Gap_Door', 'C': 'Gap_Quarter'}[k], 'lamp_seal', out(L.facing(ruled(X, np.gradient(X, axis=0)), up)))
    # кромка крыла: последние 6 мм панели и её загиб сдвигаются к двери
    import asm; xa, _, _, _, (z0, z1) = Q['A']; D = asm.smooth(c, (410,), 4, True); P = loc(D['P']); z = P[..., 1]; e = xa(np.clip(z, z0, z1)); t = np.clip((P[..., 0]-(e-6.5))/6., 0, 1)*np.clip((1078-z)/24, 0, 1)*(P[..., 2] > 860); P[..., 0] += GAPA*t*(P[..., 0] < e+3); two(O, 'Body', 'paint', out(dict(P=P, N=np.stack([D['N'][..., 0], D['N'][..., 2], -D['N'][..., 1]], -1), uv=P[..., :2])), one=True)
def main(c, O, ic): sill(c, O); breather(c, O); gaps(c, O)
