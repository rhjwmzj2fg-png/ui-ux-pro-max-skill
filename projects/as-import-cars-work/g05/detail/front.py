# Передняя часть xLine: решётка (серебристые ламели, чёрный короб), камера, противотуманки, серебристые накладки, датчики, защита бампера, подложка за проёмами.
# Местные оси деталей в мм: a = |y| (левая сторона), z вверх, h к носу (−x). Правая сторона зеркальна.
import numpy as np, lib as L, geo, emblem
F0 = (np.zeros(3), np.array([[0, -1., 0], [0, 0, 1.], [-1., 0, 0]]))
SLAT = {379: [(62.9, 625.9), (70.2, 623.), (76.1, 621.4), (75.6, 665.2), (68.95, 679.), (68.75, 808.3), (75.05, 825.9), (75.1, 866.2), (62.8, 863.4)], 380: [(111.1, 618.), (123.6, 617.8), (123.95, 663.6), (117.5, 677.5), (119., 810.), (125.3, 827.3), (125.6, 873.), (113.6, 871.9)],
        378: [(159., 618.3), (171.5, 618.6), (172.45, 665.), (166.2, 678.5), (169.05, 812.), (175.6, 829.), (176.4, 876.4), (164.4, 875.8)], 377: [(206.9, 620.1), (219.5, 620.7), (220.95, 666.9), (214.75, 679.4), (219.05, 813.8), (225.7, 829.6), (227.2, 878.), (215.3, 877.8)],
        375: [(255., 623.1), (267.5, 624.1), (269.45, 670.4), (263.5, 682.5), (269.3, 815.6), (275.6, 830.5), (278., 878.3), (266.2, 878.4)], 376: [(303.2, 628.9), (316., 633.2), (318.6, 676.4), (312.4, 689.3), (319.5, 817.5), (326.6, 834.6), (328.7, 876.9), (317., 877.4)],
        374: [(352.2, 660.9), (365.6, 675.3), (366.5, 688.2), (360.9, 703.2), (368.6, 818.9), (376., 834.9), (378., 864.), (366.2, 869.5)]}   # контуры серебристых граней: прямые BMW, углы сняты с её же кромок
RIB = (386, 384, 387, 382, 381, 383, 385, 388)
TAKES = (806, 1029, 1030, 372, 390, 1038, 1039, 1040, 1041, 1042, 1043, 1071, 1072, 1233, 1234)+tuple(SLAT)+RIB+tuple(range(392, 407))
DEPS = ('alloyv', 'uph', 'emblem')
unit = L.unit
def loc(P): return np.stack([-P[..., 1], P[..., 2], -P[..., 0]], -1)*1e3
def out(D): D = dict(D); D['P'] = D['P']*1e-3; D['uv'] = D['uv']*1e-3; return L.put(D, F0)
def two(O, name, mat, D, sep=True):
    """левая деталь и её зеркало"""
    O.add(name+('_L' if sep else ''), mat, D); O.add(name+('_R' if sep else ''), mat, L.mirror(D))
def loop(c, n, k=0):
    """самый длинный край детали BMW в местных осях, без повтора точки"""
    D = c.raw(n); b = sorted(L.borders(dict(P=D['P'], N=D['N'])), key=lambda q: -len(q[0])); p = loc(b[k][0]); return p[:-1] if np.linalg.norm(p[0]-p[-1]) < 1e-3 else p
def ring(p, step):
    """гладкий замкнутый контур"""
    from scipy.interpolate import CubicSpline
    p = np.asarray(p, float); p = p[np.linalg.norm(p-np.roll(p, 1, 0), axis=1) > 1e-4]; q = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return CubicSpline(s, q, bc_type='periodic')(np.linspace(0, s[-1], int(np.ceil(s[-1]/step)), endpoint=False))
def height(c, n, rms=.045):
    """гладкая высота h(a, z) по вершинам детали BMW; сглаживание снимает округление координат до .1 мм"""
    V = np.unique(loc(c.raw(n)['P']).reshape(-1, 3).round(3), axis=0); V = V[np.unique(V[:, :2].round(2), axis=0, return_index=True)[1]]; f = None
    for s in 10.**np.arange(0, 7.1, .5):
        g = L.tps(V, s); f = g if f is None or np.sqrt(((g(V[:, 0], V[:, 1])-V[:, 2])**2).mean()) < rms else f
        if f is not g: break
    return f
def along(c, n, P, k=8., rms=.05):
    """гладкая высота h(a, z) узкой ламели: ряды вершин BMW стоят через 20 мм, поэтому ось вдоль ламели сжата в k раз, поперёк отсчёт от внутренней кромки"""
    P = np.asarray(P, float); lo = lambda z: P[0, 0]+(P[-1, 0]-P[0, 0])*(np.asarray(z, float)-P[0, 1])/(P[-1, 1]-P[0, 1]); V = np.unique(loc(c.raw(n)['P']).reshape(-1, 3).round(3), axis=0); W = np.c_[V[:, 0]-lo(V[:, 1]), V[:, 1]/k, V[:, 2]]; W = W[np.unique(W[:, :2].round(2), axis=0, return_index=True)[1]]; f = None
    for s in 10.**np.arange(-1, 6.1, .5):
        g = L.tps(W, s); f = g if f is None or np.sqrt(((g(W[:, 0], W[:, 1])-W[:, 2])**2).mean()) < rms else f
        if f is not g: break
    return lambda a, z: f(np.asarray(a, float)-lo(z), np.asarray(z, float)/k)
def outward(W, p):
    """стенки вокруг узкого высокого контура p смотрят от его оси"""
    b = np.linspace(p[:, 1].min(), p[:, 1].max(), 40); a = np.array([p[np.abs(p[:, 1]-v) < 9, 0].mean() for v in b]); return L.facing(W, lambda P: np.stack([P[:, 0]-np.interp(P[:, 1], b, a), 0*P[:, 0], 0*P[:, 0]], -1))
def floor(c):
    """дно короба решётки: гладкий многочлен по граням BMW, обращённым вперёд"""
    V = loc(c.raw(1029)['P']); fn = np.cross(V[:, 1]-V[:, 0], V[:, 2]-V[:, 0]); X = V.mean(1)[np.abs(fn[:, 2]) > .93*np.maximum(np.linalg.norm(fn, axis=1), 1e-9)]
    def B(a, z): u, w = (np.ravel(a)-218)/200, (np.ravel(z)-748)/130; return np.stack([u**i*w**j for i in range(4) for j in range(4-i)], -1)
    w = np.ones(len(X))
    for _ in range(12): k = np.linalg.lstsq(B(X[:, 0], X[:, 1])*w[:, None], X[:, 2]*w, rcond=None)[0]; w = 1/(1+((X[:, 2]-B(X[:, 0], X[:, 1])@k)/2.5)**2)
    return lambda a, z: (B(a, z)@k).reshape(np.shape(a))
