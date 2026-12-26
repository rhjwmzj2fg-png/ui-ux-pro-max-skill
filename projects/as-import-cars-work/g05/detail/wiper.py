"""Дворники. Задний построен заново по сечениям BMW и фото Mineral White (8), China (28), (32): колпак, рычаг со швом и гранью, втулка в стекле, щётка с рёбрами и наконечником.
Передние: детали BMW на своих местах, правильные материалы и форсунки омывателя в адаптерах. Местные оси заднего (мм): y вправо, v вверх по стеклу, w от стекла"""
import numpy as np, geo, lib as L, uph, glass
from scipy.interpolate import PchipInterpolator as PC
from shapely.geometry import MultiPoint, Polygon, box
DEPS = ('glass', 'uph'); TAKES = (1147, 1148, 1150, 1151, 1153, 1156, 1159, 896, 897, 898, 1048, 1049, 1051)
O_, R_ = glass.TAIL; box_ = lambda D: dict(D, uv=geo.boxuv(D)); world = lambda P: (O_+np.asarray(P)@R_)*1e-3
# ---- корпус заднего: контур по низу (y, v), высота низа и верха вдоль рычага
LOW = [(-17.6, -215.5), (-16.2, -222), (-12.6, -228.4), (-7.4, -233.8), (0, -239.6), (8, -243.6), (16, -245.7), (26, -246.1), (40, -245.1), (62, -243), (90, -240.4), (120, -237.8), (150, -235), (180, -231.8), (210, -228.2), (236, -224.9), (255, -222.5), (270, -220.8), (292, -218.6)]
UP = [(292, -201.6), (270, -200.9), (250, -200.6), (230, -201.2), (210, -202.2), (180, -203.7), (150, -205.2), (120, -207), (90, -209), (62, -211.2), (40, -213.2), (28, -213.9), (20, -212.6), (14, -208.8), (9, -204), (3, -200), (-4, -199), (-10.5, -201.5), (-15.4, -207.5)]
BASE = PC((-18, 24, 48, 62, 90, 150, 210, 250, 264, 275, 300), (12.3, 13.4, 14, 13.6, 12.7, 10, 6, 2.6, 1.2, .3, -1.6)); TOP = PC((-18, 0, 20, 40, 62, 90, 120, 150, 180, 210, 230, 250, 264, 275, 300), (48.1, 48.6, 48.9, 48.9, 48.5, 46.8, 43.7, 39.4, 33.8, 27.3, 22, 16.2, 11.8, 8.4, 3.4)); SEAM, END, TILT = 54.6, 268.6, .40          # шов; торец рычага (y у низа) и его наклон
def outline():
    a, b = (L.resample(L.spline(p, 700), 2.4) for p in (LOW, UP)); return L.ccw(L.dedup(np.vstack([a, np.linspace(a[-1], b[0], 9)[1:-1], b]), .05))
def shell(crease, off=0.):
    """корпус целиком (длиннее нужного, торец режется потом): ряды контура от внутренней кромки низа через грань до верха; crease = излом на плече рычага, off = сдвиг наружу"""
    p = outline(); n, _ = L.vn2(p); n = geo.unit(sum(np.roll(n, k, 0)*w for k, w in ((-1, 1), (0, 2), (1, 1)))); y = p[:, 0]; H = TOP(y)-BASE(y); s = np.interp(y, (150, 264, 292), (1., .62, .3)); rv, rh = 8.4*s, 8.8*s; hs = H-rv; ds = .115*hs; C = np.tan(np.radians(6.6+crease*24))*rv; z = np.zeros(len(p))
    row = lambda d, h: np.c_[p-n*(d-off)[:, None], BASE((p-n*d[:, None])[:, 0])+h]
    R = [row(z+2.4, z+9*s), row(z+2.4, z), row(z+.5, z), row(z, z+.5)]+[row(ds*t, .5+(hs-.5)*t) for t in (.25, .5, .75, 1.)]
    for t in np.linspace(0, 1, 9)[1:]: d = ds*(1-t)**2+(ds+C)*2*t*(1-t)+(ds+rh)*t*t; h = hs*(1-t)**2+H*2*t*(1-t)+H*t*t; q = row(d, h); T = TOP(q[:, 0]); q[:, 2] = np.minimum(q[:, 2]*(1-t*t)+T*t*t, T) if t < 1 else T; q[:, 2] += off*t; R.append(q)
    soft = [3, 4, 5, 6]+([] if crease else [7])+list(range(8, len(R)-1)); D = L.loft(np.array(R), soft); q = R[-1]; G = L.gridfill(q[:, :2], (), 4.); X = G['P']; u = np.linspace(-20, 295, 700); g = np.gradient(TOP(u), u); k = np.interp(X[..., 0], u, g); return L.cat(D, dict(G, P=np.stack([X[..., 0], X[..., 1], TOP(X[..., 0])+off], -1), N=geo.unit(np.stack([-k, 0*k, 1+0*k], -1))))
