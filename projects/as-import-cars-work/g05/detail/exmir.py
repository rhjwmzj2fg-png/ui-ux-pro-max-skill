"""Наружные зеркала. Форма: вершины и нормали CAD BMW, развёрнутые из центра C, гладкий сплайн без волн; острая грань крышки по фото. Детали: крышка в цвет кузова, прозрачная полоска поворотника, чёрный глянцевый низ с камерой, стекло.
Оси, мм: u = |y| наружу, v = z вверх, w = -x вперёд; строится левое, правое = зеркало. Развёртка (U, V): стереографическая, 200 = 90° от оси вперёд"""
import numpy as np, lib as L, solid as S
C = np.array([1010., 1188., -950.])
loc = lambda P: np.stack([-P[..., 1], P[..., 2], -P[..., 0]], -1)*1e3
ln = lambda N: np.stack([-N[..., 1], N[..., 2], -N[..., 0]], -1)
back = lambda Q: np.stack([-Q[..., 2], -Q[..., 0], Q[..., 1]], -1)
unit = lambda a: a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); ss = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
s5 = lambda t: np.clip(t, 0, 1)**3*(10-15*np.clip(t, 0, 1)+6*np.clip(t, 0, 1)**2)
def uv(P): d = np.asarray(P, float)-C; r = np.linalg.norm(d, axis=-1); d = d/np.maximum(r, 1e-9)[..., None]; k = 200/np.maximum(1+d[..., 2], .02); return d[..., 0]*k, d[..., 1]*k, r
def ray(U, V): q = (U*U+V*V)/4e4; return np.stack([U/200*2, V/200*2, 1-q], -1)/(1+q)[..., None]
def basis(U, V):
    e = .01; return unit(ray(U+e, V)-ray(U-e, V)), unit(ray(U, V+e)-ray(U, V-e)), 100*(1+(U*U+V*V)/4e4)   # орты и масштаб: единиц развёртки на радиан
def slope(U, V, r, n):
    """градиент радиуса по развёртке у поверхности с нормалью n"""
    d = ray(U, V); a, b, k = basis(U, V); g = (d-n/np.maximum((n*d).sum(-1), .05)[..., None])*np.asarray(r)[..., None]; return (g*a).sum(-1)/k, (g*b).sum(-1)/k
class Fair:
    """сглаживающий бикубический B-сплайн на сетке: значения и наклоны в вершинах + штраф на третьи производные"""
    def __init__(s, lo, hi, h): s.kn = [np.r_[[a]*3, np.linspace(a, b, int(round((b-a)/h))+1), [b]*3].astype(float) for a, b in zip(lo, hi)]; s.lo, s.hi = lo, hi; s.n = [len(k)-4 for k in s.kn]; s.h = h
    def B(s, i, x, d=0):
        from scipy.interpolate import BSpline; x = np.clip(x, s.lo[i]+1e-6, s.hi[i]-1e-6)
        if d == 0: return BSpline.design_matrix(x, s.kn[i], 3).tocsr()
        e = 1e-3; return (s.B(i, x+e)-s.B(i, x-e))/(2*e)
    def rows(s, U, V, du=0, dv=0):
        import scipy.sparse as sp; A, B = s.B(0, U, du).tocsr(), s.B(1, V, dv).tocsr(); return sp.vstack([sp.kron(A[i], B[i]) for i in range(len(U))]).tocsr()
    def fit(s, eqs, lam):
        """lam: число или функция от U (сила сглаживания)"""
        import scipy.sparse as sp; from scipy.sparse.linalg import spsolve; n, m = s.n; D = lambda k, o: sp.csr_matrix(np.diff(np.eye(k), o, axis=0)); I = sp.identity; lf = lam if callable(lam) else (lambda u: lam+0*u); W = lambda k: sp.diags(np.sqrt(lf(np.linspace(s.lo[0], s.hi[0], k)))); P = [sp.kron(W(n-3)@D(n, 3), I(m)), sp.kron(W(n), D(m, 3)), 1.7*sp.kron(W(n-2)@D(n, 2), D(m, 1)), 1.7*sp.kron(W(n-1)@D(n, 1), D(m, 2))]
        A = sp.vstack([e[0].multiply(e[2][:, None]) for e in eqs]+P).tocsr(); b = np.r_[np.concatenate([e[1]*e[2] for e in eqs]), np.zeros(sum(p.shape[0] for p in P))]; s.c = spsolve((A.T@A).tocsc(), A.T@b).reshape(n, m); from scipy.interpolate import RectBivariateSpline
        x, y = [np.linspace(a, b, int((b-a)/2)+1) for a, b in zip(s.lo, s.hi)]; s.f = RectBivariateSpline(x, y, (s.B(0, x)@s.c)@s.B(1, y).toarray().T, s=0); return s
    def __call__(s, U, V, du=0, dv=0): return s.f.ev(np.clip(U, s.lo[0], s.hi[0]), np.clip(V, s.lo[1], s.hi[1]), dx=du, dy=dv)
