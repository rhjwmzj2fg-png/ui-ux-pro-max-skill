# Задняя консоль: дефлекторы, колёсики, климат второго ряда, ниша с ковриком, розетка. Профиль и ширина сняты с фото (10) по симметричным точкам; всё в мм.
import numpy as np, lib as L, geo
from scipy.interpolate import CubicSpline, PchipInterpolator
TAKES = (503,); DEPS = ('geo',); m = .001; R = L.rnd; A = lambda *p: np.array(p, float)
class Cyl:
    """изогнутая вдоль s поверхность: плоские детали (u, -s, h) кладутся на неё; h наружу"""
    def __init__(s, *P): P = A(*P); s.t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s.c = CubicSpline(s.t, P); s.n = s.t[-1]
    def at(s, v): v = np.asarray(v, float); k = np.clip(v, 0, s.n); d = s.c(k, 1); d = d/np.linalg.norm(d, axis=-1, keepdims=True); return s.c(k)+d*(v-k)[..., None], d
    def on(s, P): q, d = s.at(-P[:, 1]); h = P[:, 2]; return np.c_[q[:, 0]-d[:, 1]*h, P[:, 0], q[:, 1]+d[:, 0]*h]*m
    def put(s, D, g=None): D = L.warp(D, s.on if g is None else (lambda P: s.on(np.c_[P[:, :2], P[:, 2]+g(P[:, 0], -P[:, 1])])), 1e-2); D['uv'] = D['uv']*m; return D
FACE = Cyl((1758, 892.5), (1776, 883.5), (1791, 872), (1810, 850), (1825.5, 826.4), (1837.2, 795), (1844.5, 765), (1850, 738), (1853.5, 705), (1854.5, 673), (1854, 640))
BASE = Cyl((1857.5, 665.5), (1851, 655), (1838.5, 642.5), (1827, 628), (1817.5, 610), (1809, 588), (1801.5, 562), (1794.8, 532), (1788.6, 498.5), (1787, 484))
HW = CubicSpline([-10, 0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200], [82.3, 84, 86.5, 89, 91.5, 94, 95.6, 95.8, 95, 93, 90.4, 87.5])
HF = PchipInterpolator([-10, 55, 90, 120, 145, 175, 194], [.2, .6, 2.0, 3.3, 3.0, 1.3, .7])   # насколько рама и боковины выступают над чёрной панелью
def field(s0, s1, off=3.2, top=None, bot=None, r=0):
    """контур панели между боковинами рамы; top/bot = верхний и нижний край как функции от u"""
    a = np.linspace(s0, s1, max(4, int((s1-s0)/3))); w = HW(a)-off; l = np.c_[-w, -a]; u = np.linspace(-1, 1, 41); b = np.zeros((0, 2)) if bot is None else np.c_[u*w[-1], -bot(u*w[-1])][1:-1]; t = np.zeros((0, 2)) if top is None else np.c_[-u*w[0], -top(-u*w[0])][1:-1]
    return R(np.vstack([l, b, (l*[-1, 1])[::-1], t]), 0) if not r else R(np.vstack([l, b, (l*[-1, 1])[::-1], t]), [0]*(len(l)-1)+[r]+[0]*len(b)+[r]+[0]*(len(l)-1)+[0]*len(t), 8)
def frame(O):
    """серебристая рама буквой U"""
    a = np.linspace(-9, 176, 64); l = np.c_[-HW(a), -a]; P = np.vstack([l, A((-90, -192.3), (-60, -192.9), (0, -193.3), (60, -192.9), (90, -192.3)), (l*[-1, 1])[::-1]]); r = np.zeros(len(P)); r[64] = r[68] = 12; P = L.resample(R(P, r.tolist(), 14), 1.8); h = HF(np.clip(-P[:, 1], -10, 194)); X = FACE.on(np.c_[P, h]); U = L.unit(FACE.on(np.c_[P, h+1])-X)
    e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; e = np.clip(np.minimum(e, e[-1]-e)/18, 0, 1); e = e*e*(3-2*e); sec = R(A((3.6, -6.5), (3.8, -.2), (3.1, .8), (.2, 1.9), (-.7, 1.7), (-2.6, .5), (-3.2, -.6), (-3.2, -6.5)), [.1, .5, .7, .45, .45, .7, .6, .1], 5)*m
    O.add('ConsoleR_Frame', 'alu', L.sweep(X, sec, U, sharp=28, scale=np.c_[.35+.65*e, .45+.55*e]))
