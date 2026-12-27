# Потолочная консоль: рамка, две лампы с рёбрами, панель микрофонов, клавиша люка, передние клавиши. У BMW в файле её нет, только ниша в обшивке.
# Размеры сняты с фото (3), (4), (5), (8), (9) по симметричным точкам и привязаны к нише; мм. u влево (к водителю), v вперёд, w вниз.
import numpy as np, lib as L, shapely
from scipy.interpolate import PchipInterpolator
from shapely.geometry import Point, Polygon, LineString
m = .001; R = L.rnd; A = lambda *p: np.array(p, float); _a = np.radians(11.5)
OC = (A(1.27, 0, 1.55), np.array([[0, -1, 0], [-np.cos(_a), 0, -np.sin(_a)], [np.sin(_a), 0, -np.cos(_a)]]))
put = lambda D: L.put(dict(P=D['P']*m, N=D['N'], uv=D['uv']*m), OC)
soft = lambda x, k=5.: k*np.logaddexp(0, np.asarray(x, float)/k); ss = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def sym(P): P = np.asarray(P, float); return L.ccw(L.dedup(np.vstack([P, (P*[-1, 1])[::-1]]), 1e-6))
def buf(p, d, js=1): g = Polygon(p).buffer(d, join_style=js, quad_segs=10); return L.ccw(np.array(g.exterior.coords)[:-1])
def arc(P, n): return L.spline(np.asarray(P, float), n)
# внешний край (левая половина от середины спереди до середины сзади)
OUT = A((0, 122.5), (25, 122), (50, 120.5), (72, 118.3), (86, 116.2), (94, 112.8), (99.5, 107), (102.6, 98), (104.2, 84), (105, 64), (105.6, 30), (105.6, 0), (105, -25), (103.6, -50), (101.6, -70), (99.5, -84), (97, -97), (93.3, -109), (87, -119), (78.5, -127.5), (67, -135), (50, -140.8), (25, -144.2), (0, -145))
JO = -96.5     # стык задней дуги и боковин
def H(u, v): u, v = np.asarray(u, float), np.asarray(v, float); return 5.6-.0005*u*u-.0006*np.maximum(v-45, 0)**2-.21*soft(-v-74)
def edge(v0, v1, n=150):
    """кусок внешнего края слева между двумя v"""
    c = arc(OUT, 1200); k = (c[:, 1] <= v0) & (c[:, 1] >= v1); return L.resample(c[k], (v0-v1)/n if n else 2.)
def lip(P, drop=0., r=6., deep=15.):
    """скруглённый внешний край вдоль линии P: от поверхности H-drop плавно вниз под обшивку"""
    n = L.unit(np.gradient(P, axis=0)); n = np.c_[-n[:, 1], n[:, 0]]; n *= np.sign((n*(P-[0, -10])).sum(1))[:, None]; x = np.r_[0, np.linspace(0, 1, 12)**.8, 1]; d = 1-np.clip(1-x**2.5, 0, 1)**(1/2.5); X = []
    for i, (a, b) in enumerate(zip(x, d)): q = P-n*(r*(1-a)); z = H(q[:, 0], q[:, 1])-drop-r*b; z = z if i < len(x)-1 else z-deep+r; X.append(np.c_[q, z])
    X[0] = X[1]-np.c_[n, 0*n[:, :1]]*1.; X[0][:, 2] = H(X[0][:, 0], X[0][:, 1])-drop; X = np.array(X); e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    D = L.surf(X, uv=np.stack(np.meshgrid(np.arange(len(X))*1., e, indexing='ij'), -1)); k = D['uv'][..., 0].max(1) > 1.5; D = {q: v[k] for q, v in D.items() if v is not None}; return L.facing(D, lambda q: q-[0, -10, -30])
def plate(p, h=0., z0=-6., bev=.6, holes=(), step=2.4, seg=4, hb=None, g=H): return L.drape(L.plate(L.dense(L.ccw(p), step), h, z0, bev, holes, hb, step, seg), g, 1e-2)
def near(line, r=.6):
    from scipy.spatial import cKDTree
    T = cKDTree(L.resample(line, .3)); return lambda p: T.query(p)[0] < r