# грань крышки: точки (u, v) по нижнему ряду BMW и фото c06k, угол излома в градусах
CREASE = [(905, 1243., -842), (912, 1243.8, -829), (925.8, 1244.2, -819.4), (935.7, 1244.6, -818.3), (961.9, 1245.2, -824.1), (982.9, 1245.8, -831.8), (1010, 1246.3, -845), (1038.9, 1246.7, -861.6), (1057.5, 1246.9, -876.7), (1076.5, 1246.9, -900.2), (1090, 1246.7, -921), (1100, 1246.3, -950)]
BEND = [(905, 48), (926, 46), (936, 43), (962, 40), (1000, 37), (1030, 31), (1050, 24), (1065, 15), (1078, 6), (1089, 0), (1110, 0)]
TAKES = (1220, 1221, 1222, 1223, *range(1259, 1267), 1287, 1288, *range(1299, 1305)); DEPS = ('solid', 'uph', 'front')
# задний край крышки по CAD, от внутреннего нижнего угла через верх к наружному нижнему (u, v, w)
REAR = [(906.6, 1178.4, -832.3), (907.8, 1200, -834.6), (909.3, 1225, -838.), (910.9, 1242.3, -842.), (913.6, 1252.3, -850.2), (918.6, 1265, -866.5), (924.6, 1274.8, -884.), (932.2, 1282.5, -899.7), (944, 1287.7, -905.4), (957.8, 1289.2, -909.1), (974.5, 1289.2, -913.8), (1002.9, 1284.4, -922.7), (1033.2, 1278, -931.6), (1059.2, 1269, -939.7), (1081, 1255.6, -947.), (1093.1, 1243.1, -951.), (1101.6, 1230.9, -954.2), (1111.8, 1211.1, -958.2), (1115.8, 1201.6, -959.7), (1119.4, 1189.8, -961.5), (1120.5, 1182.5, -962.)]
LOW = [(906.6, 1178.4, -832.3), (913.3, 1177.6, -809.2), (921.5, 1176.6, -805.), (931.3, 1176.4, -803.5), (946.7, 1176.4, -804.6), (969.7, 1176.3, -812), (1007.5, 1176.7, -826.9), (1035.5, 1177.1, -840), (1060.3, 1177.5, -853.5), (1088.7, 1178.3, -874), (1106.4, 1179.4, -895.3), (1116.5, 1180.6, -919.7), (1119.6, 1181.5, -937.), (1120.5, 1182.5, -962)]     # нижняя кромка крышки
BOT = [(951., 1166.4, -806.), (962, 1166.4, -809.5), (989.3, 1166.1, -819.7), (1007.1, 1166.3, -827.4), (1034.9, 1166.7, -840.5), (1062.7, 1167.3, -855.7), (1087.2, 1167.9, -872.6), (1105.5, 1168.8, -892.8), (1118.4, 1170.3, -924.), (1120.7, 1171., -940.), (1120.8, 1172.2, -962.8)]                                                                                               # верх нижнего корпуса
def outer(c, n, cos=.12):
    d = c.raw(n); P = loc(d['P']).reshape(-1, 3); N = ln(d['N']).reshape(-1, 3); r = unit(P-C); k = (N*r).sum(1) > cos; o = {}
    for p, m in zip(P[k], N[k]): o.setdefault(tuple(p.round(1)), []).append(m)
    return o