BAR_W = {386: (4.6, 6., 6.3, 6.3, 5.), 384: (5.2, 6.1, 6.4, 6.4, 4.9), 387: (5.1, 6.2, 6.5, 6.4, 4.9), 382: (5.1, 5.9, 6.3, 6.3, 5.), 381: (4.3, 5.4, 6., 6., 5.), 383: (3.8, 4.8, 5.4, 5.6, 4.9), 385: (3.6, 4.4, 4.9, 5.3, 4.9), 388: (3.6, 4.2, 4.7, 4.9, 4.4)}   # ширина серебристой вставки снизу вверх на долях 0 .25 .5 .8 1 (фронтальный снимок)
def bar(c, n):
    """контур вставки заслонки: осевая линия детали BMW, ширина со снимка"""
    from scipy.interpolate import PchipInterpolator as PC
    o = loop(c, n)[:, :2]; z0, z1 = o[:, 1].min(), o[:, 1].max(); lo, hi = o[o[:, 1] < z0+1.2, 0].mean(), o[o[:, 1] > z1-1.2, 0].mean(); t = np.linspace(0, 1, 9); w = PC([0, .25, .5, .8, 1.], BAR_W[n])(t)/2; m = lo+(hi-lo)*t-.3; z = z0+(z1-z0)*t
    return L.rnd(np.vstack([np.c_[m+w, z], np.c_[m-w, z][::-1]]), [1.1]+[30.]*7+[1.6, 1.6]+[30.]*7+[1.1], 4)
def grille(c, O):
    R = ring(loop(c, 1029), 9.); fl = floor(c); at = lambda q, f, d=0.: np.c_[q, f(q[:, 0], q[:, 1])+d]; ce = R[:, :2].mean(0); B = {n: L.dense(bar(c, n), 3.) for n in RIB}; H = {n: L.inset(p, -2.) for n, p in B.items()}; S = []
    G = [L.facing(L.drape(L.gridfill(R[:, :2], [L.inset(h, -.35) for h in H.values()], 9.), fl, 1e-2), (0, 0, 1)), L.facing(L.loft([R, at(R[:, :2], fl, -1.)]), lambda P: np.c_[ce-P[:, :2], 0*P[:, :1]])]
    for n in RIB:                                 # вставка в пазу глянцевой заслонки
        p, h = B[n], H[n]; S.append(L.facing(L.drape(L.plate(p, .15, -2.4, .7, step=2.2, seg=3), fl, 1e-2, True), (0, 0, 1))); G += [L.facing(L.loft([at(L.inset(h, -.35), fl), at(h, fl, -.35), at(h, fl, -2.4)], soft=(1,)), (lambda q: lambda P: -np.stack([P[:, 0]-np.interp(P[:, 1], *q), 0*P[:, 0], 0*P[:, 0]-.3], -1))((lambda z: (z, np.array([p[np.abs(p[:, 1]-v) < 9, 0].mean() for v in z])))(np.linspace(p[:, 1].min(), p[:, 1].max(), 30)))), L.facing(L.drape(L.flat(h, -2.3), fl, 1e-2), (0, 0, 1))]
    for n in SLAT:
        q = np.array(SLAT[n]); d = q[-2:]-[q[0], q[0]]; q[-2:] += 7.*d/np.linalg.norm(d, axis=1)[:, None]; g = along(c, n, SLAT[n]); p = L.dense(L.inset(L.rnd(q, [1.]*(len(q)-6)+[2.5, 3.5, 4., 3., 1., 1.], 5), -.42), 3.); S.append(L.facing(L.drape(L.plate(p, 0., -3., 1.15, step=2.2, seg=3), g, 1e-2, True), (0, 0, 1)))
        q0, q1, q2 = L.inset(p, .3), L.inset(p, -1.9), L.inset(p, -5.4); m = at(q1, fl); m[:, 2] = .5*(m[:, 2]+g(p[:, 0], p[:, 1])); G.append(outward(L.loft([at(q0, g, -1.4), m, at(q2, fl, -1.)], soft=(1,)), p))
    two(O, 'Grille_Slats', 'satin_silver', out(L.cat(*S))); two(O, 'Grille_Core', 'gloss', out(L.cat(*G)))
# --- серебристая накладка xLine вокруг бокового воздухозаборника ---
# огибающая поверхность накладки: (a, z, h) по гребням чёрной вставки и носу нижней планки BMW
LIP = [(873.7, 400, 680.5), (882., 400, 671.), (875.9, 420, 683.6), (885., 420, 673.), (876.5, 440, 686.9), (886., 440, 676.), (876.8, 460, 690.3), (886.5, 460, 679.), (876.9, 480, 693.7), (887., 480, 682.), (874.4, 540, 705.1), (885.5, 540, 691.), (859.6, 555, 720.8), (874., 555, 707.), (852.6, 565, 728.8), (867., 565, 715.), (857., 585, 724.2), (870., 585, 713.2), (880., 590, 702.), (859., 592, 722.), (871., 600, 708.5), (880., 605, 702.)]
BAR = [(630, 820.5), (650, 820.8), (660, 820.5), (680, 817.6), (700, 812.), (720, 803.), (740, 793.4), (760, 783.1), (780, 772.8), (800, 762.5), (820, 751.4), (835, 742.9)]
NOSE = [(430, 911.5), (445, 909.5), (470, 908.9), (485, 909.), (500, 905.2), (525, 896.), (550, 885.4), (575, 874.), (600, 861.7), (625, 849.), (650, 835.8), (675, 822.4), (700, 808.6), (725, 794.6), (750, 780.), (775, 765.2), (790, 755.9), (805, 746.6)]
def skin():
    P = LIP+[(a, z, h) for a, h in BAR for z in (560, 575, 592)]+[(a, z, h-(1.2 if z < 435 else 0.)) for a, h in NOSE for z in (432, 442)]; f = L.tps(np.array(P, float), 1.)
    from scipy.interpolate import RectBivariateSpline as RB
    a, z = np.arange(425., 900., 5.), np.arange(420., 605., 5.); A, Z = np.meshgrid(a, z, indexing='ij'); return RB(a, z, f(A, Z))
def azim(f, a, z):
    """косинус поворота поверхности накладки в плане: глубина по нормали p -> смещение по h = p/cos"""
    return 1/np.sqrt(1+f.ev(np.clip(a, 640, 886), np.minimum(z, 604), 1, 0)**2)
def ruled(X, V, closed=False):
    """лента по рядам X (K, n, 3) с поперечными касательными V: нормаль = касательная пути × V; лицо задаёт вызывающий (L.facing)"""
    tp = unit(np.roll(X, -1, 1)-np.roll(X, 1, 1)) if closed else unit(np.gradient(X, axis=1)); M = unit(np.cross(tp, V)); K, n = X.shape[:2]; i = np.arange(n if closed else n-1); j = (i+1) % n; d = np.linalg.norm(np.roll(X, -1, 1)-X, axis=2).mean(0); uu = np.r_[0, np.cumsum(d)]; a1 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=2).mean(1))]; F = []
    for k in range(K-1):
        q = lambda A: np.concatenate([np.stack([A[k][i], A[k][j], A[k+1][j]], 1), np.stack([A[k][i], A[k+1][j], A[k+1][i]], 1)]); c = lambda x, y: np.stack([x, np.full(len(i), y)], -1); u0, u1 = uu[i], uu[i+1]; F.append(L.soup(q(X), q(M), np.concatenate([np.stack([c(u0, a1[k]), c(u1, a1[k]), c(u1, a1[k+1])], 1), np.stack([c(u0, a1[k]), c(u1, a1[k+1]), c(u0, a1[k+1])], 1)])))
    return L.clean(L.cat(*F))
