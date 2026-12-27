"""orw.py <f|r|t (крыша сверху: u = x-2 м назад, v = y вправо)|qL|dL|dfL> <выход> <мм/px> u0,u1,v0,v1 "камера[:гамма[:сдвиг u,v]]" … : снимок, развёрнутый на стекло. f = лобовое 1268, r = заднее 1082, dfL = окно передней двери 1196, dL = задней 1194, qL = форточка 1269.
Оси: u поперёк (для боковых окон вдоль машины), v вверх по стеклу, мм; начало в базовой точке FR. BMW=номера: их видимые границы красным; GRID=шаг сетки, мм"""
import sys, os, numpy as np, car, slz, geo, lib as L
from PIL import Image, ImageDraw
from mathutils.bvhtree import BVHTree; from mathutils import Vector
from scipy.ndimage import map_coordinates
from scipy.interpolate import griddata
FR = {'f': ((.774, 0, 1.36), (0, 1., 0), (.857, 0, .515), 1268), 'r': ((3.66, 0, 1.41), (0, 1., 0), (-.748, 0, .664), 1082), 't': ((2., 0, 1.69), (1., 0, 0), (0, 1., 0), (409, 418, 1214, 1215))}
def frame(k, c=None):
    if k in FR: o, u, v, n = FR[k]; o, u, v = map(np.array, (o, u, v)); v = v/np.linalg.norm(v); return o, u, v, np.cross(u, v)*(1 if k in 'ft' else -1)*(-1 if k == 'f' else 1), n
    n = dict(dfL=1196, dfR=1197, dL=1194, dR=1195, qL=1269, qR=1270)[k]; P = np.asarray(c.raw(n)['P']).reshape(-1, 3); o = (P.min(0)+P.max(0))/2; q = P-P.mean(0); w = np.linalg.svd(q[::max(1, len(q)//4000)], full_matrices=False)[2][2]; w = w*np.sign(w[1])*(1 if k.endswith('R') else -1); u = np.array([1., 0, 0]); u -= w*(u@w); u /= np.linalg.norm(u); v = np.cross(w, u); v *= np.sign(v[2]); return o, u, v, w, n
if __name__ == '__main__':
    c = car.Car(); k, out, mm = sys.argv[1], sys.argv[2], float(sys.argv[3]); u0, u1, v0, v1 = map(float, sys.argv[4].split(',')); o, eu, ev, ew, n = frame(k, c)
    if k == 'f' and ew[0] > 0: ew = -ew
    if k == 'r' and ew[0] < 0: ew = -ew
    P = np.asarray(c.raw(*(n if isinstance(n, tuple) else (n,)))['P']).reshape(-1, 3); T = BVHTree.FromPolygons(P.tolist(), np.arange(len(P)).reshape(-1, 3).tolist()); us = np.arange(u0, u1+12, 12.); vs = np.arange(v0, v1+12, 12.)
    H = np.array([[(lambda q: np.nan if q is None else (np.array(q)-o)@ew*1e3)(T.ray_cast(Vector(o+(eu*a+ev*b)*1e-3+ew*.5), Vector(-ew))[0]) for a in us] for b in vs]); U, V = np.meshgrid(us, vs); g = np.isfinite(H); H = np.where(g, H, griddata((U[g], V[g]), H[g], (U, V), method='nearest'))
    W, h = int((u1-u0)/mm), int((v1-v0)/mm); uu, vv = np.meshgrid(u0+(np.arange(W)+.5)*mm, v1-(np.arange(h)+.5)*mm); D = map_coordinates(H, [(vv-v0)/12, (uu-u0)/12], order=1, mode='nearest'); px = lambda a, b: ((a-u0)/mm, (v1-b)/mm)
    B = []
    for m in [int(x) for x in os.environ.get('BMW', '').split(',') if x]:
        for p, *_ in L.borders(c.raw(m)): q = (np.asarray(p)-o)@np.stack([eu, ev, ew], 1)*1e3; B.append((m, q))
    R = []
    for a in sys.argv[5:]:
        cam, *s = a.split(':'); gm = float(s[0]) if s and s[0] else 1.; su, sv = map(float, s[1].split(',')) if len(s) > 1 else (0, 0); Q = slz.U(cam); f = os.path.basename(Q.J['photo']); b = '../ref/big/'+f; im = Image.open(b if os.path.exists(b) else '../ref/hi/'+f).convert('RGB'); K = im.width/1920
        X = (o+(eu*(uu+su)[..., None]+ev*(vv+sv)[..., None]+ew*D[..., None])*1e-3)*1e3; q = Q.px(X.reshape(-1, 3)); A = np.asarray(im, float); O = np.stack([map_coordinates(A[..., i], [q[:, 1]*K, q[:, 0]*K], order=1, mode='constant').reshape(h, W) for i in range(3)], -1); O = 255*(np.clip(O, 0, 255)/255)**(1/gm); m = Image.fromarray(O.astype(np.uint8)); d = ImageDraw.Draw(m)
        for z, q in B: d.line([px(x[0], x[1]) for x in q], fill=(255, 40, 40))
        G = float(os.environ.get('GRID', 0))
        if G:
            for v in np.arange(np.ceil(u0/G)*G, u1, G): d.line([px(v, v0), px(v, v1)], fill=(255, 210, 0)); d.text((px(v, v1)[0]+2, 2), str(int(v)), fill=(255, 0, 255))
            for v in np.arange(np.ceil(v0/G)*G, v1, G): d.line([px(u0, v), px(u1, v)], fill=(0, 200, 220)); d.text((2, px(0, v)[1]+1), str(int(v)), fill=(255, 0, 255))
        d.text((W//2, 4), cam, fill=(255, 0, 0)); R.append(m)
    m = Image.new('RGB', (W, (h+6)*len(R))); [m.paste(r, (0, i*(h+6))) for i, r in enumerate(R)]; m.save(out, quality=92); print(m.size, 'кадр', np.round(o, 3), np.round(ev, 3), np.round(ew, 3))
