# Диск 22" M с двойными спицами (742 M): точёные «лезвия» с канавкой, окрашенные рёбра к ступице, боковины в две грани.
# Размеры сняты с одного снимка по пятикратной симметрии. Оси и общие детали как в alloy.py, мм. Числа для половины группы (ось группы вверх) или окна.
import numpy as np, shapely, lib as L, emblem, alloy as A
from alloy import rot, arc, side, wall, turned, unit, place, lip
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
DEPS = ('emblem', 'alloy')
TAKES = A.TAKES
F = 296.7
DP = CubicSpline([60, 100, 110, 140, 180, 220, 260, 280, 310], [-3.6, -2.7, -2.5, -1.7, -.6, .4, 1.0, 1.2, 1.2])     # точёная плоскость
def body(deep):
    """окрашенный верх: конус ступицы, излом на радиусе 91, дальше почти плоско"""
    q = lambda r: deep*np.interp(r, [28, 45, 59, 91, 110, 180], [1, .97, .86, .34, .16, 0]); return lambda r: -4.9-.5*1.3*np.logaddexp(0, (91-np.asarray(r, float))/1.3)-q(r), q
# окно между группами, ось окна вверх: лицевая кромка | излом боковины | нижняя кромка; от ступицы к ободу
B = [((0, 40.5), (0, 41., -33.5), (0, 41.5, -38)), ((8, 41.2), (7.6, 41.8, -33.7), (7.2, 42.3, -38)), ((15, 44.2), (13.8, 45.3, -34), (13.2, 45.8, -38)), ((18.5, 50.6), (17.4, 51.2, -34), (16.9, 51.5, -38)), ((23.4, 60.6), (18.9, 59.5, -34.2), (18.3, 59.5, -38)), ((29.5, 73.1), (18.6, 72, -33.4), (15.6, 73, -37)), ((35.5, 85.4), (20.4, 86, -31.2), (16.2, 86, -36)), ((40, 93), (24, 95, -29.4), (15.8, 97, -57)), ((45, 102), (29.6, 106, -27.6), (24.2, 102.8, -56.5)), ((50.3, 111.8), (37.4, 118.7, -26), (33.4, 119, -48.5)),
     ((49.7, 139.6), (45.9, 139.9, -21), (45.1, 140.3, -42)), ((60.5, 163.5), (58.0, 164.7, -18.5), (56.0, 166, -35)), ((83, 213.4), (80.2, 214.6, -13.2), (77.4, 215.8, -28)), ((106.2, 265.2), (103.2, 265, -5.6), (99.4, 264.6, -13.5))]
# долина между рёбрами одной группы и окно за ней, ось группы вверх: лицевая кромка | нижняя кромка
V = [((0, 53.2), (0, 54.2, -28)), ((4.6, 54.6), (3.9, 55.4, -28)), ((7.3, 59), (6.1, 60, -28.2)), ((8.0, 75), (6.4, 75, -29)), ((8.7, 91), (6.7, 91, -30)), ((10.1, 110.5), (7.4, 110.5, -31.5)), ((16.0, 157.6), (11.8, 157, -36)), ((28.3, 171.3), (24.6, 173.5, -34)), ((31.5, 186), (28.4, 187, -30)), ((38.5, 232), (35.0, 232, -25)), ((46, 283), (42.2, 283, -14))]
NOSE = [(27.6, 123), (25.2, 120.3), (18, 112.2), (16.2, 110), (14.6, 109.2), (12.7, 109.7), (11.4, 110.9), (10.8, 112.6), (10.2, 115.2)]
G1 = [(19.2, 130), (31, 150.5), (33.5, 160), (37.5, 185), (58.4, 297.4)]; G2 = [(22.8, 128.3), (35.3, 145), (38.2, 160), (43, 185), (63.8, 297.4)]      # канавка в лезвии
def nose():
    """граница точёной плоскости у носка лезвия: гладкая линия, (расстояние со знаком: в сторону ступицы плюс)"""
    n = gaussian_filter1d(np.vstack([np.linspace(a, b, 12, endpoint=False) for a, b in zip(NOSE[:-1], NOSE[1:])]+[[NOSE[-1]]]), 2., axis=0, mode='nearest'); S = LineString(n); box = Polygon(np.vstack([n, [(-60, 115.2), (-60, 0), (60, 0), (60, 123)]]))
    return n, lambda p: shapely.distance(S, shapely.points(p))*np.where(shapely.contains_xy(box, p[:, 0], p[:, 1]), 1, -1)