INN = A((83.4, -97.2), (79, -110), (73.5, -120.5), (66, -129), (54, -135.3), (28, -138.9), (0, -140.1))              # внутренний край задней дуги
POD = A((84.8, -95.8), (87.2, -84), (87, -68), (79, -60), (66, -49), (53, -38), (37, -22.5), (29, -14.3), (21.5, -6.5), (19, 1), (18.6, 8), (18.6, 42), (20, 53.5), (43, 92.6)); PODR = [0, 6, 9, 0, 0, 0, 0, 10, 10, 8, 0, 14, 8, 0]
def facet(O, P, w, d=3.5, dz=0.):
    """наклонная грань от верхней кромки P внутрь на w мм; одинаково слева и справа"""
    P = L.resample(P, 1.6); n = L.unit(np.gradient(P, axis=0)); n = np.c_[n[:, 1], -n[:, 0]]; n *= np.sign((n*(A(0, -60)-P)).sum(1).mean()); t = np.linspace(0, 1, len(P)); w = np.interp(t, *w); X = []
    for a, b in ((0, .3), (.12, .55), (.35, 1.15), (.65, 2.2), (.9, 3.2), (1.02, d), (1.25, d+.35)): q = P+n*(w*a)[:, None]; X.append(np.c_[q, H(q[:, 0], q[:, 1])+dz-b])
    D = L.facing(L.surf(np.array(X)), (0, 0, 1)); [O.add('OHC_Frame', 'piano', put(D if g > 0 else L.mirror(D, 0))) for g in (1, -1)]
def frame(O):
    """глянцевая рамка: задняя дуга, боковины вокруг ламп, передний ободок"""
    r = 6.; ins = lambda P: (lambda n: P-n*(np.sign((n*(P-[0, -10])).sum(1))*r)[:, None])((lambda t: np.c_[-t[:, 1], t[:, 0]])(L.unit(np.gradient(P, axis=0))))
    back = edge(JO-.4, -146); back = np.vstack([back, (back*[-1, 1])[::-1][1:]]); O.add('OHC_Frame', 'piano', put(lip(back, 1.)))
    b = ins(back); ii = arc(INN, 60); ii = np.vstack([ii, (ii*[-1, 1])[::-1][1:]]); p = np.vstack([b, ii[::-1]]); nb = near(b); O.add('OHC_Frame', 'piano', put(plate(p, -1., -9, lambda q: np.where(nb(q), .001, .35)))); facet(O, arc(INN, 60), ([0, .25, .55, .8, 1], [5.6, 5, 3.4, 1.2, .8]), 3., -1.)
    s = edge(92.6, JO+.4); f = edge(130, 93.6); f = np.vstack([(f*[-1, 1])[::-1][:-1], f])
    for g in (1, -1): O.add('OHC_Frame', 'piano', put(lip(s*[g, 1])))
    O.add('OHC_Frame', 'piano', put(lip(f)))
    q = POD.copy(); pc = R(np.vstack([[60, -140], q, [80, 140]]), [0]+PODR+[0], 9)[1:-1]; pod = np.vstack([ins(s), pc]); facet(O, pc, ([0, .1, .5, .62, .72, .8, 1], [5.6, 6.4, 6.4, 7.4, 7.4, 3, 1.8])); ns = near(ins(s)); lens = [buf(LENS, .35)]
    for g in (1, -1):
        O.add('OHC_Frame', 'piano', put(plate(L.ccw(pod*[g, 1]), 0, -7, lambda q: np.where(ns(q*[g, 1]), .001, .35), [L.ccw(l*[g, 1]) for l in lens], hb=.35)))
    fr = ins(f); w = L.ccw(np.vstack([[-89.8, 60], [89.8, 60], KEYF[::-1], KEYF[1:]*[-1, 1]])); w = Polygon(w).buffer(-5).buffer(5, quad_segs=12); nf = near(fr)
    p = Polygon(fr).buffer(0).difference(w); O.add('OHC_Frame', 'piano', put(plate(L.dedup(np.array(p.exterior.coords)[:-1], 1e-6), 0, -7, lambda q: np.where(nf(q), .001, .7))))
    # дно: ложбина вокруг панели микрофонов и площадка между лампами с ровным передним краем, под канавкой чёрная полка
    fl = Polygon(buf(sym(OUT), -8.5)).intersection(shapely.box(-120, -160, 120, 92.6)); O.add('OHC_Frame', 'piano', put(plate(np.array(fl.exterior.coords)[:-1], 0, -4, .45, step=3., g=lambda u, v: H(u, v)-3.4-1.2*ss((-v-80)/20))))
    O.add('OHC_Frame', 'black', put(L.drape(L.gridfill(L.dense(A((-97, 84), (97, 84), (97, 106), (-97, 106)), 4), (), 4.), lambda u, v: H(u, v)-7.2, 1e-2)))