VS = (55.4, 65.7, 76.1, 86.7)       # передние кромки ламелей
def vents(O, put):
    out = {}; add = lambda mat, *D, o='ConsoleR_Vents': O.add(o, mat, *[put(d) for d in D]); H = {}
    for g in (-1, 1): H[g] = L.ccw(R(A((4.3*g, -46), (83*g, -46), (87*g, -93), (4.3*g, -93)), 2.8, 7))
    add('piano', L.plate(L.ccw(field(38.4, 95.8, top=lambda u: 38.4+0*u, bot=lambda u: 95.8+0*u)), .35, -5, .8, [H[-1], H[1]], 1.1, 2.4, 5))
    for g in (-1, 1):
        o = H[g]; i = L.inset(o, 1.2); n = lambda p, z: np.c_[p, np.full(len(p), z)]; c = np.r_[o.mean(0), -10]; w = L.loft([n(o, -.6), n(o, -4.6), n(L.inset(o, .3), -4.9), n(i, -4.9), n(L.inset(o, 1.5), -5.2), n(L.inset(o, 1.55), -7)], soft=(2, 4)); add('plastic_smooth', L.orient(w, c, False)); add('black', L.flat(L.inset(o, 1.6), -29.8), L.orient(L.loft([n(L.inset(o, 1.5), -6.8), n(L.inset(o, 1.7), -30)]), c, False))
        for s in VS: e = np.interp(s, [46, 93], [83, 87])-1.0; p = np.linspace(5.4, e, 24); add('satin_dark', L.sweep(np.c_[p*g, np.full(24, -s), np.full(24, -3.2)], R(A((-.62, 0), (.62, 0), (1.05, -4.5), (.45, -15), (-.45, -15), (-1.05, -4.5)), [.55, .55, 2.5, .3, .3, 2.5], 5), (0, 0, 1), sharp=60))
        for u in np.arange(13, 84, 11.6): add('black', L.slab(L.rect(1.1, 46, .3, (u*g, -69.5)), -19, -29, .4, 2))
        # бегунок: чёрное тело и две серебристые грани; рисунок одинаковый слева и справа
        k = lambda P, r: R(np.array(P, float)+[48*g, 0], r, 6); body = k([(-32, -87), (-29.5, -83.6), (-16.8, -73.2), (20, -73.2), (33.5, -70), (30.8, -76.6), (26.4, -82), (8, -87), (-8, -89)], [.8, 1.2, 2.2, 2, .5, 1.5, 2.5, 3, 3])
        add('plastic_smooth', L.slab(body, .7, -9, .9, 4), o='ConsoleR_Slider_%s' % 'LR'[g > 0]); tl = lambda D, a, b, z: L.warp(D, lambda P: np.c_[P[:, :2], P[:, 2]+z+a*(P[:, 0]-48*g)+b*(P[:, 1]+80)], 1e-3); add('satin_silver', tl(L.slab(k([(-20.8, -80.2), (-16.6, -75.4), (8.6, -75.4), (-1, -80.2)], [.5, .6, .4, .6]), 1.0, 0, .3, 3), .004, .10, 0), tl(L.slab(k([(-7, -86.5), (8, -84.3), (19, -81.8), (24.6, -78.4), (22.2, -75.9), (32.2, -71.2), (19.5, -75.7)], [.2, 3, 2.5, 1.2, .5, .2, 9]), 1.2, 0, .3, 3), .012, -.05, 0), o='ConsoleR_Slider_%s' % 'LR'[g > 0]); add('satin_dark', L.slab(k([(-31, -86.6), (-29, -84.6), (-10, -84.0), (-9, -86.6)], .5), .95, 0, .25, 2), o='ConsoleR_Slider_%s' % 'LR'[g > 0])
