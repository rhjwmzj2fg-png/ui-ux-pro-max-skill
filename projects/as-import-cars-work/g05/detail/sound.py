# Сменные аудиосистемы: Harman Kardon и Bowers & Wilkins. Базовая (HiFi) строится в дверях (spk, doorf, doorb) и на торпедо (dash).
# Имена объектов: <место>_<система>, система = HiFi | HK | BW. Harman Kardon снят с X7 G07 (та же дверь), крышка B&W на торпедо с X7 M60i.
import json, os, numpy as np, lib as L, car as C_, spk, dash, doorf
m = .001; DEPS = ('spk', 'dash', 'doorf', 'doorb', 'arm', 'geo', 'roof'); mm = spk.mm; HERE = os.path.dirname(os.path.abspath(__file__)); unit = L.unit
STEP = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); _J = {}
def logo(name, h, z=.12, base=0., bev=.03, w=None):
    """надпись аудиосистемы (контуры logos.json, высота прописной h), середина в нуле; единицы те же, что у h"""
    J = _J.setdefault('l', json.load(open(os.path.join(HERE, 'logos.json'))))[name]; X = max(p[0] for g in J for p in g['o']); k = lambda q: L.dedup((np.array(q, float)-[X/2, .5])*[h if w is None else w/X, h], 1e-4)
    return L.cat([L.slab(L.ccw(k(g['o'])), z, base, bev, 1, [k(q) for q in g['h']]) if bev else L.flat(L.ccw(k(g['o'])), z, [k(q) for q in g['h']]) for g in J])
def rings(C, R, n, b, dep, k=3):
    """края круглых отверстий: скругление b и стенка до глубины dep. C (N,2), R (N,): радиус в свету; плоская заготовка, z вверх"""
    t = np.arange(n)*2*np.pi/n; e = np.c_[np.cos(t), np.sin(t)]; C, R = np.asarray(C, float), np.asarray(R, float); rows = [(b*(1-np.sin(a)), -b*(1-np.cos(a)), np.cos(a), np.sin(a)) for a in np.linspace(0, np.pi/2, k)]+[(0., -dep, 0., 1.)]; P, N = [], []; j, i = np.arange(n), (np.arange(n)+1) % n
    X = [np.concatenate([C[:, None]+e[None]*(R[:, None, None]+o), np.full((len(C), n, 1), z)], -1) for o, z, c, s in rows]; V = [np.broadcast_to(np.concatenate([-e*s, np.full((n, 1), c)], -1), (len(C), n, 3)) for o, z, c, s in rows]
    for A, B, a, b_ in zip(X[:-1], X[1:], V[:-1], V[1:]):
        P += [np.stack([A[:, j], A[:, i], B[:, i]], 2), np.stack([A[:, j], B[:, i], B[:, j]], 2)]; N += [np.stack([a[:, j], a[:, i], b_[:, i]], 2), np.stack([a[:, j], b_[:, i], b_[:, j]], 2)]
    P, N = (np.concatenate(q).reshape(-1, 3, 3) for q in (P, N)); return L.soup(P, N, P[..., :2])
def lip(c, b, dep, hole=False, k=4):
    """скругление и стенка вдоль замкнутого края c (край плоского верха); hole: материал снаружи контура"""
    c = L.ccw(np.asarray(c, float)); v, kk = L.vn2(c); v = -v if hole else v; X, N = [], []
    for a in np.linspace(0, np.pi/2, k): X.append(np.c_[c+v*(kk*b*np.sin(a))[:, None], np.full(len(c), -b*(1-np.cos(a)))]); N.append(np.c_[v*np.sin(a), np.full(len(c), np.cos(a))])
    X.append(np.c_[c+v*(kk*b)[:, None], np.full(len(c), -dep)]); N.append(np.c_[v, np.zeros(len(c))]); P, M = [], []; i = np.arange(len(c)); j = np.roll(i, -1)
    for A, B, a, b_ in zip(X[:-1], X[1:], N[:-1], N[1:]): P += [np.stack([A[i], A[j], B[j]], 1), np.stack([A[i], B[j], B[i]], 1)]; M += [np.stack([a[i], a[j], b_[j]], 1), np.stack([a[i], b_[j], b_[i]], 1)]
    P, M = np.concatenate(P), np.concatenate(M); return L.fixwind(L.soup(P, M, P[..., :2]))