KEYF = arc(A((0, 114.4), (30, 113.8), (54, 112.8), (76, 110.8), (89.6, 108.4)), 40)       # передний край клавиш
def keys(O):
    c = np.vstack([(KEYF*[-1, 1])[::-1][:-1], KEYF]); lin = lambda t: np.array([42.0+12.2*t, 95.4+17*t]); f = lambda a, b: KEYF[(KEYF[:, 0] > a+.4) & (KEYF[:, 0] < b-.4)]-[0, .8]
    mid = f(-1, 53.6); mid = np.vstack([[41.6, 95.5], [53.6, 112.0], mid[::-1]]); mid = L.ccw(np.vstack([mid, (mid*[-1, 1])[::-1][1:]])); O.add('OHC_Key_C', 'piano', put(plate(L.dedup(mid, 1e-6), .15, -5, .6, step=2)))
    sd = f(54.6, 86.5); sd = np.vstack([[42.6, 95.5], [88.8, 95.5], [88.6, 104]]+[sd[::-1]]+[[54.7, 111.9]]); sd = R(sd, [.4, 1.2, 5]+[0]*(len(sd)-4)+[.5], 6)
    for g, n in ((1, 'L'), (-1, 'R')): O.add('OHC_Key_'+n, 'piano', put(plate(L.ccw(sd*[g, 1]), .15, -5, .6, step=2)))
    ink(O, 'OHC_Icons', RAY, (69.5, 104.6), .2); ink(O, 'OHC_Icons', RAY, (-69.5, 104.6), .2); ink(O, 'OHC_Icons', CAB, (0, 104.6), .2)
# ---- лампы
LENS = A((82.5, -50.2), (85.9, -47.9), (87.2, -44), (88.8, -26), (90.6, 1), (92.3, 38), (92.6, 66), (92.2, 85.6), (89.3, 90.2), (71.2, 90.0), (52.2, 88.6), (47.7, 84.6), (29, 57.7), (27.5, 52), (27.4, 32), (27.4, 8), (28.9, -.5), (33.1, -7.2), (51.7, -25), (68.7, -40)); LENS = L.resample(R(LENS, 3., 6), 1.2, True)
OE = PchipInterpolator([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9.6], [-47.2, -36.5, -25, -13.6, -1.8, 9.6, 19.2, 28.6, 37, 45, 49.5]); CE = PchipInterpolator([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9.6], [31.3, 37.4, 43.6, 49.4, 54.8, 59.8, 64.3, 68.4, 72.0, 75.2, 77]); FE = PchipInterpolator([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9.6], [32.2, 41.6, 47.4, 52.6, 57.4, 61.8, 65.9, 69.6, 72.9, 75.9, 77.6])
UO = PchipInterpolator([-52, -44, -26, 1, 38, 66, 88], [81, 84.2, 85.9, 87.8, 89.4, 89.8, 89.5])       # граница рёбер у внешнего края
FV = PchipInterpolator([27, 32.2, 41.6, 47.4, 52.6, 57.4, 70, 80, 92], [50, 57.2, 71.2, 79.2, 83.6, 84.8, 85.6, 86, 86.2])     # граница рёбер спереди
def rib(k, n=46):
    """линия ребра k: от внешнего края вдоль задней грани, большой поворот, дальше вперёд; k=0 граница, 9.6 последнее у лампочки"""
    o = A(UO(OE(k)), OE(k)); f = A(FE(k), FV(FE(k))); c = A(CE(k), o[1]+(o[0]-CE(k))*np.interp(k, [0, 1.5], [.875, .79])); q = R(np.array([o, c, f]), [0, np.interp(k, [0, 1, 4, 9.6], [7, 26, 24, 7]), 0], 16)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, t[-1], n), t, q[:, j]) for j in (0, 1)], 1)