class Shell:
    """радиус оболочки R(U, V) от центра C"""
    rob = .3; hi, lo, u0, u1 = .5, .01, -64., -26.; ws = 1.5; corner = staticmethod(lambda U, V: (U < 60) & (V > 84))
    def __init__(s, c, lam=None, log=True):
        from scipy.interpolate import UnivariateSpline; q = np.array(CREASE, float); U, V, r = uv(q); s.cr = UnivariateSpline(U, V, k=3, s=.4); s.b = lambda x, X=U.copy(), k=np.interp(q[:, 0], *np.array(BEND, float).T): np.interp(x, X, k); s.Ur = (U[0], U[-1]); pts = []
        for n in (1287, 1220):
            for p, N in outer(c, n).items():
                p = np.array(p); u_, v_, r_ = uv(p); up = v_ > s.cr(u_) if n == 1287 else False; N = np.array(N); m = max(N, key=lambda k: k@unit(p-C)); g = [k for k in N if k@m > .93]; g = unit(np.mean(g, 0)); ok = 1.
                if n == 1287 and 1240 < p[1] < 1249.3 and p[0] < 1070: ok = 0.              # нижний ряд у грани: BMW скругляет её, на фото ребро острое
                if n == 1287 and abs(p[1]-1178) < 4 and g[1] < -.5: ok = 0.
                if n == 1220 and (p[1] < 1158 or p[0] < 944 or g@unit(p-C) < .4 or abs(g[1]) > .3 or (p[0] > 1090 and p[2] < -957)): ok = 0.   # от нижнего корпуса только пояс у стыка
                if ok: pts.append((*p, *g, n, up))
        A = s.A = np.array(pts, float); P, N = A[:, :3], A[:, 3:6]; U, V, r = uv(P); s.f = Fair((-112, -46), (236, 192), 9.); s.amp(); K = s.ramp(U, V); e = .05; Ku, Kv = (s.ramp(U+e, V)-s.ramp(U-e, V))/(2*e), (s.ramp(U, V+e)-s.ramp(U, V-e))/(2*e); gu, gv = slope(U, V, r, N); w = np.ones(len(U)); wg = 4.
        Ue, Ve, re = uv(np.array(REAR, float)); we = np.full(len(Ue), 4.); S = c.smooth(1287, k=4); q = loc(S['P']).reshape(-1, 3); k = np.unique(q.round(1), axis=0, return_index=True)[1]; q, m = q[k], ln(S['N']).reshape(-1, 3)[k]; Us, Vs, rs = uv(q); k = ((m*unit(q-C)).sum(1) > .35) & s.corner(Us, Vs)   # угол сверху у водителя: вершин мало, добавлены точки сглаженной поверхности BMW
        Ue, Ve, re, we = np.r_[Ue, Us[k]], np.r_[Ve, Vs[k]], np.r_[re, rs[k]], np.r_[we, np.full(k.sum(), s.ws)]; Me = s.f.rows(Ue, Ve)
        lam = lam or (lambda u: np.exp(np.log(s.lo)+(np.log(s.hi)-np.log(s.lo))*ss((u-s.u0)/(s.u1-s.u0)))); rob = np.where(U < -34, 1.2, s.rob)
        M, Mu, Mv = s.f.rows(U, V), s.f.rows(U, V, 1, 0), s.f.rows(U, V, 0, 1); wn = np.where(np.abs(N[:, 1]) < .9, 1., .5)
        for i in range(9):
            if i in (3, 5, 7): s.crease(); K = s.ramp(U, V); Ku, Kv = (s.ramp(U+e, V)-s.ramp(U-e, V))/(2*e), (s.ramp(U, V+e)-s.ramp(U, V-e))/(2*e)
            s.f.fit([(M, r-K, 6*w), (Mu, gu-Ku, wg*w*wn), (Mv, gv-Kv, wg*w*wn), (Me, re-s.ramp(Ue, Ve), we)], lam); q = s.f(U, V)+K-r; w = 1/np.sqrt(1+(q/rob)**2)
        s.res = q
        if log: print('оболочка: вершин %d, отход мм: сред. %.2f, 95%% %.2f, макс. %.2f' % (len(q), np.abs(q).mean(), np.percentile(np.abs(q), 95), np.abs(q).max()))
    def crease(s):
        """кривая грани на развёртке так, чтобы её высота шла по прямой (вид спереди на фото)"""
        from scipy.interpolate import UnivariateSpline; U = np.linspace(s.Ur[0], 175, 130); V = s.cr(U)
        for _ in range(12): P = s.P(U, V); V = V-(P[:, 1]-(1244.4+.0165*(P[:, 0]-925)))/np.maximum((s.P(U, V+.5)-s.P(U, V-.5))[:, 1], .4)*.8
        s.cr = UnivariateSpline(U, V, k=4, s=len(U)*.05**2)
    def amp(s):
        """излом в градусах -> скачок наклона dR/dt поперёк грани"""
        from scipy.interpolate import UnivariateSpline; q = np.array(CREASE, float); U, V, r = uv(q); n1 = unit(np.c_[np.interp(q[:, 0], [905, 926, 936, 962, 1000, 1052, 1070, 1100], [-.8, -.2, .02, .25, .34, .53, .66, .85]), np.full(len(q), .5), np.interp(q[:, 0], [905, 926, 936, 962, 1000, 1052, 1070, 1100], [.3, .8, .85, .81, .76, .62, .5, .2])])
        T = unit(np.gradient(q, axis=0)); a = np.radians(s.b(U)); n2 = n1*np.cos(a)[:, None]+np.cross(T, n1)*np.sin(a)[:, None]; n2 = np.where((n2[:, 1] > n1[:, 1])[:, None], n1*np.cos(a)[:, None]-np.cross(T, n1)*np.sin(a)[:, None], n2); g1, g2 = np.array(slope(U, V, r, n1)), np.array(slope(U, V, r, n2)); t = np.c_[-s.cr(U, 1), np.ones(len(U))]; t = unit(t); j = ((g1-g2).T*t).sum(1); s.j = j; k = np.linspace(U[0], 150, 80); X = lambda u: np.polynomial.chebyshev.chebvander(np.clip((np.asarray(u, float)-35)/116, -1, 1), 5); q = np.linalg.lstsq(X(k), np.interp(k, U, j), rcond=None)[0]; s.a = lambda u: X(u)@q; s.n2 = n2
    def ramp(s, U, V, eps=.4, T=15.):
        """излом: выше грани наклон меняется скачком, вдали от грани добавка выходит на полку, конец грани растворяется"""
        u = np.clip(U, s.Ur[0], 149.); t = (V-s.cr(u))/np.sqrt(1+s.cr(u, 1)**2); p = (np.sqrt(t*t+eps*eps)+t)/2; return s.a(u)*s5((145-u)/80)*p/np.sqrt(1+(p/T)**2)
    def R(s, U, V): return s.f(U, V)+s.ramp(U, V)
    def P(s, U, V): return C+ray(U, V)*s.R(U, V)[..., None]
    def N(s, U, V, e=.2): a = s.P(U+e, V)-s.P(U-e, V); b = s.P(U, V+e)-s.P(U, V-e); return unit(np.cross(a, b))
    def fast(s):
        """таблицы для быстрых вызовов: радиус и косина оболочки к лучу"""
        from scipy.interpolate import RectBivariateSpline; x, y = np.arange(-112, 236.1, .5), np.arange(-46, 192.1, .5); X, Y = np.meshgrid(x, y, indexing='ij'); lam = 100*(1+(X*X+Y*Y)/4e4); e = .25; gu, gv = (s.R(X+e, Y)-s.R(X-e, Y))/(2*e), (s.R(X, Y+e)-s.R(X, Y-e))/(2*e); s.m = RectBivariateSpline(x, y, np.sqrt(1+(gu*gu+gv*gv)*lam**2/s.R(X, Y)**2), kx=1, ky=1); return s
    def env(s, X): U, V, r = uv(X); q = np.clip(U, -112, 236), np.clip(V, -46, 192); return (r-s.R(U, V))/s.m.ev(*q)+.6*np.hypot(U-q[0], V-q[1])
