"""Задний бампер xLine: серебристая накладка с четырьмя выштамповками, рамки выхлопа, туннели, трубы, датчики, катафоты, заглушка буксирной петли.
Местные координаты: u = мм вдоль базовой кривой (влево -, вправо +), z = высота, h = наружу. Объёмы BMW сохранены, рисунок снят с двух снимков сзади."""
import numpy as np, lib as L, geo
from front import folded, ruled, rail, ring
from geo import unit
TAKES = (412, 819, 949, 950, 989, 990, 1154, 1155, 1157, 1158)
DEPS = ('front', 'uph', 'side', 'roof', 'asm')
# базовая кривая через каждые 40 мм: x, |y|
BASE = np.array([(3979.929, 0), (3979.674, 39.999), (3978.911, 79.991), (3977.647, 119.971), (3975.893, 159.932), (3973.662, 199.87), (3970.967, 239.779), (3967.82, 279.655), (3964.229, 319.493), (3960.176, 359.287), (3955.578, 399.021), (3950.293, 438.67), (3944.151, 478.195), (3936.964, 517.542),
                 (3928.537, 556.642), (3918.676, 595.405), (3907.188, 633.717), (3893.878, 671.432), (3878.46, 708.335), (3860.159, 743.886), (3837.533, 776.824), (3809.308, 805.062), (3776.006, 827.111), (3739.757, 843.977), (3702.254, 857.876), (3664.308, 870.527), (3626.26, 882.87), (3588.2, 895.2), (3550.1, 907.5)])
_c = {}
def _s():
    if not _c:
        from scipy.interpolate import CubicSpline; b = np.vstack([BASE[:0:-1]*[1, -1], BASE]); u = np.arange(-len(BASE)+1, len(BASE))*40.; _c['x'], _c['y'] = CubicSpline(u, b[:, 0]), CubicSpline(u, b[:, 1])
    return _c['x'], _c['y']