RAMP = PchipInterpolator([-9, 0, .3, 1.6, 2.9, 3.4, 9], [0, 0, .06, .5, .94, 1, 1])
def curves(T, sg, n):
    """станции -> гладкие линии с одним параметром: от левого угла у обода через ось к правому; sg: скругление изломов каждой линии, мм"""
    f = np.array([t[0] for t in T], float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; w = np.linspace(0, u[-1], n); h = w[1]; R = []
    for k in range(len(T[0])):
        q = np.array([t[k] for t in T], float); e = np.stack([np.interp(w, u, c) for c in q.T], 1); m = e[::-1].copy(); m[:, 0] *= -1; e = np.vstack([m[:-1], e]); p = 40; a, b = e[0]-e[1], e[-1]-e[-2]; i = np.arange(1, p+1)[:, None]
        e = np.vstack([(e[0]+a*i)[::-1], e, e[-1]+b*i]); R.append(gaussian_filter1d(e, sg[k]/h, axis=0)[p:-p])
    return R
def loop(q, R, z, cut, na=80, m=8, i1=36):
    """замкнутый ряд стенки: длинная кромка q (n, 3) и дуга обода радиуса R на высоте z, углы скруглены; номера точек общие для всех рядов"""
    def end(q):
        a = unit(q[0]-q[1]); e = np.vstack([q[0]+a*np.linspace(40, .5, 60)[:, None], q]); r = np.hypot(e[:, 0], e[:, 1]); k = np.where((r[:-1] > R) & (r[1:] <= R))[0][-1]; t = (r[k]-R)/(r[k]-r[k+1]); c = e[k]+(e[k+1]-e[k])*t; e = np.vstack([c, e[k+1:]])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e[:, :2], axis=0), axis=1))]; j = len(e)-len(q)+i1; w = np.linspace(cut, s[j], i1+1); return np.stack([np.interp(w, s, v) for v in e.T], 1), np.degrees(np.arctan2(c[1], c[0]))
    l, al = end(q); r, ar = end(q[::-1]); long = np.vstack([l, q[i1+1:-i1-1], r[::-1]]); dc = np.degrees(cut/R); a = np.c_[arc(R, ar+dc, al-dc, na), np.full(na, z)]; out = []
    for s, t in ((long, a), (a, long)):
        out.append(s); p, q0 = s[-1], t[0]; u, v = unit(s[-1, :2]-s[-2, :2]), unit(t[1, :2]-t[0, :2]); h = np.linalg.solve(np.c_[u, v], (q0-p)[:2])[0]; o = np.r_[p[:2]+u*h, (p[2]+q0[2])/2]; w = np.sqrt(max((1+u@v)/2, .02)); x = np.linspace(0, 1, m+2)[1:-1, None]; out.append(((1-x)**2*p+2*w*x*(1-x)*o+x*x*q0)/((1-x)**2+2*w*x*(1-x)+x*x))
    return np.vstack(out)
FR = [.30, .62, .92]                                                                            # доли от кромки до излома
def rows(f, m, d, b, z0, R, zR, cut):
    """десять рядов стенки окна: кромка, фаска (на лезвии шире), грань до излома, грань до низа"""
    out = []; ro = [0, .35, 2., 4., 7., 10.1, 13.1, 14.6, 18.1, 21.6]; rz = [0, -.12, -.95, -2.1, -4., -6., -7.9, -9.5, -14.6, -19.7]; o3, z3 = 1.2*(1-b)+2.6*b, 1.7*(1-b)+3.7*b; q3 = np.c_[side(f, 1.)*o3[:, None]+f*(1-o3)[:, None], z0-z3]
    for j in range(10):
        if j < 4: o = [0*b, .2+.1*b, .7*(1-b)+1.9*b, o3][j]; z = z0-[0*b, .12+.1*b, .7*(1-b)+2.2*b, z3][j]; q = np.c_[side(f, 1.)*o[:, None]+f*(1-o)[:, None], z]
        elif j < 7: q = q3+(m-q3)*FR[j-4]
        else: q = m+(d-m)*[.10, .55, 1.][j-7]
        out.append(loop(q, R-ro[j], zR+rz[j], cut[j]))
    return out