def field(poly, cuts, H, b, dep, area=16., q=18):
    """плоская пластина с отверстиями: H = [(центры, радиусы, число граней)], cuts: большие вырезы; кромки вырезов делаются отдельно (lip)"""
    import triangle; V, S, O, n = [L.ccw(np.asarray(poly, float))], [], [], 0; V += [L.ccw(np.asarray(c, float)) for c in cuts]
    for r in V: i = np.arange(len(r)); S.append(np.c_[i, np.roll(i, -1)]+n); n += len(r)
    from shapely.geometry import Polygon
    O += [np.array(Polygon(c).representative_point().coords[0])[None] for c in cuts]
    for C, R, k in H:
        t = np.arange(k)*2*np.pi/k; e = np.c_[np.cos(t), np.sin(t)]; X = np.asarray(C)[:, None]+e[None]*(np.asarray(R)[:, None, None]+b); i = np.arange(k)[None]+np.arange(len(C))[:, None]*k+n; S.append(np.stack([i, np.roll(i, -1, 1)], -1).reshape(-1, 2)); n += X.shape[0]*k; V.append(X.reshape(-1, 2)); O.append(np.asarray(C))
    d = dict(vertices=np.concatenate(V), segments=np.concatenate(S))
    if O: d['holes'] = np.concatenate(O)
    t = triangle.triangulate(d, f'pq{q}a{area}Y'); X = t['vertices'][t['triangles']]; X = np.where((np.cross(np.c_[X[:, 1]-X[:, 0], 0*X[:, 0, 0]], np.c_[X[:, 2]-X[:, 0], 0*X[:, 0, 0]])[:, 2] < 0)[:, None, None], X[:, ::-1], X); P = np.concatenate([X, 0*X[..., :1]], -1)
    return L.cat([L.soup(P, np.broadcast_to([0, 0, 1.], P.shape), X)]+[rings(C, R, k, b, dep) for C, R, k in H])
class Height:
    """высота z(x, y) бикубическим сплайном на прямоугольнике; on(D, up) кладёт плоскую деталь по нормали"""
    def __init__(s, f, box, step=.5, blur=0.):
        from scipy.interpolate import RectBivariateSpline; from scipy.ndimage import gaussian_filter; x, y = (np.linspace(a, b, int(round((b-a)/step))+1) for a, b in (box[:2], box[2:])); Z = f(*np.meshgrid(x, y, indexing='ij')); s.q = RectBivariateSpline(x, y, gaussian_filter(Z, blur/step, mode='nearest') if blur else Z)
    def __call__(s, x, y): return s.q.ev(x, y)
    def on(s, D, up=0.):
        def f(P): x, y, h = P.T; n = unit(np.stack([-s.q.ev(x, y, 1, 0), -s.q.ev(x, y, 0, 1), np.ones(len(x))], -1)); return np.c_[x, y, s.q.ev(x, y)]+n*(h+up)[:, None]
        return L.warp(D, f, 1e-2)
class Two:
    """две высоты: внутри контура g1, снаружи g0 (стык проходит там, где они совпадают, или по прорези)"""
    def __init__(s, g0, g1, poly): s.g0, s.g1, s.poly = g0, g1, poly
    def on(s, D, up=0.):
        from shapely import contains_xy; k = contains_xy(s.poly, D['P'][..., 0], D['P'][..., 1]); a, b = s.g0.on(D, up), s.g1.on(D, up); return dict(D, P=np.where(k[..., None], b['P'], a['P']), N=np.where(k[..., None], b['N'], a['N']))