class Zone:
    """область на развёртке: приблизительное расстояние в мм до контура, внутри минус"""
    def __init__(s, poly, rc=2.):
        import shapely; from shapely.geometry import Polygon; from scipy.interpolate import RectBivariateSpline; A = Polygon(poly).buffer(0); A = A.buffer(-rc).buffer(rc) if rc else A; s.A = A; shapely.prepare(A); x, y = np.arange(-113, 237.1, .5), np.arange(-47, 193.1, .5); X, Y = np.meshgrid(x, y, indexing='ij'); d = shapely.distance(shapely.points(X, Y), A.exterior)*np.where(shapely.contains_xy(A, X, Y), -1, 1); s.f = RectBivariateSpline(x, y, d, kx=1, ky=1, s=0); s.box = X.min(), X.max()
    def __call__(s, X): U, V, r = uv(X); q = np.clip(U, -113, 237), np.clip(V, -47, 193); return (s.f.ev(*q)+np.hypot(U-q[0], V-q[1]))*r/(100*(1+(U*U+V*V)/4e4))
def line(pts, n, s, per=0):
    from scipy.interpolate import splprep, splev; U, V, _ = uv(np.array(pts, float)); t, _ = splprep([U, V], s=len(U)*s, k=3); return np.array(splev(np.linspace(0, 1, n), t)).T
