# Литые диски X5 (G05). Форма снята со снимков: один сектор виден на фото пять раз под разными углами, поэтому читается и глубина.
# Местные оси колеса, мм: x вправо, y вверх, d наружу от плоскости закраины. 20" bicolor с V-образными спицами, 22" M bicolor с двойными спицами.
# Колёса стоят по центрам арок кузова: база 2975, колея 1666/1685 мм (паспорт); в файле BMW база на 22 мм длиннее, а колёса глубже на 21 мм.
import numpy as np, lib as L, emblem
from scipy.interpolate import CubicSpline, splprep, splev
from shapely.geometry import LineString, Polygon
from shapely.ops import substring
from scipy.spatial import cKDTree
DEPS = ('emblem',)
TAKES = tuple(range(911, 919))+tuple(range(995, 1015))+tuple(range(1056, 1060))+(808, 809, 810, 811)
AX = dict(F=(-.060, .833), R=(2.915, .8425)); HZ = .3405; GROUND = -.0095
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
ET22 = dict(F=-.0020, R=-.0030)                        # поправка вылета дисков 22 дюйма: 9,5J ET37 и 10,5J ET43 на тех же ступицах
def lip(ax, J): return AX[ax][1]+J*.0127+.014          # |y| наружной плоскости закраины, J: ширина диска в дюймах
def place(D, ax, left, y):
    """из осей колеса (мм) в машину (м); поворот без отражения, поэтому слева и справа одна и та же деталь"""
    s = 1 if left else -1; f = (np.array([AX[ax][0], -s*y, HZ]), np.array([[s, 0, 0], [0, 0, 1.], [0, -s, 0]])); D = dict(D); D['P'] = D['P']*1e-3; return L.put(D, f)
def pose(O, p, pre, phase, ax, J):
    """для сравнения со снимком: колёса с именем на pre встают точно в измеренное положение p = (центр м, поворот, развал °)"""
    a, b = np.radians(p[3]), np.radians(p[4]); Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); q = np.radians(phase-90); S = np.array([[np.cos(q), 0, -np.sin(q)], [0, 1, 0], [np.sin(q), 0, np.cos(q)]]); c = np.array([AX[ax][0], -lip(ax, J), HZ])
    for o in O.d:                                               # pre: имена через +; шина и тормоз с диском не вращаются
        if any(o.startswith(q) for q in pre.split('+')): M = Rz@Rx@S if o.startswith('Wheel') else Rz@Rx; O.piv.pop(o, None); O.d[o] = {g: [((P-c)@M.T+np.array(p[:3]), N@M.T, U, A) for P, N, U, A in l] for g, l in O.d[o].items()}