def trim(D, e, cap=False):
    """срезать конец рычага наклонной плоскостью y = e - TILT*w; cap = закрыть торец пластиной с фаской"""
    sh = lambda P, k: np.stack([P[..., 0]+k*TILT*P[..., 2], P[..., 1], P[..., 2]], -1); mm = lambda D, k: dict({a: D[a] for a in ('P', 'N', 'uv')}, P=D['P']*k); Q = uph.punch(mm(dict(D, P=sh(D['P'], 1)), 1e-3), L.dense(L.rect(300, 200, 0, (e+150, -210)), 1.5)*1e-3, (0, 1), step=.0012); Q = mm(Q, 1e3); Q['P'] = sh(Q['P'], -1)
    if not cap: return Q
    m = geo.unit(np.array([1., 0, TILT])); o = np.array([e, 0, 0.]); X = np.vstack([np.asarray(s).reshape(-1, 3) for s in L.cuts(D, o, m)]); c = np.array([X[:, 1].mean(), 0]); b = float(BASE(e)); S = L.ccw(np.array(MultiPoint(X[:, 1:]).convex_hull.exterior.coords)[:-1]); lift = lambda q, d: np.c_[e-TILT*q[:, 1]+m[0]*d, q[:, 0], q[:, 1]+m[2]*d]; i = np.array(Polygon(S).buffer(-.8).exterior.coords)[:-1]; i = L.resample(i, .8, True); j = np.argmin(np.linalg.norm(i-S[0], axis=1)); i = np.roll(L.ccw(i), -j, 0); S2 = L.resample(S, .8, True); n = 120; f = lambda q: (lambda l: np.stack([np.interp(np.linspace(0, l[-1], n, endpoint=False), l, np.r_[q[:, k], q[0, k]]) for k in (0, 1)], 1))(np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]); A, B = f(S2), f(i); w = L.facing(L.loft(np.array([lift(A, 0.), lift((A+B)/2, .34), lift(B, .5)]), [1]), lambda P: P-np.r_[e-3, c[0], b+3]); V, T = L.tri(B); X = lift(V, .5)[T]
    return L.cat(Q, w, L.facing(L.soup(X, np.broadcast_to(m, X.shape), V[T]), m))
def parts():
    """колпак и рычаг: один корпус, разрезанный швом; язык рычага входит в паз колпака"""
    tong = Polygon(L.rnd([(29.5, -235.4), (SEAM+30, -235.4), (SEAM+30, -223.6), (29.5, -223.6)], [5.6, .1, .1, 5.6], 8)); arm = tong.union(Polygon([(SEAM, -270), (300, -270), (300, -180), (SEAM-3.5, -180), (SEAM-3.5, -223), (SEAM, -236)])).buffer(1.6).buffer(-3.2).buffer(1.6); g = .38; ring = lambda q: L.dense(L.ccw(np.array(q.exterior.coords)[:-1]), 1.5)*1e-3
    mm = lambda D, k: dict({a: D[a] for a in ('P', 'N', 'uv')}, P=D['P']*k); cut = lambda D, q: mm(uph.punch(mm(D, 1e-3), ring(q), (0, 1), step=.0012), 1e3)
    return cut(shell(0.), arm.buffer(g)), cut(trim(shell(1.), END, True), box(-60, -290, SEAM+3, -170).difference(arm.buffer(-g)).buffer(0))
