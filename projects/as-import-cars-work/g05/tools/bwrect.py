"""центральный динамик B&W: снимок X7 M60i -> план детали. bwrect.py <выход> <мм/px> y0,y1,x0,x1 (мм, y вправо, x от стекла к водителю)"""
import sys, numpy as np, lib as L
from PIL import Image, ImageDraw
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
F = '/tmp/claude-0/s/616312895387/scratchpad/ref/bw/5760-2025_BMW_X7_M60i_Interior.jpg'
OUT = L.rnd(np.array([(586, -164), (612, -168.5), (735, -111), (775.5, -62), (775.5, 62), (735, 111), (612, 168.5), (586, 164)], float), [10, 6, 60, 34, 34, 60, 6, 10], 10); OUT = L.resample(OUT, .5, True)[:, ::-1]        # (y, x)
C = np.array([(100, 70), (200, 72), (300, 74), (430, 78), (560, 81), (750, 86), (940, 91), (1130, 98), (1330, 105), (1520, 114), (1700, 122), (1800, 128), (1850, 158), (1840, 185), (1790, 245), (1700, 325), (1600, 400), (1550, 428), (1480, 440), (1200, 440), (960, 437), (700, 425), (480, 405), (430, 396), (380, 373), (320, 330), (240, 260), (150, 175), (60, 105), (35, 85)], float)/5.507246+[845, 372]
H = lambda p, Q: (lambda q: q[:, :2]/q[:, 2:])(np.c_[Q, np.ones(len(Q))]@np.array([[p[0], p[1], p[2]], [p[3], p[4], p[5]], [p[6], p[7], 1.]]).T)
S = np.array([(-164, 586), (164, 586), (-111, 735), (111, 735)], float); T = np.array([(855, 384.5), (1177, 395.5), (905, 437), (1132, 447)], float); A = []
for (u, v), (x, y) in zip(S, T): A += [[u, v, 1, 0, 0, 0, -u*x, -v*x, x], [0, 0, 0, u, v, 1, -u*y, -v*y, y]]
A = np.array(A); p0 = np.linalg.solve(A[:, :8], A[:, 8]); sc = np.array([1, 1, 100, 1, 1, 100, 1e-3, 1e-3])
f = lambda p: cKDTree(H(p*sc, OUT)).query(C)[0]; r = least_squares(f, p0/sc, loss='soft_l1', f_scale=.5, x_scale=np.maximum(np.abs(p0/sc), 1e-2)); p = r.x*sc; e = f(r.x); print('невязка контура, px: медиана %.2f, макс %.2f' % (np.median(e), e.max()))
np.save('bwH.npy', p)
if __name__ == '__main__':
    o, mm = sys.argv[1], float(sys.argv[2]); a0, a1, b0, b1 = map(float, sys.argv[3].split(',')); im = np.asarray(Image.open(F).convert('RGB'), float); k = im.shape[1]/1920; n, m = round((a1-a0)/mm), round((b1-b0)/mm); u, v = np.meshgrid(a0+(np.arange(n)+.5)*mm, b0+(np.arange(m)+.5)*mm); q = H(p, np.c_[u.ravel(), v.ravel()])*k; R = np.stack([map_coordinates(im[..., c], [q[:, 1]-.5, q[:, 0]-.5], order=3).reshape(m, n) for c in range(3)], -1); g = float(sys.argv[4]) if len(sys.argv) > 4 else 1.
    J = Image.fromarray((255*(np.clip(R, 0, 255)/255)**g).astype('uint8')); d = ImageDraw.Draw(J); st = float(sys.argv[5]) if len(sys.argv) > 5 else 20
    if st:
        for a in np.arange(np.ceil(a0/st)*st, a1, st): x = (a-a0)/mm; d.line([(x, 0), (x, m)], fill=(255, 60, 60) if a == 0 else (150, 60, 60)); d.text((x+2, 1), '%g' % a, fill=(255, 230, 0))
        for b in np.arange(np.ceil(b0/st)*st, b1, st): y = (b-b0)/mm; d.line([(0, y), (n, y)], fill=(150, 60, 60)); d.text((2, y+1), '%g' % b, fill=(255, 230, 0))
    w = [tuple((q-[a0, b0])/mm) for q in OUT]; d.line(w+[w[0]], fill=(0, 220, 255)); J.save(o, quality=92); print(J.size)
