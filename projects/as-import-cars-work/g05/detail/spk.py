# Динамики передней двери: сетка среднечастотника под подлокотником, нижняя панель с рифлением, сетка пищалки в треугольнике зеркала.
import numpy as np, lib as L
m = .001; mm = lambda D: {k: (v*m if k in ('P', 'uv') else v) for k, v in D.items()}
S = L.F((1.04, -.72, .945), (-1, 0, 0), (0, 0, 1))      # вправо = вперёд, вверх, w = в салон
A_, B_ = (4.44, .10), (-.03, 2.68); HOLE = [(0, 0), (3.70, .07), (5.04, 2.15), (1.63, 1.19)]      # узор сетки, мм (снят с фото)
FACE = [(-116.6, -36.8, 9.4), (-113.3, -34.6, 9.3), (-95, -22.7, 8.3), (-66.9, -4.4, 5.6), (-40.6, -36.6, -6.3), (-36.3, 15.2, -2.8), (-10.1, 32.6, -2.1), (-5.7, 35.4, -3.9), (13.3, 32.7, -8.2), (17.2, -37, -10.9), (40.8, -36.2, -17.1), (43.7, 28.1, -15.9), (49.9, -36.1, -18.6), (61.1, 21.9, -19.7), (73.6, 19.8, -23.6), (78.8, 18.9, -25.8), (81, 18.5, -27.1), (99.8, -25.8, -25.4), (103.3, -32.2, -25.6), (-85, -37, 0), (-60, -37, -4)]
OUT = [(-112, -36.6), (-86, -36.6), (-46, -36.6), (4, -36.2), (54, -36), (96, -35.2), (103.5, -34.6), (99, -22), (92, -2), (84.5, 20.4), (70, 23), (46, 27.8), (22, 32), (4, 34), (-8, 33.6), (-14.5, 29.6), (-26.5, 21.8), (-44, 10.8), (-61, -.4), (-81, -14), (-99, -25.4)]
OUT_R = [1.5]+[30]*4+[14, 5, 30, 30, 6]+[40]*4+[8, 20]+[60]*5
def outline(): return L.ccw(L.rnd(np.array(OUT, float), OUT_R, 5))
def surface(): return L.tps(FACE, 30.)
def mid(O, system='HiFi'):
    f = surface(); o = 'DoorF_L_Mid_'+system; out = outline(); D, n = L.net(out, A_, B_, HOLE); O.add(o, 'speaker', L.put(mm(L.drape(D, f, fast=True)), S)); print('ячеек сетки', n)
    O.add(o, 'black', L.put(mm(L.drape(L.subdiv(L.flat(out, -2.6), 3), f, 1e-2)), S))
    # поворот корпуса сетки к двери
    r = [np.array(p, float) for p in ([(84.2, 20.8, -29.6), (99.5, -22, -26.4), (103.8, -35, -26.2)], [(86.5, 20.4, -33.5), (103, -21, -30), (108.5, -35, -29.6)], [(89.6, 19.8, -41), (107, -20, -39), (113.4, -34.6, -38.4)], [(91.8, 19, -48), (108.8, -20, -47), (116, -34, -46.6)], [(93.6, 18, -56), (110.4, -19, -56), (118, -33.6, -56)])]
    q = L.quilt(np.stack([L.spline(p, 9) for p in r]), 2., 5, closed=False); q.pop('J'); O.add('DoorF_L', 'plastic', L.put(L.facing(mm(q), (.5, 0, .5)), S))
    # планка под сеткой: тонкая светлая кромка и гладкая полка
    u = np.linspace(-113, 104.5, 60); c = np.c_[u, np.full(60, -38.6)]; w = f(c[:, 0], c[:, 1]); O.add(o, 'satin_dark', L.put(mm(L.sweep(np.c_[c, w-1.2], L.rnd(np.array([(-1.55, -1.6), (1.55, -1.6), (1.55, 1.25), (-1.55, .7)]), [.3, .3, .35, .8], 4), (0, 0, 1))), S))