def rear(c, O):
    G = glass.Pane(c, 1082, glass.TAIL, (-700, 700, -290, 270)); gl = lambda y, v: float(G.g.ev(y, v)); put = lambda n, m, D: O.add(n, m, box_(dict(D, P=world(D['P']), N=D['N']@R_)))
    cap, arm = parts(); put('Wiper_Rear', 'wiper_rear', cap); put('Wiper_Rear', 'wiper_rear', arm); put('Wiper_Rear', 'lamp_seal', trim(shell(1., -1.5), 75.)); O.piv['Wiper_Rear'] = world((0, -217, gl(0, -217)))
    # втулка в стекле и вал
    m = np.array([0, -217., gl(0, -217)]); s = (gl(0, -205)-gl(0, -229))/24; w = geo.unit(np.array([0, -s, 1.])); F = (m, np.stack([[1., 0, 0], np.cross(w, [1., 0, 0]), w])); turn = lambda pr, seg=64: (lambda D: dict(D, P=F[0]+D['P']@F[1], N=D['N']@F[1]))(L.revolve(np.array(pr, float), seg, 30))
    put('Wiper_Rear_Seal', 'plastic_smooth', turn([(17.6, -.6), (17.6, 1.2), (17., 2.9), (15.4, 4.4), (13.4, 5.1), (11.6, 5.), (10.6, 4.2), (10.2, 2.6), (10.2, -.4)])); put('Wiper_Rear_Seal', 'lamp_seal', turn([(10.4, .3), (8., .3), (8., 30.)], 40))
    # щётка: сечение (поперёк, над стеклом) вдоль прямой, затем посадка на кривизну стекла
    a, b = np.array([66., -226.6]), np.array([412.5, -198.7]); t = geo.unit(np.r_[b-a, 0]); q = np.array([-t[1], t[0], 0]); n = 58; run = lambda A, B, n: np.c_[np.linspace(A, B, n)[:, None]*t[None, :2]+a, np.zeros(n)]; ln = np.linalg.norm(b-a); bl = lambda m_, pr, A=0., B=ln-9, n=n: O.add('Wiper_Rear_Blade', m_, G.on(L.sweep(run(A, B, n), np.array(pr, float), (0, 0, 1.))))
    rr = lambda w, z0, z1, r: L.rect(w, z1-z0, r, (0, (z0+z1)/2), 3)
    bl('rubber', [(-.35, .05), (.35, .05), (.55, 3.6), (-.55, 3.6)]); bl('rubber', rr(5.4, 3.3, 4.2, .35)); bl('rubber', rr(2.2, 4., 5.4, .1)); bl('rubber', rr(6., 5.2, 6.1, .4)); bl('rubber', rr(4., 6., 6.8, .1)); bl('plastic_smooth', L.rnd([(-3.4, 6.6), (3.4, 6.6), (3.4, 9.1), (1.9, 10.), (-1.9, 10.), (-3.4, 9.1)], [.3, .3, .8, 1.5, 1.5, .8], 4))
    e = L.rnd([(-4., 2.2), (4., 2.2), (4., 9.3), (2.2, 10.6), (-2.2, 10.6), (-4., 9.3)], [.7, .7, 1., 1.6, 1.6, 1.], 4); c0 = np.array([0, 6.3])
    for A, B in ((ln-17.5, ln), (0., 13.)):          # наконечники со скруглённым торцом
        s_ = np.r_[A, A+.35, A+1, np.linspace(A+1, B-1.6, 5)[1:], B-.9, B-.35, B]; k = np.r_[.86, .95, 1, 1, 1, 1, 1, .97, .9, .78]; R = [np.c_[(a+t[:2]*x)[None]+q[None, :2]*(((e-c0)*f)[:, :1]), ((e-c0)*f+c0)[:, 1]] for x, f in zip(s_, k)]; D = L.loft(np.array(R), list(range(1, len(R)-1))); D = L.facing(D, lambda P: P-np.r_[a+t[:2]*(A+B)/2, 6.3]); cp = [L.facing(dict(L.flat(np.c_[(e-c0)*f+c0]), ), (0, 0, 1.)) for f in (.86, .78)]
        O.add('Wiper_Rear_Blade', 'plastic_smooth', G.on(D))
        for d_, x, sg in ((cp[0], A, -1.), (cp[1], B, 1.)): P = d_['P']; P = np.r_[a+t[:2]*x, 0]+P[..., :1]*q+P[..., 1:2]*np.array([0, 0, 1.]); O.add('Wiper_Rear_Blade', 'plastic_smooth', G.on(L.facing(L.soup(P, np.broadcast_to(t*sg, P.shape), d_['uv']), t*sg)))
    # замок щётки под концом рычага
    pr = rr(9., 9.5, 17.5, 1.); bl('lamp_seal', pr, 168., 196., 6)
def front(c, O):
    for n in (1150, 1151, 1153): O.add('Wiper_Front', 'wiper', box_(c.smooth(n, k=3)))
    for n in (1156, 1159): O.add('Wiper_Front', 'wiper', box_(L.autosmooth({k: np.asarray(c.raw(n)[k]) for k in ('P', 'N')}, 24)))       # адаптеры гранёные, как на фото
    for n in (1147, 1148): O.add('Wiper_Front', 'rubber', box_({k: c.raw(n)[k] for k in ('P', 'N')}))
    for n, y, d in ((1156, -90.5, (.49, 0, -.87)), (1159, 496., (.62, -.17, -.77))):        # форсунки: рамка 9.5 x 6 мм с тёмным окном на верхней грани
        S = L.Skin(c.raw(n)); P = np.asarray(c.raw(n)['P']).reshape(-1, 3); d = geo.unit(np.array(d, float)); x = P[np.abs(P[:, 1]*1e3-y) < 30].mean(0); h = [(r[0], r[1]) for k in np.arange(-9, 9.1, .6) for r in [S.ray(np.array([x[0], y*1e-3, x[2]])-d*.05+np.cross(d, (0, 1., 0))*k*1e-3, d)] if r[0] is not None]
        if not h: print('форсунка: нет попадания', n); continue
        X = np.array([q[0] for q in h]); N = np.array([q[1] for q in h]); f = np.abs((N@-d)) > .93; o, w = X[f].mean(0), geo.unit(N[f].mean(0)*np.sign((N[f].mean(0)@-d))); u = geo.unit(np.array([0, 1., 0])-w*w[1]); F = L.F(o, u, np.cross(w, u)); m = 1e-3; r = L.rect(9.6, 6., 1.6, seg=5); q = L.rect(6.8, 3.4, 1., seg=5)
        O.add('Wiper_Front', 'wiper', L.put(L.plate(r*m, .9*m, -1.6*m, .35*m, holes=[q*m], hbev=.25*m, step=.003, seg=3, hz0=-1.2*m), F)); O.add('Wiper_Front', 'lamp_seal', L.put(L.flat(L.rect(7.4, 4., 1.)*m, .1*m), F))
def main(c, O, ic): rear(c, O); front(c, O)
