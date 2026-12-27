"""ошибка сглаженных нормалей против эталонного многочлена (высоты и нормали BMW): nerr.py <номер> x0,x1,z0,z1 <степень> "(параметры)" ..."""
import sys, car as C, geo, numpy as np
i = int(sys.argv[1]); x0, x1, z0, z1 = map(float, sys.argv[2].split(',')); d = int(sys.argv[3]); c = C.Car(); D = c.raw(i); P = D['P'].reshape(-1, 3); N = D['N'].reshape(-1, 3); s = np.sign(np.median(P[:, 1])); q = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 2] > z0) & (P[:, 2] < z1) & (N[:, 1]*s > .3); P, N = P[q], N[q]; _, u = np.unique(np.round(P*1e4), axis=0, return_index=True); P, N = P[u].astype(float), N[u].astype(float)
I = [(a, b) for a in range(d+1) for b in range(d+1-a)]; T = lambda t: np.polynomial.chebyshev.chebvander(t, d); dT = lambda t: np.stack([np.polynomial.chebyshev.chebval(t, np.polynomial.chebyshev.chebder(np.eye(d+1)[k])) if k else 0*t for k in range(d+1)], 1); rx, rz = (x1-x0)/2, (z1-z0)/2
def B(p): X = (p[:, 0]-(x0+x1)/2)/rx; Z = (p[:, 2]-(z0+z1)/2)/rz; a, b, e, f = T(X), T(Z), dT(X), dT(Z); return [np.stack(l, 1) for l in ([a[:, i]*b[:, j] for i, j in I], [e[:, i]*b[:, j]/rx for i, j in I], [a[:, i]*f[:, j]/rz for i, j in I])]
A, Ax, Az = B(P); k = np.linalg.lstsq(np.concatenate([A, .02*Ax, .02*Az]), np.r_[P[:, 1], -.02*N[:, 0]/N[:, 1], -.02*N[:, 2]/N[:, 1]], rcond=None)[0]
def nrm(p): _, ax, az = B(p); n = np.stack([-(ax@k), np.ones(len(p)), -(az@k)], 1)*s; return n/np.linalg.norm(n, axis=1)[:, None]
g = np.degrees(np.arccos(np.clip((nrm(P)*N).sum(1), -1, 1))); print('эталон: вершин', len(P), 'нормали файла: медиана %.2f 90%% %.2f макс %.2f' % tuple(np.percentile(g, (50, 90, 100))), 'высота ско %.3f мм' % ((A@k-P[:, 1]).std()*1e3))
D0 = c.smooth(i, k=4, strips=True); p = D0['P'].reshape(-1, 3); mx, mz = .06*(x1-x0), .06*(z1-z0); q = (p[:, 0] > x0+mx) & (p[:, 0] < x1-mx) & (p[:, 2] > z0+mz) & (p[:, 2] < z1-mz) & (D0['N'].reshape(-1, 3)[:, 1]*s > .3); R = nrm(p[q].astype(float))
def rep(nm, M): m = geo.unit(M.reshape(-1, 3)[q].astype(float)); g = np.degrees(np.arccos(np.clip((m*R).sum(1), -1, 1))); print('%-34s медиана %.3f 90%% %.3f 99%% %.3f макс %.3f' % (nm, *np.percentile(g, (50, 90, 99, 100))))
rep('PN', D0['N'])
import time
for a in sys.argv[4:]: t=time.time(); r=geo.fair3(D0, 4, **eval('dict('+a.lstrip('f')+')'))['N']; rep(a or 'fair3', r); print('   %.1f с' % (time.time()-t))