def frame(u): x, y = _s(); tx, ty = x(u, 1), y(u, 1); m = np.hypot(tx, ty); return np.stack([x(u), y(u)], -1), np.stack([ty/m, -tx/m], -1)
def world(P): P = np.asarray(P, float); q, n = frame(P[..., 0]); q = q+n*P[..., 2:3]; return np.stack([q[..., 0], q[..., 1], P[..., 1]], -1)*1e-3
def inv(P):
    """мировые метры -> (u, z, h) мм"""
    P = np.asarray(P, float)*1e3; q = P[..., :2].reshape(-1, 2); t = np.linspace(-1100, 1100, 1101); C = frame(t)[0]; s = np.concatenate([t[((k[:, None]-C[None])**2).sum(-1).argmin(1)] for k in np.array_split(q, len(q)//4000+1)])
    for _ in range(5): c, n = frame(s); s = np.clip(s+((q-c)*np.stack([-n[:, 1], n[:, 0]], -1)).sum(1)/(1+.0), -1110, 1110)
    c, n = frame(s); return np.stack([s, P[..., 2].ravel(), ((q-c)*n).sum(1)], -1).reshape(P.shape)
def bend(D, e=1e-2): return L.warp(D, world, e)
def two(O, name, mat, D): O.add(name+'_L', mat, D); O.add(name+'_R', mat, L.mirror(D))
def out(D): D = dict(D); D['P'] = D['P']*1e-3; D['uv'] = D['uv']*1e-3; return D

# --- серебристая накладка ---
EDGE = np.array([(0, 457.0), (-90.8, 457.1), (-195.7, 457.9), (-240., 458.5), (-256., 459.6), (-267., 463.9), (-286.3, 474.7), (-304.5, 485.8), (-314., 488.7), (-330., 489.1), (-378.3, 489.), (-419.8, 488.5), (-457.3, 487.7), (-490.2, 486.4), (-507.7, 484.7), (-521.3, 481.2), (-530., 476.8), (-537., 470.8), (-542.9, 463.),
                 (-550.5, 449.3), (-557.5, 436.4), (-564.9, 422.6), (-573.4, 408.1), (-590.6, 380.9), (-606.3, 357.8), (-614.6, 343.2)])          # верхняя кромка и бок у рамки выхлопа (левая половина)
BUMP = dict(c=(135., 398.), z=425.5, a0=55.5, m=.43, r=17., w=14., e=6.)                    # выштамповки: центры, верх подошвы, полуширина у верха, наклон боков, скругление, ширина ската, высота
def edge(n=2.):
    from scipy.interpolate import PchipInterpolator as PC
    from scipy.ndimage import gaussian_filter1d as gf
    p = EDGE[::-1]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = PC(d, p)(np.linspace(0, d[-1], int(d[-1]/n)+1)); q[1:-1] = np.where(q[1:-1, :1] > -300, q[1:-1], gf(q, 1.6, axis=0, mode='nearest')[1:-1]); return np.vstack([q, q[-2::-1]*[-1, 1]])
def bumps():
    from shapely.geometry import Polygon
    F, T = [], []
    for c in (-BUMP['c'][1], -BUMP['c'][0], *BUMP['c']):
        hw = lambda z: BUMP['a0']+BUMP['m']*(BUMP['z']-z); p = Polygon([(c-hw(300), 300), (c+hw(300), 300), (c+hw(BUMP['z']), BUMP['z']), (c-hw(BUMP['z']), BUMP['z'])]); F.append(p.buffer(-BUMP['r']).buffer(BUMP['r'], 24)); T.append(F[-1].buffer(-BUMP['w']).buffer(-6).buffer(6, 24))
    return F, T
def relief():
    """подъём выштамповок e(u, z): мягкая подошва, более чёткий гребень"""
    import shapely; F, T = bumps(); [shapely.prepare(x) for x in F+T]
    def f(u, z):
        o = np.zeros(np.shape(u)); q = shapely.points(np.ravel(u), np.ravel(z)); r = o.ravel()
        for a, b in zip(F, T):
            i = np.nonzero(shapely.contains(a, q))[0]
            if len(i): da = shapely.distance(a.exterior, q[i]); db = np.where(shapely.contains(b, q[i]), 0, shapely.distance(b, q[i])); t = da/np.maximum(da+db, 1e-6); r[i] = prof(t)
        return BUMP['e']*r.reshape(np.shape(u))
    return f
def prof(t, a=.42, b=.2):
    """скат со скруглением у подошвы (a) и у гребня (b), C1"""
    s = 1/(1-a/2-b/2); return np.where(t < a, s*t*t/(2*a), np.where(t < 1-b, s*(t-a/2), 1-s*(1-t)**2/(2*b)))
def base(c):
    """гладкая поверхность накладки BMW h(|u|, z)"""
    from scipy.interpolate import RectBivariateSpline as RB; import shapely; from shapely.geometry import Polygon; from roof import plate_fit
    D = c.smooth(819, k=4); v = inv(D['P']); K = L.Skin(dict(P=v, N=np.tile([0, 0, 1.], (len(v), 3, 1)))); u, z = np.arange(0, 641., 6.), np.arange(332., 500., 2.); E = edge(); A = Polygon(np.vstack([E, [(620, 300), (-620, 300)]])).buffer(-4.5); shapely.prepare(A); Z = np.zeros((len(u), len(z))); W = 0*Z
    for i, a in enumerate(u):
        for j, b in enumerate(z):
            if b > 342 and shapely.contains_xy(A, -a, b):
                r = K.ray((-a, b, 200.), (0, 0, -1.))[0]
                if r is not None: Z[i, j] = r[2]; W[i, j] = 1.
    w = np.clip((u[:, None]-430)/60, 0, 1); Z = plate_fit(Z, W, .35, 40.-36.*w*np.ones((1, len(z)))); f = RB(u, z, Z, kx=3, ky=3, s=0); return lambda a, b: f.ev(np.abs(a), b)
def skid(c, O):
    from side import sheet
    f, e = base(c), relief(); g = lambda u, z: f(u, z)+e(u, z); E = edge(); lo = 342.6; F, T = bumps(); r = 2.1
    from shapely.geometry import Polygon
    A = Polygon(np.vstack([E, [(640, lo-60), (-640, lo-60)]])); box = lambda q: q.intersection(Polygon([(-700, lo), (700, lo), (700, 520), (-700, 520)])); P = box(A.buffer(-r)); lines = []
    for a, b in zip(F, T): lines += [np.array(q.exterior.coords) for q in (a, b, b.buffer(2.8), a.buffer(-5.9)) if not q.is_empty]
    x = np.linspace(-600, 600, 121); lines += [np.c_[x, 0*x+z] for z in (440., 363., 355.)]
    D = sheet(np.array(P.exterior.coords)[:-1], g, lines=lines, area=22., ax=1.5, end=.4); S = [bend(D)]
    # скругление к стыку с полосой в цвет кузова и борт вглубь
    q = E[(E[:, 1] > lo)]; n = np.gradient(q, axis=0); n = unit(np.c_[-n[:, 1], n[:, 0]]); n *= np.sign((n*(q-[0, 400])).sum(1).sum())      # наружу от накладки
    H = lambda p: g(p[:, 0], p[:, 1]); rows, V = [], []
    for k in np.linspace(0, 1, 7): a = k*np.pi/2; p = q-n*(r*(1-np.sin(a))); i = q-n*r; hi = H(i); rows.append(np.c_[p, hi-r*(1-np.cos(a))+(H(np.minimum(p, i+3))*0)]); V.append(np.c_[n*np.cos(a), -np.full(len(q), np.sin(a))])
    rows.append(rows[-1]-[0, 0, 7.]); V.append(V[-1]); W = ruled(np.stack(rows), np.stack(V)); c0 = np.array([0, 400.]); S.append(bend(L.facing(W, lambda X: np.c_[X[:, :2]-c0, 0*X[:, 0]+40.])))
    # нижняя кромка: завиток внутрь
    p = np.array(P.exterior.coords); p = p[np.abs(p[:, 1]-lo) < .01]; x = np.linspace(p[:, 0].min(), p[:, 0].max(), 420); h = g(x, 0*x+lo); X = np.stack([np.c_[x, 0*x+lo, h], np.c_[x, 0*x+lo-.5, h-1.6], np.c_[x, 0*x+lo+.3, h-3.2], np.c_[x, 0*x+lo+4., h-5.]]); S.append(bend(L.facing(L.surf(X), (0, -1., -.2))))
    O.add('Skid_Rear', 'satin_silver', L.cat(*S))

# --- рамка выхлопа: станции по кругу (левая, взгляд сзади, по часовой от верхнего левого угла проёма) ---
# P1 = задняя кромка проёма, P2 = передняя кромка, R = ребро или середина грани, P3 = наружная кромка, P4 = борт вглубь; затем радиусы у P2, R, P3
ST = [((-811.8, 421.7, -21.5), (-806.4, 423., -11.4), (-808., 427.4, -10.7), (-809., 431.4, -14.2), (0, 1.3, -11), 1.6, 1., 4.),
      ((-752., 424.2, -26.), (-747., 425.7, -16.8), (-747., 430., -14.7), (-747., 434.4, -17.2), (0, 1.3, -11), 1.6, 1., 4.),
      ((-693.7, 426.7, -25.5), (-687., 428., -14.4), (-687., 432., -12.5), (-687., 436.4, -16.2), (0, 1.3, -11), 1.6, 1., 4.),
      ((-648., 428.2, -22.5), (-640., 428.9, -11.5), (-641., 433.2, -10.2), (-642., 437.8, -14.4), (0, 1.3, -11), 1.6, 1., 4.),
      ((-614.5, 429.2, -20.), (-606., 429.5, -9.6), (-606., 434., -8.2), (-606., 438.8, -12.6), (0, 1.3, -11), 1.6, 1., 4.),
      ((-609., 429., -20.), (-594., 429.5, -8.8), (-592., 434.2, -7.5), (-590., 439., -11.9), (0, 1.3, -11), 2., 1., 4.),
      ((-606.2, 427.4, -20.2), (-587., 427.4, -8.6), (-582., 431.3, -7.3), (-576.8, 436., -11.8), (-.6, .8, -11), 3., 1., 4.),
      ((-606.3, 421.5, -22.), (-584.4, 422.4, -9.6), (-578.5, 425.1, -8.5), (-571.8, 428.1, -13.2), (-1.2, 0, -11), 4., 1., 3.6),
      ((-608.6, 414., -24.5), (-589.2, 413.4, -13.4), (-582.8, 413.9, -11.), (-575.9, 414.5, -15.4), (-1.4, -.5, -12), 4., 1., 3.4),
      ((-626., 388.3, -35.9), (-607., 388., -24.8), (-600.8, 387.2, -22.3), (-594.2, 386., -27.), (-1.4, -.6, -12), 4., 1., 3.4),
      ((-642., 370.3, -44.6), (-617.8, 369.6, -33.), (-611.2, 369.8, -30.7), (-604.5, 370.2, -35.2), (-1.4, -.8, -13), 4., 1., 3.6),
      ((-650., 361.6, -48.9), (-628., 360.2, -38.3), (-620.8, 359.5, -37.1), (-612.8, 358., -42.4), (-1., -1.6, -15), 4., 1., 4.),
      ((-660., 358., -51.5), (-641., 354.8, -41.3), (-636., 352., -42.2), (-628., 347.3, -47.4), (-.5, -2.6, -24), 3.4, 1., 4.5),
      ((-677., 356.7, -52.3), (-670., 352.4, -43.1), (-668., 347.2, -46.8), (-666., 341.4, -52.3), (0, -3.8, -36), 3., 1., 4.5),
      ((-753., 355.4, -52.3), (-753.6, 351.4, -42.6), (-755., 346.4, -45.9), (-757., 340.6, -51.4), (0, -3.8, -36), 3., 1., 4.5),
      ((-804., 354.8, -47.2), (-802., 350.7, -38.), (-803., 346., -40.3), (-805., 340.4, -45.2), (0, -3.8, -36), 3., 1., 4.5),
      ((-820., 354.9, -43.8), (-818., 350.9, -35.), (-821.5, 346., -36.6), (-826., 339.9, -41.), (0, -3.5, -30), 3., 1.5, 4.5),
      ((-831., 356.6, -39.8), (-830., 353., -30.2), (-843., 345.8, -31.1), (-852., 339., -36.6), (0, -3., -22), 3., 3., 4.5),
      ((-838., 360.2, -35.5), (-837., 357., -25.6), (-863., 347.6, -26.8), (-890., 336.6, -41.6), (0, -1.6, -13), 3., 4., 5.),
      ((-843., 364.2, -31.), (-841.3, 361.7, -21.), (-873.5, 354.3, -20.9), (-926.5, 341.2, -37.2), (1.4, -1., -10), 3., 4., 5.),
      ((-846.4, 369., -27.2), (-843.3, 367.3, -17.), (-877., 362.4, -16.), (-937.5, 354., -25.6), (1.6, 0, -9), 2.6, 4., 4.5),
      ((-847.4, 375.5, -24.5), (-843.6, 374.2, -14.2), (-873.8, 372., -13.5), (-934.4, 368., -19.8), (1.6, 0, -9), 2.2, 4., 4.),
      ((-834.6, 399., -21.5), (-830.6, 398.4, -10.5), (-858., 397.4, -9.7), (-916.5, 396., -17.4), (1.6, 0, -9), 2., 4., 4.),
      ((-825.8, 413.2, -20.8), (-822.2, 412.6, -9.7), (-847.6, 415., -8.3), (-905.3, 414., -16.8), (1.6, 0, -9), 2., 4., 4.),
      ((-821.4, 418., -20.7), (-817.4, 418., -9.8), (-842.6, 422., -8.1), (-894.5, 427.4, -17.6), (.8, .8, -10), 2., 3.6, 4.),
      ((-817.6, 420.3, -20.9), (-813.4, 420.9, -10.1), (-838., 426., -8.6), (-868., 430.6, -12.5), (0, 1.3, -11), 2., 2.4, 4.),
      ((-814.8, 421.3, -21.2), (-809.9, 422.4, -10.8), (-824., 427., -9.9), (-836., 430.8, -10.7), (0, 1.3, -11), 1.8, 1.4, 4.)]
ANG = [122, 96, 76, 62, 50, 42, 34, 26, 19, 1, -16, -26, -36, -52, -90, -113, -122, -130, -140, -152, -165, -178, -205, -219, -226, -231, -235]               # угол на овале вокруг трубы для станции (0 = вправо, 90 = вверх)
CUT = lambda y: 3775.+(y+705.)*48/76                                                      # косой срез трубы и края кожуха
OVAL = lambda a, dy, dz, c=(-705., 388.): (c[0]+dy*np.cos(np.radians(a)), c[1]+dz*np.sin(np.radians(a)))
STRAIGHT = ((1, 5), (8, 10), (13, 14), (21, 23))                                               # прямые стороны рамки: номера станций
def stations():
    """станции + вспомогательные узлы у концов прямых сторон: кромки прямые, без волны; -> узлы (n+1, 5, 3) в (u,z,h), радиусы (n+1, 3), углы трубы, номера исходных станций"""
    g = np.array([[*q[0], *q[1], *q[2], *q[3], *(np.array(q[3])+q[4])] for q in ST], float).reshape(len(ST), 5, 3); r = np.array([q[5:8] for q in ST], float); an = np.array(ANG, float); K = list(range(len(ST))); G, Q, A, N = [], [], [], []; fit = {}
    for i, j in STRAIGHT:
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g[i:j+1, 3], axis=0), axis=1))]; t = d/d[-1]; c = (1-t)[:, None, None]*g[i]+t[:, None, None]*g[j]; w = (t*(1-t))[:, None, None]; k = (w*(g[i:j+1]-c)).sum(0)/max((w*w).sum(), 1e-9); f = lambda x, i=i, j=j, k=k: (1-x)*g[i]+x*g[j]+x*(1-x)*k
        for n, x in zip(range(i+1, j), t[1:-1]): fit[n] = f(x)
        e = min(.14, 7/d[-1]); fit[(i, 0)] = (f(e), e/(j-i) if j-i == 1 else e*d[-1]/d[1]); fit[(j, 1)] = (f(1-e), 1-(e if j-i == 1 else e*d[-1]/(d[-1]-d[-2])))
    for n in K:
        if (n, 1) in fit: p, x = fit[(n, 1)]; G.append(p); Q.append((1-x)*r[n-1]+x*r[n]); A.append((1-x)*an[n-1]+x*an[n]); N.append(n-1+x)
        G.append(fit.get(n, g[n])); Q.append(r[n]); A.append(an[n]); N.append(float(n))
        if (n, 0) in fit: p, x = fit[(n, 0)]; G.append(p); Q.append((1-x)*r[n]+x*r[n+1]); A.append((1-x)*an[n]+x*an[n+1]); N.append(n+x)
    return np.array(G+[G[0]]), np.array(Q+[Q[0]]), np.array(A+[A[0]-360]), np.array(N+[float(len(ST))])
