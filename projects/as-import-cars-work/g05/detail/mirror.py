# Корпус камеры и датчиков у лобового стекла и безрамочное зеркало. Объём и контуры из CAD BMW, прорези, площадка и наклон зеркала сняты с фото 3, 4, 5, 8.
import numpy as np, shapely, lib as L, ohc
from shapely.geometry import Polygon, LineString
from roof import put, lay, pl, side, spl, sm, buf
TAKES = (836, 847, 848, 869); DEPS = ('roof', 'ohc')
m = .001; A = lambda *p: np.array(p, float); U_ = lambda P: L.unit(np.asarray(P, float))
# половины контуров, мм: u к водителю, v вперёд (x = -v), z вверх
PL = A((0, -1113), (100, -1113), (107, -1111.5), (110.6, -1106), (111.2, -1094), (110.2, -1060), (108.6, -1020), (107.4, -1004), (103, -997), (93, -992.5), (78, -989.2), (60, -987), (46, -985.6), (30, -985), (0, -985))
SL = [[(79, -1096.5), (84.6, -1088.5), (87.3, -1080), (90, -1052)], [(67.5, -1096), (75.2, -1086.5), (78.6, -1077.5), (82.5, -1045.5)], [(55.5, -1096), (65.5, -1084.5), (69.7, -1075.5), (75.3, -1039.5)]]
FN = [[(7.8, -1081), (8.4, -1064), (10.4, -1055.5), (16.6, -1045)], [(0, -1081.5), (0, -1064), (0, -1055), (0, -1045.5)]]
RID = A((47, -1120), (47, -1090), (49, -1078), (52.5, -1064), (59, -1042), (66, -1012), (72, -985))
SHD = A((43.4, 1534), (43.4, 1520), (42.8, 1509), (41.2, 1498), (38.4, 1486), (33.8, 1472.5), (27, 1459.5), (18, 1449), (9, 1443), (0, 1441))
WZ = lambda x: 1527+.567*(x-1000)                # нижняя поверхность лобового стекла у корпуса, мм
half = lambda P: np.vstack([P, (P[::-1]*[-1, 1])[1:-1]])
def heights(car):
    """высоты BMW: поле с прорезями и средняя площадка, гладкие квадратичные поверхности"""
    sk = L.Skin(car.smooth(836, 848, k=3)); f = []
    for u0, u1, v0, v1 in ((68, 98, -1104, -1006), (0, 34, -1076, -1030)):
        q = [(u*g, v, p[2]*1e3) for u in np.linspace(u0, u1, 7) for g in (1, -1) for v in np.linspace(v0, v1, 12) for p, n in [sk.ray(A(-v*m, -u*g*m, 1.2), A(0, 0, 1))] if p is not None]; q = np.array(q); B = lambda u, v: np.stack([np.ones_like(u), (v+1050)/50, ((v+1050)/50)**2, (u/60)**2], -1); k = np.linalg.lstsq(B(q[:, 0], q[:, 1]), q[:, 2], rcond=None)[0]; f.append((lambda k: lambda u, v: B(np.asarray(u, float), np.asarray(v, float))@k)(k))
    rid = lambda v: np.interp(v, RID[:, 1], RID[:, 0]); zs, zp = f
    def H(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a = np.abs(u); t = np.clip((-v-1085.5+(a/47)**2*1.5)/14.5, -.3, 1.3); r = .09; soft = lambda q: (lambda k: np.where(np.abs(k) >= r, np.maximum(k, 0), (k+r)**2/(4*r)))(q); wd = 3.8+16*sm((v+1014)/16); w = sm((rid(v)-a+wd/2)/wd)*(1-(soft(t)-soft(t-1))); s = zs(u, v); return -(s+(np.minimum(zp(u, v), s-2)-s)*w)
    return H
def strip(P, w0, w1, r=1.):
    """прорезь: полоса переменной ширины вдоль оси"""
    q = spl(A(*P), 40); t = np.linspace(0, 1, 40); T = L.unit(np.gradient(q, axis=0)); n = np.c_[-T[:, 1], T[:, 0]]; w = (w0+(w1-w0)*t)[:, None]/2; return L.ccw(L.rnd(np.vstack([(q+n*w)[::3], (q-n*w)[::-3]]), [r if i in (0, 13, 14, 27) else 0 for i in range(28)], 4)) if len(q[::3]) == 14 else None
def housing(car, O):
    H = heights(car); o = 'Camera_Cover'; out = L.ccw(L.resample(spl(np.vstack([half(PL), half(PL)[:1]]), 900)[:-1], 2.5, True)); holes = [side(q, g) for P in SL for q in [strip(P, 3.1, 2.3)] for g in (1, -1)]+[side(strip(FN[0], 2.6, 3.0), g) for g in (1, -1)]+[strip(FN[1], 2.4, 2.6)]
    bv = lambda p: np.where(p[:, 1] < -1109, .5, np.where(np.abs(p[:, 0]) > 101, 9., 6.)); from scipy import ndimage as nd; bev = lambda p: nd.gaussian_filter1d(bv(p), 5, mode='wrap')
    rid = lambda v: np.interp(v, RID[:, 1], RID[:, 0]); vv = np.linspace(-1107, -994, 70); e = 2.6; bx = lambda D: {k: v for k, v in lay(D, H).items() if k in 'PN'}; uu = np.linspace(-44, 44, 45)
    r0, r1 = np.c_[rid(vv)-e, vv], np.c_[rid(vv)+e, vv]; f0 = np.c_[uu, np.full(45, -1083.)]; f1 = np.c_[uu, np.full(45, -1104.)]; band = [L.ccw(np.vstack([r0, r1[::-1]])*[g, 1]) for g in (1, -1)]; rear = shapely.unary_union([Polygon(b_).buffer(.02) for b_ in band]+[shapely.box(-44.4, -1104, 44.4, -1083)]); cut = L.ccw(L.dedup(np.array(rear.exterior.coords)[:-1], .3))
    O.add(o, 'cover', bx(L.plate(out, 0, -14, bev, [L.dense(h, 1.5) for h in holes]+[L.dense(cut, 2.2)], lambda p: np.where(len(p) > 150, .001, .35)*np.ones(len(p)), 2.6, 6, -3.2)))
    for g in (1, -1): t = np.linspace(0, 1, 15)[:, None, None]; t = np.r_[-.12, np.linspace(0, 1, 15), 1.12][:, None, None]; w3 = np.r_[-1107.9, vv, -993.2]; Q = (np.c_[rid(w3)-e, w3]*(1-t)+np.c_[rid(w3)+e, w3]*t)*[g, 1]; O.add(o, 'cover', bx(L.facing(L.surf(np.dstack([Q, 0*Q[..., 0]-.02])), (0, 0, 1))))
    r = np.r_[-.7, 0, 1.2, 1.9, 2.5, 3.1, 3.7, 4.4, np.linspace(5.6, 14.4, 6), 15.6, 16.3, 16.9, 17.5, 18.1, 18.8, 21, 21.7]; uu = np.linspace(-45, 45, 60); Q = np.stack(np.broadcast_arrays(uu[None], -1083-r[:, None], -.02), -1); O.add(o, 'cover', bx(L.facing(L.surf(Q), (0, 0, 1))))
    for g in (1, -1): O.add(o, 'black', lay(L.gridfill(L.dense(side(A((50, -1101), (97, -1101), (97, -1012), (66, -1012)), g), 5), (), 5., -9.), H))
    O.add(o, 'black', lay(L.gridfill(L.dense(L.ccw(A((-24, -1086), (24, -1086), (24, -1024), (-24, -1024))), 5), (), 5., -9.), H))
    # боковые стенки до лобового стекла и чёрный уплотнитель
    k = np.array([(abs(p[0]) > 44) and p[1] > -1112 for p in out]); mm, kk = L.vn2(out); n = L.unit(mm)
    for g in (1, -1):
        q = k & (out[:, 0]*g > 0); p, nn, b = out[q], n[q], bev(out)[q]; s = np.argsort(np.arctan2(p[:, 1]+1050, (p[:, 0]*g-60))); p, nn, b = p[s], nn[s], b[s]; h0 = H(*p.T)-b; h1 = np.minimum(-WZ(-p[:, 1])-1.5, h0-1.); dl = np.minimum((h0-h1)*.25, 10.); X = np.array([np.c_[p+nn*(dl*(t-.22*(1-np.exp(-t/.22)))/(1-.22))[:, None] if t > 0 else p, h0*(1-t)+h1*t] for t in (-.02, 0, .08, .2, .35, .5, .65, .8, .92, 1.)])
        O.add(o, 'cover', put(L.facing(L.surf(X), lambda P, g=g: np.c_[P[:, 0]-60*g, P[:, 1]+1050, 0*P[:, 0]]))); E = X[-1]; Y = np.array([E+np.c_[nn*a, np.full(len(E), h)] for a, h in ((-.4, .6), (.5, .2), (.7, -.8), (.7, -5))]); O.add(o, 'rubber', put(L.facing(L.surf(Y), lambda P, g=g: np.c_[P[:, 0]-60*g, P[:, 1]+1050, 0*P[:, 0]])))
def back():
    """задняя грань шейки: x(u, z), мм"""
    from scipy.interpolate import CubicSpline
    zz = np.linspace(1430, 1545, 47); cs = CubicSpline(zz, __import__('scipy.ndimage').ndimage.gaussian_filter1d(np.interp(zz, [1435, 1450, 1460, 1470, 1480, 1490, 1500, 1511, 1540], [990, 995, 998, 1001, 1004.2, 1008, 1012.6, 1018.6, 1036]), 2.2)); return lambda u, z: cs(z)-11.5*(np.abs(u)/36.)**2.2
def neck(O):
    """шейка: щит с задней гранью и мягким ребром, боковины до стекла; оси: u, z, высота = x"""
    o = 'Camera_Cover'; P = L.ccw(L.resample(np.vstack([spl(SHD, 60), (spl(SHD, 60)[::-1]*[-1, 1])[1:]]), 2.5)); f = back(); to = lambda X: np.stack([X[..., 2]*m, -X[..., 0]*m, X[..., 1]*m], -1)
    def pt(D): D = {k: v for k, v in D.items() if k in 'PN'}; D['P'] = to(D['P']); D['N'] = np.stack([D['N'][..., 2], -D['N'][..., 0], D['N'][..., 1]], -1); return D
    face = pt(L.drape(L.plate(P, 0, -9, lambda p: np.where(p[:, 1] > 1532, .5, 7.5), (), None, 3., 6), f, 1e-2)); O.add(o, 'cover', L.facing(face, lambda q: q-A(.95, 0, 1.50)))
    k = P[:, 1] < 1530; Q = P[k]; Q = Q[np.argsort(np.arctan2(Q[:, 0], -(Q[:, 1]-1545)))]; e = 7.5; d = .5; gu, gz = (f(Q[:, 0]+d, Q[:, 1])-f(Q[:, 0]-d, Q[:, 1]))/(2*d), (f(Q[:, 0], Q[:, 1]+d)-f(Q[:, 0], Q[:, 1]-d))/(2*d); S = np.c_[Q, f(*Q.T)]-L.unit(np.c_[-gu, -gz, np.ones(len(Q))])*e; z, a = Q[:, 1], np.abs(Q[:, 0]); s = sm((1492-z)/26); xw = 1000+(z-1527)/.567; tip = A(917.5, 1480); xe = xw*(1-s)+tip[0]*s; E = np.c_[np.sign(Q[:, 0])*np.minimum(a, np.interp(xe, [918, 930, 945, 965, 985], [28, 32, 36.5, 40, 43])), z*(1-s)+tip[1]*s, xe]; C = np.c_[Q[:, 0], z*(1-s)+(z-2.5)*s, (S[:, 2]+E[:, 2])/2*(1-s)+950*s]
    X = np.array([S*(1-t)**2+C*2*t*(1-t)+E*t*t for t in np.r_[-.01, np.linspace(.01, 1, 16)]]); D = L.surf(X); D = L.facing(pt(D), lambda q: q-A(.965, 0, 1.495)); O.add(o, 'cover', D); n2 = np.c_[Q[:, 0]/43, (z-1500)/60, 0*z]; Y = np.array([X[-1]+n2*a+A(0, 0, -h) for a, h in ((.0, -.3), (.9, .3), (1., 3.5))]); fd = sm((E[:, 2]-921)/14)[None, :, None]; Y = X[-1][None]+(Y-X[-1][None])*np.concatenate([fd, fd, .25+.75*fd], 2); O.add(o, 'rubber', L.facing(pt(L.surf(Y)), lambda q: q-A(.965, 0, 1.495)))
    return to
def fillet(car, O):
    """мягкий переход от площадки к шейке"""
    H = heights(car); f = back(); u = np.linspace(-39, 39, 42); r = 12.; x = np.full(42, 1016.)
    for _ in range(30): x = .5*x+.5*f(u, -H(u, -x))                       # линия встречи площадки и шейки
    z = -H(u, -x); P0 = np.c_[u, -(x+r), H(u, -(x+r))+.03]; P2 = np.c_[u, -(f(u, z-r)+.03), -(z-r)]; d0, d2 = np.c_[0*u, 0*u+1, H(u, -(x+r)+1)-H(u, -(x+r))], np.c_[0*u, -(f(u, z-r+1)-f(u, z-r)), 0*u-1]
    k = np.array([np.linalg.lstsq(np.c_[a_[1:], -b_[1:]], (q2-q0)[1:], rcond=None)[0][0] for a_, b_, q0, q2 in zip(d0, d2, P0, P2)]); C = P0+d0*k[:, None]; X = np.array([P0*(1-t)**2+C*2*t*(1-t)+P2*t*t for t in np.linspace(0, 1, 12)]); O.add('Camera_Cover', 'cover', put(L.facing(L.surf(X), A(0, -.6, .8))))
# ---- зеркало: контур стекла BMW, положение и размер подобраны по фото 3, 4, 5
GL = A((0, 32.8), (16.7, 32.8), (60, 31.4), (102.2, 27.6), (109, 25.8), (111.6, 23.7), (116.7, 11.4), (119.4, 2.2), (122.3, -15.1), (121.9, -17.6), (120.8, -19.4), (119.2, -20.7), (106.9, -22.9), (84.6, -24.5), (47, -25.9), (14.1, -26.4), (0, -26.4))
C0, N0, BALL = A(1.0478, -.0123, 1.4644), U_((.9545, -.288, -.0775)), A(1.003, 0, 1.4795); V0 = U_(A(.09, .028, .995)-N0*(A(.09, .028, .995)@N0)); U0 = np.cross(V0, N0); MF = (C0, np.array([U0, V0, N0]))
def glass(O):
    p = np.array(Polygon(half(GL)*1.08).buffer(-9, join_style=1).buffer(9, quad_segs=10).exterior.coords)[:-1]; p = L.ccw(L.resample(np.vstack([spl(np.vstack([p, p[:1]]), 500), ]), 2., True)); off = lambda d: L.ccw(np.array(Polygon(p).buffer(d, quad_segs=6).exterior.coords)[:-1]); W = lambda D: L.put({k: (v*m if k == 'P' else v) for k, v in D.items() if k in 'PN' or k == 'uv'}, MF); o = 'Mirror_Inside'
    O.add(o, 'mirror', W(L.flat(off(-2.6), 0., ()))); ring = lambda rows, mat, soft=True: O.add(o, mat, W(L.facing(L.surf(np.array([np.c_[at(d), np.full(NP, h)] for d, h in rows]), cu=False, cv=True), lambda q: np.c_[q[:, :2], 0*q[:, 0]+.0] if rows[0][1] < -.7 else np.c_[q[:, :2]*.02, 0*q[:, 0]+1])))
    NP = 260; base = L.resample(np.vstack([p, p[:1]]), 1.)[:-1]; mm, kk = L.vn2(base); nn = L.unit(mm); s = np.linspace(0, len(base), NP, endpoint=False).astype(int); base, nn = base[s], nn[s]; at = lambda d: base+nn*d
    ring([(-2.6, 0), (-2.2, -.03), (-1.4, -.28), (-.5, -.8), (-.1, -1.4)], 'glass_black'); ring([(-.1, -1.4), (0, -2.), (0, -3.1), (-.3, -3.5), (-1.4, -3.6)], 'glass_black'); ring([(-1.4, -3.4), (-1.5, -4.4)], 'black'); ring([(-1.5, -4.1), (-.5, -4.2), (-.2, -4.6), (-.1, -8), (-.3, -11.7), (-.6, -12.1), (-1.5, -12.2)], 'satin_dark'); ring([(-1.5, -12.0), (-1.6, -12.9)], 'black')
    ring([(-1.6, -12.6), (-.9, -12.8), (-.6, -13.3), (-2.4, -17), (-4.4, -21), (-6.2, -24.2), (-8.6, -26.6), (-11.4, -27.9), (-15, -28.3)], 'mirror_back'); b = L.dedup(np.array(Polygon(at(-15)).buffer(0).exterior.coords)[:-1]); D = L.facing(L.flat(L.ccw(b), -28.3, ()), (0, 0, -1)); O.add(o, 'mirror_back', W(D))
    # кронштейн: шар на шейке, муфта с кольцом
    J = C0-N0*.0281; ax = U_(J+N0*.004-BALL); t, h = L.unit(np.cross(ax, A(0, 0, 1))), 0; F = (BALL, np.array([t, np.cross(ax, t), ax])); d = np.linalg.norm(J-BALL)*1e3+3
    def rev(prof, mat): O.add(o, mat, L.put({k: (v*m if k == 'P' else v) for k, v in L.revolve(prof, 48).items() if k in ('P', 'N', 'uv')}, F))
    rev([(13.4, -8), (13.6, 1.6), (13., 2.6), (12., 2.9)], 'plastic'); rev([(12., 2.6), (12.2, 3.), (12.2, 5.6), (11.8, 6.1), (10.8, 6.2)], 'satin_silver'); rev([(10.8, 6.), (10.6, d-3), (11.4, d-1.6), (11.6, d+1)], 'plastic')
def main(car, O, ic):
    housing(car, O); neck(O); fillet(car, O); glass(O); O.piv['Mirror_Inside'] = BALL
