"""Номерные таблички: логотип клиента на чёрном щитке в рамке, спереди и сзади. Отдельные объекты, в конфигураторе выключаются"""
import os, re, numpy as np, geo, lib as L, emblem
from shapely.geometry import Polygon
DEPS = ('emblem',); FONT = 'manrope-latin-600-normal'          # контуры без перекрытий (instancer, OverlapMode.REMOVE)
HERE = os.path.dirname(os.path.abspath(__file__))
def mark(n=6):
    """знак AS с сайта: контуры в долях высоты, начало в левом нижнем углу"""
    pol = None
    for d in open(os.path.join(HERE, 'mark.txt')).read().split('\n'):
        for sub in re.findall(r'M[^M]+', d):
            c = []; cur = None
            for op, a in re.findall(r'([MLCZ])([^MLCZ]*)', sub):
                v = np.array([float(x) for x in re.findall(r'-?\d+\.?\d*', a)]).reshape(-1, 2)
                if op in 'ML': c += list(v)
                elif op == 'C':
                    for q in v.reshape(-1, 3, 2): p0 = c[-1]; t = np.linspace(0, 1, n+1)[1:, None]; c += list((1-t)**3*p0+3*t*(1-t)**2*q[0]+3*t*t*(1-t)*q[1]+t**3*q[2])
            if len(c) > 2: q = Polygon(np.array(c)).buffer(0); pol = q if pol is None else pol.symmetric_difference(q)
    x0, y0, x1, y1 = pol.bounds; k = lambda q: np.c_[(np.array(q)[:, 0]-x0), y1-np.array(q)[:, 1]]/(y1-y0)
    return [(L.dedup(k(g.exterior.coords[:-1]), 1e-4), [L.dedup(k(h.coords[:-1]), 1e-4) for h in g.interiors]) for g in (pol.geoms if hasattr(pol, 'geoms') else [pol]) if g.area > 20], (x1-x0)/(y1-y0)
def ink(G, h, x, y, z=.7):
    """контуры высотой h, выпуклые на z"""
    f = lambda q: np.asarray(q)*h+[x, y]; return [L.plate(L.ccw(f(o)), z, -.1, .12, holes=[f(q) for q in hs], hbev=.12, step=14., seg=2) for o, hs in G]
def build(O, name, f, drop):
    bend = lambda P: np.concatenate([P[..., :2], P[..., 2:]-drop*(P[..., :1]/260)**2], -1); put = lambda D: L.put(dict((lambda B: dict(B, P=B['P']*1e-3, uv=B['uv']*1e-3))(L.warp(D, bend, 1e-2))), f); add = lambda m, D: O.add(name, m, put(D)); up = lambda D, z, y=0: dict(D, P=D['P']+[0, y, z])
    r = lambda w, h, q, y=0.: L.dense(L.rect(w, h, q, (0, y), 6), 14.)
    add('plastic_ext', up(L.plate(r(526., 132., 9.), 9.2, .6, 1.5, holes=[r(512., 104., 5., 8.)], hbev=.7, hz0=6.4, step=14., seg=3), 0))
    for x in (-205., -70., 70., 205.): add('plastic_ext', up(L.plate(L.rect(26., 3.2, 1., (x, -47.4), 3), 9.9, 8.6, .5, step=14., seg=2), 0))          # защёлки рамки
    add('plate', L.plate(r(516., 108., 6., 8.), 7.4, 6.4, .3, step=14., seg=2))
    add('plate_ink', L.plate(r(500., 93., 9., 8.), 7.75, 7.3, .15, holes=[r(496.6, 89.6, 7.4, 8.)], hbev=.15, step=14., seg=2))
    G, w = mark(); T1, w1 = emblem.glyphs('Car Import', FONT); T2, w2 = emblem.glyphs('& Sales', FONT); H, h = 66., 23.; W = w*H+20+max(w1, w2)*h; x = -W/2
    for D in ink(G, H, x, 8-H/2)+ink(T1, h, x+w*H+20, 8+6.2)+ink(T2, h, x+w*H+20, 8-6.2-h+1.): add('plate_ink', up(D, 7.4))
    for s in (-1, 1): add('chrome', dict((lambda D: dict(D, P=D['P']+[s*234., 8., 7.4]))(L.revolve(np.array([(8.4, -.4), (8.3, .9), (7.6, 1.7), (6., 2.1), (3., 2.35), (.001, 2.4)]), 48, 40))))
def main(c, O, ic):
    """сзади плоскость площадки под номер, спереди середина бампера"""
    n = np.array([.968, 0, .25]); n /= np.linalg.norm(n); u = np.array([0, 1., 0]); build(O, 'Plate_R', L.F(np.array([3.8452, 0, .958]), u, np.cross(n, u)), 4.5)
    n = np.array([-1., 0, -.028]); n /= np.linalg.norm(n); u = np.array([0, -1., 0]); build(O, 'Plate_F', L.F(np.array([-.9361, 0, .528]), u, np.cross(n, u)), 9.)
