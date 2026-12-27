"""плоский контур -> снимок гомографией (без соответствий), развёртка в мм. функции fit(контур мм, точки снимка, 4 пары для старта), sheet(...)"""
import numpy as np
from PIL import Image, ImageDraw
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
H = lambda p, Q: (lambda q: q[:, :2]/q[:, 2:])(np.c_[Q, np.ones(len(Q))]@np.array([[p[0], p[1], p[2]], [p[3], p[4], p[5]], [p[6], p[7], 1.]]).T)
def fit(O, C, S, T, fs=.7):
    A = []
    for (u, v), (x, y) in zip(S, T): A += [[u, v, 1, 0, 0, 0, -u*x, -v*x, x], [0, 0, 0, u, v, 1, -u*y, -v*y, y]]
    A = np.array(A, float); p0 = np.linalg.lstsq(A[:, :8], A[:, 8], rcond=None)[0]; sc = np.maximum(np.abs(p0), [.1, .1, 1, .1, .1, 1, 1e-4, 1e-4]); f = lambda p: cKDTree(H(p*sc, O)).query(C)[0]; r = least_squares(f, p0/sc, loss='soft_l1', f_scale=fs); e = f(r.x); print('невязка контура, px: медиана %.2f, макс %.2f' % (np.median(e), e.max()), e.round(1)); return r.x*sc
def inv(p, X):
    M = np.linalg.inv(np.array([[p[0], p[1], p[2]], [p[3], p[4], p[5]], [p[6], p[7], 1.]])); q = np.c_[X, np.ones(len(X))]@M.T; return q[:, :2]/q[:, 2:]
def sheet(F, p, o, mm, box, O=None, g=1., st=10, flip=False):
    im = np.asarray(Image.open(F).convert('RGB'), float); k = im.shape[1]/1920; a0, a1, b0, b1 = box; n, m = round((a1-a0)/mm), round((b1-b0)/mm); u, v = np.meshgrid(a0+(np.arange(n)+.5)*mm, b1-(np.arange(m)+.5)*mm); q = H(p, np.c_[u.ravel(), v.ravel()])*k; R = np.stack([map_coordinates(im[..., c], [q[:, 1]-.5, q[:, 0]-.5], order=3).reshape(m, n) for c in range(3)], -1); J = Image.fromarray((255*(np.clip(R, 0, 255)/255)**g).astype('uint8')); d = ImageDraw.Draw(J)
    if st:
        for a in np.arange(np.ceil(a0/st)*st, a1, st): x = (a-a0)/mm; d.line([(x, 0), (x, m)], fill=(150, 60, 60)); d.text((x+2, 1), '%g' % a, fill=(255, 230, 0))
        for b in np.arange(np.ceil(b0/st)*st, b1, st): y = (b1-b)/mm; d.line([(0, y), (n, y)], fill=(150, 60, 60)); d.text((2, y+1), '%g' % b, fill=(255, 230, 0))
    if O is not None: w = [((a-a0)/mm, (b1-b)/mm) for a, b in O]; d.line(w+[w[0]], fill=(0, 220, 255))
    J.save(o, quality=93); print(o, J.size)
