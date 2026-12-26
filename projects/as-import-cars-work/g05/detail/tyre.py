# Шины X5: профиль по размеру, протектор из отдельных блоков, пятно контакта и вздутие боковины под весом машины, размер на боковине.
# Марок нет: на снимках чужие товарные знаки. Местные оси те же, что у дисков (alloy.py): x вправо, y вверх, d наружу от закраины, мм.
import numpy as np, lib as L, emblem, alloy
from scipy.interpolate import splprep, splev, interp1d
from shapely.geometry import Polygon, LineString, box
DEPS = ('emblem', 'alloy')
TAKES = (574, 575, 576, 577)
LOAD = (alloy.HZ-alloy.GROUND)*1e3          # от оси до дороги, мм
unit = alloy.unit
class Tyre:
    """размер: ширина диска J (дюймы), радиус закраины F, ширина профиля W, наружный радиус R"""
    def __init__(s, J, F, W, R):
        s.J, s.F, s.W, s.R = J, F, W, R; h = R-F; s.dc = -(J*12.7+14); w = W/2+.5; b = s.dc+w; s.b = b
        p = [(F+1.2, -8.5), (F+2.4, -4.6), (F+5.2, -.6), (F+9.5, 2.3), (F+14.5, 3.7), (F+20, 4.6), (F+.36*h, b-1.2), (F+.47*h, b), (F+.58*h, b-1.1), (R-29, b-4.6), (R-21.5, b-9.6), (R-14.5, b-16.6), (R-8.8, b-25.6), (R-5.2, b-36), (R-3.0, b-50), (R-1.4, b-72), (R-.4, b-100), (R, s.dc)]
        p = np.array(p); q = p[:-1][::-1]*[1, -1]+[0, 2*s.dc]; p = np.vstack([p, q]); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s.t, _ = splprep(p.T, u=u, s=len(p)*.04, k=3)
        v = np.linspace(0, u[-1], 4001); X = np.stack(splev(v, s.t), 1); s.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; s.v = v; s.L = s.l[-1]; s.X = X
        s.edge = float(np.interp(R-25.5, X[:1200, 0], s.l[:1200]))                                    # кромка протектора
        s.d2s = lambda d: float(np.interp(-d, -X[(np.arange(4001) > 900) & (np.arange(4001) < 3100), 1], s.l[(np.arange(4001) > 900) & (np.arange(4001) < 3100)]))
    def at(s, l):
        v = np.interp(l, s.l, s.v); r, d = splev(v, s.t); a, b = splev(v, s.t, 1); n = np.hypot(a, b); return r, d, -b/n, a/n    # точка и наружная нормаль профиля
    def map(s, P):
        """(x по окружности мм на радиусе R, l вдоль профиля, h над поверхностью) -> точка шины с учётом веса"""
        x, l, h = np.asarray(P, float).T; r, d, nr, nd = s.at(l); a = x/s.R; r, d = r+nr*h, d+nd*h
        X, Y = r*np.sin(a), r*np.cos(a)                              # a = 0 сверху, по часовой
        f = np.clip((r-s.F)/(s.R-s.F), 0, 1); q = np.clip(-Y/r, 0, 1); pen = s.R*q-LOAD; k = 5.; pen = np.where(pen > -40, k*np.logaddexp(0, pen/k), 0.)   # глубина, на которую дорога поджала шину
        Y = Y+pen*f**1.35*np.where(q > 0, 1/np.maximum(q, .5), 0)*q; side = np.sign(d-s.dc); d = d+side*6.5*np.clip(pen/28, 0, 1.2)*np.sin(np.pi*np.clip(f*1.04, 0, 1))**1.2*np.clip(np.abs(d-s.dc)/(s.W/2)*1.2, 0, 1)
        return np.stack([X, Y, d], -1)
    def warp(s, D): return L.warp(D, s.map, 2e-2)
def blocks(T, n=50):
    """один шаг протектора: блоки плеч и рёбер в развёртке (x, l); между ними канавки"""
    p = 2*np.pi*T.R/n; g = [T.d2s(T.dc+k*T.W/275) for k in (71, 24, -24, -71)]; w = (9.5, 10.5, 10.5, 9.5); e0, e1 = T.edge+1.5, T.L-T.edge-1.5; B = []
    def strip(f, y0, y1, gap): y = np.linspace(y0, y1, 14); return Polygon(np.vstack([np.c_[f(y)+gap/2, y], np.c_[f(y)+p-gap/2, y][::-1]]))
    def slit(f, y0, y1, wd, x0): y = np.linspace(y0, y1, 9); return LineString(np.c_[f(y)+x0, y]).buffer(wd/2, cap_style=2)
    for out in (True, False):                                                                         # плечи: сквозная прорезь на шаг, между ними короткая
        a, b = (e0, g[0]-w[0]/2) if out else (g[3]+w[3]/2, e1); m = (lambda y: y-a) if out else (lambda y: b-y); H = b-a; f = lambda y, m=m, H=H: 9.*(np.maximum(m(y), 0)/H)**1.5-3.*np.exp(-m(y)/9.)
        q = strip(f, a, b, 3.0); l0, l1 = (a, a+.52*H) if out else (b-.52*H, b); q = q.difference(slit(f, l0-1, l1, 1.3, p*.5)); l0, l1 = (a+.66*H, b) if out else (a, a+.34*H); q = q.difference(slit(f, l0, l1+1 if out else l1, 1.1, p*.27)).difference(slit(f, l0, l1+1 if out else l1, 1.1, p*.74)); B.append((q, .9))
    for i, sg in ((0, 1), (1, -1), (2, 1)):                                                           # три средних ребра
        a, b = g[i]+w[i]/2, g[i+1]-w[i+1]/2; H = b-a; f = lambda y, a=a, H=H, sg=sg: sg*(14*((y-a)/H)-7); q = strip(f, a, b, 1.1); q = q.difference(slit(f, a-1, a+.42*H, 2.2, p*.36)).difference(slit(f, b-.42*H, b+1, 2.2, p*.70)); B.append((q, .8))
    return p, B, (g, w, e0, e1)
