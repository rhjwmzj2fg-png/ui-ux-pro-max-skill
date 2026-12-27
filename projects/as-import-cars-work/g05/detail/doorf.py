# Нижняя карта передней двери: лицо с плавной кромкой кармана (кромка снята с фото 3 на обеих дверях, форма = BMW 118) и рифлёная панель под динамиком (BMW 128, угол и губа по фото 3 и 11). Левая дверь; правая = зеркало.
import numpy as np, lib as L, doorb as B, spk, arm
from scipy.ndimage import gaussian_filter1d
m = .001; mm, bx, A_ = B.mm, B.bx, B.A_
G = L.F((1.2, -.76, .70), (-1, 0, 0), (0, 0, 1)); g = lambda P: np.array([((1.2-p[0])*1e3, (p[1]-.7)*1e3) for p in P])      # карта: вправо = вперёд, вверх, w = в салон
MOUTH = [(1.4210, .8665), (1.4149, .8570), (1.4050, .8405), (1.3940, .8212), (1.3835, .8008), (1.3715, .7805), (1.3565, .7640), (1.3375, .7515), (1.3120, .7415), (1.2850, .7345), (1.2590, .7285), (1.2290, .7215), (1.1970, .7145), (1.1590, .7060), (1.1300, .6995), (1.0990, .6930), (1.0645, .6860), (1.0300, .6800), (.9950, .6765), (.9600, .6785), (.9260, .6865), (.8985, .6990), (.8775, .7150), (.8650, .7330), (.8615, .7520), (.8640, .7720), (.8705, .7900), (.8790, .8045)]
BODY = [(.9005, .8550), (.9210, .9000), (.9265, .9125), (.7650, .9125), (.7500, .9000), (.7485, .8000), (.7450, .7000), (.7435, .6200), (.7480, .5800), (.7570, .5450), (.7720, .5100), (.7970, .4870), (.8250, .4735), (.8700, .4660), (1.0000, .4635), (1.3500, .4655), (1.4000, .4775), (1.4400, .4925), (1.4750, .5110), (1.5100, .5510), (1.5270, .5800), (1.5430, .6200), (1.5540, .6600), (1.5640, .7000), (1.5780, .7800), (1.5885, .8500), (1.5895, .8668), (1.4450, .8655)]
RB = [0, 0, 1.5, 2, 2, 60, 60, 60, 60, 60, 60, 60, 60, 60, 0, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 12, 2, 0]
RIM = [(1.42, -.736), (1.36, -.7312), (1.29, -.7295), (1.23, -.7290), (1.19, -.7285), (1.16, -.7275), (1.13, -.7255), (1.10, -.7222), (1.065, -.717), (1.03, -.7115), (.995, -.7085), (.96, -.7095), (.925, -.7175), (.90, -.729), (.88, -.742), (.865, -.753)]      # глубина чистой кромки кармана по нижней дуге (x, y)
def low(car, O, o='DoorF_L'):
    """лицо карты: пластина с мягкой кромкой кармана на сглаженной поверхности BMW, снаружи юбка до двери"""
    from shapely.geometry import Polygon, LineString, Point; from shapely import points, distance
    mo = L.spline(g(MOUTH), 170); bo = L.rnd(g(BODY), RB, 6); poly = L.ccw(L.dedup(np.r_[mo, bo], 1e-3)); Mb = Polygon(mo).buffer(5)
    M_ = np.array(MOUTH)[:25]; ex = [(*g([(x, np.interp(x, M_[::-1, 0], M_[::-1, 1]))])[0], (y+.76)*1e3) for x, y in RIM]
    f = B.field(car, (118,), lambda u, v, w: w > -26 and not Mb.contains(Point(u, v)), 1200., (13., 11.), (-395, 456, -240, 214), f=G, gs=5., extra=ex); d_ = lambda p, l: distance(points(p), l); lm = LineString(mo); lt = LineString(np.r_[mo[-1:], g(BODY)[:4]]); lk = LineString(np.r_[g(BODY)[-2:], mo[:1]])
    bev = lambda p: np.where(d_(p, lm) < .4, np.interp(p[:, 0], [-220, -190, -120, -40, 200, 290, 330], [2.4, 4.5, 8, 7.5, 8, 9.5, 7]), np.where((d_(p, lt) < .5) | (d_(p, lk) < .5), 1.2, 11.))
    D = L.put(mm(L.drape(L.plate(L.dense(poly, 3.5), 0, -22, bev, step=6., seg=6), f, 2e-2)), G); O.add(o, 'dash_low', bx(D))
    b = L.resample(np.array(LineString(np.r_[bo[3:-1]]).coords), 8.); w = f(b[:, 0], b[:, 1]); X = np.stack([np.c_[b, w-19.], np.c_[b, .5*(w-19.)-28.], np.c_[b, np.full(len(b), -57.)]]); O.add(o, 'dash_low', bx(L.facing(L.put(mm(L.surf(X)), G), lambda P: P-np.array([1.16, P[..., 1].mean(), .69])*1.)))
    return f