def frame_(O):
    g, rad, ang, num = stations(); m = len(g)-1; P = [world(g[:, i])*1e3 for i in range(5)]
    kt = np.unique(np.concatenate([np.linspace(i, i+1, max(4, int(np.linalg.norm(P[3][i+1]-P[3][i])/2.4), int(np.linalg.norm(P[1][i+1]-P[1][i])/2.4)), endpoint=False) for i in range(m)])); R = [rail(p, kt) for p in P]; per = lambda v: np.interp(kt, np.arange(m+1), v)[:, None]; r2, rr, r3 = (per(rad[:, i]) for i in range(3)); num = per(num)[:, 0]
    bow = lambda a, b, n: [a+(b-a)*x for x in np.linspace(0, 1, n)]; X, V = folded([bow(R[0], R[1], 3), bow(R[1], R[2], 7), bow(R[2], R[3], 14), bow(R[3], R[4], 4)], [r2, rr, r3], 6); n = np.r_[frame(-735.)[1], 0]; two(O, 'Exhaust', 'satin_silver', out(L.facing(ruled(X, V, True), n)))
    # чёрная подложка щели вокруг рамки
    o = unit(R[3]-R[3].mean(0)); k = R[4]-R[3]; t = unit(np.roll(R[3], -1, 0)-np.roll(R[3], 1, 0)); q = unit(np.cross(t, n)); q *= np.sign((q*(R[3]-R[3].mean(0))).sum()); top = np.maximum(np.clip((R[3][:, 2:]-352)/10, 0, 1), np.clip((-per(g[:, 3, 0])-885)/20, 0, 1)); cb = np.exp(-((num-11.2)/1.6)**2)[:, None]; a = R[4]-q*2.5-n*.4; b = R[3]+q*(1+9*top+7*cb)-n*(12.5+2*top+20*cb); two(O, 'Exhaust_Gap', 'lamp_seal', out(L.facing(L.surf(np.stack([a, b]), cv=True), n))); X = np.stack([np.c_[x := np.linspace(-590, -536, 12), 0*x+y0, 0*x+h0] for y0, h0 in ((416., -30.), (446., -24.))]); two(O, 'Exhaust_Gap', 'lamp_seal', bend(L.facing(L.surf(X), (0, 0, 1.))))
    # туннель: от задней кромки проёма воронкой к овальному краю кожуха, дальше кожух вокруг трубы
    an = per(ang)[:, 0]; y, z = OVAL(an, 51., 45.); A, B = R[0], np.stack([CUT(y)-3., y, z], -1); d = np.linalg.norm(B-A, axis=1)[:, None]; TA = unit(R[0]-R[1])*d*.75; TB = np.array([-1., 0, 0])*d*.55; x = np.linspace(0, 1, 26)[:, None, None]; F = (2*x**3-3*x*x+1)*A+(x**3-2*x*x+x)*TA+(-2*x**3+3*x*x)*B+(x**3-x*x)*TB
    F = np.concatenate([(R[0]+(R[1]-R[0])*.12+q*.3)[None], F[1:]]); e2 = lambda dy, dz, dx, x0=None: (lambda q: np.stack([CUT(q[0])+dx if x0 is None else 0*q[0]+x0, *q], -1))(OVAL(an, dy, dz)); C = [F[-1], e2(50.4, 44.4, -3.9), e2(49.3, 43.3, -4.6), e2(48., 42., -5.1), e2(46.9, 40.9, -6.1), e2(46.3, 40.3, -8.), e2(45.6, 39.6, 0, 3725.), e2(45.2, 39.2, 0, 3690.)]
    inn = lambda P: np.stack([0*P[:, 0]+.25, -(P[:, 1]+735), -(P[:, 2]-391)], -1); two(O, 'Exhaust_Duct', 'plastic_ext', out(L.cat(L.facing(L.surf(F, cv=True), inn), L.facing(L.surf(np.stack(C), cv=True), inn)))); Z = np.stack([C[-1], 0*C[-1]+C[-1].mean(0)]); two(O, 'Exhaust_Duct', 'lamp_black', out(L.facing(L.surf(Z, cv=True), (1., 0, 0))))
    # труба: овал вдоль машины со скошенным срезом, внутри тёмная; за ней латунно-бурый экран
    a = np.linspace(0, 360, 120, endpoint=False); T = lambda s, dx, e=0.: np.stack([(CUT(OVAL(a, 38.6-s, 30.2-s)[0])+dx) if e is not None else 0*a+dx, *OVAL(a, 38.6-s, 30.2-s)], -1)
    two(O, 'Exhaust_Pipe', 'exhaust', out(L.facing(L.loft([T(0, 3640., None), T(0, -1.2), T(.25, -.3), T(.8, 0), T(1.4, -.3), T(1.7, -1.4), T(1.7, -9.)], [.01, 1., .5, .5, .5, 1., .01], True), lambda P: np.stack([0*P[:, 0]+20, P[:, 1]+705, P[:, 2]-388], -1))))
    I = L.facing(L.loft([T(1.7, -9.), T(1.8, -30.), T(2.2, 3650., None), T(2.4, 3600., None)], [.01, 6., 6., .01], True), lambda P: np.stack([0*P[:, 0], -(P[:, 1]+705), -(P[:, 2]-388)], -1)); two(O, 'Exhaust_Pipe', 'exhaust_in', out(I)); cap = np.stack([0*a+3602., *OVAL(a, 36.4, 28.)], -1); two(O, 'Exhaust_Pipe', 'lamp_black', out(L.facing(L.surf(np.stack([cap, cap*0+cap.mean(0)]), cv=True), (1., 0, 0))))
    G = lambda s, dx: np.stack([CUT(OVAL(a, 35.-s, 30.-s, (-715., 373.))[0])+dx, *OVAL(a, 35.-s, 30.-s, (-715., 373.))], -1); two(O, 'Exhaust_Pipe', 'exhaust_brown', out(L.facing(L.loft([G(0, -11.), G(.6, -9.8), G(1.2, -11.), G(1.6, -60.), G(6., -72.)], [.01, .5, .6, 6., .01], True), lambda P: np.stack([0*P[:, 0]+5, -(P[:, 1]+715), -(P[:, 2]-373)], -1))))

