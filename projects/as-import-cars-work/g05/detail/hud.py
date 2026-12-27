# Проекция на лобовое (HUD): рамка в уступе торпедо, чаша, тёмное вогнутое стекло над проектором, заглушка для машины без проекции и сама картинка перед глазами водителя.
import numpy as np, lib as L
from lib import unit
from top import outn, faced, mm
TAKES = (604, 625); DEPS = ('top', 'front', 'uph', 'roof')
HOLE = np.array([(548.6, -320.6, 1195.8), (538.9, -255.9, 1196.8), (560.0, -257.5, 1192.8), (581.3, -259.8, 1190.3), (596.5, -261.8, 1191.3), (641.6, -269.1, 1200.0), (695.4, -280.2, 1210.5), (724.5, -287.3, 1216.1), (745.4, -293.5, 1220.2), (751.1, -296.6, 1221.3), (753.5, -298.9, 1221.7), (756.9, -307.0, 1222.5), (760.5, -326.8, 1223.2), (762.8, -348.0, 1223.5), (765.3, -387.0, 1223.4), (765.1, -440.8, 1221.7), (764.2, -457.1, 1220.8), (763.0, -468.2, 1220.0), (759.8, -478.6, 1218.9), (756.5, -481.7, 1218.0), (744.5, -486.8, 1215.3), (704.5, -497.8, 1206.2), (653.2, -508.8, 1193.9), (641.8, -510.8, 1191.6), (627.8, -513.1, 1189.9), (614.4, -515.2, 1189.6), (603.7, -516.6, 1190.5), (593.4, -517.8, 1192.1), (581.4, -474.6, 1193.0), (567.5, -417.2, 1194.1), (559.3, -378.7, 1194.8)])     # внутренняя кромка уступа BMW, мм
TOP = np.array([(538.9, -255.9), (756.5, -301.), (762., -478.), (593.4, -517.8)]); LOW = np.array([(515., -282.), (665.9, -267.), (721.5, -469.), (566., -497.6)])      # углы проёма и стекла: перед справа, зад справа, зад слева, перед слева
EYE, DIST, DOWN, SIZE = np.array([1.72, -.398, 1.40]), 2.2, 5.6, (.178, .089)       # глаз водителя; мнимое изображение: 7 x 3,5 дюйма, 2,2 м, взгляд чуть вниз
sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1))
def ringed(P, r, step):
    """замкнутый контур: углы не острее r, шаг step, против часовой"""
    from shapely.geometry import Polygon
    g = Polygon(P[:, :2]).buffer(-r, quad_segs=16).buffer(r, quad_segs=16).exterior; n = int(round(g.length/step)); return L.ccw(np.array([g.interpolate(i*g.length/n).coords[0] for i in range(n)]))
def station(p, corners):
    """номер стороны + доля длины вдоль неё для каждой точки контура"""
    k = [int(np.argmin(np.linalg.norm(p-c, axis=1))) for c in corners]; n = len(p); s = np.linalg.norm(np.roll(p, -1, 0)-p, axis=1); u = np.zeros(n); sg = 1 if (k[1]-k[0]) % n < (k[3]-k[0]) % n else -1; k = k if sg > 0 else [k[0], k[3], k[2], k[1]]; lab = [0, 1, 2, 3, 4] if sg > 0 else [4, 3, 2, 1, 0]
    for j in range(4):
        i = np.arange(k[j], k[j]+(k[(j+1) % 4]-k[j]) % n) % n; t = np.r_[0, np.cumsum(s[i])]; u[i] = lab[j]+(lab[j+1]-lab[j])*t[:-1]/t[-1]
    return u % 4