def build(J, F, W, R, size, load):
    T = Tyre(J, F, W, R); n = 50; p, B, (g, w, e0, e1) = blocks(T, n); O = dict(tyre=[], tread=[]); one = []
    for q, bev in B:
        for z in (q.geoms if hasattr(q, 'geoms') else [q]):
            z = z.buffer(-.5, join_style=1).buffer(.5, join_style=1); c = L.dedup(np.array(z.exterior.coords)[:-1], 1e-3); c = L.dense(Polygon(c).simplify(.08).exterior.coords[:-1], 11.); a, i = L.rim(c, 0, -7.4, bev, 2); d = L.gridfill(i*[.42, 1], (), 7.); d['P'][..., 0] /= .42; d['uv'][..., 0] /= .42; one += [a, d]
    one = L.cat(*one); al = []
    for k in range(n): d = dict(one); d['P'] = one['P']+[k*p, 0, 0]; al.append(d)
    O['tread'].append(T.warp(L.cat(*al)))
    A = np.linspace(0, 2*np.pi*R, 241); A[-1] = A[0]+2*np.pi*R
    def ringsurf(ls, h, m=241, tex=1.):
        x = np.linspace(0, 2*np.pi*R, m); XX, LL = np.meshgrid(x, ls, indexing='ij'); H = np.broadcast_to(h, XX.shape); X = T.map(np.stack([XX, LL, H], -1).reshape(-1, 3)).reshape(m, len(ls), 3); D = L.surf(X[:-1], cu=True, uv=np.stack([XX, LL], -1)*1e-3*tex); r = X.mean(0); return D
    ls = np.linspace(e0-1.5, e1+1.5, 60); y = np.minimum(ls-e0, e1-ls); O['tread'].append(ringsurf(ls, -.6-6.6*np.clip((y-3)/26, 0, 1)**.8))      # дно канавок
    # боковины: валик у закраины, поясок, рёбра у кромки протектора
    S = np.unique(np.r_[np.linspace(0, e0+1.2, 46), T.edge+np.array([-9, -8.6, -8.2, -7.6, -7.2, -6.8, -2.6, -2.2, -1.6, -1.0, -.4, .2, .9])]); hx = np.where(np.abs(S-(T.edge-7.9)) < .55, .7, 0)+np.where(np.abs(S-(T.edge-1.3)) < 1.0, .8, 0)
    k0 = float(np.interp(F+.30*(R-F), T.X[:1200, 0], T.l[:1200])); extra = k0+np.array([-1.2, -.8, -.35, .35, .8, 1.2]); hs = interp1d(np.r_[S, extra], np.r_[hx, [0, .55, .8, .8, .55, 0]], fill_value='extrapolate'); S = np.unique(np.r_[S, extra]); O['tyre'].append(ringsurf(S, hs(S))); S2 = T.L-np.linspace(0, e0+1.2, 26)[::-1]; O['tyre'].append(ringsurf(S2, 0.))
    def write(s, h, r, a, z=.75, font='bold', sp=0.):
        """надпись по дуге: середина под углом a (град. от верха по часовой), низ букв на радиусе r"""
        t = emblem.text(s, h, z, font, .18, sp, True); t = L.warp(t, lambda P: np.c_[P[:, 0]*R/(r+h/2)+np.radians(a)*R, np.interp(r+h/2+P[:, 1], T.X[:1200, 0], T.l[:1200]), P[:, 2]-.1], 1e-2); O['tyre'].append(T.warp(t))
    lo = F+.12*(R-F); up = F+.46*(R-F); H = .115*(R-F)
    for a in (0, 180): write(size, H, lo+2.2, a+38); write(load, H, lo+2.2, a+62)
    for a, s in ((-32, 'RADIAL  TUBELESS'), (148, 'RADIAL  TUBELESS'), (100, 'OUTSIDE'), (280, 'OUTSIDE')): write(s, H*.55, lo+4, a, .5)
    write('TREADWEAR 280   TRACTION A   TEMPERATURE A', H*.42, up, -20, .4, 'regular'); write('MAX LOAD 1060 KG   MAX PRESS 340 KPA', H*.42, up, 165, .4, 'regular')
    return O
def t20(car, O, ic): make(O, 'Tyre20', (('F', 9., 271.3, 275, 377.7, '275/45 R20', '110Y'), ('R', 10.5, 271.3, 305, 376., '305/40 R20', '112Y')))
def t22(car, O, ic): make(O, 'Tyre22', (('F', 9.5, 296.7, 275, 375.7, '275/35 R22', '104Y'), ('R', 10.5, 296.7, 315, 373.9, '315/30 R22', '107Y')))
def t19(car, O, ic): make(O, 'Tyre19', (('F', 9., 258.6, 265, 373.8, '265/50 R19', '110W'), ('R', 9., 258.6, 265, 373.8, '265/50 R19', '110W')))
def make(O, name, S):
    for ax, J, F, W, R, size, load in S:
        T = build(J, F, W, R, size, load)
        for left in (True, False):
            n = f'{name}_{ax}{"L" if left else "R"}'; O.piv[n] = (alloy.AX[ax][0], (-1 if left else 1)*alloy.AX[ax][1], alloy.HZ)
            e = alloy.ET22[ax] if F > 290 else 0.
            for g, v in T.items(): O.add(n, g, *[alloy.place(q, ax, left, alloy.lip(ax, J)+e) for q in v])