def lamp(O, g):
    """рассеиватель: бортик со скосом, рёбра (светлые валики и узкие тёмные канавки), гладкая зона с лампочкой"""
    top = 2.7; G = lambda u, v: H(u, v); lay = lambda D: put(L.drape(D, G, 1e-2)) if g > 0 else put(L.mirror(L.drape(D, G, 1e-2), 0)); o = 'OHC_Lamp_'+'LR'[g < 0]; w = L.dense(L.ccw(LENS), 1.5); i = buf(LENS, -2.8)
    a = L.resample(w, 1.2, True); n = L.vn2(a)[0]; rows = [(0, -3), (0, .55), (.25, .95), (1.8, 2.35), (2.5, 2.66), (2.9, top)]; X = np.stack([np.c_[a-n*d, np.full(len(a), z)] for d, z in rows], 1); D = L.loft(np.swapaxes(X, 0, 1), soft=(2, 4)); O.add(o, 'lamp_rim', lay(L.facing(D, lambda q: q-[60, 20, -40])))
    prof = ((0, -.9), (.07, -.62), (.16, -.2), (.3, 0), (.6, 0), (.78, -.16), (.92, -.55), (1, -.9)); N = 10; T_ = np.array([t for t, z in prof]); raw = lambda D: dict(lay(D), uv=D['uv'] if g > 0 else D['uv'][:, ::-1]); br = lambda q: np.clip(1.04-np.linalg.norm(q-[83.6, 64], axis=-1)/118, .02, .98)
    for j in range(N):
        s = 1. if j < N-1 else .6; Y = np.array([np.c_[rib(j+t*s), np.full(46, top+z*(1 if j < N-1 or t < .5 else .3))] for t, z in prof]); O.add(o, 'lamp', raw(L.facing(L.surf(Y, uv=np.stack([np.broadcast_to(T_[:, None], Y.shape[:2]), br(Y[..., :2])], -1)), (0, 0, 1))))
    # гладкая зона у лампочки и поля до бортика
    zone = Polygon(a).buffer(-2.85); ks = np.linspace(0, 9.6, 49); ribs = Polygon(np.vstack([rib(0), [rib(k)[-1] for k in ks[1:-1]], rib(9.6)[::-1], [rib(k)[0] for k in ks[1:-1]][::-1]])).buffer(0).buffer(.02); rest = zone.difference(ribs)
    for q in (rest.geoms if hasattr(rest, 'geoms') else [rest]):
        if q.area > .5: D = L.gridfill(np.array(q.exterior.coords)[:-1], (), 2.5, top-.05); D['uv'] = np.stack([np.full(D['P'].shape[:2], .4), br(D['P'][..., :2])], -1); c = D['P'].mean((0, 1)); O.add(o, 'lamp_gold' if q.buffer(.5).contains(Point(82.6, 68.5)) else 'lamp', raw(D))
    # лампочка в золотистом отражателе и яркая точка в самом углу (по фото Coffee 4)
    bowl = L.revolve([(1.9, -3.1), (3.4, -2.7), (5.2, -1.5), (6.4, -.35), (6.9, .1), (7.5, .12), (7.9, -.1)], 40, 50, out=None); mv = lambda D, u, v, h: dict(D, P=D['P']+[u, v, h]); O.add(o, 'lamp_gold', lay(L.facing(mv(bowl, 82.6, 68.5, top+.05), (0, 0, 1)))); O.add(o, 'lamp_hot', lay(mv(L.revolve([(0, 2.1), (1.1, 1.8), (1.9, .9), (2.2, -.2), (2.0, -1.2)], 28, 60), 82.6, 68.5, top-1.6))); O.add(o, 'lamp_hot', lay(L.slab(L.circle(1.1, 20, (87.9, 85.2)), top+.2, top-1, .2, 2)))