bz = lambda A, B, C, x: ((1-x)**2*A+2*x*(1-x)*B+x*x*C, unit(2*(1-x)*(B-A)+2*x*(C-B)))
def folded(strips, r, seg=5):
    """ряды с мягкими рёбрами: strips = полосы (K, n, 3) с общими крайними рядами, r = радиусы рёбер между ними -> (X, V)"""
    S = [np.array(q, float) for q in strips]; G = [unit(np.gradient(q, axis=0)) if len(q) > 2 else unit(np.repeat((q[1]-q[0])[None], 2, 0)) for q in S]; X, V = [], []; back = np.zeros(S[0].shape[1:])
    for i, (q, g) in enumerate(zip(S, G)):
        q = q.copy(); lo = 0
        if i: q[0] = nxt; g[0] = gn
        if i < len(S)-1:
            e = S[i][-1]; va = unit(S[i][-1]-S[i][-2]); vb = unit(S[i+1][1]-S[i+1][0]); la, lb = np.linalg.norm(S[i][-1]-S[i][-2], axis=1)[:, None], np.linalg.norm(S[i+1][1]-S[i+1][0], axis=1)[:, None]; rr = np.minimum(np.minimum(r[i], .45*la), .45*lb); A, C = e-va*rr, e+vb*rr; q[-1] = A; g[-1] = va; X += list(q); V += list(g)
            for x in np.linspace(0, 1, seg+2)[1:-1]: p, v = bz(A, e, C, x); X.append(p); V.append(v)
            nxt, gn = C, vb
        else: X += list(q); V += list(g)
    return np.stack(X), np.stack(V)
# контур лицевой грани против часовой: (a, z, скругление угла), затем сдвиги первой и второй грани за ребром на отрезке до следующего узла: начало, конец; радиус второго ребра.
# Размеры сняты с фронтального снимка (z, a: среднее левой и правой стороны) и двух боковых (глубина)
def face():
    n, e = [], []
    def seg(a, z, r, d0, d1=None, r2=.7): n.append((a, z, r)); e.append((np.r_[np.ravel(d0), r2], np.r_[np.ravel(d1 if d1 is not None else d0), r2]))
    U = ((0, .5, -6), (0, 1.2, -13)); OU = ((.3, 0, -3), (.3, 0, -8)); T = lambda dz, dh: ((0, dz, dh), (0, dz-1.2, dh-4.))
    for i, (a, z) in enumerate(((452.5, 425.8), (480, 428.4), (500, 429.6), (550, 430.6), (600, 431.2), (650, 431.7), (700, 432.2), (750, 432.7), (812, 433.), (860, 433.2))): seg(a, z, 0 if i else 2., U)
    for i, (a, z) in enumerate(((889.4, 433.5), (889.6, 460), (889.4, 480), (889., 500), (888.6, 520), (888., 540), (887.2, 560), (886.4, 575))): seg(a, z, 0 if i else 1.8, OU)
    J = [(885.8, 588.4, 1.8, .4, -.9), (870, 584.9, 0, 3., -8.8), (851., 581.1, 16., 5.8, -13.2), (800, 578.8, 0, 6.8, -15.), (750, 576.9, 0, 6.5, -14.6), (700, 574.7, 0, 6., -13.2), (674, 573.8, 0, 3.7, -8.), (648.5, 573.2, 3.4, .5, -1.1)]
    for p, q in zip(J[:-1], J[1:]): seg(*p[:3], T(*p[3:]), T(*q[3:]))
    seg(648.5, 573.2, 3.4, ((.2, -.1, -3), (.3, -.2, -7))); D = ((0, .3, -4), (0, .8, -10))
    for a, z, r in ((641.8, 563.8, 2.2), (700, 563.2, 0), (750, 564.2, 0), (800, 565.1, 0)): seg(a, z, r, D)
    seg(847., 565.9, 11., ((-.36, -.5, -.8), (-.36, -.5, -9)), ((-1.9, -1.4, -2.2), (-2., -1.5, -11)))
    V = ((-3., 0, -3), (-3.2, 0, -11)); seg(871.2, 548.5, 9., ((-2.3, 0, -2.4), (-2.5, 0, -11)), V); seg(873.4, 500, 0, V); seg(874.4, 480, 0, V); seg(875.2, 457., 4., ((-3.3, 6.1, -3.5), (-3.5, 8., -12)), ((0, 7.4, -11.), (0, 15., -40)))
    Q = [(856.5, 443.2, 5., 7.6, -10.5, 15., -41., .7), (800, 442.3, 0, 8.6, -11., 15.8, -42.5, .8), (750, 441.6, 0, 9.6, -12., 16.2, -44., 1.), (700, 441., 0, 10.8, -13.5, 17., -46., 1.6), (650, 440.5, 0, 11.8, -16., 17.6, -47., 4.), (600, 440., 0, 11., -17., 16.6, -43., 6.), (550, 439.2, 0, 9.6, -16., 14.8, -38., 6.), (500, 438.6, 0, 9., -15., 13.2, -32., 6.), (470, 438.2, 0, 8.8, -13., 12.3, -24., 5.), (444.2, 437.4, 2., 8.6, -8., 9.8, -20., 3.)]
    for p, q in zip(Q[:-1], Q[1:]): seg(*p[:3], ((0, p[3], p[4]), (0, p[5], p[6])), ((0, q[3], q[4]), (0, q[5], q[6])), p[7])
    seg(444.2, 437.4, 2., ((-1.6, -.9, -5), (-2.6, -1.4, -15)))
    return n, e                                 # узлы 648.5 и 444.2 записаны дважды: конец одной зоны, начало другой; нулевые отрезки убирает trim
def trim(step=2.6, d=1.1):
    f = skin(); n, e = face(); p = np.array([q[:2] for q in n]); rr = [q[2] for q in n]; keep = [i for i in range(len(p)) if np.linalg.norm(p[i]-p[i-1]) > 1e-6]; p, rr, e = p[keep], [rr[i] for i in keep], [e[i] for i in keep]; m = len(p)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0)-p, axis=1))]; w = np.array([max(.4, .45*r) for r in rr]); ks, kv = [], []
    for i in range(m): ks += [s[i]+w[i], s[i+1]-w[(i+1) % m]]; kv += [e[i][0], e[i][1]]
    P = L.dense(L.rnd(p, rr, 7), step); q = np.roll(p, -1, 0); t = np.clip(((P[:, None]-p)*(q-p)).sum(2)/((q-p)**2).sum(1), 0, 1); g = np.linalg.norm(p+(q-p)*t[..., None]-P[:, None], axis=2); j = g.argmin(1); u = s[j]+t[np.arange(len(P)), j]*(s[j+1]-s[j]); kv = np.array(kv); E = np.stack([np.interp(u, ks, kv[:, k], period=s[-1]) for k in range(7)], -1)
    N2, kk = L.vn2(P); kk = np.clip(kk, .5, 1.6)[:, None]; b = np.c_[P, f.ev(P[:, 0], P[:, 1])]; T1, T2 = b+E[:, :3], b+E[:, 3:6]; I = P-N2*kk*1.7; st = np.c_[I, f.ev(I[:, 0], I[:, 1])]; X, V = folded([[st, b], [b, T1], [T1, T2]], [d, E[:, 6:7]]); S = L.facing(ruled(X, V, True), (0, 0, 1)); g = lambda x, y: f.ev(np.ravel(x), np.ravel(y)).reshape(np.shape(x)); return L.cat(S, L.facing(L.drape(L.gridfill(I, (), 6.), g, 1e-2), (0, 0, 1)))