# --- Bowers & Wilkins: крышка на торпедо. Снимок развёрнут в план (bwcam.py); приподнятое видно дальше от водителя: x_видимый = x - 2,97·h
# полудуга арки: внешний край (y, x, высота) и внутренний край (y, x) у самой крышки
ARCH = [(0, 709.5, 9.0, 0, 722.2), (10, 709.8, 9.0, 8.5, 722.25), (20, 710.5, 9.0, 17, 722.6), (28, 711.5, 8.95, 23.5, 723.4), (34.5, 713.6, 8.85, 28.3, 724.9), (39, 716.5, 8.65, 31.6, 726.9), (42.3, 720.2, 8.3, 34.2, 729.6), (45, 725, 7.7, 36.4, 733), (47.4, 731, 6.8, 38.8, 737.6), (49.6, 738, 5.6, 41.2, 743), (51.6, 746, 4.1, 43.6, 749.3), (53.5, 753.5, 2.7, 45.8, 755.3), (54.8, 759.5, 1.5, 47.2, 759.4)]
FOOT = [(55.0, 761.6, 1.1), (54.4, 763.6, .8), (52.6, 764.8, .55), (50.4, 764.6, .4), (48.6, 763.2, .35), (47.7, 761.2, .35)]      # закруглённый низ стойки: y, x, высота
def arch():
    """замкнутый контур арки (x, y) с высотами и её поверхность h(x, y)"""
    A = np.array(ARCH, float); F = np.array(FOOT, float); R = np.r_[np.c_[A[:, 1], A[:, 0], A[:, 2]], np.c_[F[:, 1], F[:, 0], F[:, 2]], np.c_[A[::-1, 4], A[::-1, 3], np.full(len(A), .35)]]; W = np.r_[R, (R*[1, -1, 1])[::-1]]; W = W[np.r_[True, np.linalg.norm(np.diff(W, axis=0), axis=1) > .05]]; W = W[:-1] if np.linalg.norm(W[0]-W[-1]) < .05 else W
    no = len(A)+3; i0 = L.spline(np.r_[(R[:no]*[1, -1, 1])[::-1][:-1], R[:no]], 420)                                                          # наружный край вместе с закруглениями стоек (от левой к правой)
    c = L.spline(W, 900, closed=True); mid = np.c_[(A[:, 1]+A[:, 4])/2, (A[:, 0]+A[:, 3])/2, (A[:, 2]+.35)/2-.35]; P = np.r_[W, mid, (mid*[1, -1, 1])[1:]]; P = P[np.unique(P[:, :2].round(1), axis=0, return_index=True)[1]]; return c, i0, L.tps(P, .02)
def ground(surf, box=(576, 786, -180, 180)):
    """поверхность крышки B&W: базовая выпуклость плюс упругий подъём к арке (натянутая пластинка; наклон 5,7° над аркой снят с шага отверстий)"""
    from roof import plate_fit; from shapely.geometry import Polygon; from shapely import contains_xy; from scipy.spatial import cKDTree; c, o, hb = arch(); A = Polygon(c[:, :2]); z = [(599, 78), (640, 71), (690, 65), (722, 63), (748, 62), (760, 60.5), (765.8, 57.5)]; IZ = Polygon([(xi-.4, yi) for *_, yi, xi in ARCH]+[(790, 47.4), (790, -47.4)]+[(xi-.4, -yi) for *_, yi, xi in ARCH[::-1]]).buffer(0); free = Polygon(z+[(x, -y) for x, y in z[::-1]])          # внутри арки крышка плоская
    x, y = np.arange(590, 776.1, 1.), np.arange(-86, 86.1, 1.); X, Y = np.meshgrid(x, y, indexing='ij'); q = X.ravel(), Y.ravel(); W = np.where(contains_xy(free, *q), 0., 1.); d, k = cKDTree(o[:, :2]).query(np.c_[q]); I = d < .75; Z = np.where(I, np.maximum(o[k, 2]-.35, 0), 0.); W[I] = 1.; H = Height(lambda a, b: plate_fit(Z.reshape(X.shape), 50*W.reshape(X.shape), 1.), (x[0], x[-1], y[0], y[-1]), 1.)
    def f(a, b): s = np.shape(a); r = np.c_[np.ravel(a), np.ravel(b)]; k = (r[:, 0] > x[0]) & (r[:, 0] < x[-1]) & (np.abs(r[:, 1]) < y[-1]) ; h = np.zeros(len(r)); h[k] = H(r[k, 0], r[k, 1]); return (surf(r[:, 0]*m, r[:, 1]*m)/m+h).reshape(s)
    return Two(Height(f, box, .5), Height(lambda a, b: surf(a*m, b*m)/m, box, 2.), IZ), c, o, hb