def wheels(O, put):
    add = lambda o, mat, *D: O.add(o, mat, *[put(d) for d in D]); dome = lambda u, s: 1.5*(1-np.clip((s-114)/17.4, -1, 1)**2); H = [L.ccw(R(np.array(L.rect(29, 9.6))+[c, -111.4], 1.6, 5)) for c in (-50, 50)]
    O.add('ConsoleR_Panel', 'piano', FACE.put(L.plate(L.ccw(field(96.7, 131.2, top=lambda u: 96.7+0*u, bot=lambda u: 131.2+0*u)), .2, -6, .7, H, .7, 1.6, 4), dome))
    for n, h in zip('LR', H):
        c = h.mean(0); w = L.loft([np.c_[h, np.full(len(h), z)] for z in (1.0, -9)]); add('ConsoleR_Panel', 'plastic_smooth', L.orient(w, np.r_[c, -4], False)); add('ConsoleR_Panel', 'black', L.flat(h, -8.9)); f = (np.array([c[0], c[1]-3.9, -36.2]), np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]])); o = 'ConsoleR_Wheel_'+n
        O.add(o, 'alu_dark', put(L.put(L.revolve([(37.6, 0), (38.3, .1), (38.6, .5), (38.6, 7.3), (38.3, 7.7), (37.6, 7.8)], 40, 40, -21, 21), f)))
        for i in range(4): t = np.radians((i-1.5)*8.2); u, v = np.array([np.cos(t), np.sin(t), 0]), np.array([-np.sin(t), np.cos(t), 0]); g = L.F(u*38.4+[0, 0, 3.9], v, (0, 0, 1)); O.add(o, 'alu', put(L.put(L.put(L.slab(L.rect(2.7, 5.0, 1.0), 1.15, -.4, .7, 5), g), f)))
        add('ConsoleR_Panel', 'alu', L.slab(L.dense(R(A((c[0]-15, -117.3), (c[0]+15, -117.3), (c[0]+13.6, -115.9), (c[0]-13.6, -115.9)), .4, 4), 3), 2.35, 0, .3, 3))
