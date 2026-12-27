"""где fair3 не применился: f3i.py <номера> x0,x1,z0,z1 [K]"""
import sys, car as C, geo, numpy as np
ids = tuple(map(int, sys.argv[1].split(','))); x0, x1, z0, z1 = map(float, sys.argv[2].split(',')); kw = eval('dict('+sys.argv[3]+')') if len(sys.argv) > 3 else {}; c = C.Car(); D0 = c.smooth(*ids, k=4, strips=True); I = []; geo.fair3(D0, 4, info=I, **kw); rs, be, dv, p = [np.concatenate([t[i] for t in I]) for i in range(4)]; q = (p[:, 0] > x0) & (p[:, 0] < x1) & (p[:, 2] > z0) & (p[:, 2] < z1); print('точек', len(p), 'в окне', q.sum()); print('все: остаток', np.percentile(rs, (50, 90, 99)).round(2), 'вес', np.percentile(be, (1, 10, 50)).round(2), 'сдвиг', np.percentile(dv, (50, 90, 99)).round(2))
nx, nz = 14, 12; gx = np.clip(((p[q, 0]-x0)/(x1-x0)*nx).astype(int), 0, nx-1); gz = np.clip(((p[q, 2]-z0)/(z1-z0)*nz).astype(int), 0, nz-1)
for nm, v in (('остаток', rs[q]), ('вес', be[q]), ('сдвиг', dv[q])):
    print(nm, 'x', x0, '...', x1)
    for j in range(nz-1, -1, -1): print('z%.2f ' % (z0+(j+.5)*(z1-z0)/nz), ' '.join('%5.2f' % np.mean(v[(gx == i) & (gz == j)]) if ((gx == i) & (gz == j)).any() else '  -  ' for i in range(nx)))
D = c.raw(*ids); P = D['P']; m = P.mean(1); q = (m[:, 0] > x0) & (m[:, 0] < x1) & (m[:, 2] > z0) & (m[:, 2] < z1) & (D['N'][:, :, 1].mean(1) < -.5); print('треугольников BMW в окне', q.sum(), 'вершин', len(np.unique(np.round(P[q].reshape(-1, 3)*1e4), axis=0)))