# ---- панель микрофонов
HC = PchipInterpolator([-150, -138, -130, -116, -100, -79, -55, -44.3, -30], [-13, -7.8, -4.5, 1, 5, 10.5, 14.3, 15.2, 15.6]); WP = lambda u, v: HC(np.clip(v, -150, -30))-.0009*np.asarray(u, float)**2
MO = A((0, -26.5, 1.9), (12, -26.8, 1.9), (22, -27.6, 2), (30, -31.5, 2), (40, -41, 2), (54, -55, 1.8), (61.5, -62.5, 1.6), (68, -68, 1), (73.5, -73.5, -.2), (76.5, -80, -1.6), (77.3, -87, -3.6), (76, -97, -6.6), (73.7, -105, -8.6), (70.5, -114, -10.8), (65.5, -123, -12.6), (58, -130, -13.6), (47, -135.4, -14), (25, -137.8, -13.6), (0, -138.6, -13.4))
MI = A((0, -44.3), (10, -44.5), (19.5, -45.3), (27, -47.8), (35, -51.8), (48, -59.5), (55, -64.5), (61, -69.8), (65, -75.5), (67.5, -82), (69, -90), (69, -98), (68, -106), (65.6, -115), (61.5, -123.5), (55, -130), (45.5, -133.8), (25, -136), (0, -136.8))
GR = A((0, -135.0), (12, -134.8), (33, -133.2), (46.5, -131.6), (53.2, -128.5), (57.6, -122.8), (60.4, -115.2), (0, -116.4))
def mic(O):
    k = np.arange(len(MO)); t = np.linspace(0, len(MO)-1, (len(MO)-1)*7+1); f = lambda P: np.stack([PchipInterpolator(k, P[:, j])(t) for j in range(P.shape[1])], 1); full = lambda P: np.vstack([P, (P*([-1]+[1]*(P.shape[1]-1)))[::-1][1:-1]])
    o, i = full(f(MO)), full(f(MI)); i3 = np.c_[i, WP(i[:, 0], i[:, 1])]; d = i3-o; ln = np.linalg.norm(d, axis=1, keepdims=True); d = d/ln; c = np.r_[0, 0, 1.]; X = [o-[0, 0, 4.], o, o+d*.9+c*.25, o+d*ln*.5+c*.35, i3-d*1.4+c*.1, i3-d*.5-c*.02]
    q = L.inset(L.ccw(i), .9); q = q if L.area2(i) > 0 else q[::-1]; X.append(np.c_[q, WP(q[:, 0], q[:, 1])]); D = L.loft(np.array(X), soft=(2, 3, 4, 5)); D = L.facing(D, lambda p: p-[0, -90, -40]); D['uv'] = D['P'][..., :2]; c_ = D['P'].mean(1); k_ = (np.abs(c_[:, 0]) < 27) & (c_[:, 1] > -60); O.add('OHC_Mic', 'plastic', put({a: b[~k_] for a, b in D.items() if b is not None})); O.add('OHC_Mic', 'piano', put({a: b[k_] for a, b in D.items() if b is not None}))
    fr = L.ccw(R(np.vstack([GR[:-1], (GR[:-1]*[-1, 1])[::-1][:-1]]), [0, 0, 0, 6, 6, 5, 1.6, 1.6, 5, 6, 6, 0, 0], 6)); top = lambda D: put(L.drape(D, WP, 1e-2)); big = L.ccw(q)
    top_ = L.plate(L.dense(big, 2.5), 0, -.01, .005, [buf(fr, .3)], .3, 2.5, 3, hz0=-3); top_['uv'] = top_['P'][..., :2]; O.add('OHC_Mic', 'plastic', top(top_))
    sl = [L.ccw(R(A((24.4*g, y-1.15), ((e+.4)*g, y-1.15), ((e-.8)*g, y+1.15), (24.4*g, y+1.15)), .5, 4)) for g in (1, -1) for y, e in ((-130.2, 51.6), (-126.5, 54), (-122.5, 56), (-118.6, 57.6))]
    sk = lambda p: np.c_[p[:, 0], p[:, 1]-1.7*(1-np.clip((np.abs(p[:, 0])-24)/32, 0, 1))]; sl = [sk(L.dense(s, 3)) for s in sl]; ins = L.plate(L.dense(fr, 2.5), 0, -3, .3, sl, .25, 2., 3, hz0=-3.2); ins['uv'] = ins['P'][..., :2]; O.add('OHC_Mic', 'plastic', top(ins)); O.add('OHC_Mic', 'black', top(L.gridfill(L.dense(buf(fr, 1.5), 4), (), 4., -7.5)))
    for g in (1, -1):
        for u in (43.5, 33.0): O.add('OHC_Mic', 'plastic_smooth', top(L.slab(L.rect(1., 19, .2, (u*g, -125)), -3.1, -7, .15, 2)))
    # малая решётка: утопленное поле с тремя рядами
    h = [R(L.rect(39.5, 2.1)+[-1.5, y], .45, 4) for y in (-111.2, -106.3, -101.4)]; pad = R(L.rect(43.5, 15.6)+[-1.5, -106.3], .8, 5); gd = L.plate(L.dense(pad, 3), .12, -.6, .12, [L.dense(x, 3) for x in h], .15, 2.4, 2, hz0=.02); gd['uv'] = gd['P'][..., :2]; O.add('OHC_Mic', 'plastic_smooth', top(gd))
    for x in h: O.add('OHC_Mic', 'black', top(L.gridfill(L.dense(L.inset(L.ccw(x), .05), 3), (), 3., .03)))