def climate(O, put, ic):
    add = lambda o, mat, *D, g=None: O.add(o, mat, *[FACE.put(d, g) for d in D]); rec = L.ccw(R(A((-84.5, -134.2), (-82.5, -150), (-78, -164), (-69, -176), (69, -176), (78, -164), (82.5, -150), (84.5, -134.2)), [3.4, 30, 30, 10, 10, 30, 30, 3.4], 9)); w = field(131.9, 189.2, r=9, top=lambda u: 131.9+0*u)
    add('ConsoleR_Panel', 'piano', L.plate(L.ccw(w), .3, -5, .7, [rec], 2.6, 2.2, 6)); add('ConsoleR_Climate', 'piano', L.flat(L.dense(rec, 3), -2.9)); a = L.inset(rec, .1)
    gl = L.ccw(R(A((-66.5, -135.2), (-59.6, -160.2), (59.6, -160.2), (66.5, -135.2)), [2, 3, 3, 2], 6)); add('ConsoleR_Climate', 'glass_black', L.plate(gl, -2.35, -3, .25, (), None, 3, 3)); sc = L.subdiv(L.flat(A((-60, -158), (60, -158), (60, -136.2), (-60, -136.2)), -2.3), 8); sc = FACE.put(sc); u = sc['P'][..., 1]/m; sc['uv'] = np.stack([(u+60)/120, 0*u], -1); q = L.subdiv(L.flat(A((-60, -158), (60, -158), (60, -136.2), (-60, -136.2)), -2.3), 8)['P'][..., 1]; sc['uv'][..., 1] = (q+158)/21.8; O.add('ConsoleR_Climate', 'scr_rear', sc)
    for g in (-1, 1):
        for P, r in (([(37.6, -161.4), (54.2, -161.4), (58.2, -173.6), (44.0, -173.6)], [.5, .5, .5, .5]), ([(55.0, -161.4), (75.4, -161.4), (68.2, -172.6), (66.6, -173.6), (59.0, -173.6)], [.5, 1.2, 2.5, 2.5, .5])): add('ConsoleR_Climate', 'piano', L.plate(L.ccw(R(np.array(P)*[g, 1], r, 4)), -2.05, -3, .32, (), None, 2.5, 3))
    # четыре качалки: верхняя кромка утоплена, нижняя выступает
    e = lambda s: np.interp(s, [155.6, 173.4], [36.6, 42.8]); hz = lambda u, s: -2.3+1.5*np.clip((s-156)/17, 0, 1)-.75*np.sin(np.pi*np.clip((s-158)/13, 0, 1))
    for i in range(4):
        t0, t1 = -1+i*.5, -.5+i*.5; g_ = .32; P = A((t0*e(155.6)+g_, -155.6), (t0*e(173.4)+g_, -173.4), (t1*e(173.4)-g_, -173.4), (t1*e(155.6)-g_, -155.6)); o = 'ConsoleR_Toggle_%d' % (i+1); add(o, 'alu', L.plate(L.ccw(R(P, .7, 4)), 0, -3.4, .62, (), None, .9, 5), g=hz); q = lambda s, k: (t0+(t1-t0)*.5+(t1-t0)*.5*k)*e(s); w_ = 1.25/9.2; add(o, 'toggle', L.plate(L.ccw(R(A((q(158.6, -1+w_), -158.6), (q(171.6, -1+w_), -171.6), (q(171.6, 1-w_), -171.6), (q(158.6, 1-w_), -158.6)), .5, 4)), .16, -.4, .14, (), None, .9, 3), g=hz)
    I = lambda n, u, s, k, z: O.add('ConsoleR_Icons', 'icons', FACE.put(U(ic(n, (np.zeros(3), np.eye(3)), (u*m, -s*m), k, 0)), z)); U = lambda D: dict(P=np.asarray(D['P'])/m, N=D['N'], uv=D['uv']/m)
    kz = lambda u, s: -2.0+0*u; tz = lambda u, s: hz(u, s)+.2
    for n, u, s, k in (('seatheat', -67.4, 167.4, .78), ('auto', -48.6, 167.6, .86), ('seatheat', 67.4, 167.4, .78)): I(n, u, s, k, kz)
    I('maxac', 49.4, 167.4, .88, kz)
    for n, i, k in (('temp', 0, .8), ('fanr', 1, .9), ('airflow', 2, .74), ('temp', 3, .8)): I(n, (-.75+i*.5)*e(165), 165.2, k, tz)