# --- датчики парковки, катафоты, заглушка петли ---
def strip(c, O):
    """полоса бампера в цвет кузова: деталь BMW, вокруг датчиков своя чаша"""
    import asm, uph; D = asm.smooth(c, (412,), 4, True); D = {k: D[k] for k in ('P', 'N')}; D['uv'] = geo.boxuv(D); K = L.Skin(D)
    for s in (-1, 1):
        o = world((s*280.5, 510.4, 0)); n = np.r_[frame(s*280.5)[1], 0]; r = [K.ray(o+n*.05+np.array([0, 0, 1])*b+np.array([-n[1], n[0], 0])*a, -n) for a, b in ((.0175, 0), (-.0175, 0), (0, .0175), (0, -.0175), (.0124, .0124), (-.0124, .0124), (.0124, -.0124), (-.0124, -.0124))]; q = np.array([x[0] for x in r]); C = q.mean(0); m = np.linalg.svd(q-C)[2][2]; m = m*np.sign(m@n); u = unit(np.cross((0, 0, 1.), m)); fr = (C, np.stack([u, np.cross(m, u), m]))
        t = np.linspace(0, 2*np.pi, 96, endpoint=False); ro = 17.2; e = []                            # край чаши лежит точно на полосе
        for x in t: d = u*np.cos(x)+fr[1][1]*np.sin(x); p, nn = K.ray(C+d*ro*1e-3+m*.05, -m); e.append(p)
        e = np.array(e); a = ((e-C)@u, (e-C)@fr[1][1]); keep = lambda P: np.abs((P.mean(1)-C)@m) < .03; Q = dict(D, P=np.stack([(D['P']-C)@u, (D['P']-C)@fr[1][1], (D['P']-C)@m], -1), N=np.stack([D['N']@u, D['N']@fr[1][1], D['N']@m], -1)); z = Q['P'][..., 2]; Q = uph.punch(Q, np.c_[a[0], a[1]], (0, 1), lambda P: np.abs(P[..., 2].mean(1)) < .03, step=.0012); back = lambda P: C+P[..., :1]*u+P[..., 1:2]*fr[1][1]+P[..., 2:]*m; D = dict(P=back(Q['P']), N=Q['N'][..., :1]*u+Q['N'][..., 1:2]*fr[1][1]+Q['N'][..., 2:]*m, uv=Q['uv'])
        w = (e-C)@m*1e3; row = lambda rr, h, k: np.stack([np.cos(t)*rr, np.sin(t)*rr, w*k+h], -1); X = np.stack([row(ro, 0, 1.), row(ro-.5, -.12, 1), row(ro-1.1, -.5, .95), row(ro-2.6, -1.2, .8), row(ro-5., -1.9, .5), row(10.6, -2.3, .2), row(10.2, -2.6, .1), row(10.1, -4.5, 0)])
        d = L.facing(L.surf(X, cv=True), (0, 0, 1.)); d = dict(d, P=C+(d['P'][..., :1]*u+d['P'][..., 1:2]*fr[1][1]+d['P'][..., 2:]*m)*1e-3, N=d['N'][..., :1]*u+d['N'][..., 1:2]*fr[1][1]+d['N'][..., 2:]*m, uv=d['uv']*1e-3); nm = 'Sensor_RC_'+('L' if s < 0 else 'R'); O.add(nm, 'paint', d)
        O.add(nm, 'black', L.put(out(L.revolve([(10.15, -3.2), (10.05, -2.05), (9.85, -1.95), (9.4, -1.95), (9.2, -2.1), (9.1, -3.)], 72)), fr)); O.add(nm, 'paint', L.put(out(L.revolve([(9.05, -3.), (8.95, -1.95), (8.6, -1.72), (6., -1.64), (.001, -1.6)], 72)), fr))
    O.add('Strip_Rear', 'paint', D); f = field(c, 412)
    for u0 in (402., 477.):                                                                   # заглушка буксирной петли: два шва поперёк полосы, только справа
        z = np.r_[np.linspace(486, 527, 28), np.linspace(528, 545., 36)]; h = f(0*z+u0, z); k = np.isfinite(h) & (h > -36); z, h = z[k], h[k]; X = np.stack([np.c_[0*z+u0+a, z, h+b] for a, b in ((-.75, -.05), (-.55, .09), (.55, .09), (.75, -.05))]); O.add('Tow_Cover_R', 'black', bend(L.facing(L.surf(X), (0, 0, 1.))))