EDGE = np.array([(887.3, 578.3, 685.3), (886.1, 590.3, 687.5), (884.8, 601.5, 689.7), (883.5, 610.8, 691.6), (882.6, 621.9, 700.), (879.6, 631.8, 702.5), (875.5, 640., 705.8)])   # кромка краски у воздухозаборника
def under(D, S, gap=1.3):
    """прижать деталь D под накрывающую деталь S: под S вершины опускаются ниже неё на gap мм, рядом с её краем подъём не круче 1:1 (взгляд спереди, −h)"""
    from shapely.geometry import Polygon, Point; from shapely.ops import unary_union; from shapely import prepare
    k = L.Skin(S); T = S['P'][..., :2]; ar = np.cross(np.c_[T[:, 1]-T[:, 0], np.zeros(len(T))], np.c_[T[:, 2]-T[:, 0], np.zeros(len(T))])[:, 2]; sh = unary_union([Polygon(t).buffer(.02) for t in T[np.abs(ar) > .02]]); ed = sh.boundary; prepare(sh); top = S['P'][..., 2].max()+30.
    P = D['P'].reshape(-1, 3); u, inv = np.unique(P.round(3), axis=0, return_inverse=True); lo, hi = S['P'].reshape(-1, 3).min(0), S['P'].reshape(-1, 3).max(0); m = np.nonzero((u[:, :2] > lo[:2]-12).all(1) & (u[:, :2] < hi[:2]+12).all(1) & (u[:, 2] > lo[2]-12))[0]
    for i in m:
        p = Point(u[i, :2]); d = 0.
        if sh.contains(p): q = u[i, :2]
        else:
            d = p.distance(ed)
            if d > 12: continue
            e = ed.interpolate(ed.project(p)); e = np.array([e.x, e.y]); v = e-u[i, :2]; q = e+v/max(np.linalg.norm(v), 1e-6)*.35
        r = k.ray(np.r_[q, top], (0, 0, -1.))[0]
        if r is not None and u[i, 2] < r[2]+14: u[i, 2] = min(u[i, 2], r[2]-gap+d)
    return dict(D, P=u[inv.ravel()].reshape(-1, 3, 3))
# чёрная рамка вокруг противотуманки: станции против часовой от носика линзы. I = край линзы, E = гребень (кромка углубления), U = наружный край: внизу зазор к накладке, выше зазор к краске, слева внизу стык с формой BMW;
# доля подошвы стенки, радиус подошвы, радиус гребня, радиус наружной кромки, глубина борта, дно зазора под накладкой, 1 = угол
RING = [((684.5, 594.7), (671., 591.2), (640., 565.1), .3, 4., 1.6, .5, 4., 7., 0), ((685.6, 593.5), (674., 590.9), (647., 574.1), .38, 3., 1.3, .5, 4., 7., 0), ((687.4, 592.8), (678., 590.7), (656., 576.), .45, 2., 1.1, .5, 4., 7., 0), ((695., 592.8), (690., 590.4), (678., 579.2), .6, 1.2, .9, .5, 4., 7., 0), ((706., 593.1), (705., 590.4), (702., 582.), .7, 1., .8, .5, 4., 7., 0), ((750., 594.7), (750., 591.3), (750., 584.5), .7, 1., .8, .5, 4., 7., 0),
        ((800., 597.), (800., 593.4), (800., 586.7), .7, 1., .8, .5, 4., 7., 0), ((848., 599.3), (849., 596.), (851., 588.), .7, 1., .8, .5, 4., 7., 0), ((857.5, 599.9), (863., 597.6), (873., 589.3), .6, 1.4, 1., .5, 4., 7., 0), ((861.3, 601.8), (870.8, 601.), (885.1, 590.2), .45, 3., 1.6, .6, 5., 4., 1), ((862., 606.), (874.2, 608.), (884.4, 596.), .4, 5., 3., 1.1, 9., .01, 0), ((862., 614.), (873.4, 617.5), (881.9, 612.), .35, 5., 4., 1.1, 9., .01, 0),
        ((860., 621.), (869.6, 626.5), (879.6, 625.4), .3, 4., 4., 1.1, 9., .01, 0), ((856.2, 626.), (864.4, 633.2), (876.2, 635.2), .34, 3., 3., 1.1, 9., .01, 0), ((851., 629.4), (858., 636.8), (868.4, 642.9), .3, 2.5, 2., 1.1, 9., .01, 0), ((841., 632.4), (847., 638.2), (853.5, 646.2), .24, 2.5, 1.7, 1.1, 9., .01, 0), ((800., 632.2), (800., 636.3), (800., 643.1), .2, 2.5, 1.6, 1.1, 9., .01, 0), ((750., 627.7), (750., 630.6), (750., 637.8), .2, 2.5, 1.7, 1.1, 9., .01, 0),
        ((715., 621.), (716., 625.8), (712., 632.6), .18, 3., 2.4, 1.1, 9., .01, 0), ((700., 612.8), (694., 618.6), (684., 628.4), .15, 5., 4.5, 1.1, 9., .01, 0), ((692., 603.8), (679.5, 608.), (665.5, 620.2), .12, 6., 7., 1.1, 9., .01, 0), ((687.6, 598.4), (672., 599.), (649.6, 602.), .12, 6., 8., 1.7, 9., .01, 0), ((685.6, 595.8), (669.6, 594.), (633., 578.), .2, 5., 5., 2., 9., .01, 0), ((684.9, 595.1), (669.8, 592.6), (622.7, 562.), .24, 4., 3., 2.2, 9., .01, 1), ((684.6, 594.8), (670.3, 591.7), (637.6, 562.9), .27, 4., 2., .004, 3., .01, 1)]
BEND = {23: (648., 581.), 24: (643., 578.5), 0: (646., 579.5), 1: (655., 581.5)}                # станция -> точка, к которой изогнута линия гребень-край
HOLE = (654.7, 588.2)
def seat(c):
    """гладкая плоскость линзы противотуманки по вершинам BMW: h(a, z)"""
    V = loc(c.raw(1233)['P']).reshape(-1, 3); B = lambda a, z: np.stack([a*0+1, a, z, a*a, z*z, a*z], -1); u = lambda a, z: B((np.ravel(a)-776)/90, (np.ravel(z)-612)/20); k = np.linalg.lstsq(u(V[:, 0], V[:, 1]), V[:, 2], rcond=None)[0]; return lambda a, z: (u(a, z)@k).reshape(np.shape(a))
def rail(P, kt, cor=()):
    """замкнутая кривая по узлам P (первый повторён в конце): прямые остаются прямыми, cor = узлы с углом"""
    d = np.linalg.norm(np.diff(P, axis=0), axis=1); m = unit(np.diff(P, axis=0)); n = len(m); g = np.array([unit(m[i-1]*d[i % n]+m[i % n]*d[i-1]) for i in range(n)]); g0, g1 = g.copy(), np.roll(g, -1, 0)
    for i in cor: g0[i] = m[i]; g1[i-1] = m[i-1]
    i = np.clip(kt.astype(int), 0, n-1); x = (kt-i)[:, None]; l = d[i][:, None]; return (2*x**3-3*x*x+1)*P[i]+(x**3-2*x*x+x)*g0[i]*l+(-2*x**3+3*x*x)*P[i+1]+(x**3-x*x)*g1[i]*l
def rails():
    S = RING+[RING[0]]; I, E, U = (np.array([s[i] for s in S], float) for i in (0, 1, 2)); kt = np.unique(np.concatenate([np.linspace(i, i+1, max(3, int(np.linalg.norm(U[i+1]-U[i])/2.2)), endpoint=False) for i in range(len(S)-1)])); M = np.array([BEND.get(i % len(RING), (E[i]+U[i])/2) for i in range(len(S))])
    return S, kt, rail(I, kt), rail(E, kt), rail(U, kt, [i for i, s in enumerate(RING) if s[9]]), rail(M, kt)