def dash_bw(car, O):
    from shapely.geometry import Polygon, Point; from shapely.prepared import prep; from shapely import contains_xy
    surf, o = dash.cover(); out = L.ccw(L.resample(o/m, 2., True)); G, c, oe, hb = ground(surf); B = Height(lambda x, y: surf(x*m, y*m)/m, (576, 786, -180, 180), 2.); top = np.array(Polygon(out).buffer(-1.7).exterior.coords)[:-1]; A = Polygon(c[:, :2]); IZ = Polygon([(x+.2, y) for *_, y, x in ARCH]+[(785, 47.2), (785, -47.2)]+[(x+.2, -y) for *_, y, x in ARCH[::-1]]).buffer(0); hole = A.buffer(1.75, 24).difference(IZ).union(A.buffer(.85, 24)).buffer(.6, 12).buffer(-1.2, 12).buffer(.6, 12); hole = L.resample(np.array(hole.exterior.coords)[:-1], 1.2, True)
    # поля крупных отверстий: шаг 7,3 мм, к краям шаг и диаметр убывают; посередине поля отверстия сквозные, ближе к краям глухие
    U = prep(Polygon(out).buffer(-5.2)); big, rb, shut = [], [], []
    yc = lambda x: np.interp(x, [590, 633, 660, 690, 725, 765], [103, 99, 93.5, 85, 77.5, 75]); wb = lambda x: np.interp(x, [600, 618, 640, 690, 725, 750, 765], [19, 19, 18, 17.5, 13.5, 4, 1]); yi = lambda x: np.interp(x, [593, 626, 660, 690, 705, 718, 735, 752, 766], [71, 66.5, 60.5, 58.5, 59.5, 62.5, 66.5, 72, 76])
    for r in range(28):
        x = 595.+6.32*r
        for k in range(8, 26):
            y0 = 7.3*(k+.5*(r % 2)); d = y0-yc(x); w = wb(x); s = np.sign(d); e = max(abs(d)-w, 0.); S = 82. if s > 0 else 26.; q = np.exp(-e/S); y = yc(x)+s*(min(abs(d), w)+S*(1-q)); open_ = e == 0 and 628 < x < 748
            if y < yi(x) or (s > 0 and q < .42): continue
            R = 2.9 if e == 0 else 2.35*q**1.05 if s > 0 else 2.5*q**1.6
            if e == 0 and not open_: R = 2.7-.9*np.clip((628-x)/34, 0, 1) if x < 640 else 1.5
            if R < .72 or not U.contains(Point(x, y)): continue
            for g in (1, -1): big.append((x, g*y)); rb.append(R); shut.append(not open_)
    big, rb, shut = np.array(big), np.array(rb), np.array(shut)
    # середина: та же сетка вдвое мельче
    Z = [(591.5, 67), (626, 61.5), (655, 55), (676, 47), (697, 33), (703.5, 18), (704.2, 0)]; Z = Polygon(Z+[(x, -y) for x, y in Z[-2::-1]]).difference(A.buffer(5.4)); X = np.array([(593.4+3.16*r, 3.65*(k+.5*(r % 2))) for r in range(40) for k in range(-22, 22)]); X = X[contains_xy(Z, X[:, 0], X[:, 1])]
    # твитер внутри арки: спираль Фибоначчи
    n = np.arange(1, 1400); a = n*np.pi*(3-5**.5); F = np.c_[747-1.27*np.sqrt(n)*np.sin(a), 1.27*np.sqrt(n)*np.cos(a)]; inner = Polygon([(x, y) for y, x, _, yi_, xi in ARCH for x, y in [(xi, yi_)]]+[(771.2, 50), (771.2, -50)]+[(xi, -yi_) for *_, yi_, xi in ARCH[::-1]]).buffer(0).difference(A.buffer(2.6)); ok = contains_xy(inner, F[:, 0], F[:, 1]) & contains_xy(Polygon(out).buffer(-4.2), F[:, 0], F[:, 1]); F = F[ok]; rf = .64-.30*np.clip((np.abs(F[:, 1])-16)/32, 0, 1)
    D = L.cat([field(top, [hole], [(big, rb, 20), (X, np.full(len(X), .56), 10), (F, rf, 9)], .14, 1.15, 14.), lip(top, 1.7, 5.5), lip(hole, .6, 3.2, True)]); print('B&W торпедо: отверстий', len(big), len(X), len(F))
    ob = 'Speaker_Center_BW'; M = lambda D: {k: (v*m if k in ('P', 'uv') else v) for k, v in D.items()}; O.add(ob, 'speaker_bw', M(G.on(D, .4)))
    # дно: неглубокое под глухими отверстиями, далеко внизу чёрное под сквозными
    band = []; xs = np.arange(630, 750, 6.)
    for g in (1, -1): band.append(L.ccw(np.array([(x, g*(yc(x)-wb(x)-2.4)) for x in xs]+[(x, g*(yc(x)+wb(x)+2.4)) for x in xs[::-1]])))
    O.add(ob, 'speaker_bw', M(G.on(L.gridfill(np.array(Polygon(out).buffer(-2.2).exterior.coords)[:-1], [hole]+band, 4., -1.12), .4))); O.add(ob, 'black', M(B.on(L.gridfill(np.array(Polygon(out).buffer(-1.8).exterior.coords)[:-1], (), 8., -4.6))))
    O.add(ob, 'black', M(G.on(L.gridfill(ring(Polygon(hole).buffer(.4)), [ring(A.buffer(-.9))], 2., -.9), .4)))                 # чёрное дно щели вокруг арки
    # арка: чёрный глянцевый скос к водителю, хромовая нить по верхнему краю, приглушённая надпись
    band = np.array(A.buffer(-.25).exterior.coords)[:-1]; Q = Height(lambda x, y: surf(x*m, y*m)/m+hb(x, y), (700, 772, -62, 62), .5); O.add(ob, 'piano', M(Q.on(L.plate(L.resample(band, 1., True), 0, -1.6, .22, step=1.6, seg=3), .45))); e = np.c_[oe[:, :2], Q(oe[:, 0], oe[:, 1])+.55]; O.add(ob, 'chrome', M(L.tube(L.resample(e, 1.2), .52, 10)))
    x0, h0 = 717.2, .1; s = 1/np.hypot(1, (Q(x0+1, 0)-Q(x0-1, 0))/2); t = L.warp(logo('bw', 3.5, .0, bev=0), lambda P: np.c_[x0-P[:, 1]*s, P[:, 0], P[:, 2]], 1e-3); t = L.subdiv(t, 1); O.add(ob, 'logo_dim', M(Q.on(L.facing(t, (0, 0, 1)), .47)))
