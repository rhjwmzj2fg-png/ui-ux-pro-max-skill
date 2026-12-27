import sys, numpy as np, lib as L, flank, car as C
from card import load
from shapely import points, contains
from scipy.ndimage import gaussian_filter1d
c = C.Car()
for k, f, o, ids in (('f', 'door', 'DoorF_L', (118, 114, 116, 119)), ('r', 'doorb', 'DoorB_L', (3, 10, 8, 9))):
    T = np.concatenate([p for a, b, p in load(f, (o,)) if (a == o and b in ('dash_top', 'leather', 'dash_low')) or b == 'plastic_smooth' and 'Speaker' in a]); R = np.concatenate([np.asarray(c.raw(i)['P'], float).reshape(-1, 3, 3) for i in ids]); P, Q = flank.shape(T), flank.shape(R); print(o, 'моя рамка', np.round(P.bounds, 3), 'BMW', np.round(Q.bounds, 3))
    u = np.arange(-.03, .06, .00025); sk, sr = (L.Skin(dict(P=t, N=t*0+[0, 1., 0])) for t in (T, R)); y = L.tps([tuple(map(float, r)) for r in flank.RING[k]], .5)
    e = np.array(P.exterior.coords)[:-1]; a, b = (int(np.argmin(np.hypot(*(e-q).T))) for q in flank.ENDS[k]); n = len(e); g = np.roll(e, -a, 0)[:(b-a) % n+1]; h = np.roll(e, -b, 0)[:(a-b) % n+1][::-1]; e = L.resample(g if g[:, 1].min() < h[:, 1].min() else h, .003); q = np.c_[[gaussian_filter1d(v, 5, mode='nearest') for v in e.T]].T; q = L.resample(q, .003); t = L.unit(np.gradient(q, axis=0)); nn = np.c_[t[:, 1], -t[:, 0]]; nn *= -1 if ((q-np.array(P.centroid.coords)[0])*nn).sum(1).mean() < 0 else 1
    G = q[:, None]+u[None, :, None]*nn[:, None]; D = [np.where((i_ := contains(p, points(G.reshape(-1, 2))).reshape(len(q), -1)).any(1), u[len(u)-1-np.argmax(i_[:, ::-1], 1)], np.nan) for p in (P, Q)]
    ray = lambda s, p: (r[1]*1e3 if (r := s.ray(np.array([p[0], -.45, p[1]]), np.array([0, -1., 0]))[0]) is not None else np.nan)
    print('  x,z | вылет BMW за мою кромку | высота моей карты на 3, 8, 15, 25 мм внутрь | BMW там же | BMW у своего края | лист')
    for i in range(0, len(q), 14): p = q[i]; v = nn[i]; d, r = D[0][i], D[1][i]; print('  %.3f %.3f | %5.1f |' % (*p, (r-d)*1e3), *['%7.1f' % ray(sk, p+v*(d-e_)) for e_ in (.003, .008, .015, .025)], '|', *['%7.1f' % ray(sr, p+v*(d-e_)) for e_ in (.0, .003, .008, .015, .025)], '|', '%7.1f' % ray(sr, p+v*(r-.001)), '| %.1f' % y((p+v*r)[0]*1e3, (p+v*r)[1]*1e3))