def field(c, n):
    D = c.smooth(n, k=4); v = inv(D['P']); K = L.Skin(dict(P=v, N=np.tile([0, 0, 1.], (len(v), 3, 1)))); hit = lambda a, b: K.ray((a, b, 120.), (0, 0, -1.))[0]; return lambda u, z: np.array([np.nan if (q := hit(a, b)) is None else q[2] for a, b in zip(np.ravel(u), np.ravel(z))])
def seat(K, o, n, r, m=96):
    """посадка круглой детали на кривую поверхность: рамка (центр, оси) и высота поверхности по кругу радиуса r, мм"""
    e = np.array([-n[1], n[0], 0]); t = np.linspace(0, 2*np.pi, m, endpoint=False); q = np.array([K.ray(o+n*.06+(e*np.cos(x)+np.array([0, 0, 1.])*np.sin(x))*r*1e-3, -n)[0] for x in t]); C = q.mean(0); f = np.linalg.svd(q-C)[2][2]; f *= np.sign(f@n); u = unit(np.cross((0, 0, 1.), f)); v = np.cross(f, u); w = []
    for x in t: w.append((K.ray(C+(u*np.cos(x)+v*np.sin(x))*r*1e-3+f*.06, -f)[0]-C)@f*1e3)
    return (C, np.stack([u, v, f])), t, np.array(w)
