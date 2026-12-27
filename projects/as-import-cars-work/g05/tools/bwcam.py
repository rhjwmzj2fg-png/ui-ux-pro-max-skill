"""камера снимка X7 M60i по контуру центрального динамика на выпуклой поверхности торпедо; развёртка: bwcam.py <выход> <мм/px> y0,y1,x0,x1 [гамма] [сетка] [высота над поверхностью, мм]"""
import sys, os, numpy as np, lib as L
from PIL import Image, ImageDraw
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
F = '/tmp/claude-0/s/616312895387/scratchpad/ref/bw/5760-2025_BMW_X7_M60i_Interior.jpg'
B = np.array([(.6162, -.1649, 1.1956), (.5834, -.1010, 1.1944), (.5808, .0002, 1.1950), (.5823, .0828, 1.1950), (.5893, .1642, 1.1945), (.6977, .1298, 1.1894), (.7459, .1052, 1.1832), (.7667, .0835, 1.1802), (.7738, .0327, 1.1793), (.7752, .0024, 1.1792), (.7725, -.0483, 1.1796), (.7666, -.0729, 1.1805), (.7507, -.0944, 1.1829), (.7099, -.1246, 1.1882)]); qf = lambda x, y: np.stack([np.ones_like(x), x, x*x, x**3, y*y], -1); KZ = np.linalg.lstsq(qf(B[:, 0], B[:, 1]), B[:, 2], rcond=None)[0]; surf = lambda x, y: qf(x, y)@KZ
OUT = L.rnd(np.array([(586, -164), (612, -168.5), (735, -111), (775.5, -62), (775.5, 62), (735, 111), (612, 168.5), (586, 164)], float), [10, 6, 60, 34, 34, 60, 6, 10], 10); OUT = L.resample(OUT, .5, True)*1e-3; O3 = np.c_[OUT, surf(OUT[:, 0], OUT[:, 1])]
C = np.array([(100, 70), (200, 72), (300, 74), (430, 78), (560, 81), (750, 86), (940, 91), (1130, 98), (1330, 105), (1520, 114), (1700, 122), (1800, 128), (1850, 158), (1840, 185), (1790, 245), (1700, 325), (1600, 400), (1550, 428), (1480, 440), (1200, 440), (960, 437), (700, 425), (480, 405), (430, 396), (380, 373), (320, 330), (240, 260), (150, 175), (60, 105), (35, 85)], float)/5.507246+[845, 372]
W, Hh = 1920, 1280; KX = float(os.environ.get('KX', '1'))
def rot(e, t, r):
    d = t-e; d /= np.linalg.norm(d); x = np.cross(d, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(d, x); return np.stack([x*np.cos(r)+y*np.sin(r), y*np.cos(r)-x*np.sin(r), d])        # строки: вправо, вниз, вперёд
def proj(p, X):
    R = rot(p[:3], np.array([p[3], p[4], 1.19]), p[5]); q = (X-p[:3])@R.T; f = p[6]*W; return np.c_[q[:, 0]/q[:, 2]*f+W/2+p[7], q[:, 1]/q[:, 2]*f+Hh/2+p[8]]
if os.path.exists('bwcam.npy') and not os.environ.get('FIT'): p = np.load('bwcam.npy')
else:
    best = None
    for f0 in ((.72, .8, .9) if not os.environ.get('F0') else (float(os.environ['F0']),)):
        for ex in (1.7, 2.1, 2.5):
            for ez in (1.45, 1.6):
                # точка прицела подбирается так, чтобы динамик попал на своё место
                p0 = np.array([ex, 0., ez, .9, 0., 0., f0, 0, 0]); w = np.array([1, 1, 1, 1, 1, 1, 1., 40, 40]); g = lambda q: np.r_[cKDTree(proj(q*w, O3)).query(C)[0], (q[6]-f0)*20, q[7]*2, q[8]*2]; 
                for it in range(2):
                    q = proj(p0, O3).mean(0)-C.mean(0); p0[4] += 0; s = 1e-3
                    J = np.stack([(proj(p0+np.eye(9)[i]*s, O3).mean(0)-proj(p0, O3).mean(0))/s for i in (3, 4)], 1); p0[3:5] -= np.clip(np.linalg.solve(J, q), -.6, .6)
                try: r = least_squares(g, p0/w, loss='soft_l1', f_scale=.6, max_nfev=120)
                except Exception as e: continue
                e = g(r.x)[:len(C)]
                if best is None or r.cost < best[0]: best = (r.cost, r.x*w, e); print('f0 %.2f старт %.1f %.2f -> невязка медиана %.2f макс %.2f' % (f0, ex, ez, np.median(e), e.max()), (r.x*w).round(3))
    p = best[1]; np.save('bwcam.npy', p); print('невязки', best[2].round(1))
if __name__ == '__main__' and len(sys.argv) > 3:
    o, mm = sys.argv[1], float(sys.argv[2]); a0, a1, b0, b1 = map(float, sys.argv[3].split(',')); im = np.asarray(Image.open(F).convert('RGB'), float); k = im.shape[1]/1920; n, m = round((a1-a0)/mm), round((b1-b0)/mm); u, v = np.meshgrid(a0+(np.arange(n)+.5)*mm, b0+(np.arange(m)+.5)*mm); up = float(sys.argv[6]) if len(sys.argv) > 6 else 0
    X = np.c_[(584.5+(v.ravel()-586)*KX)*1e-3, u.ravel()*1e-3]; q = proj(p, np.c_[X, surf(X[:, 0], X[:, 1])+up*1e-3])*k; R = np.stack([map_coordinates(im[..., c], [q[:, 1]-.5, q[:, 0]-.5], order=3).reshape(m, n) for c in range(3)], -1); g = float(sys.argv[4]) if len(sys.argv) > 4 else 1.
    J = Image.fromarray((255*(np.clip(R, 0, 255)/255)**g).astype('uint8')); d = ImageDraw.Draw(J); st = float(sys.argv[5]) if len(sys.argv) > 5 else 20
    if st:
        for a in np.arange(np.ceil(a0/st)*st, a1, st): x = (a-a0)/mm; d.line([(x, 0), (x, m)], fill=(255, 60, 60) if a == 0 else (150, 60, 60)); d.text((x+2, 1), '%g' % a, fill=(255, 230, 0))
        for b in np.arange(np.ceil(b0/st)*st, b1, st): y = (b-b0)/mm; d.line([(0, y), (n, y)], fill=(150, 60, 60)); d.text((2, y+1), '%g' % b, fill=(255, 230, 0))
        w = [tuple((q-[a0, b0])/mm) for q in OUT[:, ::-1]*1e3]; d.line(w+[w[0]], fill=(0, 220, 255))
    J.save(o, quality=92); print(J.size)
