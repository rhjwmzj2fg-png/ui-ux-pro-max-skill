"""обшивка стоек: гладкая ткань вокруг выходов ремня, накладки ремня с волнистой губой, дефлектор и подпись AIRBAG. Размеры сняты со снимков c10 и c9 (мм)"""
import numpy as np, lib as L, geo, uph, emblem, car as carm
m = .001; TAKES = tuple(range(837, 847))+(849, 850); DEPS = ('uph', 'geo', 'emblem')
FC = np.array([2.7400, -.6360, 1.3950]), np.array([[-1, 0, 0], [0, .33, .944], [0, .944, -.33]])   # задняя стойка: вперёд, вверх, в салон
FB = np.array([1.7975, -.6520, 1.3507]), np.array([[-1, 0, 0], [0, .33, .944], [0, .944, -.33]])   # проём BMW повёрнут на 26.7° к проёму задней стойки
FV = np.array([1.8460, -.7350, 1.0400]), None
LIP = [(-37, 37.5), (-30, 35.2), (-20, 29.5), (-10, 26.2), (0, 25.5), (10, 27), (20, 31), (28, 33.6), (34, 33.6), (42, 30), (50, 22.5), (56, 12), (57.5, 1), (54.5, -10), (47, -20), (36, -28), (22, -34), (6, -37), (-10, -36.8), (-23, -32.5), (-35, -23.5), (-43, -10), (-47, 6), (-47.3, 22), (-44, 33)]
MOUTH = [(-33, 18), (-25, 17.3), (-17, 14.2), (-8, 12.4), (2, 12.6), (12, 16.2), (21, 21.6), (28, 23.3), (35, 20.5), (40, 13), (41, 4), (38, -5), (31, -12), (20, -17), (5, -19.5), (-10, -18.5), (-21, -14.5), (-30, -7), (-35.5, 4), (-36, 12)]
ARCH = [(-47, 36), (-40, 48), (-27, 57.5), (-9, 62), (9, 61), (27, 53), (41, 40), (52, 24), (58, 8), (55, -14), (40, -30), (20, -39), (-10, -40), (-36, -29), (-50, -4), (-51, 22)]
sp = lambda a, k=1.5: L.ccw(L.resample(L.spline(np.array(a, float), 300, True), k, True))
def ortho(f): u, v = L.unit(np.array(f[0], float)), np.array(f[1], float); v = L.unit(v-u*(u@v)); return np.array([u, v, np.cross(u, v)])
FV = FV[0], ortho(((-.69, .72, -.03), (.12, .10, .99)))
FC = FC[0], ortho((FC[1][0], FC[1][1])); FB = FB[0], ortho((FB[1][0], FB[1][1])); _c, _s = np.cos(np.radians(26.7)), np.sin(np.radians(26.7)); FB = FB[0], np.array([FB[1][0]*_c+FB[1][1]*_s, FB[1][1]*_c-FB[1][0]*_s, FB[1][2]])
def fix(f): R = f[1]; return f if R[2][1] > 0 or abs(R[2][0]) > .5 else (f[0], np.array([R[0], R[1], -R[2]]))
def off(p, d): return np.array(__import__('shapely').geometry.Polygon(p).buffer(d).exterior.coords)[:-1]
class Local:
    """деталь в мм в рамке f (u, v, наружу к салону); рамка может быть левой, тогда обход треугольников переворачивается при возврате"""
    def __init__(s, f): s.o, s.R = f; s.h = np.linalg.det(s.R) < 0
    def inn(s, D): D = {k: np.array(v) for k, v in D.items() if v is not None and k in 'PN'}; D['P'] = (D['P']-s.o)@s.R.T/m; D['N'] = D['N']@s.R.T; return D
    def out(s, D):
        D = dict(D); D['P'] = np.asarray(D['P'])*m@s.R+s.o; D['N'] = np.asarray(D['N'])@s.R
        if D.get('uv') is not None: D['uv'] = np.asarray(D['uv'])*m
        return L.fixwind(D)