def turn(S, rows, fade=1.):
    """тело вращения по посадке: rows = (радиус, высота, доля рельефа поверхности)"""
    fr, t, w = S; X = np.stack([np.stack([np.cos(t)*r, np.sin(t)*r, w*k+h], -1) for r, h, k in rows]); return L.put(out(L.facing(L.surf(X, cv=True), (0, 0, 1.))), fr)
SIDE = (((-835.6, 537.9), 21., 'Sensor_RS'), ((-1090.2, 484.7), 10.6, 'Sensor_RB'))
def sensors(c, O):
    """датчики в накладке: крупный с вогнутой обоймой, малый сбоку; сидят в углублениях BMW"""
    D = c.smooth(812, k=3); K = L.Skin(D)
    for (u0, z0), r, nm in SIDE:
        n = np.r_[frame(u0)[1], 0]; S = seat(K, world((u0, z0, 0)), n, r); P = lambda pr, k=96: L.put(out(L.revolve(pr, k)), S[0])
        if r > 12:
            two(O, nm, 'plastic_ext', turn(S, [(21., .02, 1.), (20.7, .1, 1.), (20.35, .02, .98), (20.12, -.28, .95), (20.05, -1.6, .9)])); two(O, nm, 'black', turn(S, [(20.2, -1.35, .9), (19.3, -1.45, .88)]))
            two(O, nm, 'sensor_ring', turn(S, [(19.6, -1.8, .9), (19.55, -.95, .9), (19.35, -.62, .9), (18.9, -.56, .88), (18.2, -.78, .8), (16.6, -1.55, .62), (14.4, -2.5, .4), (12.4, -3.12, .2), (11.3, -3.32, .1), (11.02, -3.5, 0), (10.95, -5., 0)]))
            two(O, nm, 'black', P([(11.1, -4.4), (8., -4.4)])); two(O, nm, 'sensor_ring', P([(10.35, -4.6), (10.3, -3.1), (10.1, -2.82), (9.2, -2.75), (8.95, -2.95), (8.9, -4.6)])); two(O, nm, 'sensor_cap', P([(8.45, -4.6), (8.35, -3.05), (8., -2.85), (4., -2.76), (.001, -2.74)]))
        else:
            two(O, nm, 'plastic_ext', turn(S, [(10.6, .02, 1.), (10.35, .08, 1.), (10., 0., .98), (9.75, -.3, .95), (9.68, -2.4, .9)], 1.)); two(O, nm, 'black', P([(9.75, -2.2), (8., -2.2)], 72)); two(O, nm, 'sensor_ring', P([(9.35, -2.4), (9.3, -1.45), (9.1, -1.3), (8.75, -1.3), (8.6, -1.5), (8.55, -2.4)], 72)); two(O, nm, 'sensor_cap', P([(8.4, -2.4), (8.3, -1.75), (8., -1.6), (4., -1.55), (.001, -1.54)], 72))