def smooth(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def lift(D, z): D = dict(D); P = D['P'].copy(); r = np.hypot(P[..., 0], P[..., 1]); g = (z(r+.05)-z(r-.05))/.1; N = unit(np.stack([-g*P[..., 0]/r, -g*P[..., 1]/r, np.ones_like(r)], -1)); P[..., 2] = P[..., 2]+z(r); D['P'], D['N'] = P, N; return D
def m22(car, O, ic):
    for ax, J, deep in (('F', 9.5, 0.), ('R', 10.5, 6.7)):
        DS, q = body(deep); low = lambda e: np.c_[e[:, :2], e[:, 2]-q(np.hypot(e[:, 0], e[:, 1]))*1.]; W = -(J*25.4+28); nb, nv = 230, 180; nl, nd = nose(); painted = lambda p: RAMP(np.clip(nd(np.c_[np.abs(p[:, 0]), p[:, 1]]), -8, 8)); ztop = lambda p: (lambda w, q_: DP(q_)*(1-w)+DS(q_)*w)(painted(p), np.hypot(*p.T)); tog = lambda p: np.where(p[:, :1] > 0, rot(p, 36), rot(p, -36))
        bf, bm, bd = curves(B, (1.5, 3., 2.8), nb); bm, bd = low(bm), low(bd); vf, vd = curves(V, (1.4, 3.), nv); vd = low(vd); z0 = ztop(vf); zb = ztop(tog(bf)); vm = np.c_[vf+(vd[:, :2]-vf)*.5, z0+(vd[:, 2]-z0)*.5]
        cut = [3.8, 3.8, 3.6, 3.4, 3.2, 3., 2.8, 2.8, 3., 3.2]; RB = rows(bf, bm, bd, 1-painted(tog(bf)), zb, 286.8, float(DP(285)), cut); RV = rows(vf, vm, vd, 1-painted(vf), z0, 287., float(DP(287)), cut); T = {k: [] for k in ('rim_face', 'rim_orbit', 'rim_dark', 'bolt', 'rubber', 'steel', 'brass')}
        wb, wv = Polygon(RB[0][:, :2]).buffer(0), Polygon(RV[0][:, :2]).buffer(0); wb_ = lambda a: Polygon(rot(np.array(wb.exterior.coords), a)); s = Polygon(np.vstack([[(0, 0), (62, 0), (62, 123)], nl, (nl*[-1, 1])[::-1], [(-62, 123), (-62, 0)]])); ro = lambda P, a: Polygon(rot(np.array(P.exterior.coords), a)); sec = Polygon([(0, 0), (-104.6, 144), (104.6, 144)]); s = s.intersection(sec); hub = unary_union([ro(s, -72*k) for k in range(5)]+[Polygon(L.circle(60, 90))]); band = LineString(nl).buffer(3.45).intersection(Polygon(np.vstack([nl, [(6, 100), (30, 100)]])).buffer(0)).difference(wb_(-36)).difference(wv); win = unary_union([ro(wb, -72*k-36) for k in range(5)]+[ro(wv, -72*k) for k in range(5)])
        g = L.rnd(np.array(G1+G2[::-1]), [1.6, 6, 6, 12, .3, .3, 12, 6, 6, 1.6], 7); g = L.resample(L.ccw(g), 1.6, True); gr = [turned2(g, -72*k, s) for k in range(5) for s in (1, -1)]
        face = Polygon(L.circle(294.4, 480)).difference(win).difference(hub).difference(unary_union([Polygon(x).buffer(0) for x in gr])); bands = unary_union([ro(Polygon(np.array(band.exterior.coords)*[sg, 1]), -72*k) for k in range(5) for sg in (1, -1)]); paint = Polygon(L.circle(130, 200)).intersection(hub).difference(win).difference(Polygon(L.circle(28.5, 96))).difference(bands)
        for P in (face.geoms if hasattr(face, 'geoms') else [face]):
            if P.area > 30: T['rim_face'].append(A.turnface(np.array(P.exterior.coords)[:-1], [np.array(h.coords)[:-1] for h in P.interiors], DP))
        for P in (paint.geoms if hasattr(paint, 'geoms') else [paint]):
            if P.area > 30: T['rim_orbit'].append(lift(L.gridfill(np.array(P.exterior.coords)[:-1], [np.array(h.coords)[:-1] for h in P.interiors], 2.5), DS))
        fl = A.flange(DP, 294.4, F); zf = fl[-1, 1]-4.3; ag = [np.degrees(np.arctan2(p[0], p[1])) for p in (np.array(G1[-1]), np.array(G2[-1]))]; T['rim_orbit'] += [L.revolve(np.vstack([fl[:-4], [(F, zf)]]), 240, 30), L.revolve(np.array([(265.0, -18.2), (268.4, -21), (269.6, -24), (269.6, -28.6), (268.2, -30.6), (263, -34.4), (252, -42.6), (247, -48), (245, -55), (244.4, -66), (244.4, W+172), (248, W+162), (260, W+140), (265, W+122), (267, W+106), (267.6, W+26), (273, W+14), (F-7, W+8), (F-2.5, W+4.5), (F-.6, W+2)]), 240, 22, out=None)]; ped = np.vstack([[(F, zf)], fl[-4:]])
        for k in range(5): T['rim_face'] += [L.revolve(ped, 24, 30, 90-72*k-ag[0], 90-72*k+ag[0]), L.revolve(ped, 48, 30, 90-72*k-72+ag[1], 90-72*k-ag[1])]
        for x in gr:                                                                             # канавка: стенки и дно
            i = lambda d: L.inset(L.ccw(x), d); zz = lambda p, h: np.c_[p, DP(np.hypot(*p.T))-h]; c = np.array(x).mean(0); D = L.loft([zz(i(0), 0), zz(i(.25), .35), zz(i(.5), 3.6), zz(i(1.0), 4.2)], soft=(1, 2)); sk = L.gridfill(i(1.0), (), 4.); e = unit(c); T['rim_orbit'] += [trim(q_, np.r_[e, 0], 296.55) for q_ in (inward(D, x), lift(sk, lambda r: DP(r)-4.2))]
        bn = L.gridfill(np.array(band.exterior.coords)[:-1], (), .7); q_ = bn['P'][..., :2].reshape(-1, 2); e = .04; zz = ztop(q_); N = unit(np.c_[(ztop(q_-[e, 0])-ztop(q_+[e, 0]))/(2*e), (ztop(q_-[0, e])-ztop(q_+[0, e]))/(2*e), np.ones(len(q_))]); bn['P'] = np.c_[q_, zz].reshape(bn['P'].shape); bn['N'] = N.reshape(bn['P'].shape)      # скос носка лезвия
        web = lambda x, y: -35.2-1.95*.8*np.logaddexp(0, (np.asarray(y)-86.5)/.8)-q(np.hypot(x, y)); seat = -84.3-deep; sd = bd[len(bd)//2:]; p = sd[(np.arange(len(sd)) < 90) & (sd[:, 1] < 74.5), :2]; p = p[:np.argmax(p[:, 1])+1]
        pk = L.resample(np.vstack([p, [(9.6, 76.6), (5., 78.0), (0, 78.4), (-5., 78.0), (-9.6, 76.6)], (p*[-1, 1])[::-1][:-1]]), 1.6, True); j = np.argmax(p[:, 1]); yw = np.linspace(75, 97, 16); hw = np.full(16, 20.5); w = np.vstack([np.c_[hw, yw], [(x, 98.6) for x in np.linspace(19, -19, 21)], np.c_[-hw, yw][::-1]]); w = Polygon(w).buffer(0).union(Polygon(pk).buffer(3.4)).buffer(.8).buffer(-.8); w = np.array(w.exterior.coords)[:-1]
        pin = lambda z, k: np.c_[pk*[k, k]+[0, 57*(1-k)], np.full(len(pk), z)]; wm = float(web(0, 57.)); floor = lambda x, y: np.interp(np.hypot(x, y), [54, 75, 91, 110, 160], [-25.4, -26, -27, -28.4, -32.5])-q(np.hypot(x, y))
        e = vd[len(vd)//2:]; e = e[e[:, 1] < 152]; fp = np.vstack([e[:, :2]+[1.5, -.6], [(x, 155.5-1.5*(x/12)**2) for x in np.linspace(12.5, -12.5, 11)], (e[:, :2]*[-1, 1]+[-1.5, -.6])[::-1][:-1]]); fp = np.array(Polygon(fp).buffer(0).exterior.coords)[:-1]; hl = L.circle(4.3, 32, (0, 59.2))
        for k in range(5):
            t = -72*k; T['rim_orbit'] += [turned(wall(RB, (0, 160)), t-36), turned(wall(RV, (0, 200)), t), turned(L.drape(L.plate(L.dense(w, 4.), 0, -16, 2.2, [pk], 1.3, 1.8, hz0=-7.), web, 1e-2), t-36), turned(L.drape(L.plate(L.dense(L.ccw(fp), 3.), 0, -9, 1.6, [hl], .5, 3., hz0=-3.), floor, 1e-2), t)]
            T['rim_orbit'] += [turned(bn, t), turned(L.mirror(bn, 0), t)]
            zh = float(floor(0, 59.2)); T['rim_dark'] += [turned(wall([pin(wm-3., 1.025), pin(wm-20, 1.), pin(seat+3, .975), pin(seat, .93), pin(seat-.1, .05)], (0, 57)), t-36), turned(L.put(L.facing(L.revolve(np.array([(4.3, zh-1.5), (4.2, zh-16), (0, zh-16.5)]), 28, 30, out=None), lambda P: -P*[1, 1, 0]+[0, 0, .1]), (np.array([0, 59.2, 0]), np.eye(3))), t)]
            T['bolt'] += [turned(L.put(d, (np.array([0, 56, 0]), np.eye(3))), t-36) for d in A.bolt(seat, k == 2)]
        pad = -(J*12.7+14-dict(F=37, R=43)[ax]); T['rim_dark'].append(L.revolve(np.array([(82, web(0, 78)-12), (79, web(0, 78)-22), (76, pad+3), (75, pad)]), 120, 30)); z1 = float(DS(28.5)); T['rim_dark'] += [L.facing(L.revolve(np.array([(28.5, z1), (28.2, z1-.8), (28., z1-9), (0, z1-9)]), 96, 30, out=None), lambda P: -P*[1, 1, 0]+[0, 0, 5])]
        for g_, v in plaque().items(): T.setdefault(g_, []).extend(L.put(d, L.F((0, 37.6, float(DS(37.6))-.2), (-1, 0, 0), (0, -.894, -.447))) for d in v)
        T = {g_: [turned(d, 180) for d in v] for g_, v in T.items()}                             # группа со знаком M смотрит вниз
        for g_, v in A.valve(268., -24, 90, n=32).items(): T['steel' if g_ == 'brass' else g_] += v
        for g_, v in A.cap(27.4).items(): T.setdefault(g_, []).extend(L.put(d, (np.array([0, 0, z1-.8]), np.eye(3))) for d in v)
        for left in (True, False):
            n_ = 'Wheel22_%s%s' % (ax, 'L' if left else 'R'); O.piv[n_] = (A.AX[ax][0], (-1 if left else 1)*A.AX[ax][1], A.HZ)
            for g_, v in T.items():
                if v: O.add(n_, g_, *[place(d, ax, left, lip(ax, J)+A.ET22[ax]) for d in v])
def trim(D, d, v):
    """отрезать всё, что дальше v вдоль d"""
    D = L.cut(D, 0, [v], d); k = D['P'].mean(1)@d < v; return {q: D[q][k] for q in ('P', 'N', 'uv')}
def turned2(p, a, s): p = np.array(p)*[s, 1]; return rot(p, a)
def inward(D, x):
    """лицом внутрь узкого контура x"""
    from shapely.geometry import Point; P = D['P']; c = P.mean(1); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); n = unit(n); k = np.argsort(-np.abs(np.hypot(n[:, 0], n[:, 1])))[:40]; q = Polygon(x).buffer(0); s = sum(1 if q.contains(Point(*(c[i, :2]+n[i, :2]*.6))) else -1 for i in k); return L.orient2(D, s) if hasattr(L, 'orient2') else flip(D) if s < 0 else D
def flip(D): D = dict(D); D['P'], D['N'] = D['P'][:, ::-1], -D['N'][:, ::-1]; D['uv'] = D['uv'][:, ::-1]; return D
def plaque():
    """табличка M: хромовая рамка, чёрное поле, полосы и буква"""
    k = .22; w, h = 10.8, 6.6; f = lambda a, b: L.rnd(np.array([(-a-k*b, -b), (a-k*b, -b), (a+k*b, b), (-a+k*b, b)]), .7, 5); R = dict(chrome=[L.slab(f(w, h), 1.5, -2.5, .45, 3, [f(w-1.1, h-1.0)])], black=[L.flat(f(w-1., h-.9), .7)])
    for g, d in emblem.mlogo(7.4, .35, .05).items(): d['P'] = d['P']+np.array([0, 0, .7]); R[g] = [d]
    return R