def tray(O, put):
    """ниша: полость, рёбристый коврик, серебристый бортик по бокам и спереди"""
    P = L.resample(R(A((-82.3, -193), (-78.6, -251), (78.6, -251), (82.3, -193)), [0, 5.5, 5.5, 0], 10), 1.6); h = lambda s: np.interp(s, [196, 214, 236, 250], [-10, -7.5, -2.6, -.4]); X = FACE.on(np.c_[P, h(-P[:, 1])]); U = L.unit(FACE.on(np.c_[P, h(-P[:, 1])+1])-X); low = np.clip((-P[:, 1]-238)/11, 0, 1); low = low*low*(3-2*low)
    sec = R(A((-4.6, -3), (-4.6, .5), (-3.9, 1.3), (-.8, 1.55), (-.2, .5), (.35, .5), (.9, 1.35), (3.7, .8), (4.5, -.3), (4.7, -3)), [.1, .6, .6, .5, .25, .25, .5, .8, .6, .1], 4)*m; O.add('ConsoleR_TrayEdge', 'satin_silver', L.sweep(X, sec, U, sharp=30, scale=np.c_[.45+.55*low, .8+.2*low]))
    o = L.ccw(R(A((-79, -197), (-75.6, -249), (75.6, -249), (79, -197)), [4, 5, 5, 4], 6)); n = lambda p, z: np.c_[p, z if np.ndim(z) else np.full(len(p), z)]; z0 = h(-o[:, 1])-.5; w = L.loft([n(o, z0), n(L.inset(o, .6), z0-4), n(L.inset(o, 2.5), -60), n(L.inset(o, 5), -69), n(L.inset(o, 10), -73)], soft=(1, 2, 3)); O.add('ConsoleR_Tray', 'plastic', put(L.orient(w, (0, -225, -30), False)), put(L.flat(L.inset(o, 9.8), -72.9)))
    z = FACE.at(249.)[0][1]; mat = L.slab(R(A((1787, -69), (1849, -73), (1849, 73), (1787, 69)), 5, 6), z+2.3, z, .7, 3); mat['uv'] = mat['uv']*m; mat['P'] = mat['P']*m; O.add('ConsoleR_Mat', 'rib', mat)
EU = PchipInterpolator([-9, 0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 192, 200, 215, 235, 252, 262], [86, 87.4, 90, 92.5, 95, 97.4, 99, 99.2, 98.4, 96.4, 93.8, 91, 87.6, 85.9, 84.4, 83.4, 83.2]); EB = PchipInterpolator([0, 3, 12, 25, 45, 70, 100, 135, 165, 200], [83.2, 84.2, 88, 91.5, 94.6, 96, 96.6, 96.2, 95.6, 95])
def side(O):
    """боковина: от рамы и ниши скругляется в бок тоннеля; передняя кромка примыкает к планке BMW 854"""
    f = lambda u, s, h: FACE.on(A((u, -s, h)))[0]/m; b = lambda s: BASE.on(A((EB(s), -s, 0)))[0]/m
    E = [f(EU(s), s, h) for s, h in ((-9, -.6), (22, -.2), (50, .1), (80, .9), (115, 2.6), (150, 2.3), (188, .2), (222, -1.8), (250, -.5))]+[b(s) for s in (2, 14, 32, 65, 105, 145, 192)]
    B = A((1738, 115, 868), (1750, 115.6, 845), (1764, 117.6, 825), (1779, 120.3, 803), (1787.5, 122.3, 773), (1792, 123.5, 747), (1793, 124.6, 720), (1791, 125.2, 697), (1787.5, 125.8, 677), (1784.3, 126, 660), (1781.6, 126, 642), (1778.6, 126, 620), (1773.6, 125.5, 588), (1768.4, 125, 554), (1762.6, 124.7, 519), (1757, 124.4, 484))
    k = np.arange(len(E)); t = np.linspace(0, k[-1], 190); e, q = PchipInterpolator(k, np.array(E))(t), PchipInterpolator(k, B)(t); w = np.interp(t, [0, 7, 9, 10, 15], [13, 15, 17, 20, 20]); nx = np.interp(t, [0, 1, 3, 7.5, 9, 11, 15], [.5, .8, .95, 1, .7, .95, 1]); p1 = e+np.c_[nx*0-1.5, w, 0*w]; d = np.linalg.norm((e-q)[:, [0, 2]], axis=1); p2 = q+np.c_[.42*(e[:, 0]-q[:, 0]), .02*d, .42*(e[:, 2]-q[:, 2])]; v = np.linspace(0, 1, 30)[:, None, None]; S = (1-v)**3*e+3*(1-v)**2*v*p1+3*(1-v)*v*v*p2+v**3*q
    front = q-S[-2]; front = L.unit(front); lip = [q+front*.7+[0, -.35, 0], q+front*.95+[0, -1.2, 0], q+front*.95+[0, -7, 0]]; xw = np.where(t < 8.8, e[:, 0]-3, np.minimum(1793.6, e[:, 0]-2)); nh = np.clip(1-np.abs(t-7.1)/1.15, 0, 1); nh = np.clip(nh*2.2, 0, 1); ins = [np.c_[xw-13*nh, (e[:, 1]-2.8)*(1-nh)+79.5*nh, e[:, 2]], np.c_[e[:, 0]-2.0, e[:, 1]-2.5, e[:, 2]], np.c_[e[:, 0]-.5, e[:, 1]-1.3, e[:, 2]]]; X = np.stack(ins+list(S)+lip)*m; D = L.surf(X); D = L.facing(D, (.3, 1, 0)); O.add('ConsoleR_Side', 'dash_low', D, L.mirror(D))