TOP = np.array([(-1010.9, 591.2), (-997.8, 599.4), (-983.4, 608.1), (-970.5, 615.2), (-964.5, 618.1), (-955.2, 621.7), (-945.9, 624.3), (-936.2, 626.1), (-921.2, 627.6), (-907.6, 628.4), (-889.5, 629.1), (-854.9, 629.8), (-811.1, 630.2), (-778., 630.3), (-744., 630.25), (-717.8, 630.15), (-677.2, 629.7)])
def reflex(c, O):
    """катафоты: контур BMW, стекло 4 мм с мягкой кромкой, под ним красный уголковый рисунок, тёмная щель между полями, чёрный шов вокруг"""
    from scipy.interpolate import PchipInterpolator as PC, RectBivariateSpline as RB
    from shapely.geometry import Polygon
    x = np.linspace(-1010.9, -677.2, 160); z = PC(*TOP.T)(x); n = unit(np.c_[-np.gradient(z), np.gradient(x)]); t = np.c_[x, z]-n*1.6; A = Polygon(np.vstack([t[::-1], [(-1011.5, 589.8), (-990, 589.1), (-949, 588.8), (-885, 588.7), (-651.2, 588.7)]])).buffer(-.8).buffer(.8, 8); poly = ring(np.array(A.exterior.coords)[:-1], 2.); poly = poly if L.area2(poly) > 0 else poly[::-1]
    f = field(c, 989); u, v = np.meshgrid(np.arange(-1004, -650, 7.), np.arange(590., 630., 3.2), indexing='ij'); import shapely; k = shapely.contains_xy(A.buffer(-1.6), u, v); h = f(u[k], v[k]); g = np.isfinite(h); T = L.tps(np.c_[u[k][g], v[k][g], h[g]], 3.); U, Z = np.linspace(-1020, -640, 96), np.linspace(580, 638, 16); H = RB(U, Z, T(*np.meshgrid(U, Z, indexing='ij')), s=0)
    lay = lambda D, d=0.: L.warp(dict(D, uv=D['uv']*1e-3), lambda P: world(np.stack([P[..., 0], P[..., 1], H.ev(P[..., 0], P[..., 1])+P[..., 2]+d], -1)), 1e-2)
    two(O, 'Reflex_Rear', 'lens', lay(L.plate(poly, 0., -3.4, .8, step=5.))); two(O, 'Reflex_Rear', 'tail_reflex', lay(L.gridfill(L.inset(poly, .7), [], 4., -1.7)))
    u = np.linspace(-952, -812, 60); z = 614.4+(u+882)*.010; X = np.stack([np.c_[u, z+a, H.ev(u, z)-1.2] for a in (-1.4, 1.4)]); two(O, 'Reflex_Rear', 'tail_dark', bend(L.facing(L.surf(X), (0, 0, 1.))))
    q = np.c_[poly, H.ev(*poly.T)]; e = -unit(L.inset(poly, .5)-poly); R = lambda d, h: np.c_[poly+e*d, q[:, 2]+h]; two(O, 'Reflex_Rear', 'lamp_seal', bend(L.facing(L.surf(np.stack([R(-.2, -1.2), R(.1, -3.), R(4.5, -6.)]), cv=True), (0, 0, 1.))))