class Box:
    def __init__(s, car):
        from scipy.ndimage import gaussian_filter1d as gf
        q = np.unique(np.round(car.raw(625)['P'].reshape(-1, 3)*1e3, 1), axis=0); s.g = L.tps(q, .4); s.pane = L.ccw(q[:, :2][__import__('scipy.spatial').spatial.ConvexHull(q[:, :2]).vertices]); s.l = L.tps(HOLE, .05); s.sk = L.Skin(car.smooth(579, k=4)); s.p = ringed(HOLE, 3.5, 2.6); s.n = outn(s.p); s.u = station(s.p, TOP); a, b = TOP[0], TOP[3]; t = unit(b-a); s.front = np.abs((s.p-a)@np.array([-t[1], t[0]])); f = sm(1-s.front/34.); s.do = 11.1-3.1*f
        z = s.dash(s.p+s.n*17.5)-s.l(*s.p.T); s.h = gf(np.clip(z-1.3, 1.7, 6.6)*(1-f)+1.7*f, 5, mode='wrap')
    def dash(s, p): return np.array([s.sk.ray(np.array([x*1e-3, y*1e-3, 1.4]), np.array([0, 0, -1.]))[0][2]*1e3 for x, y in p])
    def tray(s, O):
        r = ringed(np.c_[s.pane, s.pane[:, :1]], 5., 1.2); u = station(r, LOW); k = np.argsort(u); r, u = r[k], u[k]; G = np.stack([np.interp(s.u, np.r_[u-4, u, u+4], np.tile(r[:, i], 3)) for i in (0, 1)], -1); G = np.c_[G, s.g(*G.T)-1.4]
        N = np.c_[s.n, 0*s.n[:, :1]]; Z = np.array([0, 0, 1.]); up = np.tile(Z, (len(N), 1)); top = s.l(*s.p.T)+s.h; at = lambda d, h: np.c_[s.p+s.n*np.reshape(d, (-1, 1)), top+h]; e = 1.1; w = np.linspace(0, np.pi/2, 5)
        X = [np.c_[s.p+s.n*s.do[:, None], s.l(*s.p.T)-.6]]+[at(s.do-e*(1-np.cos(a)), -e*(1-np.sin(a))) for a in w]; V = [up]+[up*np.cos(a)-N*np.sin(a) for a in w]; A = at(2.4, -.3); C = at(0., -.45); W = unit(G-C); B = C+W*3.2; V0 = unit(C-A); q = np.linspace(0, 1, 7)[:, None, None]; X += list((1-q)**2*A+2*q*(1-q)*C+q*q*B); V += list(unit((1-q)*(C-A)+q*(B-C))); X.append(G); V.append(W)
        O.add('HUD_Tray', 'hud_tray', mm(faced(np.array(X), np.array(V), 1, N, True)))
    def glass(s, O):
        from shapely.geometry import Polygon
        g = np.array(Polygon(s.pane).buffer(2.).exterior.coords)[:-1]; D = L.gridfill(L.ccw(g), step=5.); O.add('HUD_Glass', 'glass_black', mm(L.drape(D, s.g, 1e-2))); O.add('HUD_Glass', 'black', mm(L.facing(L.drape(L.gridfill(L.ccw(g), step=12.), lambda x, y: s.g(x, y)-1.6, 1e-2), (0, 0, -1.))))
    def blank(s, O):
        """заглушка: обивка торпедо продолжается через проём, вокруг тонкий стык"""
        P = []; f = sm(1-s.front/34.)
        for d in (17.5, 20., 25., 31., 38.): k = np.arange(0, len(s.p), 4); q = s.p[k]+s.n[k]*(d-9.*f[k])[:, None]; P.append(np.c_[q, s.dash(q)])
        P = np.vstack(P); t = L.tps(P, 6.); print('заглушка HUD: отклонение от обивки, мм', np.abs(t(*P[:, :2].T)-P[:, 2]).max().round(2)); c = s.p+s.n*s.do[:, None]; O.add('HUD_Blank', 'dash_top', mm(L.drape(L.plate(L.dense(L.ccw(c), 3.), -.25, -5.5, 1.3, step=6., seg=4), t, 1e-2)))
def image(O):
    """мнимое изображение: плоскость перед глазами водителя, видна только с его места"""
    a = np.radians(DOWN); d = np.array([-np.cos(a), 0, -np.sin(a)]); u = np.array([0, 1., 0]); D = L.flat(L.rect(*SIZE)); D = dict(D, uv=D['uv']/np.array(SIZE)+.5); O.add('HUD_Image', 'scr_hud', L.put(D, L.F(EYE+d*DIST, u, np.cross(-d, u)))); O.piv['HUD_Image'] = tuple(EYE+d*DIST)
def main(car, O, ic): b = Box(car); b.tray(O); b.glass(O); b.blank(O); image(O)