def patch(D, poly, inner, dz=None, sel=(-60, 30), band=(0, 4, 9, 14), step=2.6, drop=(), keep=None):
    """D в мм: вырезать область poly со всем рельефом BMW, натянуть гладкую поверхность (проём inner остаётся); возврат: деталь, заплата, высота g"""
    poly = L.ccw(np.asarray(poly, float)); sk = L.Skin(dict(P=D['P'], N=D['N'])); Q = []
    for b in band:
        q = L.resample(np.array(__import__('shapely').geometry.Polygon(poly).buffer(max(b, .05)).exterior.coords)[:-1], 5. if b else 2.5, True)
        for x in q:
            if keep is not None and not keep(*x): continue
            p, n = sk.ray((x[0], x[1], 60.), (0, 0, -1.))
            if p is not None and n[2] > .45 and sel[0] < p[2] < sel[1]+30: Q.append(p)
    Q = np.array(Q); f = L.tps(Q, .05); g0 = f if dz is None else (lambda x, y: f(x, y)+dz(x, y)); lo_, hi_ = poly.min(0)-14, poly.max(0)+14; gx, gy = (np.linspace(lo_[i], hi_[i], int(hi_[i]-lo_[i])+1) for i in (0, 1)); S_ = __import__('scipy.interpolate').interpolate.RectBivariateSpline(gx, gy, g0(*np.meshgrid(gx, gy, indexing='ij'))); g = lambda x, y: S_.ev(x, y)   # сплайн убирает изломы, от которых портятся нормали
   
    E = uph.punch(dict(P=D['P']*m, N=D['N']), poly*m, (0, 1), sel=lambda P: (P[..., 2].min(1) > sel[0]*m) & (P[..., 2].max(1) < (sel[1]+30)*m), step=.002); E['P'] = E['P']/m   # punch считает в метрах
    G = L.gridfill(L.resample(L.ccw(off(poly, .35)), step*.8, True), [L.ccw(np.asarray(i, float)) for i in inner], step, -.02); G = L.drape(G, g, 1e-2); return E, {k: G[k] for k in ('P', 'N')}, g
def dist(poly):
    from scipy.spatial import cKDTree; import shapely; from shapely.geometry import Polygon
    p = L.resample(np.asarray(poly, float), .4, True); T = cKDTree(p); Q = Polygon(p); shapely.prepare(Q)
    def d(x, y): X = np.c_[np.ravel(x), np.ravel(y)]; return (T.query(X)[0]*np.where(shapely.contains_xy(Q, X[:, 0], X[:, 1]), 1, -1)).reshape(np.shape(x))
    return d
def letters(O, obj, mat, lo, g, tx, cx, dz):
    """надпись: слева как есть, справа зеркалится только место, буквы читаются"""
    a = dict(tx, P=tx['P']+dz); O.add(obj+'_L', mat, lo.out(L.drape(a, g, 1e-2))); q = dict(tx, P=tx['P']*[-1, 1, 1], N=tx['N']*[-1, 1, 1]); q = L.fixwind(dict(q, P=q['P']+dz)); O.add(obj+'_R', mat, L.mirror(dict(uv=np.zeros(q['P'].shape[:2]+(2,)), **{k: v for k, v in lo.out(L.drape(q, g, 1e-2)).items() if k in 'PN'})))
def well(p, g, lo, deep=5.6, under=3.):
    """стенка выреза по нормали к поверхности и полка под накладкой, чтобы щель не просвечивала"""
    q = L.resample(L.ccw(p), 1.5, True); c = q.mean(0); n = L.vn2(q)[0]; X = np.stack([np.c_[q-n*k, np.full(len(q), -t)] for k, t in ((0, 0), (0, 1.5), (0, deep), (under, deep+.3))], 1); D = L.surf(X, cu=True); G = L.unit(np.cross(D['P'][:, 1]-D['P'][:, 0], D['P'][:, 2]-D['P'][:, 0])); D['N'] = np.repeat(G[:, None], 3, 1); D = L.facing(D, lambda P: np.r_[c, 9.]-P); return lo.out(L.drape(D, g, 1e-2))