bow = lambda E, M, U, x: (1-x)**2*E+2*x*(1-x)*M+x*x*U
def frame(c, BM):
    """рамка вокруг фары; BM: вставка BMW в местных осях"""
    from scipy.interpolate import PchipInterpolator as PC; pl = seat(c); f = skin(); k = L.Skin(BM); S, kt, I, E, U, M = rails(); ph, rF, rE, rU, dp, wd = (PC(np.arange(len(S)), [s[i] for s in S])(kt)[:, None] for i in range(3, 9))
    # высоты: полоса сверху и слева по BMW, гребень над плоскостью фары, скат к накладке, плоская правая часть
    C = [(671, 591.2, 805.6), (680, 590.7, 800.8), (690, 590.4, 795.5), (700, 590.3, 790.4), (725, 590.8, 777.6), (750, 591.3, 764.9), (775, 592.3, 752.1), (800, 593.4, 739.3), (825, 594.7, 726.5), (849, 596., 714.2), (863, 597.6, 705.), (870.8, 601., 699.3), (874.2, 608., 696.7), (873.4, 617.5, 696.9), (869.6, 626.5, 700.3), (864.4, 633.2, 708.), (880, 626, 697.), (882, 612, 693.6), (884, 600, 691.2), (885.5, 590, 689.6), (873, 590, 700.), (878, 604, 694.2)]
    j = np.array([(660, 2., -4.4), (674, 3.7, -8.), (700, 6., -13.2), (750, 6.5, -14.6), (800, 6.8, -15.), (851, 5.8, -13.2), (868, 3.2, -9.4)]); cr = np.interp(j[:, 0], [648.5, 674, 700, 750, 800, 851, 870], [573.2, 573.8, 574.7, 576.9, 578.8, 581.1, 584.9]); C += [(a, z+dz, f.ev(a, z)+dh-1.2) for (a, dz, dh), z in zip(j, cr)]+[(a, z+dz-2.2, f.ev(a, z)+dh+(2. if a > 690 else .2)) for (a, dz, dh), z in zip(j, cr)]
    from shapely.geometry import Polygon, Point; band = Polygon(U).buffer(-2.6).difference(Polygon(E).buffer(2.2)); hit = lambda a, z: k.ray((float(a), float(z), 900.), (0, 0, -1.))[0]
    for a in np.arange(614., 872., 6.):
        for z in np.arange(562., 646., 5.):
            if band.contains(Point(a, z)) and np.hypot(a-652, z-585) > 11 and (z > 636.5 or a < 846) and not (a > 658 and z < 592+max(0, 676-a)*.3) and (r := hit(a, z)) is not None: C.append((a, z, r[2]))
    for a in (624, 628, 632, 636):
        for z in (557, 560, 563, 566): C.append((a, z, hit(a, z)[2]+.03)) if hit(a, z) is not None else None
    g0 = L.tps(np.array(C, float), 2.); from scipy.interpolate import RectBivariateSpline as RB; ga, gz = np.arange(610., 896., 2.), np.arange(548., 656., 2.); A, Z = np.meshgrid(ga, gz, indexing='ij'); gs = RB(ga, gz, g0(A, Z), kx=3, ky=3); G = lambda q: np.c_[q, gs.ev(q[:, 0], q[:, 1])]; fl = lambda q, d: np.c_[q, pl(q[:, 0], q[:, 1])+d]
    n = unit(E-I); F = I+(E-I)*ph; no, _ = L.vn2(U); B = G(U)-np.c_[0*dp, 0*dp, dp]; st = [[fl(I-n*2.2, -1.3), fl(F, -1.3)], [fl(F, -1.3), G(E)], [G(bow(E, M, U, x)) for x in (0, .2, .38, .55, .72, .87, 1.)], [G(U), B], [B, B+np.c_[no*wd, -.3*wd]]]
    X, V = folded(st, [rF, rE, rU, 0*rU+.004], 6); D = L.facing(ruled(X, V, True), (0, 0, 1)); D['uv'] = geo.boxuv(D); c0 = np.array(HOLE); D, h = collar(D, c0, 5.95, [(6.4, .35, 0, 0), (5.95, .02, 0, 0), (5.55, .14, 0, 0), (5.3, .5, 0, 0), (5.2, 1.4, 0, 0), (5.2, 0, 1, 785.), (4.2, 0, 1, 783.), (.01, 0, 1, 783.)]); h['uv'] = geo.boxuv(h)
    return L.cat(D, h), Polygon(U)
def collar(D, c, r0, prof, h0=830.):
    """круглое гнездо в детали с местными осями: сдвиг к нулю высоты и обратно"""
    import alloyv; s = np.array([0, 0, h0]); D, H = alloyv.collar(dict(D, P=D['P']-s), c, r0, [(r, d, w, z-h0) for r, d, w, z in prof]); return dict(D, P=D['P']+s), dict(H, P=H['P']+s)
def refan(R, A, D):
    """веер узких треугольников из вершины A до точки D заменить полосой между прямой A-D и дугой напротив: нормаль у вершины перестаёт скакать"""
    P = R['P']; V = P.reshape(-1, 3); A, D = (V[np.linalg.norm(V-q, axis=1).argmin()] for q in (A, D)); at = lambda q: np.linalg.norm(P-q, axis=2) < 2e-5; f = np.nonzero(at(A).any(1))[0]; nx = {}
    for t in f: i = at(A)[t].argmax(); nx[tuple(np.round(P[t, (i+1) % 3], 6))] = (t, (i+1) % 3, (i+2) % 3)
    pv = {tuple(np.round(P[t, j], 6)): (t, j, i) for t, i, j in nx.values()}; q = tuple(np.round(D, 6)); fwd = q in nx and np.linalg.norm(P[nx[q][0], nx[q][2]]-D) < .02; T = nx if fwd else pv; path, used = [], []
    while q in T and len(used) < 12:
        t, i, j = T[q]; path.append((t, i)); used.append(t); q = tuple(np.round(P[t, j], 6))
        if q == tuple(np.round(REFAN_END(P), 6)): path.append((t, j)); break
    t0 = path[0][0]; ia = at(A)[t0].argmax(); val = lambda t, i: {k: R[k][t, i].astype(float) for k in ('P', 'N', 'A')}; va, vd = val(t0, ia), val(*path[0]); arc = [val(*p) for p in path[1:]]; s = np.r_[0, np.cumsum([np.linalg.norm(b['P']-a['P']) for a, b in zip(arc[:-1], arc[1:])])]; s /= s[-1]
    base = [{k: vd[k]*(1-x)+va[k]*x for k in vd} for x in s]; new = {k: [] for k in ('P', 'N', 'A')}
    for j in range(len(arc)-1):
        for tr in ((base[j], arc[j], arc[j+1]), (base[j], arc[j+1], base[j+1])):
            for k in new: new[k].append(np.stack([v[k] for v in (tr if fwd else tr[::-1])]))
    keep = np.ones(len(P), bool); keep[used] = False; O = {k: np.concatenate([R[k][keep], np.array(new[k]).astype(R[k].dtype)]) for k in new}; O['I'] = np.r_[R['I'][keep], np.full(len(new['P']), R['I'][used[0]])]; return O