def clean(D, k): return {q: v[k] for q, v in D.items()}
def shells(s, gap=.42):
    """-> крышка, линза поворотника, световод, тёмная часть полоски, чёрное дно под стыками"""
    low, rear, bot = line(LOW, 300, .02), line(REAR, 600, .6), line(BOT, 300, .02); at = lambda q, k: np.c_[q[:, 0], q[:, 1]+k]; out_ = lambda D, d: clean(D, s.env(D['P'].mean(1)) > d)
    lo, up = bot[bot[:, 0] > -31], low[low[:, 0] > -43.5]; end = lambda q: q[q[:, 0] < 221.5]
    cap = Zone(np.r_[low, rear[::-1][1:-1]], 1.5); st = Zone(np.r_[end(at(lo, 1.2)), end(at(up, -.9))[::-1]], .8); ins = lambda x: (np.interp(x, lo[:, 0], lo[:, 1])+1.9, np.interp(x, up[:, 0], up[:, 1])-1.6); x1, x2 = np.linspace(-20, 217, 200), np.linspace(-4, 217, 200); y1, y2 = np.linspace(-39, -21.5, 40), np.linspace(-41, -5.5, 40)   # светлая часть полоски и тёмная у внутреннего конца, граница косая
    pipe = Zone(np.r_[np.c_[x1, ins(x1)[0]], np.c_[x2, ins(x2)[1]][::-1]], .5); dark = Zone(np.r_[np.c_[y1, ins(y1)[0]], np.c_[y2, ins(y2)[1]][::-1]], .5); fl = Zone(np.r_[at(low[low[:, 0] < 222], 4.)[::-1], at(low[low[:, 0] < -44], -6.), at(lo, -5.)], 0)
    jobs = [(lambda X: S.rmax(S.rmax(s.env(X), cap(X)+gap, 1.), -s.env(X)-5., .5), (900, 1160, -968), (1126, 1294, -798), .8, 70000, -4.),
            (lambda X: S.rmax(S.rmax(s.env(X)+.12, st(X), .8), -s.env(X)-3.5, .4), (936, 1160, -968), (1126, 1188, -798), .7, 22000, -3.1),
            (lambda X: S.rmax(S.rmax(s.env(X)+3., pipe(X), .8), -s.env(X)-6., .5), (936, 1160, -968), (1126, 1188, -798), .8, 9000, -5.5),
            (lambda X: S.rmax(S.rmax(s.env(X)+3.6, dark(X), .5), -s.env(X)-6., .5), (936, 1160, -850), (1016, 1182, -798), .8, 4000, -5.5),
            (lambda X: S.rmax(S.rmax(s.env(X)+7., fl(X), .5), -s.env(X)-9.5, .5), (900, 1155, -968), (1122, 1192, -800), 1.2, 7000, -8.)]
    return [out_(D, j[5]) for D, j in zip(S.meshes([j[:5] for j in jobs], it=3, band=True), jobs)]
