"""волосяные линии: рёбра, у которых нормали двух сторон расходятся до и после дробления: hair.py <номера python>"""
import sys, asm, car as C, geo, numpy as np, time
def seam(P, N):
    w, _ = geo.weld(P, 2e-6); a, b = w.ravel(), w[:, [1, 2, 0]].ravel(); Na, Nb = N.reshape(-1, 3), N[:, [1, 2, 0]].reshape(-1, 3); fl = a > b; Na, Nb = np.where(fl[:, None], Nb, Na), np.where(fl[:, None], Na, Nb); k = np.minimum(a, b).astype(np.int64)*(w.max()+1)+np.maximum(a, b); o = np.argsort(k, kind='stable'); s = k[o]; q = np.nonzero(s[1:] == s[:-1])[0]; i, j = o[q], o[q+1]
    g = lambda A, B: np.degrees(2*np.arcsin(np.clip(np.linalg.norm(A-B, axis=1)/2, 0, 1))); d = np.maximum(g(Na[i], Na[j]), g(Nb[i], Nb[j])); X = P.reshape(-1, 3); Y = P[:, [1, 2, 0]].reshape(-1, 3); return d, (X[i]+Y[i])/2, np.linalg.norm(X[i]-Y[i], axis=1)
c = C.Car(); ids = eval(sys.argv[1]) if len(sys.argv) > 1 else tuple(range(668, 702)); D = asm.smooth(c, ids, 4, True); t = time.time(); T = geo.fine([D['P'], D['N']]); print('дробление', len(D['P']), '->', len(T[0]), '%.1f с' % (time.time()-t))
for nm, P, N in (('до', D['P'].astype(float), D['N'].astype(float)), ('после', T[0], T[1])):
    d, m, l = seam(P, N); q = (d > .003) & (d < 9.); print(nm, 'рёбер', len(d), 'расходятся на .003-9 гр:', q.sum(), 'длина %.0f мм' % (l[q].sum()*1e3), 'из них >.05:', (d[q] > .05).sum(), 'острых >9:', (d >= 9).sum()); o = np.argsort(-d*q)[:6]; [print('   ', m[i].round(4), '%.3f' % d[i], '%.1f мм' % (l[i]*1e3)) for i in o if q[i]]
