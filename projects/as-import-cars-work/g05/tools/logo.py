"""логотипы аудиосистем: картинка с Викисклада -> контуры (субпиксель), высота прописной = 1, базовая линия = 0. Запись в g05/detail/logos.json"""
import sys, json, numpy as np
from PIL import Image
from contourpy import contour_generator
from shapely.geometry import Polygon
from shapely.ops import unary_union
R = '/tmp/claude-0/s/616312895387/scratchpad/ref/bw/svg/'; OUT = {}
def trace(f, box=None, tol=.22):
    a = np.asarray(Image.open(R+f).convert('LA'), float); a = a[..., 1]*(1-a[..., 0]/255)          # чёрное на прозрачном
    if box: a = a[box[1]:box[3], box[0]:box[2]]
    a = np.pad(a, 2); C = [np.asarray(l) for l in contour_generator(z=a).lines(127.5)]; P = [Polygon(l) for l in C if len(l) > 5]; P = [p.buffer(0) for p in P if p.area > 6]; P.sort(key=lambda p: -p.area); S = []
    for p in P:
        d = sum(q.contains(p.representative_point()) for q in P if q is not p and q.area > p.area); S.append((d, p))
    out = []
    for d, p in S:
        if d % 2: continue
        h = [q for e, q in S if e == d+1 and p.contains(q.representative_point())]; out.append(Polygon(p.exterior.coords, [q.exterior.coords for q in h]).simplify(tol))
    return sorted(out, key=lambda p: p.bounds[0])
def norm(G, y0, h):          # y0 = базовая линия (px), h = высота прописной
    x0 = min(g.bounds[0] for g in G); f = lambda r: [[round((x-x0)/h, 4), round((y0-y)/h, 4)] for x, y in list(r.coords)[:-1]]
    return [dict(o=f(g.exterior), h=[f(i) for i in g.interiors]) for g in G]
B = trace('Bowers_and_Wilkins_logo.png'); b = [g.bounds for g in B]; print('B&W: фигур', len(B), 'точек', sum(len(g.exterior.coords)+sum(len(i.coords) for i in g.interiors) for g in B)); i = B[0].bounds; OUT['bw'] = norm(B, i[3], i[3]-i[1])
H = trace('Harman_Kardon_logo.png', (0, 0, 1962, 206)); i = H[0].bounds; print('HK: фигур', len(H), [tuple(np.round(g.bounds)) for g in H]); OUT['hk'] = norm(H, i[3], i[3]-i[1])
for k, v in OUT.items(): X = np.array([p for g in v for p in g['o']]); print(k, 'ширина', X[:, 0].max().round(3), 'низ/верх', X[:, 1].min().round(3), X[:, 1].max().round(3))
json.dump(OUT, open(sys.argv[1], 'w'), separators=(',', ':'))