REFAN_END = lambda P: P.reshape(-1, 3)[np.linalg.norm(loc(P).reshape(-1, 3)-[644., 560.3, 816.7], axis=1).argmin()]
def insert(c, O, T):
    """чёрная вставка воздухозаборника: форма BMW ниже накладки, своя рамка вокруг фары, заделанный паз декоративной полоски; чистые кромки ламелей и кольца датчика"""
    w3 = lambda a, z, h: np.array([-h, -a, z])*1e-3; D = geo.sleek(geo.tess(refan(c.raw(1071), w3(637., 545.8, 815.5), w3(655.2, 542.8, 777.6)), 4), 4, 1.3, 14., .02); D = dict(P=loc(D['P']), N=np.stack([-D['N'][..., 1], D['N'][..., 2], -D['N'][..., 0]], -1)); R, pg = frame(c, D)
    from shapely.geometry import Polygon; from shapely.ops import unary_union; import shapely, uph
    low = Polygon([(640, 564.2), (648.5, 565.2), (700, 573.), (750, 575.), (800, 577.), (851, 579.2), (889, 587.5), (889, 596), (640, 596)]); cut = unary_union([pg.buffer(4.).intersection(shapely.box(590, 563.4, 905, 665)), pg.buffer(-1.2), low]).buffer(.01); q = np.array(cut.exterior.coords)[:-1]; D['uv'] = geo.boxuv(D)
    D = uph.punch({k: D[k]*(1e-3 if k == 'P' else 1) for k in ('P', 'N', 'uv')}, L.ccw(q)*1e-3, (0, 1), step=.004); D['P'] = D['P']*1e3; D = under(D, T); s = loop(c, 1071, 1); s = s[np.argsort(np.arctan2(s[:, 1]-490, s[:, 0]-760))] if False else s
    t = L.tps(s, 3.); p = Polygon(s[:, :2]).buffer(.25).intersection(shapely.box(840, 380, 900, 440)); p = max(p.geoms, key=lambda x: x.area) if p.geom_type != 'Polygon' else p; fil = L.facing(L.drape(L.gridfill(L.dense(L.ccw(np.array(p.exterior.coords)[:-1]), 3.), (), 3.), lambda a, z: t(a, z)+.04, 1e-2), (0, 0, 1)); fil['uv'] = geo.boxuv(fil)
    bk = []
    for i in (3, 4): q = loop(c, 1071, i); t1 = L.tps(q, 3.); r = L.dense(L.inset(L.ccw(q[:, :2]), -.4), 3.); g1 = L.facing(L.drape(L.gridfill(r, (), 3.), lambda a, z, t1=t1: t1(a, z)-.8, 1e-2), (0, 0, 1)); bk.append(g1)
    bk = L.cat(fil, *bk); bk['uv'] = geo.boxuv(bk); D['uv'] = geo.boxuv(D); two(O, 'Bumper_Insert', 'plastic_ext', out(L.cat(L.autosmooth(D, 38), R, bk)))
    from scipy.interpolate import make_smoothing_spline as ms
    H = np.array([(600, 821.2), (612, 820.6), (633, 819.), (652, 817.8), (669, 815.8), (682, 811.8), (705, 802.), (723, 793.6), (745, 782.4), (769, 769.6), (793, 756.6), (817, 742.), (835, 726.6), (848, 708.6), (857, 689.), (864, 670.)]); g = ms(H[:, 0], H[:, 1], lam=60.)
    for q in ([(612.8, 486.9), (616.2, 482.3), (668, 482.9), (768, 484.2), (854.5, 485.3), (854.5, 493.7), (768, 493.3), (668, 492.1), (619, 491.6)], [(615.2, 525.6), (618.6, 521.8), (668, 522.4), (768, 524.3), (842.5, 525.6), (842.5, 533.1), (768, 531.7), (668, 530.), (619.5, 529.4)]):
        p = L.dense(L.rnd(q, [1.6, 1.6, 0, 0, .8, .8, 0, 0, 1.6], 4), 2.5); f = lambda a, z, z0=q[0][1]: g(np.ravel(a)).reshape(np.shape(a))+(z0-z)*.10+(3.5 if z0 > 500 else 0.)*np.clip((720-a)/100, 0, 1); two(O, 'Bumper_Insert', 'gloss', out(L.facing(L.drape(L.plate(p, .55, -3., .8, step=2., seg=3), f, 1e-2), (0, 0, 1))))
    two(O, 'Sensor_F', 'plastic_ext', out(L.put(L.revolve([(13.1, -2.), (12.95, .1), (12.7, .35), (12.2, .35), (12., -.5), (11.7, .35), (9.5, .35), (9.2, .1), (9., -.7), (8.8, .15), (8.5, .4), (7.9, .4), (7.7, -.5), (7.45, .1), (7., .3), (4., .38), (.001, .42)], 64), SENS)))
SENS = L.F((828., 512.5, 729.5), *(lambda n: (np.cross((0, 1., 0), n), np.cross(n, np.cross((0, 1., 0), n))))(np.array([.503, -.03, .864])))      # датчик парковки в блоке воздухозаборника
# --- противотуманная фара ---
LENS = [(684.5, 594.7), (686.6, 598.), (692., 604.), (700., 612.8), (706.5, 617.2), (715., 621.), (731., 624.7), (750., 627.7), (775., 630.4), (800., 632.2), (822., 632.9), (841., 632.6), (849.5, 630.6), (855., 626.8), (859.4, 621.4), (861.8, 614.), (862.2, 606.), (861.6, 601.8), (859.6, 600.3), (852., 599.4), (800., 597.), (750., 594.7), (720., 593.6), (690., 592.6), (686., 592.7)]
WIN = ([(709., 600.8), (740., 601.), (791., 602.6), (848., 603.8), (853.6, 604.3), (854., 611.), (852., 619.), (845., 623.8), (805., 624.), (775., 622.8), (748., 620.3), (727., 617.), (716., 612.5)], [2.5, 0, 0, 0, 2.5, 0, 4, 4, 0, 0, 0, 5, 4])
CELL = (700.5, 41.)                             # начало первой ячейки и шаг
def fog(c, O):
    """противотуманка: линза, серебристая рамка, четыре ячейки: гранёная чаша с диодом, плоское зеркало с наклоном назад, перегородки-клинья, чёрный потолок"""
    f = seat(c)
    ol = ring(LENS, 3.); w = L.dense(L.ccw(L.rnd(WIN[0], WIN[1], 5)), 3.); at = lambda q, d: np.c_[q, f(q[:, 0], q[:, 1])+d]; put = lambda D: L.facing(L.drape(D, f, 1e-2), (0, 0, 1))
    two(O, 'Fog_Lens', 'lens', out(put(L.plate(L.inset(ol, -.3), .7, -1.2, 1.1, step=5., seg=4))))
    w2 = L.inset(w, 1.4); tub = outward2(L.loft([at(w, -3.4), at(w2, -9.)]), w); bz = [put(up(L.plate(L.inset(ol, -1.), 0., -2.5, .5, holes=[w], hbev=.8, step=5., seg=3), -2.2)), tub]
    two(O, 'Fog', 'lamp_silver', out(L.cat(*bz)))
    a0, pit = CELL; z0, z1 = 597., 629.; C, R, E, K = [], [], [], []; hd = lambda a, z, d: np.stack([a, z, f(a, z)+d], -1); dep = lambda y: -7.-17.*y                # зеркала уходят назад кверху и отражают чёрный потолок
    def web(i, xs, ys, d): x, y = np.meshgrid(xs, ys, indexing='ij'); return L.facing(L.surf(hd(a0+pit*(i+x), z0+(z1-z0)*y, d(x, y))), (0, 0, 1))
    for i in range(4):
        # чаша из трёх вертикальных граней, каждая чуть вогнута по высоте; плоское зеркало; уступ между ними
        for j, (x0, x1, d0, d1) in enumerate(((.02, .15, -3., -9.), (.15, .29, -9., -10.5), (.29, .43, -10.5, -4.))): C.append(web(i, np.linspace(x0, x1, 4), np.linspace(0, 1, 9), lambda x, y: dep(y)*.8-3.+(d0+(d1-d0)*(x-x0)/(x1-x0))*(1-.35*y)-3.5*np.sin(np.pi*np.clip(y*1.15, 0, 1))))
        C.append(web(i, np.linspace(.46, .985, 6), np.linspace(0, 1, 5), lambda x, y: dep(y)-9.*(1-(x-.46)/.525)*(1-.3*y))); C.append(web(i, np.array([.43, .46]), np.linspace(0, 1, 5), lambda x, y: np.where(x < .445, dep(y)*.8-3.-4.*(1-.35*y)-3.5*np.sin(np.pi*np.clip(y*1.15, 0, 1)), dep(y)-9.*(1-.3*y))))
        # глазок диода: утоплен в чашу, наклонён вместе с ней
        p = np.array([a0+pit*(i+.225), 606.2]); fr = (np.r_[p, f(p[:1], p[1:])[0]-23.5], L.F((0, 0, 0), (1., 0, .0), (0, .93, -.37))[1]); R.append(L.put(L.revolve([(3.5, -5.), (3.4, .5), (3.05, .9), (2.7, .9), (2.4, .3), (2.35, -.6)], 32), fr)); K.append(L.put(L.flat(L.circle(2.5, 24), -.5), fr)); E.append(L.put(L.revolve([(2., -.45), (1.8, .1), (1.2, .5), (.001, .65)], 24), fr))
    for i in range(5):                          # клинья: внизу почти у стекла, кверху назад
        y = np.linspace(0, 1, 9); a, z = a0+pit*i+0*y, z0+(z1-z0)*y; fd = -5.-20.*y
        for q in (-.55, .55): C.append(L.facing(L.surf(np.stack([hd(a+q, z, fd), hd(a+q, z, 0*y-34.)])), (np.sign(q), 0, 0)))
        C.append(L.facing(L.surf(np.stack([hd(a-.55, z, fd), hd(a, z, fd+.35), hd(a+.55, z, fd)])), (0, 0, 1)))
    C = L.cat(*C); bx = L.inset(ol, -2.); from shapely.geometry import Polygon; import shapely; pg = Polygon(bx); m = C['P'][..., :2].mean(1); keep = shapely.contains_xy(pg, m[:, 0], m[:, 1]); C = {k: C[k][keep] for k in ('P', 'N', 'uv')}
    two(O, 'Fog', 'chrome', out(C)); two(O, 'Fog', 'lamp_silver', out(L.cat(*R))); two(O, 'Fog', 'lamp_black', out(L.cat(*K))); two(O, 'Fog_LED', 'lamp_beam', out(L.cat(*E)))
    bk = L.gridfill(L.inset(ol, -3.), (), 8.); two(O, 'Fog', 'lamp_black', out(L.cat(put(up(bk, -36.)), outward2(L.loft([at(L.inset(ol, -1.6), -3.), at(L.inset(ol, -1.6), -37.)]), ol))))