ss = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def guide(O, obj, lo, g):
    """накладка выхода ремня: губа по поверхности g, воронка, кольцо с прорезью; мм"""
    a, b = L.resample(L.ccw(np.array(__import__('shapely').geometry.Polygon(sp(LIP)).buffer(-.5).exterior.coords)[:-1]), 1.5, True), sp(MOUTH); c = b.mean(0); put = lambda D: lo.out(D); dr = lambda D: L.drape(D, g, 1e-2)
    O.add(obj, 'plastic_smooth', put(dr(L.plate(a, 1.5, -5., 1.3, [b], 3.4, 2.4, 6, hz0=-6.))))
    r = lambda k: np.array(__import__('shapely').geometry.Polygon(b).buffer(-k).exterior.coords)[:-1]; b2 = L.resample(L.ccw(r(.3)), 1.5, True); h = g(b2[:, 0], b2[:, 1])
    X = np.stack([np.c_[c+(b2-c)*(1-.10*t), h-1.-21.*t] for t in np.linspace(0, 1, 9)], 1); O.add(obj, 'plastic_smooth', put(L.facing(L.surf(X, cu=True), lambda P: np.r_[c, 0]-P*[1, 1, 0])))
    b3 = L.resample(L.ccw(r(1.6)), 1.5, True); h3 = float(np.mean(g(b3[:, 0], b3[:, 1]))); SL = L.rect(50.5, 9.2, 4., (3.5, 6.2), 10); hh = lambda x, y: h3-8.+0*x
    O.add(obj, 'plastic_smooth', put(L.drape(L.plate(b3, 3.2, -3., 1.6, [L.resample(L.ccw(np.array(__import__('shapely').geometry.Polygon(b3).buffer(-5.4).exterior.coords)[:-1]), 1.5, True)], 1.6, 2., 6), hh, 1e-2)))
    b4 = L.resample(L.ccw(r(4.)), 1.5, True); O.add(obj, 'plastic_smooth', put(L.drape(L.plate(b4, 0., -9., .4, [SL], 2.2, 2.4, 6), hh, 1e-2)))
    f = L.flat(L.resample(L.ccw(np.array(__import__('shapely').geometry.Polygon(b).buffer(1.5).exterior.coords)[:-1]), 2., True)); f['P'] = f['P']+[0, 0, h3-19.]; O.add(obj, 'black', put(f)); O.piv[obj] = tuple(lo.o); return h3
def belt_trim(O, car, n, f, obj, gobj, mat, poly, extra=()):
    lo = Local(f); D = lo.inn(geo.tess(car.raw(n), 4)); d = dist(sp(ARCH)); dz = lambda x, y: -6.5*ss(d(x, y)/15.)*ss((np.asarray(y)+14.)/36.)
    E, G, g = patch(D, poly, [sp(LIP)], dz); P = [E, G]
    for ex in extra: E, G2 = ex(E); P = [E, G, G2]
    for q in P: q = lo.out(q); O.add(obj, mat, carm.world(dict(P=q['P'], N=q['N'])))
    O.add(obj, mat, well(sp(LIP), g, lo)); guide(O, gobj, lo, g); O.piv[obj] = tuple(f[0]); return lo, g
TAG = [(25.3, 113), (26.5, 99.8+15.6), (30, 118), (66, 118.4), (69.2, 116.2), (69.6, 113), (66.5, 102.5), (62.5, 99.2), (33.5, 98.6), (30, 101.4)]
def tag(O, obj, mat, fr=FC, poly=TAG, reg=(98, 74, 12, (38, 112), 8), cen=(47.5, 108.6), sel=(-60, 30)):
    """подушка в стойке: утопленная шильда AIRBAG"""
    def f(E):
        lo = Local(fr); t = L.ccw(L.resample(L.spline(np.array(poly, float), 200, True), 1.2, True)); E, G, g = patch(E, L.rect(*reg), [t], None, step=2.6, sel=sel); a = L.ccw(np.array(__import__('shapely').geometry.Polygon(t).buffer(-.55).exterior.coords)[:-1])
        O.add(obj, mat, lo.out(L.drape(L.plate(L.resample(a, 1.2, True), -.1, -4., .9, (), None, 2.2, 5), g, 1e-2))); O.add(obj, 'black', well(t, g, lo, 4.4, 1.5))
        tx = emblem.text('AIRBAG', 5.2, .28, bev=.09, sp=.12); letters(O, obj.split('_L_')[0]+'_Text', mat, lo, g, tx, 47.5, np.array([cen[0], cen[1], -.12])); return E, G
    return f
FA = np.array([1.0672, -.6356, 1.4438]), np.array([[-.8374, -.2164, -.5019], [-.423, -.3248, .8459], [-.3461, .9207, .1804]])     # передняя стойка: вдоль стойки вниз, поперёк вверх, в салон
TAGA = [(23.3, 7.3), (19.2, 8.9), (6, 9.7), (-5, 10.1), (-16.3, 10.4), (-18.6, 9.9), (-21, 7), (-18.6, -7), (-16.6, -9.1), (-13.4, -9.5), (-6.3, -9.9), (3, -10.3), (12.3, -10.3), (18.4, -9.1), (20.4, -7.4), (22.9, -1.9)]
def front(O, car):
    """передняя стойка: деталь BMW без грубого углубления, шильда с надписью"""
    lo = Local(FA); D = lo.inn(geo.tess(car.raw(837), 4)); E, G = tag(O, 'Pillar_A_L_Tag', 'plastic', FA, TAGA, (53, 28.5, 8, (1, 0), 8), (1., 0.), (-30, 20))(D)
    for q in (E, G): q = lo.out(q); O.add('Pillar_A_L', 'roof', carm.world(dict(P=q['P'], N=q['N'])))