def base(O):
    """под нишей щёки боковин выступают назад, между ними вертикальная панель с розеткой 12 В и нижняя планка"""
    f = L.F((1795*m, 0, 0), (0, 1, 0), (0, 0, 1)); mm = lambda D: dict(P=D['P']*m, N=D['N'], uv=D['uv']*m); put = lambda D: L.put(mm(D), f); O.add('ConsoleR_Base', 'plastic', put(L.plate(L.ccw(A((-95.2, 527.4), (95.2, 527.4), (95.2, 665), (-95.2, 665))), 0, -2, .5, (), None, 12, 3)))
    ll = np.linspace(154.6, 192, 14); w = EB(ll)+.2; O.add('ConsoleR_Base', 'plastic', BASE.put(L.plate(L.ccw(np.vstack([np.c_[-w, -ll], np.c_[w, -ll][::-1]])), 0, -4, .8, (), None, 4, 4), lambda u, s: .35*np.clip((192-s)/36, 0, 1)))
    ce = L.surf(np.array([[(x, y*w_, z) for y in np.linspace(-1, 1, 5)] for x, z, w_ in ((1793, 661, 95.2), (1820, 663, 92), (1838, 664.4, 87), (1850, 665.6, 82.5), (1855.6, 667.4, 80), (1855.2, 670, 79.5), (1850, 675, 79))])*m); O.add('ConsoleR_Base', 'plastic', L.facing(ce, (0, 0, -1)))
    ring = lambda *p, a=40: L.revolve(p, 64, a); at = lambda D: L.put(mm(D), L.F((1795*m, 0, 556*m), (0, 1, 0), (0, 0, 1))); add = lambda mat, *D: O.add('ConsoleR_Socket', mat, *[at(d) for d in D])
    add('plastic_smooth', ring((17.8, -.5), (17.8, .9), (17.3, 1.5), (14.6, 1.7), (13.9, 1.2))); add('satin_dark', L.facing(L.revolve([(13.9, 1.25), (13.4, .8), (13.1, -3.2)], 64, 40, out=None), lambda P: -P*[1, 1, 0])); add('plastic', ring((13.2, -2.8), (12.6, -1.6), (11.8, -1.2), (0, -.7))); add('plastic_smooth', L.slab(L.rect(9, 3.2, 1.2, (0, -10.2)), 1.6, -1.6, .7, 4))
def main(car, O, ic):
    put = FACE.put; frame(O); vents(O, put); wheels(O, put); climate(O, put, ic); tray(O, put); side(O); base(O)
    top = lambda u: 12+10*(u/80)**2; O.add('ConsoleR_Panel', 'piano', put(L.plate(L.ccw(field(22.4, 37.4, top=top, bot=lambda u: 37.4+0*u)), .1, -5, .8, (), None, 2.2, 4))); O.add('ConsoleR_Panel', 'plastic', put(L.plate(L.ccw(field(-24, 25, off=1.5)), -1.6, -3, .02, (), None, 5, 1)))
    O.add('ConsoleR_Panel', 'black', put(L.plate(L.ccw(field(-4, 194, off=1.2)), -31, -32, .02, (), None, 8, 1)))