def rocker(O):
    """клавиша люка между лампами: сзади выше, спереди плавно уходит вниз под палец"""
    p = R(A((-8.9, -25.6), (8.9, -25.6), (9.6, 0), (9.6, 41), (-9.6, 41), (-9.6, 0)), [1, 1, 0, 3, 3, 0], 6); g = lambda u, v: H(u, v)-1.5-.9*ss((v-26)/14)-.0045*u*u; O.add('OHC_Roof_Switch', 'piano', put(plate(p, 0, -5, .8, step=1.8, g=g)))
    for d, c, k in ((OPEN, 8.4, 'print'), (TILT, 18.2, 'print'), (SHUT, 28.8, 'icons_white')): ink(O, 'OHC_Icons', d, (0, c), .05, g, k)
# ---- знаки: линии в мм
def ink(O, obj, S, c, z, g=H, mat='print'):
    q = shapely.unary_union([LineString(-np.asarray(p)).buffer(w/2, quad_segs=6) if w else Polygon(-np.asarray(p)) for p, w in S]); q = q.geoms if hasattr(q, 'geoms') else [q]
    for s in q: O.add(obj, mat, put(L.drape(L.flat(L.dense(np.array(s.exterior.coords)[:-1]+c, 1.), z, [np.array(h.coords)[:-1]+c for h in s.interiors]), g, 1e-2)))
_ar = lambda r, a0, a1, c=(0, 0), n=16: np.c_[np.cos(np.radians(np.linspace(a0, a1, n)))*r+c[0], np.sin(np.radians(np.linspace(a0, a1, n)))*r+c[1]]
RAY = [(np.vstack([_ar(1.05, -60, 240, (0, 1.4)), [[-.55, .3], [-.55, -.35], [.55, -.35], [.55, .3]]])[list(range(16))], .32), (A((-.62, .35), (-1.5, -1.2), (1.5, -1.2), (.62, .35)), .32)]+[(A((x, -1.75), (x*1.35, -2.6)), .3) for x in (-1.35, -.45, .45, 1.35)]
CAB = [(A((-3.4, -.9), (-2.5, .9), (2.5, .9), (3.4, -.9)), .34), (_ar(.75, 180, 360, (0, .75), 10), .3)]+[(A((x, -.55), (x*1.6, -1.75)), .3) for x in (-.9, 0, .9)]
OPEN = [(A((-3.1, 0), (0, 1.75), (3.1, 0), (0, -1.75), (-3.1, 0)), .55), (_ar(.45, 0, 360), 0)]
TILT = [(A((-3.6, -.7), (1.2, .9)), .5), (A((2.0, -.55), (4.0, -.55)), .5)]
SHUT = [(A((-3.2, 0), (-1.4, -1.6), (1.4, -1.6), (3.2, 0), (1.4, 1.1), (-1.4, 1.1)), 0)]
def main(car, O, ic):
    frame(O); keys(O); mic(O); rocker(O); [lamp(O, g) for g in (1, -1)]
    for g in (1, -1): f = L.F((42*g, -37.6, float(H(42, -37))-1.5), (.7, .72*g, 0), (-.45*g, .45, .9)); O.add('Ambient_OHC', 'ambient', put(L.put(L.revolve([(.95, -.4), (.9, .1), (.7, .4), (0, .5)], 24, 60), f)))