def up(D, d): D = dict(D); D['P'] = D['P']+np.array([0, 0, d]); return D
def outward2(W, p): c = p.mean(0); return L.facing(W, lambda P: np.c_[(c-P[:, :2])*[.2, 1], 0*P[:, 0]])
# --- серебристая защита под бампером: лежит на чёрной детали BMW 813; |a| -> значения (кромка с фронтального снимка, нос и низ с сечений BMW) ---
SK_E = np.array([(0, 344.1), (50, 344.1), (62, 351.3), (193, 351.), (207, 342.9), (308, 342.), (321, 349.8), (484., 349.), (512.5, 312.9)])          # верхняя кромка фаски: зубцы, углубления, скос у чёрного бампера
SK_N = np.array([(0, 921.9), (30, 921.7), (150, 919.), (255, 913.3), (340, 905.5), (400, 896.9), (440, 888.4), (475, 879.2), (500, 872.1), (512.5, 868.4)])                   # вылет носа
SK_C = np.array([(0, 331.5), (100, 331.5), (200, 330.7), (250, 330.), (300, 329.), (350, 327.5), (375, 325.), (400, 321.5), (420, 317.), (437, 313.6), (460, 312.5), (512.5, 312.2)])   # с этой прямой отсчитан прогиб нижней плоскости
SK_H = np.array([(0, 921.8), (60, 921.2), (120, 920.), (180, 917.6), (240, 914.), (300, 909.), (350, 903.8), (375, 900.5), (400, 895.8), (420, 891.3), (437, 887.4), (455, 883.5), (470, 880.5), (490, 875.), (512.5, 868.4)])
SK_B = np.array([(0, 796.8, 267.3), (60, 795.6, 266.9), (120, 792., 265.8), (180, 786.5, 264.), (240, 778.7, 261.4), (300, 768.4, 258.1), (350, 758.4, 254.8), (390, 751.2, 251.7), (420, 747.3, 249.2), (440, 746., 247.7), (455, 744.4, 247.6), (470, 742.4, 247.6), (490, 739.7, 247.6), (512.5, 735.8, 247.6)])   # нижний конец
SK_O = np.array([(0, 4.55, 4.34, 3.91, 3.04, 2.08, 1.06, 0), (180, 4.56, 4.35, 3.96, 3.14, 2.19, 1.17, 0), (300, 4.18, 4.04, 3.67, 2.87, 1.97, 1.01, 0), (350, 3.95, 3.8, 3.48, 2.76, 1.92, .99, 0), (390, 3.07, 3.02, 2.9, 2.43, 1.74, .87, 0), (420, 2.75, 2.85, 2.92, 2.68, 2.05, 1.14, 0), (440, 3.3, 3.55, 3.72, 3.52, 2.71, 1.53, 0), (470, 2.85, 3.18, 3.51, 3.43, 2.73, 1.61, 0), (512.5, 2.88, 3.17, 3.54, 3.39, 2.68, 1.51, 0)])   # выпуклость на долях .05 .1 .2 .4 .6 .8 1
SK_T = np.array([(0, 873.5, 342.4), (150, 869.5, 342.6), (255, 860.5, 343.1), (340, 847.5, 344.), (400, 841., 344.5), (440, 832.5, 345.4), (512.5, 822., 346.)])                      # задний край верхней плоскости у решётки
def skid(c, O):
    from scipy.interpolate import PchipInterpolator as PC; from scipy.ndimage import gaussian_filter1d as gf
    q = np.unique(np.concatenate([np.arange(0, 512.6, 7.), [512.5]]+[np.linspace(x-3., x+3., 11) for x in (50, 62, 193, 207, 308, 321, 484)])); q = q[(q >= 0) & (q <= 512.5)]; a = np.r_[-q[:0:-1], q]; b = np.abs(a); up_ = .9
    fine = np.arange(0, 512.51, .25); zE = np.interp(b, fine, gf(np.interp(fine, SK_E[:, 0], SK_E[:, 1]), 4., mode='nearest')); sm = lambda T, i=1: PC(T[:, 0], T[:, i])(b); hN = sm(SK_N)+1.9; soft = lambda z: 1.6*np.log1p(np.exp((z-331.)/1.6)); g = lambda z: .42*soft(z)+.010*soft(z)**2
    A = np.stack([sm(SK_H), sm(SK_C)]); B = np.stack([sm(SK_B), sm(SK_B, 2)]); d = (B-A)/np.linalg.norm(B-A, axis=0); n = np.stack([-d[1], d[0]]); face = lambda t, i: A+(B-A)*t+n*(sm(SK_O, i)+up_); F = [face(t, i) for t, i in ((.05, 1), (.2, 3), (.4, 4), (.6, 5), (.8, 6), (1., 7))]
    v = F[0]-F[1]; s = (hN-.6-F[0][0])/v[0]; C = F[0]+v*s; zE = np.maximum(zE, C[1]+1.); row = lambda h, z, x=a: np.stack([x, z, h], -1); e = 1-(b/512.5)**8*.0049; bev = [row(np.where(t < 1, hN-g(zE+(C[1]-zE)*t), C[0]), zE+(C[1]-zE)*t) for t in (0, .22, .44, .66, 1.)]; hE = hN-g(zE); hT, zT = sm(SK_T), np.minimum(sm(SK_T, 2), zE-.6)
    top = [row(hE+(hT-hE)*u, zE+(zT-zE)*(1-(1-u)**1.5)) for u in (1., .8, .6, .42, .26, .12, 0)]; low = [row(C[0], C[1])]+[row(q[0], q[1], a*(1+(e-1)*t)) for q, t in zip(F[1:], (.2, .4, .6, .8, 1.))]
    st = [top, bev, low, [low[-1], low[-1]+[0, 2.6, -3.4]]]; o = np.ones((len(a), 1)); X, V = folded(st, [1.1*o, 3.4*o, .8*o], 6); D = [L.facing(ruled(X, V), lambda P: np.stack([0*P[:, 0], P[:, 1]-(330-(900-P[:, 2])*.52), 0*P[:, 2]+30.], -1))]
    for i, s in ((0, -1.), (-1, 1.)): w = np.stack([X[10:-1, i]+[s*x, 0, -y] for x, y in ((0, 0), (.45, .25), (.6, .8), (.6, 5.))]); D.append(L.facing(L.surf(w), (s, 0, .2)))
    O.add('Skid_F', 'satin_silver', out(L.cat(*D)))