PANEL = [(-27, 84), (17, 84.5), (21, 80), (23.5, 40), (26.5, 0), (29, -36), (32.5, -52), (35.5, -68), (37.5, -82.5), (35, -84), (30, -82), (15, -74.5), (0, -67), (-12, -60), (-20, -52), (-24.5, -40), (-27.5, -20), (-30, 10), (-32, 40), (-32.5, 70), (-31, 81)]
VENT = [(-22.8, 70), (-20, 73.5), (13.5, 74.3), (16.5, 71), (19.5, 30), (22, -5), (24.3, -33.5), (22, -37), (-12.5, -37), (-15.6, -34), (-19, -5), (-21.6, 30)]
def rounded(p, r=2.2, k=1.2): q = __import__('shapely').geometry.Polygon(np.array(p, float)); return L.resample(L.ccw(np.array(q.buffer(-r).buffer(2*r).buffer(-r).exterior.coords)[:-1]), k, True)
def vent(O, car, obj='Pillar_BL_L'):
    lo = Local(FV); D = lo.inn(geo.tess(car.raw(845), 4)); pn = rounded(PANEL, 2.5); vt = rounded(VENT, 2.4); E, G, g = patch(D, pn, [L.rect(8, 40, 3, (3, 15), 6)], None, band=(.2, 3, 7), sel=(-40, 20), step=3.); q = lo.out(E); O.add(obj, 'plastic', carm.world(dict(P=q['P'], N=q['N'])))
    O.add(obj, 'plastic', well(pn, g, lo, 3.4))
    a = L.resample(L.ccw(np.array(__import__('shapely').geometry.Polygon(pn).buffer(-.45).exterior.coords)[:-1]), 1.4, True); v = 'Vent_B_L'; dr = lambda D: lo.out(L.drape(D, g, 1e-2)); O.add(v, 'plastic_smooth', dr(L.plate(a, .5, -3., 1.1, [vt], 1.4, 2.6, 5, hz0=-3.)))
    h0 = float(g(np.array([3.]), np.array([18.]))[0]); c = vt.mean(0); X = np.stack([np.c_[c+(vt-c)*(1+.02*t), g(vt[:, 0], vt[:, 1])*(1-t)+t*(h0-19.)-1.5*(1-t)] for t in np.linspace(0, 1, 5)], 1); O.add(v, 'plastic_smooth', lo.out(L.facing(L.surf(X, cu=True), lambda P: np.r_[c, 0]-P*[1, 1, 0]))); f = L.flat(L.resample(L.ccw(np.array(__import__('shapely').geometry.Polygon(vt).buffer(3.).exterior.coords)[:-1]), 3., True)); f['P'] = f['P']+[0, 0, h0-18.6]; O.add(v, 'black', lo.out(f))
    lean = lambda y: -(y-18.)*.048   # наклон ламелей вдоль проёма
    for i, u in enumerate((-9.5, 2.5, 14.5)):   # вертикальные ламели
        s = np.array([(-7., -.55), (-3, -.8), (4, -.8), (6.4, -.5), (7., 0), (6.4, .5), (4, .8), (-3, .8), (-7., .55)]); an = np.radians(90-9); y = np.linspace(-37.5, 74.5, 15); P = np.stack([np.stack([u+lean(y)+q[0]*np.cos(an)-q[1]*np.sin(an), y, np.full(15, h0-9.5+q[0]*np.sin(an)+q[1]*np.cos(an))], 1) for q in s], 1); ax = np.stack([u+lean(y), y, np.full(15, h0-9.5)], 1)
        O.add(v, 'plastic_smooth', lo.out(L.facing(L.surf(P, cv=True), lambda X: X-np.stack([np.interp(X[:, 1], y, ax[:, 0]), X[:, 1], np.full(len(X), h0-9.5)], 1))))
    for w_ in np.linspace(-28, 66, 9): O.add(v, 'plastic_smooth', lo.out(L.put(L.slab(L.rect(38, 8, .8, (.5, h0-14.5), 4), .6, -.6, .3, 3, back=True), (np.array([lean(w_), w_, 0.]), np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])))))   # поперечные, глубже
    hx = lambda k: rounded([(-9-k, 27+k*.4), (-.5-k*.3, 38+k), (10+k*.3, 38+k), (19+k, 27+k*.4), (18+k*.5, 12), (13.5+k*.6, 5-k), (-5-k*.6, 5-k), (-7.4-k, 12)], 1.4, .7); mv = lambda D, z: lo.out(dict(D, P=D['P']+[0, 0, h0+z]))
    O.add('Vent_B_L_Slider', 'plastic_smooth', mv(L.slab(hx(0), 1.2, -7., 1., 5, holes=[hx(-3.4)]), 0.)); O.add('Vent_B_L_Slider', 'plastic', mv(L.slab(hx(-3.8), .7, -6., 1.2, 5, k=1.2), 0.)); O.piv['Vent_B_L_Slider'] = tuple(lo.o); O.piv[v] = tuple(lo.o); O.piv[obj] = tuple(lo.o)
    for y0 in (-39.8, -47.4): O.add(v, 'print', dr(dict(L.slab(L.rect(21.5, .9, .3, (14.6, y0), 3), .12, -.1, .05, 1), uv=None) if False else L.slab(L.rect(21.5, .9, .3, (14.6, y0), 3), .72, .3, .1, 2)))
    tx = emblem.text('AIRBAG', 3.6, .25, bev=.07, sp=.10); letters(O, 'Vent_B_Text', 'print', lo, g, tx, 14.6, np.array([14.6, -43.6, .5]))