def rest(c, O):
    """трубы BMW до своей насадки"""
    for n, s in ((949, 'L'), (950, 'R')):
        D = c.smooth(n, k=3); D = {k: D[k] for k in ('P', 'N')}; D['uv'] = geo.boxuv(D); D = L.cut(D, 0, [3.655]); k = D['P'][..., 0].mean(1) < 3.655; O.add('Exhaust_Pipe_'+s, 'exhaust', {a: b[k] for a, b in D.items()})
def apron(c, O):
    """чёрный пластик под рамкой и краем накладки до днища BMW"""
    from scipy.interpolate import UnivariateSpline as US
    f = field(c, 1078); U, Z, H = [], [], []
    for u in np.arange(-935, -385, 10.):
        z = np.arange(334., 300., -1.); h = f(0*z+u, z); k = np.nonzero(np.isfinite(h) & (h > -145) & (h < -70))[0]
        if len(k): U.append(u); Z.append(z[k[0]]); H.append(h[k[0]])
    U, Z, H = map(np.array, (U, Z, H)); sz, sh = US(U, Z, s=len(U)*2.), US(U, H, s=len(U)*9.); g = base(c); u = np.linspace(-934., -388., 180); z1, h1 = sz(u)-2.5, sh(u)-1.5; w = np.clip((u+612)/24, 0, 1); w = w*w*(3-2*w); hs = g(np.maximum(u, -606.), 0*u+343.)-3.
    A = np.c_[u, 341.5+w*3.+9*np.exp(-((u+624)/17)**2), (1-w)*-66+w*hs]; B = np.c_[u, 335.5+w*2., (1-w)*-82+w*(hs-12)]; C = np.c_[u, z1, h1]; t = np.linspace(0, 1, 9)[:, None, None]; X = (1-t)**2*A+2*t*(1-t)*B+t*t*C; O.add('Exhaust_Apron_L', 'plastic_ext', D := bend(L.facing(L.surf(X), (0, -.5, 1.)))); O.add('Exhaust_Apron_R', 'plastic_ext', L.mirror(D))
def main(c, O, ic): skid(c, O); frame_(O); apron(c, O); strip(c, O); sensors(c, O); reflex(c, O); rest(c, O)