def ribbon(p, w, f, lift=.04):
    """тонкая линия шириной w по контуру p на поверхности h = f(a, z)"""
    p = np.asarray(p, float); g = lambda q: np.c_[q, f(q[:, 0], q[:, 1])+lift]; return L.facing(L.loft([g(L.inset(p, w/2)), g(L.inset(p, -w/2))], soft=(0, 1)), (0, 0, 1))
TOW = [(496.9, 553.), (486.7, 558.8), (415., 556.), (404.5, 553.), (399., 547.), (375., 491.), (376.5, 486.), (381.7, 484.), (390.5, 482.5), (437.8, 482.5), (446.5, 486.), (471., 515.7), (485., 535.), (493.8, 546.)]
def skinned(c, n, k=2):
    """высота h(a, z) детали BMW в местных осях лучом спереди"""
    D = c.smooth(n, k=k); s = L.Skin(dict(P=loc(D['P']), N=np.stack([-D['N'][..., 1], D['N'][..., 2], -D['N'][..., 0]], -1))); return s, lambda a, z: np.array([s.ray((float(x), float(y), 1100.), (0, 0, -1.))[0][2] for x, y in zip(np.ravel(a), np.ravel(z))]).reshape(np.shape(a))
def small(c, O):
    """заглушка буксирной петли (только справа), датчики парковки в краске"""
    s, h = skinned(c, 407); p = L.dense(L.rnd(L.ccw(np.array(TOW)), [3.]*len(TOW), 4), 2.5); O.add('Tow_Cover', 'black', L.mirror(out(ribbon(p, 1.2, h))))
    for n, (a, z) in (('Sensor_FC', (321., 506.5)), ('Sensor_FS', (923.8, 480.8))):
        X, N = s.ray((a, z, 1100.), (0, 0, -1.)) if a < 900 else s.ray((1000., z, 619.2), (-1., 0, 0)); N = unit(np.array(N, float)); u = unit(np.cross((0, 1., 0), N)); fr = (np.array(X, float), np.stack([u, np.cross(N, u), N])); two(O, n, 'black', out(L.put(L.revolve([(9.05, -.6), (8.95, .10), (8.75, .16), (8.35, .16), (8.15, .05), (8.05, -.3)], 72), fr))); two(O, n, 'paint', out(L.put(L.revolve([(8.02, -.4), (7.9, .12), (7.6, .30), (6., .38), (.001, .42)], 72), fr)))
        if a > 900: two(O, n, 'black', out(L.put(L.revolve([(14.3, -.8), (14.2, .10), (14.05, .15), (13.75, .15), (13.6, .05), (13.5, -.6)], 96), fr))); two(O, n, 'paint', out(L.put(L.revolve([(13.52, -.5), (13.35, .12), (13.05, .22), (9.5, .26), (9.2, .18), (9.08, -.3)], 96), fr)))      # у бокового датчика обойма: второе кольцо
def camera(c, O):
    """передняя камера: чёрный модуль в хромовой перемычке решётки, объектив наклонён вниз"""
    hz = lambda a, z: 921.6+.075*(z-669.)-.004*a*a; ol = L.rnd([(-17.4, 652.), (17.4, 652.), (15., 672.), (13.6, 684.8), (-13.6, 684.8), (-15., 672.)], [1.5, 1.5, 0, 3.5, 3.5, 0], 6); put = lambda D: L.facing(L.drape(D, hz, 1e-2), (0, 0, 1)); mk = lambda z: L.F((0, 672., hz(0., 672.)), (1., 0, 0), (0, .972, .236)); fr = mk(0)
    B = [put(L.plate(L.ccw(ol), 0., -5., .5, step=3., seg=3))]; tr = lambda s: L.rnd(L.ccw(np.array([(s*6.2, 682.3), (s*11.6, 682.3), (s*12.2, 676.2)])), .7, 4); B += [put(L.plate(tr(s), .45, -.5, .35, step=2., seg=3)) for s in (1, -1)]+[put(L.plate(L.rnd(L.rect(29., 1.1, 0, (0, 655.2)), .4, 3), .5, -.5, .3, step=3., seg=3))]
    B.append(L.put(L.revolve([(10.2, -4.), (10., .9), (9.6, 1.5), (9., 1.75), (6.6, 1.75), (6.35, 1.45), (6.1, 1.45), (5.8, 1.9), (4.6, 1.75), (3.9, .7), (3.5, .2)], 64), fr)); O.add('Camera_F', 'lamp_black', out(L.cat(*B)))
    O.add('Camera_F', 'gloss', out(L.put(L.revolve([(3.55, .1), (3.4, .9), (2.6, 1.6), (1.4, 2.), (.001, 2.12)], 48), fr)))
def badge(c, O):
    """эмблема на капоте"""
    n = np.array([-.454, 0, .891]); f = L.F((-.8239, 0, .9704)+n*.0002, (0, -1., 0), (.891, 0, .454))
    for m, D in emblem.roundel(.0411, 'chrome', ring=38.7).items(): O.add('Badge_Hood', m, *[L.put(d, f) for d in (D if isinstance(D, list) else [D])])
def backing(O):
    """чёрная стенка за проёмами бампера: сквозь щели и решётки не видно пустоты"""
    f = skin(); a = np.linspace(0, 893., 40); hs = np.interp(a, [0, 430, 500, 600, 700, 800, 860, 893], [820, 815, 806, 765, 712, 665, 622, 590]); z = np.array([335., 470., 600., 668.]); A, Z = np.meshgrid(a, z, indexing='ij'); H = np.repeat(hs[:, None], 4, 1); H[:, 3] -= 12.; D = L.facing(L.surf(np.stack([A, Z, H], -1)), (0, 0, 1)); two(O, 'Front_Back', 'black', out(D))
def main(c, O, ic):
    grille(c, O); T = trim(); two(O, 'Trim_Fog', 'satin_silver', out(T)); insert(c, O, T); fog(c, O); skid(c, O); small(c, O); camera(c, O); badge(c, O); backing(O)