# ---- контуры
def rot(p, a): a = np.radians(a); p = np.asarray(p, float); q = p.copy(); q[..., 0] = p[..., 0]*np.cos(a)-p[..., 1]*np.sin(a); q[..., 1] = p[..., 0]*np.sin(a)+p[..., 1]*np.cos(a); return q
def turned(D, a): D = dict(D); D['P'], D['N'] = rot(D['P'], a), rot(D['N'], a); return D
def fit(p, n=90, s=.15):
    """гладкая линия через замеры"""
    p = np.asarray(p, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; w = np.ones(len(p)); w[[0, -1]] = 30; t, _ = splprep(p.T, u=u, w=w, s=len(p)*s*s, k=3); return np.stack(splev(np.linspace(0, u[-1], n), t), 1)
def arc(r, a0, a1, n=60): t = np.radians(np.linspace(a0, a1, n)); return np.c_[r*np.cos(t), r*np.sin(t)]
def join(Q0, C0):
    """линии контура, продолженные за концы и пересечённые с соседями; C0: примерные углы (начала линий)"""
    Q, h = [], np.linspace(1, .02, 8)[:, None]*40
    for q in Q0: a, b = unit(q[1]-q[0]), unit(q[-1]-q[-2]); Q.append(LineString(np.vstack([q[0]-a*h, q, q[-1]+b*h[::-1]])))
    C = []
    for k in range(len(Q)):
        g = Q[k-1].intersection(Q[k]); g = [x.representative_point() for x in (g.geoms if hasattr(g, 'geoms') else [g]) if not x.is_empty]; C.append(min(g, key=lambda x: np.hypot(x.x-C0[k][0], x.y-C0[k][1])))
    return [np.array(substring(Q[k], Q[k].project(C[k]), Q[k].project(C[(k+1) % len(Q)])).coords) for k in range(len(Q))]
def side(e, d): t = unit(np.gradient(e, axis=0)); return e+np.c_[-t[:, 1], t[:, 0]]*d      # сдвиг линии внутрь контура на d мм
def pair(front, deep, n=200):
    """две кромки ската по общим станциям: лицевая (x, y) и нижняя (x, y, z); один и тот же параметр вдоль обеих"""
    f, d = np.array(front, float), np.array(deep, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; w = np.linspace(0, u[-1], n); w1 = np.ones(len(f)); w1[[0, -1]] = 30
    g = lambda q, s: np.stack(splev(w, splprep(q.T, u=u, w=w1, s=len(f)*s*s, k=3)[0]), 1); return g(f, .15), g(d, .5)
def ring(E, cut, ns, zf, m=8):
    """замкнутый контур (n, 3): рёбра E со скруглением углов (cut[k] мм срезано у начала ребра k), высота zf(номер ребра, x, y); число точек не зависит от формы"""
    K = len(E); S = []
    for k, e in enumerate(E):
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]; a, b = min(cut[k], s[-1]*.48), min(cut[(k+1) % K], s[-1]*.48); t = np.linspace(a, s[-1]-b, ns[k]); q = np.c_[np.interp(t, s, e[:, 0]), np.interp(t, s, e[:, 1])]; S.append(np.c_[q, zf(k, q[:, 0], q[:, 1])])
    out = []
    for k in range(K):
        a, b = S[k], S[(k+1) % K]; out.append(a[1:-1]); p, q = a[-1], b[0]; t, r = unit(a[-1, :2]-a[-2, :2]), unit(b[1, :2]-b[0, :2]); c = t@r; M = np.c_[t, r]; h = np.linalg.solve(M, (q-p)[:2])[0] if abs(np.linalg.det(M)) > .02 else np.linalg.norm((q-p)[:2])/2; o = np.r_[p[:2]+t*h, (p[2]+q[2])/2]; w = np.sqrt(max((1+c)/2, .02)); u = np.linspace(0, 1, m+1)[:, None]; out.append(((1-u)**2*p+2*w*u*(1-u)*o+u*u*q)/((1-u)**2+2*w*u*(1-u)+u*u))
    return np.vstack(out)
def wall(rows, c): return L.facing(L.loft(rows, soft=tuple(range(1, len(rows)-1))), lambda P: np.array([c[0], c[1], 0])-P*[1, 1, 0])
def turnface(outer, holes, D, step=4.):
    """точёная лицевая грань: поверхность вращения z = D(r) с окнами; развёртка по кругу, чтобы риски резца шли вокруг оси"""
    d = L.gridfill(outer, holes, step); P = d['P'].copy(); r = np.hypot(P[..., 0], P[..., 1]); P[..., 2] = D(r); g = D(r, 1); N = unit(np.stack([-g*P[..., 0]/r, -g*P[..., 1]/r, np.ones_like(r)], -1)); a = np.arctan2(P[..., 1], P[..., 0]); a = np.where(a-a[:, :1] > np.pi, a-2*np.pi, np.where(a-a[:, :1] < -np.pi, a+2*np.pi, a)); return L.soup(P, N, np.stack([a*.15, r*1e-3], -1))
def cap(r):
    """колпачок ступицы со знаком: тонкий ободок, чёрное кольцо с буквами, бело-синие четверти"""
    return emblem.roundel(r, 'chrome', ring=39.2, thin=True)
def valve(r, d, a, tilt=(-.58, .8), n=30.):
    """вентиль: резиновая втулка, латунная гайка, стержень и колпачок; основание на радиусе r, глубине d, под углом a"""
    t = np.radians(a); e = np.array([np.cos(t), np.sin(t), 0]); w = unit(e*tilt[0]+np.array([0, 0, tilt[1]])); u = np.array([-e[1], e[0], 0]); f = L.F(e*r+np.array([0, 0, d]), u, np.cross(w, u)); R = lambda p, k=28: L.put(L.revolve(np.array(p, float), k, 30), f)
    return dict(rubber=[R([(9.2, -3), (9.2, 1.2), (8.2, 2.6), (6.4, 3.0), (0, 3.0)])], brass=[L.put(L.slab(L.circle(6.1, 6), 7.4, 2.8, .5), f), R([(3.9, 7), (3.9, 13)])], steel=[R([(4.1, 12.2), (4.5, 12.6), (4.5, n-6), (4.4, n-.8), (3.4, n), (0, n)])])
def bolt(z, lock=False):
    """болт колеса: конус в гнезде, шестигранник 17 с фаской и штамповкой"""
    h = L.circle(9.8, 6); T = [L.revolve(np.array([(13.2, z), (11.6, z+3.6), (9.4, z+5.0), (0, z+5.0)]), 40, 30)]
    if lock: T += [L.revolve(np.array([(10.2, z+4), (10.2, z+19), (9.4, z+20), (7.6, z+20), (7.2, z+12), (0, z+12)]), 40, 30)]
    else: T += [L.slab(h, z+20.5, z+4, 1.0, 2), L.revolve(np.array([(5.4, z+20.6), (4.6, z+18.6), (0, z+18.4)]), 28, 30)]
    return T
def barrel(R0, z0, W, F, R=271.3):
    """обод внутри: от нижней кромки окон (R0, z0) через ручей к внутренней закраине на глубине W; F: радиус закраины"""
    k = F/271.3; q = [(R0, z0), (R0+2.5*k, z0-4), (R0+5*k, z0-12), (R0+3*k, z0-24), (226*k, z0-42), (223*k, z0-50), (223*k, z0-88), (227*k, z0-100), (239*k, z0-126), (243*k, z0-146), (244*k, W+26), (250*k, W+14), (F-7, W+8), (F-2.5, W+4.5), (F-.6, W+2)]
    return L.revolve(np.array(q), 180, 22, out=None)
def flange(D, r0, F, edge=(271.3,)):
    """наружная закраина: от лицевой грани через скругление к посадочной полке шины"""
    z = float(D(r0)); return np.array([(F-15.5, -17.), (F-13, -13.5), (F-6, -12.6), (F-1.2, -11.2), (F, -9.), (F, z-3.2), (F-.35, z-1.7), (F-1.1, z-.6), (r0, z)])
# ---- 20 дюймов, V-образные спицы
DF = [(24, -37.4), (34, -33.4), (45, -28.5), (59, -22.5), (80, -14.3), (109, -6.3), (140, -2.9), (180, -.8), (215, .3), (245, .9), (262, 1.), (275, 1.)]
ARM = [(10.5, 110.2), (13, 113.2), (18.2, 120), (24.8, 130), (31.2, 140), (37.3, 150), (43.3, 160), (49, 170), (53.6, 180), (57.0, 190), (59.9, 200), (62, 210), (63.6, 220), (64.8, 230), (65.7, 240), (66.4, 250), (66.6, 252.4)]
ARM_ = [(7.0, 117.5, -45), (8.6, 119.6, -44), (12.0, 124.6, -42), (17.0, 132.6, -39), (23.0, 141.5, -36.5), (29.6, 151, -34.4), (36.4, 161, -32), (42.8, 171, -29.6), (48.0, 181, -27.8), (51.8, 190.6, -26.6), (54.8, 200.4, -26), (57.0, 210.2, -26), (58.7, 220, -26.6), (60.0, 229, -28), (60.8, 236, -30), (61.4, 242, -32), (61.6, 244, -33)]
STEM = [(21.2, 29.1), (18.6, 31.8), (16.2, 36.0), (14.4, 42), (13.5, 50), (13.7, 60), (14.8, 70), (16.4, 80), (18.6, 90), (21.8, 100), (26.9, 110), (33.0, 120), (39.4, 130), (45.9, 140), (52.4, 150), (65.5, 170), (78.6, 190), (91.9, 210), (106.8, 229.5), (111.0, 234.2)]
STEM_ = [(0, 36.4, -39), (4.4, 36.8, -39), (9.0, 38.2, -39), (13.9, 41.8, -39), (17.9, 48.4, -39), (18.8, 58, -39.4), (15.4, 67.6, -39.8), (9.8, 75.8, -40.6), (8.0, 86, -44.5), (9.4, 94, -50), (15.2, 105, -53), (21.6, 116.5, -53), (27.0, 128.5, -51), (31.4, 140.3, -48), (34.6, 152, -46), (37.8, 176, -42), (39.6, 200, -39), (40.8, 222, -37.5), (41.6, 236, -38), (41.8, 239, -38)]   # окно между буквами V, от гнезда болта к ободу
def y20(car, O, ic):
    for ax, J, deep in (('F', 9., 0.), ('R', 10.5, 14.)):
        p = np.array(DF); q = deep*np.interp(p[:, 0], [24, 32, 45, 59, 80, 109, 180, 215], [1, .95, .72, .55, .36, .18, .03, 0]); D = CubicSpline(p[:, 0], p[:, 1]-q); W = -(J*25.4+28)
        dz = lambda r: deep*np.interp(r, [40, 56, 91, 120, 200], [.8, .62, .45, .3, 0]); web = lambda r: -39.5-6.5*np.clip((r-73)/18, 0, 1)-dz(r); low = lambda q: np.c_[q[:, :2], q[:, 2]-dz(np.hypot(q[:, 0], q[:, 1]))]
        af, ad = pair(ARM, ARM_); sf, sd = pair(rot(STEM, 36.)*[-1, 1], STEM_, 260); m = lambda e: e[::-1]*([-1, 1, 1] if e.shape[1] == 3 else [-1, 1]); full = lambda e: np.vstack([m(e), e[1:]])
        cf, cd = pair([(-10.5, 110.2), (-5.5, 108.7), (0, 108.2), (5.5, 108.7), (10.5, 110.2)], [(-7.0, 117.5, -45), (-3.6, 116.3, -45.4), (0, 115.9, -45.6), (3.6, 116.3, -45.4), (7.0, 117.5, -45)], 40)
        a, b = (np.degrees(np.arctan2(*e[-1])) for e in (af, sf)); A = [(cf, low(cd)), (af, low(ad)), None, (m(af), low(m(ad)))]; B = [(full(sf), low(full(sd))), None]
        ro = [0, .6, 1.5, 2.6, 8.2, 10.2, 15.0, 20.5, 25.5, 27.]; rz = [0, -.3, -1.2, -2.4, -7.6, -10., -18, -28, -37, -41.]; hs = [0, .3, 1.0, 2.4]; fr = [.10, .24, .48, .74, .93, 1.]; ho = [0, .5, 1.2, 2.0]; cR = [3.2, 3.3, 3.5, 3.8, 4.2, 4.6, 5.4, 6.4, 7.4, 8]; cC = [3.3, 3.5, 3.8, 4.3, 4.9, 5.3, 5.8, 6.2, 6.6, 6.8]
        def rows(E, h, cuts):
            """ряды стенки окна: сначала скругление кромки, дальше ровный скат к нижней кромке; у обода своя ступень и уклон"""
            out = []; k0 = [e is None for e in E].index(True)
            for j in range(10):
                L_, Z = [], []
                for e in E:
                    if e is None: q = arc(261-ro[j], 90-h, 90+h, 90); L_.append(q); Z.append(np.full(len(q), 1+rz[j])); continue
                    f, d = e; q = side(f, ho[min(j, 3)]); z = D(np.hypot(*f.T)); t = 0 if j < 4 else fr[j-4]; L_.append(q+(d[:, :2]-q)*t); Z.append(z-hs[min(j, 3)]+(d[:, 2]-z+hs[min(j, 3)])*t)
                T = [cKDTree(q) for q in L_]; out.append(ring(join(L_, [q[0] for q in L_]), [c[j] for c in cuts], [90 if k == k0 else (24 if len(E) == 4 and k == 0 else 90 if len(E) == 4 else 260) for k in range(len(E))], lambda k, x, y: Z[k][T[k].query(np.c_[x, y])[1]]))
            return out
        RA = rows(A, a, (cC, cC, cR, cR)); RB = rows(B, b, (cR, cR)); hole = L.circle(6.3, 36, (0, 58.5)); T = {k: [] for k in ('rim_face', 'rim_paint', 'rim_dark', 'bolt', 'rubber', 'steel', 'brass')}; H = []
        p = sd[sd[:, 1] < 75.5, :2]; pk = L.resample(np.vstack([p, [(6.0, 77.4), (0, 78.2), (-6.0, 77.4)], (p*[-1, 1])[::-1][:-1]]), 1.6, True)
        yw = np.linspace(74, 89.6, 12); hw = np.interp(yw, sd[:, 1], sd[:, 0])+2.8; w = np.vstack([np.c_[hw, yw], [(x, 89.6-.5*(1-(x/9.5)**2)) for x in np.linspace(10, -10, 9)], np.c_[-hw, yw][::-1]])
        w = np.array(Polygon(w).union(Polygon(pk).buffer(3.4)).buffer(.6).buffer(-.6).exterior.coords)[:-1]; seat = -80.-deep; wg = lambda x, y: web(np.hypot(x, y)); pin = lambda z, k: np.c_[pk*[k, k]+[0, 56*(1-k)], np.full(len(pk), z)]; wm = float(web(56.))
        for k in range(5):
            t = -72*k; H += [rot(RA[0][:, :2], t), rot(RB[0][:, :2], t-36), rot(hole, t)]; zs = float(D(58.5))
            T['rim_paint'] += [turned(wall(RA, (0, 205)), t), turned(wall(RB, (0, 160)), t-36), turned(L.drape(L.plate(L.dense(w, 4.), 0, -16, 1.4, [pk], 1.1, 4., hz0=-7.), wg, 1e-2), t-36)]
            T['rim_dark'] += [turned(wall([pin(wm-3., 1.025), pin(wm-20, 1.0), pin(seat+3, .975), pin(seat, .93), pin(seat-.1, .05)], (0, 56)), t-36), turned(L.put(L.facing(L.revolve(np.array([(5.5, zs+1.), (5.4, zs-6), (5.2, zs-17), (0, zs-17.5)]), 28, 30, out=None), lambda P: -P*[1, 1, 0]+[0, 0, .1]), (np.array([0, 58.5, 0]), np.eye(3))), t)]
            T['rim_paint'].append(turned(L.facing(wall([pin(wm-8., 1.17), pin(seat+2, 1.13), pin(seat-6, 1.13)], (0, 56)), lambda P: P-np.array([0, 56., 0])), t-36)); T['bolt'] += [turned(L.put(q, (np.array([0, 56, 0]), np.eye(3))), t-36) for q in bolt(seat, k == 2)]; T['rim_paint'].append(turned(L.facing(L.loft([np.c_[c, D(np.hypot(*c.T))-h] for c, h in ((L.circle(6.3, 36, (0, 58.5)), 0), (L.circle(5.8, 36, (0, 58.5)), .5), (L.circle(5.5, 36, (0, 58.5)), 1.4), (L.circle(5.45, 36, (0, 58.5)), 4.))], soft=(1, 2)), lambda P: np.array([0, 58.5, 0])-P*[1, 1, 0]), t))
        T['rim_face'] += [turnface(L.circle(269.0, 360), H+[L.circle(30.0, 96)], D), L.revolve(flange(D, 269., 271.3)[-5:], 240, 30)]; T['rim_paint'] += [L.revolve(flange(D, 269., 271.3)[:-4], 240, 30), barrel(234, -40, W, 271.3)]
        z0 = float(D(30)); T['rim_dark'] += [L.facing(L.revolve(np.array([(30, z0), (29.6, z0-.8), (29.4, z0-12), (0, z0-12)]), 96, 30, out=None), lambda P: -P*[1, 1, 0]+[0, 0, 5])]
        for g, v in valve(241.5, -27, -90+36.).items(): T[g] += v
        for g, v in cap(28.4).items(): T.setdefault(g, []).extend(L.put(q, (np.array([0, 0, z0-1.6-deep*.25]), np.eye(3))) for q in v)
        for left in (True, False):
            n = 'Wheel20_%s%s' % (ax, 'L' if left else 'R'); O.piv[n] = (AX[ax][0], (-1 if left else 1)*AX[ax][1], HZ)
            for g, v in T.items():
                if v: O.add(n, g, *[place(q, ax, left, lip(ax, J)) for q in v])