# рифлёная панель: рамка сетки динамика (spk.S)
S = spk.S; s2 = lambda P: np.array([((1.04-x)*1e3, (z-.945)*1e3) for x, z in P])
LIPF = [(1.2350, .8672), (1.2235, .8652), (1.2118, .8626), (1.1809, .8535), (1.1465, .8425), (1.1093, .8305), (1.0721, .8215), (1.0311, .8145), (.9942, .8100), (.9600, .8070), (.9250, .8052), (.9060, .8050), (.8935, .8072), (.8858, .8130), (.8852, .8215), (.8900, .8330), (.8946, .8425), (.9088, .8690), (.9218, .8940), (.9285, .9043)]
P122 = [(.86, -.7800, .8050), (.88, -.7782, .8019), (.90, -.7762, .7935), (.94, -.7724, .7873), (.98, -.7688, .7909), (1.02, -.7656, .8000), (1.06, -.7626, .8086), (1.10, -.7598, .8187), (1.14, -.7571, .8301), (1.18, -.7545, .8384), (1.22, -.7522, .8471), (1.26, -.7502, .8558), (1.30, -.7490, .8586), (1.34, -.7483, .8601), (1.40, -.7473, .8646), (1.45, -.7470, .8640)]      # верх стенки кармана BMW 122
ST = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def under():
    """нижняя кромка световой накладки: x, y, z сзади вперёд"""
    W = arm.Line(); Q = W.at(W.dic(arm.B2_)); k = (Q[:, 0] > 1.13) & (Q[:, 0] < 1.433); Q = Q[k]; return Q[np.argsort(-Q[:, 0])]
