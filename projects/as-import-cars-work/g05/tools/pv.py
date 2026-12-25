# детали BMW вблизи с подписанными номерами: pv.py "(центр)" "(вправо)" "(вверх)" <ширина мм> <высота мм> <px/мм> <выход> <номера через запятую>
import sys; sys.path.insert(0, '/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, lib as L, geo
from car import Car
from PIL import Image, ImageDraw
from mathutils.bvhtree import BVHTree
c0, u, v = (np.array(eval(q), float) for q in sys.argv[1:4]); w, h, s = map(float, sys.argv[4:7]); out = sys.argv[7]; ids = eval('['+sys.argv[8]+']'); u /= np.linalg.norm(u); v = v-u*(v@u); v /= np.linalg.norm(v); n = np.cross(u, v)
OFF = float(sys.argv[9]) if len(sys.argv) > 9 else .06
c = Car(); D = [c.smooth(i, k=2) for i in ids]; P = np.concatenate([d['P'] for d in D]); N = np.concatenate([d['N'] for d in D]); K = np.concatenate([np.full(len(d['P']), i) for i, d in zip(ids, D)]); t = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(len(P)*3).reshape(-1, 3).tolist(), all_triangles=True)
W, H = int(w*s), int(h*s); im = np.zeros((H, W, 3), np.uint8); idm = np.zeros((H, W), int); l = geo.unit(np.array([.35, .5, .8])); rng = np.random.default_rng(3); col = {i: 90+rng.integers(0, 150, 3) for i in ids}; dep = np.full((H, W), np.nan)
for y in range(H):
    for x in range(W):
        o = c0+u*(x/s-w/2)*.001+v*(h/2-y/s)*.001; r = t.ray_cast((o+n*OFF).tolist(), (-n).tolist(), OFF*2+.04)
        if r[0] is None: continue
        i = r[2]; a = N[i].mean(0); q = np.array([a@u, a@v, a@n]); im[y, x] = np.clip(np.array(col[K[i]])*(.25+.85*max(q@l, 0)), 0, 255); idm[y, x] = K[i]; dep[y, x] = OFF*1e3-r[3]*1e3
I = Image.fromarray(im); d = ImageDraw.Draw(I)
for i in ids:
    ys, xs = np.nonzero(idm == i)
    if len(xs) > 20: k = np.argmin((xs-np.median(xs))**2+(ys-np.median(ys))**2); d.text((xs[k]-8, ys[k]-5), str(i), fill=(255, 255, 0)); print(i, 'u %.1f..%.1f v %.1f..%.1f w %.1f..%.1f' % (xs.min()/s-w/2, xs.max()/s-w/2, h/2-ys.max()/s, h/2-ys.min()/s, np.nanpercentile(dep[ys, xs], 2), np.nanpercentile(dep[ys, xs], 98)))
for g in range(-int(w/2)//10*10, int(w/2)+1, 10): x = (g+w/2)*s; d.line([(x, 0), (x, 6)], fill=(0, 255, 255)); d.text((x+2, 0), str(g), fill=(0, 255, 255))
for g in range(-int(h/2)//10*10, int(h/2)+1, 10): y = (h/2-g)*s; d.line([(0, y), (6, y)], fill=(0, 255, 255)); d.text((8, y-5), str(g), fill=(0, 255, 255))
I.save(out, quality=92)