# --- камера кругового обзора: смотрит вбок и вниз ---
CAM, AX = np.array([1105.3, 1144.4, -908.9]), unit(np.array([.89, -.451, .066]))
E1 = unit(np.cross([0, 1., 0], AX)); E2 = np.cross(AX, E1); FR = np.stack([E1, E2, AX])
to = lambda D: dict(P=(D['P']-CAM)@FR.T, N=D['N']@FR.T); fro = lambda D: dict(P=D['P']@FR+CAM, N=D['N']@FR)
def camera(D, r0=10.4):
    """-> корпус с круглым вырезом, гладкий переход к гнезду, кольцо, объектив; всё в мм"""
    import uph; from front import ruled; Q = to(D); near = (np.abs(Q['P']).max((1, 2)) < 40); sk = L.Skin(clean(Q, near)); t = np.linspace(0, 2*np.pi, 96, endpoint=False); d = np.c_[np.cos(t), np.sin(t)]
    def hz(r):
        h = np.array([sk.ray(np.array([*(q*r), 14.]), np.array([0, 0, -1.]))[0] if True else 0 for q in d], dtype=object); h = np.array([np.nan if v is None else v[2] for v in h], float); k = np.isfinite(h); A = np.stack([np.ones_like(t)]+[f(m*t) for m in (1, 2, 3) for f in (np.cos, np.sin)], -1); return A@np.linalg.lstsq(A[k], h[k], rcond=None)[0], h
    h, raw = hz(r0+.5); h2, _ = hz(r0+2.5); sl = np.clip((h-h2)/2., -.6, .6); g = lambda r, z: np.c_[d*r, np.broadcast_to(z, t.shape)]
    X = np.stack([g(r0+.45, h-.12), g(r0+.1, h+.03+.35*sl)]+[g(r0-1.2*q, h*(1-ss(q))+(-.55)*ss(q)+.35*sl*(1-q)) for q in (.25, .5, .75, 1.)]+[g(9.05-.15*np.sin(f), -.55-.35*(1-np.cos(f))) for f in (.5, 1., 1.57)]+[g(8.9, -4.)]); V = np.gradient(X, axis=0); C_ = L.facing(ruled(X, unit(V), True), lambda P: np.stack([-.4*P[..., 0], -.4*P[..., 1], 6+0*P[..., 0]], -1))
    m = {k: v*1e-3 if k == 'P' else v for k, v in Q.items()}; m = uph.punch(m, d*r0*1e-3, (0, 1), lambda P: np.abs(P[..., 2]).max(1) < .02, .0008); m['P'] = m['P']*1e3
    R = L.revolve([(8.75, -4.), (8.7, -.3), (8.45, .35), (7.9, .62), (7.2, .62), (6.95, .35), (6.8, .1), (5.4, -.7), (5.15, -.75), (4.95, -.35), (4.4, -.25), (4.1, -.5), (3.7, -1.5)], 72); G = L.revolve([(3.75, -1.5), (3.5, -.75), (2.7, -.2), (1.4, .12), (.001, .22)], 48); W = L.revolve([(4.98, -.38), (4.7, -.2), (4.4, -.24)], 60); fl = L.revolve([(9.6, -3.4), (.001, -3.4)], 40)
    return fro(m), fro(C_), fro(R), fro(G), fro(W), fro(fl), np.nanmax(np.abs(raw-h))
def glass(c):
    """зеркальный элемент: гладкая выпуклая пластина по контуру и форме BMW"""
    from scipy.interpolate import UnivariateSpline; d = c.raw(1299); P, N = loc(d['P']).reshape(-1, 3), ln(d['N']).reshape(-1, 3); f = np.cross(P[1::3]-P[::3], P[2::3]-P[::3]); n = unit(f[(f@np.array([-.2771, .0408, -.96])) > 0].sum(0)); a = unit(np.cross([0, 1., 0], n)); F = np.stack([a, np.cross(n, a), n]); O_ = P.mean(0); Q = (P-O_)@F.T; k = N@n > .985; q = Q[k]; A = lambda x, y: np.stack([np.ones_like(x), x, y, x*x, x*y, y*y], -1); w = np.linalg.lstsq(A(q[:, 0], q[:, 1]), q[:, 2], rcond=None)[0]; rs = np.abs(A(q[:, 0], q[:, 1])@w-q[:, 2]).max()
    B = np.concatenate([(loc(c.raw(m)['P']).reshape(-1, 3)-O_)@F.T for m in (1299, 1300)]); T = B.reshape(-1, 3, 3); ang = np.radians(np.arange(0, 360, 4.)); r = []
    for t in ang:   # самый дальний ход луча в плоскости стекла
        e, m = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]); s_ = T[..., :2]@m; x = T[..., :2]@e; v = [x[:, i]+(x[:, (i+1) % 3]-x[:, i])*(s_[:, i]/np.where(np.abs(s_[:, i]-s_[:, (i+1) % 3]) < 1e-9, 1e-9, s_[:, i]-s_[:, (i+1) % 3])) for i in range(3)]; ok = [s_[:, i]*s_[:, (i+1) % 3] <= 0 for i in range(3)]; r.append(max(u[g].max() if g.any() else 0 for u, g in zip(v, ok)))
    r = np.array(r); x = np.r_[ang-2*np.pi, ang, ang+2*np.pi]; sp = UnivariateSpline(x, np.tile(r, 3), k=4, s=len(x)*.22**2); t = np.linspace(0, 2*np.pi, 260, endpoint=False); ol = np.c_[np.cos(t), np.sin(t)]*(sp(t)-.2)[:, None]; g = lambda x, y: A(np.asarray(x, float), np.asarray(y, float))@w
    D = L.drape(L.plate(L.ccw(ol), 0., -2.4, .5, step=7., seg=3), g, 1e-2); back_ = L.drape(L.plate(L.ccw(ol*.985), -2.5, -9., .4, step=12., seg=2), g, 1e-2); mv = lambda D: dict(P=D['P']@F+O_, N=D['N']@F); print('стекло: отход от BMW %.2f мм, контур ±%.2f' % (rs, np.abs(sp(ang)-r).max())); return mv(D), mv(back_)