def low128(car):
    """нижняя панель под динамиком: контур, поверхность и фаска в рамке spk.S (мм)"""
    lp = L.spline(s2(LIPF), 140); Q = under(); q = Q[Q[:, 0] < 1.236]; bu, bv, bw = (1.04-q[:, 0])*1e3, (q[:, 2]-.945)*1e3, (q[:, 1]+.72)*1e3      # край накладки в рамке сетки
    t = np.gradient(np.c_[bu, bv], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nb = np.c_[-t[:, 1], t[:, 0]]; nb *= np.sign(nb[:, 1:2]); e = np.c_[bu, bv]+nb*3.6; e = e[(e[:, 1] < -41.2) & (e[:, 0] > lp[0, 0]+2)]; top = np.r_[[(-20., -40.7), (e[-1, 0]+2.5, -40.7)], e[::-6]]; poly = L.ccw(L.dedup(np.r_[lp, top], .05))
    f0 = B.field(car, (128,), lambda u, v, w: -150 < u < 140 and v > np.interp(u, *lp[lp[:, 0] < 150].T)+4 and v < -43, 20., (8., 6.), (-190, 165, -145, -36), f=S, gs=4.); from scipy.spatial import cKDTree; kd = cKDTree(np.c_[bu, bv])
    fs = spk.surface(); uu = np.linspace(-125, 125, 60); dl = gaussian_filter1d(fs(np.clip(uu, -113, 103), 0*uu-38.6)-1.1-f0(uu, 0*uu-42.5), 2)
    def f(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); d, i = kd.query(np.c_[u.ravel(), v.ravel()]); g_ = ST(1-(d.reshape(u.shape)-3)/22); w = f0(u, v)+np.interp(u, uu, dl)*ST((v+80)/38); return w-g_*np.maximum(w-(bw[i].reshape(u.shape)-1.5), 0)
    from shapely.geometry import LineString; from shapely import points, distance; lt = LineString(top); bev = lambda p: np.where(distance(points(p), lt) < .4, .35, 1.6)
    return poly, f, bev, lp, Q
def rib(car, O, o='DoorF_L'):
    poly, f, bev, lp, Q = low128(car); D = L.drape(L.plate(L.dense(poly, 2.2), 0, -4, bev, step=3.5, seg=5), f, 2e-2); D['uv'] = D['P'][..., :2]*m; O.add(o+'_Mid_HiFi', 'rib', L.put(D|{'P': D['P']*m}, S))
    # подворот губы и потолок кармана: от губы и от накладки к верху стенки, спереди за карту
    c = np.c_[lp, f(lp[:, 0], lp[:, 1])]; t = np.gradient(lp, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[t[:, 1], -t[:, 0], 0*t[:, 0]]; G_ = lambda P: np.c_[(1.04-P[:, 0])*1e3, (P[:, 2]-.945)*1e3, (P[:, 1]+.72)*1e3]; H = np.array(P122); back = lambda u: G_(np.c_[(x := 1.04-u*m), np.interp(x, H[:, 0], H[:, 1])-.005, np.interp(x, H[:, 0], H[:, 2])-.004])
    r = Q[Q[:, 0] > 1.237]; A = np.r_[G_(r)+[0, .3, -2.], c+[0, 0, -3.2]]; fr = np.r_[np.zeros(len(r)), ST((lp[:, 0]-128)/16)]; nn = np.r_[np.zeros((len(r), 3)), n]; bk = back(A[:, 0]); z1 = A*(1-fr[:, None])+(A-nn*8+[0, 0, -24.])*fr[:, None]; k = np.stack([A, A*.93+(bk*(1-fr[:, None])+(A-nn*7+[0, 0, -26.])*fr[:, None])*.07, bk*(1-fr[:, None])+(A-nn*9+[0, 0, -40.])*fr[:, None]])
    O.add(o, 'dash_low', bx(L.facing(L.put(mm(L.surf(k)), S), (0, .2, -1.))))
# карман внутри: задняя стенка и углы по BMW 122, гнездо бутылки с дугой и перегородка по фото 1 и 3
def tub(car, O, face, o='DoorF_L'):
    n = 260; t = np.linspace(0, 1, n); ip = np.interp
    def plan(z):
        yb = lambda x: ip(z, [.55, .65, .76], [ip(x, [.90, 1.05, 1.30], [-.816, -.814, -.812]), ip(x, [.90, 1.05, 1.30], [-.816, -.8135, -.816]), ip(x, [.90, 1.05, 1.30], [-.797, -.8025, -.818])]); xr, xf = ip(z, [.60, .70, .86], [1.385, 1.415, 1.440]), ip(z, [.55, .66, .70, .712, .722, .733, .752, .772, .79, .8045, .82], [.876, .871, .872, .8735, .8730, .8662, .8632, .8655, .8720, .8803, .8890])
        q = L.rnd(np.array([(xr, -.736), (1.330, yb(1.33)), (xf+.010, yb(.88)), (xf, -.735), (xf-.03, -.55), (xr+.03, -.55)]), [0, 60, 44, 0, 0, 0], 14); k = q[:, 1] < -.7345; q = q[k]; q = q[np.argsort(-q[:, 0])] if False else q; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; q = q if q[0, 0] > q[-1, 0] else q[::-1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return np.stack([ip(t*s[-1], s, q[:, j]) for j in (0, 1)], 1)
    zs = np.linspace(.52, .87, 71); PL = np.stack([plan(z) for z in zs]); at = lambda z: np.stack([[ip(zz, zs, PL[:, i, j]) for i, zz in enumerate(z)] for j in (0, 1)], 1)
    p0 = at(np.full(n, .78)); x, y = p0.T; rear, frt = ST((x-1.318)/.03), ST((.912-x)/.026); side = np.maximum(rear, frt); H = np.array(P122); zsd = np.where(x > 1.1, .861, .820)
    zcr = ip(x, [.86, .90, .95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.30, 1.33], [.757, .760, .766, .772, .778, .785, .793, .80, .806, .808, .810]); zc = zcr*(1-side)+(zsd-.004)*side; top = np.c_[x, ip(x, H[:, 0], H[:, 1])-.0035, ip(x, H[:, 0], H[:, 2])-.002]*(1-side[:, None])+np.c_[at(zsd), zsd]*side[:, None]
    i0 = np.argmin(np.abs(x-.970)+(x > 1.2)); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p0, axis=0), axis=1))]*1e3; q -= q[i0]; ze = ip(q, [-60, 0, 30, 60, 90, 120, 170], [.704, .7000, .6912, .679, .6690, .6630, .659]); de = lambda z: 13*ST((q+6+np.clip(ze-z, 0, .11)*450)/62)*m; zf = ip(x, [.98, 1.03], [.538, .566])
    rows = [top]; cor = np.c_[at(zc), zc]
    for f in (.35, .7): rows.append(top*(1-f)+cor*f)
    for a in np.linspace(0, 1, 7): rows.append((1-a)**2*(top*.22+cor*.78)+2*a*(1-a)*cor+a*a*np.c_[at(zc-.012), zc-.012]); 
    lv = [zc-.012-(zc-.012-ze-.005)*f for f in np.linspace(0, 1, 9)[1:]]+[ze+d*m for d in (4, 3, 2.2, 1.5, .9, .3, -.3, -1, -1.8, -2.8, -4, -5.5, -7.5, -10)]+[ze-.010-(ze-.010-zf-.014)*f for f in np.linspace(0, 1, 9)[1:]]; dep = [0]*8+[0, .005, .02, .06, .13, .24, .38, .52, .65, .77, .87, .94, .985, 1.]+[1.]*8; tg = np.gradient(p0, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; nn = np.c_[tg[:, 1], -tg[:, 0]]; nn *= np.sign(-nn[n//2, 1])
    for z, d_ in zip(lv, dep): b = at(z)+nn*(de(z)*d_)[:, None]; rows.append(np.c_[b, z])
    b = rows[-1][:, :2]; M_ = np.array(MOUTH); lo = M_[:26][::-1]; lo = lo[np.argsort(lo[:, 0])]; xn = np.clip(x, .880, 1.365); zlip = ip(xn, lo[:, 0], lo[:, 1]); yn = face((1.2-xn)*1e3, (zlip-.706)*1e3)*m-.76-.0202; nr = np.c_[xn, yn]; dr = nr-b; ln = np.linalg.norm(dr, axis=1)[:, None]; dr /= np.maximum(ln, 1e-6); r = np.minimum(ln[:, 0]*.45, .014)
    for a in np.linspace(0, np.pi/2, 7)[1:]: rows.append(np.c_[b+dr*(r*(1-np.cos(a)))[:, None], zf+.014-.014*np.sin(a)])
    for f in (.4, .8, 1.): rows.append(np.c_[rows[-1][:, :2]*(1-f)+nr*f, zf]) if f < 1 else rows.append(np.c_[nr, zf])
    u_, v_ = (1.2-xn)*1e3, (zlip-.70)*1e3; fu, fv = (face(u_+3, v_)-face(u_-3, v_))/6, (face(u_, v_+3)-face(u_, v_-3))/6; zl = np.maximum(gaussian_filter1d(np.minimum(zlip+20*m*fv/np.sqrt(1+fu**2+fv**2), zlip)-.004, 4), .60)
    for f in (.02, .5, 1.): rows.append(np.c_[nr, zf+(zl-zf)*f])
    X = np.stack(rows); from shapely.geometry import Polygon; from shapely import points, distance, contains
    cy = lambda x, z: face((1.2-x)*1e3, (z-.70)*1e3)*m-.76; mp = Polygon(L.spline(g(MOUTH), 170)); uv = np.stack([(1.2-X[..., 0])*1e3, (X[..., 2]-.70)*1e3], -1); pt = points(uv.reshape(-1, 2)); dm = np.where(contains(mp, pt), 0., distance(pt, mp)).reshape(X.shape[:2]); lim = cy(X[..., 0], X[..., 2])-ip(X[..., 2], [.70, .727, .76, .79], [.0245, .0238, .015, .009])*(X[..., 0] < 1.1)-.0065*(X[..., 0] >= 1.1); w = ST(dm/3)*((X[..., 2] < ip(X[..., 0], [.879, 1.421], [.8045, .8665])) | (X[..., 0] < .884) | (X[..., 0] > 1.415)); w = np.maximum(w, ST((.945-X[..., 0])/.015)); a_, b_ = X[..., 1], lim*w; X[..., 1] = .5*(a_+b_-np.sqrt((a_-b_)**2+.004**2)); D = L.surf(X); D = L.facing(D, lambda P: np.where(np.abs(P[..., 1:2]+.80) < .03, np.array([0, 1., 0]), 0)); O.add(o, 'plastic', bx(D))
    h_ = np.linspace(565, 668, 12); q = L.ccw(np.r_[[(-822., 565.)], np.c_[cy(np.full(12, 1.0475), h_*m)*1e3-8, h_], [(-742., 673.), (-822., 678.)]]); O.add(o, 'plastic', bx(L.put(mm(L.slab(q, 7, -7, 1.8, 4)), L.F((1.0475, 0, 0), (0, 1, 0), (0, 0, 1)))))
def main(car, O, ic=None): f = low(car, O); rib(car, O); tub(car, O, f)