# пищалка: рамка треугольника зеркала
T = L.F((.915, -.8, 1.205), (-.91, .42, 0), (0, 0, 1)); T_OUT = [(-22.4, 42.6), (-9.2, 41.4), (.8, 37.4), (10.8, 32.2), (20, 26.2), (28.8, 19.0), (37.8, 9.8), (47.8, -1.6), (57, -13.2), (67, -27), (76, -41), (85.2, -56.4), (60, -59.2), (30, -62.4), (10, -64.3), (-13, -64.8), (-16.2, -40), (-19.7, -13), (-21.9, 12)]; T_R = [5.5, 40, 60, 60, 60, 60, 60, 60, 60, 60, 60, 2.5, 60, 60, 40, 9, 60, 60, 60]      # контур снят с фото, спроецированного на деталь 131
T_A, T_B = (1.361, .892), (-1.165, 1.065); T_HOLE = [(-.80, .02), (-.36, -.36), (.38, -.34), (.80, -.02), (.36, .36), (-.38, .34)]
UP = .3                                                                                      # сетка чуть выше поверхности BMW
def tface(car=None):
    """поверхность сетки пищалки: многочлен третьей степени по точкам детали BMW 131 (отклонение 0,04 мм; канавка у края детали в расчёт не вошла)"""
    K = (55.00257, 17.45052, .02766, -.01892, 3.01282, -1.63782, -.1378, -5.26914, -.42471, .47568); E = [(i, j) for i in range(4) for j in range(4-i)]
    def f(u, v): x, y = np.asarray(u, float)/50, np.asarray(v, float)/50; return sum(k*x**i*y**j for k, (i, j) in zip(K, E))
    return f
def rimline(car, P, f, sg=1.5, closed=True):
    """высота рамки вокруг сетки (детали 125 и 131) вдоль линии P: лучи по BMW, сглажено"""
    from scipy.ndimage import gaussian_filter1d; D = [car.smooth(i, k=3) for i in (125, 131)]; sk = L.Skin({k: np.concatenate([d[k] for d in D]) for k in ('P', 'N')}); h = []
    for u, v in P: a, n = sk.ray(T[0]+(u*T[1][0]+v*T[1][1]+120*T[1][2])*m, -T[1][2]); h.append(np.nan if a is None else (a-T[0])@T[1][2]/m)
    h = np.array(h)-f(P[:, 0], P[:, 1]); h[(h < -4) | (h > .5)] = np.nan; k = np.isfinite(h); i = np.arange(len(h)); h = np.interp(i, i[k], h[k], period=len(h) if closed else None); return gaussian_filter1d(np.clip(h, -3.2, .1), sg, mode='wrap' if closed else 'nearest')+f(P[:, 0], P[:, 1])
def base131(car, q):
    """рамка треугольника (деталь 131) без середины: ребро BMW под сеткой выше самой сетки, поэтому поле под сеткой вырезано"""
    import uph; D = car.smooth(131, k=4); D = dict(P=(D['P']-T[0])@T[1].T, N=D['N']@T[1].T, uv=np.zeros(D['P'].shape[:-1]+(2,))); return L.put(uph.punch(D, L.inset(q, .9)*m, (0, 1), lambda P: P[..., 2].mean(1) > -.012, .003), T)
def tweeter(car, O, system='HiFi'):
    f = tface(car); o = 'DoorF_L_Tweeter_'+system; out = L.ccw(L.rnd(np.array(T_OUT, float), T_R, 6)); A = lambda ob, k, *D: O.add(ob, k, *[L.put(mm(x), T) for x in D]); q = L.inset(out, .5); O.add('DoorF_L', 'plastic_smooth', base131(car, q)); up = lambda u, v: f(u, v)+UP
    D, n = L.net(q, T_A, T_B, T_HOLE, rad=.12, m=10, edge=.45, prof=((0, 0), (.5, -.06), (1, -.3)), deep=.8); print('ячеек пищалки', n); A(o, 'speaker', L.drape(D, up, fast=True), L.drape(L.rim(q, 0, -3.4, .3)[0], up, 1e-2)); A(o, 'black', L.drape(L.subdiv(L.flat(q, -1.0), 4), up, fast=True)); p = L.resample(out, 2., True); n = L.vn2(p)[0]; c = np.c_[p, rimline(car, p+n*.8, f)]; A('DoorF_L', 'black', L.sweep(c, L.rect(1.3, .5), (0, 0, 1), True))
    k = (p[:, 1] < -50) & (p[:, 0] > -12) & (p[:, 0] < 83); b = c[k][np.argsort(c[k][:, 0])]; b = L.resample(b, 3.); b[:, 1] -= .85; b[:, 2] = rimline(car, b[:, :2], f, 1.5, False)+.03; A('DoorF_L', 'satin_silver', L.sweep(b, L.rnd(np.array([(-.24, -1.2), (.24, -1.2), (.24, .2), (-.24, .2)]), .1, 3), (0, 0, 1)))
def rib(car, O):
    """нижняя панель двери: мелкое рифление"""
    D = car.smooth(128, k=4); D = dict(D); q = (D['P']-S[0])@S[1].T; D['uv'] = q[..., :2].copy(); O.add('DoorF_L', 'rib', D)
def main(car, O, ic, system='HiFi'): mid(O, system); tweeter(car, O, system)