def rest(O, car, n, obj, mat, k=4): O.add(obj, mat, carm.world(geo.tess(car.raw(n), k)))
def main(car, O, ic):
    belt_trim(O, car, 839, FC, 'Pillar_C_L', 'Belt_RL_Guide', 'roof', L.resample(L.ccw(np.array([(-60, 30), (-52, 56), (-30, 70), (-6, 75), (18, 72), (40, 58), (54, 40), (60.5, 20), (61, 0), (58, -14), (46, -28), (28, -39), (6, -44), (-18, -43), (-40, -34), (-54, -14), (-60, 8)], float)), 2., True), [tag(O, 'Pillar_C_L_Tag', 'plastic')])
    belt_trim(O, car, 843, FB, 'Pillar_B_L', 'Belt_FL_Guide', 'roof', L.resample(L.ccw(np.array([(-60, -10), (-62, 30), (-50, 62), (-20, 82), (15, 84), (45, 66), (62, 36), (64, 5), (58, -16), (44, -30), (26, -41), (4, -46), (-20, -45), (-42, -35)], float)), 2., True))
    vent(O, car); front(O, car); rest(O, car, 849, 'Pillar_D_L', 'roof'); rest(O, car, 841, 'Pillar_X_L', 'plastic')
    for o in list(O.d):
        if '_Text_' in o: continue
        n = o.replace('_L', '_R').replace('_RL', '_RR').replace('_FL', '_FR')
        for mt, l_ in list(O.d[o].items()):
            for P, N, U, A in l_: D = L.mirror(dict(P=P, N=N, uv=U)); O.add(n, mt, dict(**D, A=A[:, ::-1]))
        if o in O.piv: O.piv[n] = tuple(np.array(O.piv[o])*[1, -1, 1])
def trial(car, O, ic): belt_trim(O, car, 839, FC, 'Pillar_C_L', 'Belt_RL_Guide', 'roof', L.resample(L.ccw(np.array([(-60, 30), (-52, 56), (-30, 70), (-6, 75), (18, 72), (40, 58), (54, 40), (60.5, 20), (61, 0), (58, -14), (46, -28), (28, -39), (6, -44), (-18, -43), (-40, -34), (-54, -14), (-60, 8)], float)), 2., True), [tag(O, 'Pillar_C_L_Tag', 'plastic')])
def trialv(car, O, ic): vent(O, car)
def trialb(car, O, ic): belt_trim(O, car, 843, FB, 'Pillar_B_L', 'Belt_FL_Guide', 'roof', L.resample(L.ccw(np.array([(-60, -10), (-62, 30), (-50, 62), (-20, 82), (15, 84), (45, 66), (62, 36), (64, 5), (58, -16), (44, -30), (26, -41), (4, -46), (-20, -45), (-42, -35)], float)), 2., True))
