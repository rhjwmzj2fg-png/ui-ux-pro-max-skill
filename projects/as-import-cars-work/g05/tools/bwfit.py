"""уточнение камеры: контур + осевой шов + симметрия дуги + правильность шестиугольной сетки; лишний параметр: длина пластины вдоль машины"""
import os; os.environ.pop('FIT', None)
import sys, numpy as np; sys.argv = sys.argv[:1]
import bwcam as W; from scipy.optimize import least_squares; from scipy.spatial import cKDTree
cp = lambda *P: np.array(P, float)/5.507246+[845, 372]
SEAM = cp((940, 60), (942, 88), (962, 444), (964, 490)); PAIR = [cp((627, 378), (1290, 403)), cp((678, 384), (1238, 407)), cp((712, 240), (1166, 252)), cp((775, 312), (1130, 322))]
# узлы сетки: строки по 6 отверстий в левой и правой части (центры, снятые с увеличенного кадра)
def ray(p, q):
    R = W.rot(p[:3], np.array([p[3], p[4], 1.19]), p[5]); f = p[6]*W.W; d = np.c_[(q[:, 0]-W.W/2-p[7])/f, (q[:, 1]-W.Hh/2-p[8])/f, np.ones(len(q))]@R; return d/np.linalg.norm(d, axis=1)[:, None]
def res(z, s=None):
    p = z[:9]; k = z[9]; O = W.OUT.copy(); O[:, 0] = .586+(O[:, 0]-.586)*k; q = W.proj(p, np.c_[O, W.surf(O[:, 0], O[:, 1])]); a = cKDTree(q).query(W.C)[0]
    d = ray(p, SEAM); t = -p[1]/d[:, 1]; X = p[:3]+d*t[:, None]; b = (X[:, 2]-W.surf(X[:, 0], X[:, 1]))*1e3*.3          # луч через шов при y=0 должен лежать на поверхности
    c = []
    for P in PAIR:
        d = ray(p, P); m = np.array([1, -1, 1]); e0, e1 = p[:3], p[:3]*m; d0, d1 = d[0], d[1]*m; n = np.cross(d0, d1); n /= np.linalg.norm(n); c.append((e1-e0)@n*1e3)       # зеркальный луч пересекает левый
    return np.r_[a, b, np.array(c)*.6, (p[6]-.78)*3, p[7]*.03, p[8]*.03, (k-1)*5]
w = np.array([1, 1, 1, 1, 1, 1, 1, 40, 40, 1.]); best = None
for ex in (1.75, 2.0, 2.3):
    for ez in (1.45, 1.55, 1.7):
        for f0 in (.7, .82):
            p0 = np.array([ex, 0, ez, 1.23, 0, 0, f0, 0, 0]); c0 = lambda p: W.proj(p, W.O3).mean(0)-W.C.mean(0)
            for _ in range(4): s = 1e-3; J = np.stack([(c0(p0+np.eye(9)[i]*s)-c0(p0))/s for i in (3, 4)], 1); p0[3:5] -= np.clip(np.linalg.solve(J, c0(p0)), -.6, .6)
            try: r = least_squares(lambda q: res(q*w), np.r_[p0, 1.]/w, loss='soft_l1', f_scale=.7, max_nfev=150)
            except Exception as e: continue
            if best is None or r.cost < best[0]-1e-3: best = (r.cost, r.x*w); print('старт %.2f %.2f %.2f' % (ex, ez, f0), 'цена %.2f' % r.cost, (r.x*w).round(3))
z = best[1]; e = res(z); print('контур', e[:30].round(1), 'шов', (e[30:34]/.3).round(1), 'пары, мм', (e[34:38]/.6).round(1)); np.save('bwcam.npy', z[:9]); print('длина пластины ×%.3f' % z[9])