# --- двери ---
S, T = spk.S, spk.T
def ring(g, tol=.04):
    """контур самого большого куска, против часовой"""
    g = max((q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon'), key=lambda q: q.area); return L.ccw(L.dedup(np.array(g.exterior.coords)[:-1], tol))
def put(O, ob, mat, F, *D):
    for d in D: O.add(ob, mat, L.put(mm(d), F))
def smooth_top(O, ob):
    """верх накладки под динамиком: вместо ромбической сетки гладкий пластик, под ним хромовая нить и чёрная щель"""
    fs = spk.surface(); put(O, ob, 'plastic', S, L.drape(L.plate(L.dense(spk.outline(), 2.2), 0, -3.2, .7, step=3.5, seg=4), fs, 2e-2)); u = np.linspace(-113, 104.5, 70); w = fs(u, 0*u-38.3)
    put(O, ob, 'chrome', S, L.sweep(np.c_[u, np.full(70, -38.3), w-1.1], L.rnd(np.array([(-.75, -1.4), (.75, -1.4), (.75, 1.1), (-.75, 1.1)]), [.2, .2, .5, .5], 4), (0, 0, 1))); return fs
def sheet(car, O, ob, front=False):
    """нижняя панель двери: контур листа и поверхность; front: узкая тёмная полоса пластика перед листом, как у Harman Kardon"""
    from shapely.geometry import Polygon, box; poly, f, bev, lp, Q = doorf.low128(car); A = Polygon(poly).buffer(0); K = Polygon([(-240, -42.8), (103.6, -42.8), (139.6, -112), (146.6, -126), (149, -133), (149, -170), (-240, -170)]); a = ring(A.intersection(K)); b = ring(A.difference(K).intersection(box(80, -200, 220, -42.8)))
    put(O, ob, 'plastic', S, L.drape(L.plate(L.dense(b, 2.2), 0, -4, lambda p: np.where(p[:, 0]-np.interp(-p[:, 1], [42.8, 112, 126, 140], [103.6, 139.6, 146.6, 149]) < .6, .3, 1.2), step=3., seg=4), lambda u, v: f(u, v)-.8, 2e-2)); u = np.linspace(-128, 113, 60); put(O, ob, 'black', S, L.sweep(np.c_[u, np.full(60, -41.), f(u, 0*u-43.2)-2.8], L.rect(10., .5), (0, 0, 1))); return a, f
def triangle_(car):
    f = spk.tface(car); q = L.inset(L.ccw(L.rnd(np.array(spk.T_OUT, float), spk.T_R, 6)), .5); return q, lambda u, v: f(u, v)+spk.UP
TAG = L.spline([(6.6, -66.5), (9.4, -62.4), (13, -59.3), (19, -55.2), (27, -51.9), (36, -49.7), (48, -48.2), (60, -47.0), (72, -45.8), (86, -44.3)], 160)                          # верхний край таблички (рамка T, мм): снят с двух фото X7
def tag(O, ob, q, up, mat):
    """табличка с хромовой нитью в нижнем переднем углу треугольника; возвращает поле над ней для сетки"""
    from shapely.geometry import Polygon, LineString; Q = Polygon(q); U = Polygon(np.r_[TAG, [(100, -44), (100, -90), (0, -90), (0, -66.5)]]); put(O, ob, mat, T, L.drape(L.plate(L.dense(ring(Q.intersection(U)), 1.2), .25, -3.4, .3, step=2., seg=3), up, 1e-2)); l = L.resample(np.array(LineString(TAG).intersection(Q.buffer(-.35)).coords), .8)
    put(O, ob, 'chrome', T, L.sweep(np.c_[l, up(l[:, 0], l[:, 1])+.1], L.rnd(np.array([(-.62, -.9), (.62, -.9), (.62, .48), (-.62, .48)]), [.1, .1, .42, .42], 4), (0, 0, 1))); return ring(Q.difference(U.buffer(.35)).buffer(-.3))
def words(O, ob, name, mat, up, h, w, right, u0=48.5, d=6.1):
    """надпись на табличке; для правой двери она заранее отражена, чтобы после отражения двери читалась"""
    D = logo(name, h, .0, bev=0, w=w); D = L.refine(D, .9)
    if right: k = np.array([-1., 1, 1]); D = dict(P=(D['P']*k)[:, ::-1], N=(D['N']*k)[:, ::-1], uv=D['uv'][:, ::-1])
    a = np.arctan2(.103, 1.); v0 = np.interp(u0, TAG[:, 0], TAG[:, 1])-d; P = D['P']; D['P'] = np.stack([u0+P[..., 0]*np.cos(a)-P[..., 1]*np.sin(a), v0+P[..., 0]*np.sin(a)+P[..., 1]*np.cos(a), P[..., 2]+.29], -1); put(O, ob, mat, T, L.facing(L.drape(D, up, 1e-2), (0, 0, 1)))
def soft(f, poly, blur=5., step=1.5):
    """та же поверхность, но без тесных ложбин: на ней лежат чёрное дно и светящееся кольцо под листом"""
    lo, hi = np.min(poly, 0)-8, np.max(poly, 0)+8; return Height(f, (lo[0], hi[0], lo[1], hi[1]), step, blur)
def perforated(O, ob, mat, F, poly, f, C, R, n, b, dep, edge=.3, area=10., wall=.4):
    """лист с отверстиями, лежащий на поверхности f; контур poly внешний"""
    q = L.inset(L.dense(poly, 1.6), edge); put(O, ob, mat, F, L.drape(field(q, (), [(C, R, n)], b, dep, area), f, fast=True), L.drape(lip(q, edge, dep+wall), f, fast=True)); print(ob, 'отверстий', len(C))
def spiral(c, s, poly, r0, r1, near, far, margin):
    """спираль Фибоначчи вокруг c: диаметр убывает от r0 (ближе near мм) к r1 (дальше far мм)"""
    from shapely.geometry import Polygon; from shapely import contains_xy; n = np.arange(1, int((330/s)**2)); a = n*np.pi*(3-5**.5); d = s*np.sqrt(n); C = np.c_[c[0]+d*np.cos(a), c[1]+d*np.sin(a)]; k = contains_xy(Polygon(poly).buffer(-margin), C[:, 0], C[:, 1]); return C[k], r1+(r0-r1)*(1-STEP((d[k]-near)/(far-near)))
def glow(O, ob, F, f, c, r, d):
    """светящееся кольцо вокруг диффузора: плоское, лежит за решёткой не ближе d мм; широкая мягкая часть и яркая середина"""
    q = lambda a: L.circle(a, 72, c); t = np.linspace(0, 2*np.pi, 48, endpoint=False); X = np.concatenate([np.c_[np.cos(t), np.sin(t)]*a+c for a in np.linspace(.2, 1, 6)*r[3]]); z = f(X[:, 0], X[:, 1]); B = np.c_[np.ones(len(X)), X]; s = np.linalg.lstsq(B, z, rcond=None)[0]; e = B@s-z; h = lambda u, v: s[0]-e.max()-d+s[1]*u+s[2]*v; print(ob, 'кольцо за листом, мм', round(d, 1), round(float(d+e.max()-e.min()), 1))
    put(O, ob, 'ambient', F, L.drape(L.flat(q(r[3]), 0, [q(r[0])]), h, 1e-2)); put(O, ob, 'ambient_core', F, L.drape(L.flat(q(r[2]), .12, [q(r[1])]), h, 1e-2))
def hk(car, O):
    """Harman Kardon: по фото X7 с этой системой (та же архитектура двери)"""
    ob = 'DoorF_L_Mid_HK'; smooth_top(O, ob); a, f = sheet(car, O, ob); front = lambda p: (p[:, 1] > -43.1) | (np.abs(p[:, 0]-np.interp(-p[:, 1], [42.8, 112, 126, 133, 170], [103.6, 139.6, 146.6, 149, 149])) < .4); put(O, ob, 'steel_perf', S, L.drape(L.plate(L.dense(a, 2.2), 0, -3, lambda p: np.where(front(p), .25, 1.2), step=3.5, seg=4), f, 2e-2))
    from shapely.geometry import Polygon; from shapely import contains_xy; ob = 'DoorF_L_Tweeter_HK'; q, up = triangle_(car); net = tag(O, ob, q, up, 'satin_dark'); t = np.deg2rad([22, 82]); i, j = np.meshgrid(np.arange(-90, 91), np.arange(-90, 91)); C = 1.75*(i.reshape(-1, 1)*[[np.cos(t[0]), np.sin(t[0])]]+j.reshape(-1, 1)*[[np.cos(t[1]), np.sin(t[1])]])+[20, -10]; C = C[contains_xy(Polygon(net).buffer(-.95), C[:, 0], C[:, 1])]
    put(O, ob, 'speaker', T, L.drape(field(net, (), [(C, np.full(len(C), .57), 10)], .05, .8, 6.), up, fast=True), L.drape(lip(net, .3, 3.4), up, fast=True)); put(O, ob, 'black', T, L.drape(L.subdiv(L.flat(q, -1.0), 4), up, fast=True)); print(ob, 'отверстий', len(C)); return up
def bw(car, O):
    """Bowers & Wilkins в дверях: крупного фото X5 нет, рисунок отверстий перенесён с крышки торпедо, подсветка кольцом известна из описаний системы"""
    ob = 'DoorF_L_Mid_BW'; smooth_top(O, ob); a, f = sheet(car, O, ob); c = (6., -87.); C, R = spiral(c, 2.05, a, 1.22, .48, 40, 165, 3.); perforated(O, ob, 'steel_bw', S, a, f, C, R, 14, .12, 1.1); h = soft(f, a); put(O, ob, 'black', S, h.on(L.subdiv(L.flat(L.inset(a, .8), -9.), 3))); glow(O, 'Ambient_DoorF_L_BW', S, f, c, (24, 33, 37, 41.5), 2.2)
    ob = 'DoorF_L_Tweeter_BW'; q, up = triangle_(car); net = tag(O, ob, q, up, 'piano'); c = (14., -20.); C, R = spiral(c, 1.27, net, .64, .36, 14, 46, 1.7); perforated(O, ob, 'steel_bw', T, L.inset(net, -.3), up, C, R, 10, .06, .8, .3, 6., 2.6); put(O, ob, 'black', T, L.drape(L.subdiv(L.flat(q, -3.2), 4), up, fast=True)); glow(O, 'Ambient_DoorF_L_BW', T, up, c, (7., 11.2, 13.2, 16.), 1.7)
    import doorb; ob = 'DoorB_L_Speaker_BW'; f, p, q = doorb.pan(car); g = lambda u, v: f(u, v)-.1; c = (-3., -80.2); C, R = spiral(c, 2.05, p, 1.22, .48, 40, 165, 2.6); perforated(O, ob, 'steel_bw', doorb.S, L.inset(p, .1), g, C, R, 14, .12, 1.1); h = soft(g, p); put(O, ob, 'black', doorb.S, h.on(L.subdiv(L.flat(L.inset(p, .5), -6.), 3))); glow(O, 'Ambient_DoorB_L_BW', doorb.S, g, c, (24, 33, 37, 41.5), 2.2)
def main(car, O, ic):
    dash_bw(car, O); o = C_.Out(); up = hk(car, o); bw(car, o); k = np.array([1., -1, 1])
    def move(o, right):
        for a, ms in o.d.items():
            for b, l in ms.items():
                for P, N, U, A in l: O.add(*((a.replace('_L_', '_R_'), b, dict(P=(P*k)[:, ::-1], N=(N*k)[:, ::-1], uv=U[:, ::-1], A=A[:, ::-1])) if right else (a, b, dict(P=P, N=N, uv=U, A=A))))
    for right in (False, True):
        move(o, right); t = C_.Out(); words(t, 'DoorF_L_Tweeter_HK', 'hk', 'print', up, 3.8, 39., right); words(t, 'DoorF_L_Tweeter_BW', 'bw', 'logo_light', up, 3.4, 34.5, right, 48.5, 6.0); move(t, right)