def raw(c, ids, k=4):
    import asm; D = asm.smooth(c, ids, k, True); return dict(P=loc(D['P']), N=ln(D['N']))
AXIS, TURN = np.array([930.5, 1130., -852.]), -12.   # ось складывания (по дуге стыка) и доворот правого корпуса к водителю: у машин с левым рулём так на фото mw3, mw4, China (6)
def turned(D, deg):
    a = np.radians(deg); c, n = np.cos(a), np.sin(a); M = np.array([[c, 0, -n], [0, 1, 0], [n, 0, c]]); return dict(P=(D['P']-AXIS)@M.T+AXIS, N=D['N']@M.T)
def two(O, name, mat, *D):
    Z = {q: np.concatenate([d[q] for d in D]) for q in ('P', 'N')}
    for sd, W in (('L', Z), ('R', turned(Z, TURN))):
        W = dict(P=back(W['P'])*1e-3, N=back(W['N'])); W['uv'] = W['P'][..., (1, 2)].copy(); W = L.mirror(W) if sd == 'R' else W; O.add(name % sd, mat, W); O.piv[name % sd] = tuple(back(AXIS)*1e-3*np.array([1, -1 if sd == 'R' else 1, 1]))
def main(c, O, ic):
    s = Shell(c).fast(); cap, lens, pipe, dark, floor = shells(s); B, col, ring, eye, bright, fl, e = camera(raw(c, [1220])); print('гнездо камеры: разброс высоты %.2f мм' % e); G, Gb = glass(c)
    two(O, 'Mirror_%s_Cap', 'paint', cap); two(O, 'Mirror_%s_Blinker_Lens', 'lens', lens); two(O, 'Mirror_%s_Blinker', 'blinker', pipe); two(O, 'Mirror_%s', 'lamp_panel', dark); two(O, 'Mirror_%s_Glass', 'mirror', G)
    two(O, 'Mirror_%s', 'gloss', B, col, raw(c, [1259, 1261, 1262])); two(O, 'Mirror_%s', 'lamp_seal', floor, Gb, fl); two(O, 'Mirror_%s_Camera', 'lamp_black', ring); two(O, 'Mirror_%s_Camera', 'gloss', eye); two(O, 'Mirror_%s_Camera', 'satin_silver', bright)
if __name__ == '__main__':
    import car, time; c = car.Car(); s = Shell(c).fast(); q = np.abs(s.res); i = np.argsort(-q)[:6]
    for k in i: print('%.2f мм у (%.1f %.1f %.1f) деталь %d норм (%.2f %.2f %.2f)' % (s.res[k], *s.A[k, :3], s.A[k, 6], *s.A[k, 3:6]))
    t = time.time(); D = shells(s); print('тел', [len(d['P']) for d in D], 'за %.1f с' % (time.time()-t)); np.savez(__import__('os').environ['X5DIR']+'/exm.npz', **{f'{k}{i}': v for i, d in enumerate(D) for k, v in d.items()})
