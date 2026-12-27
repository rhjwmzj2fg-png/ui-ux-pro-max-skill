"""честная проверка расчёта нормалей: каждая вершина BMW предсказывается по соседям без неё: loo.py <номера python> ["параметры fair3"]…"""
import sys, car as C, geo, numpy as np, time
c = C.Car(); D0 = c.smooth(*eval(sys.argv[1]), k=4, strips=True)
for a in sys.argv[2:] or ['']:
    kw = eval('dict('+a+')'); t = time.time(); X, Y, log = geo.fair3(D0, 4, loo=True, **kw); print(a or 'как сейчас', 'вершин', len(X), '%.1f с' % (time.time()-t)); mx = 0; left = np.ones(len(X))
    for i, (nw, rs, be) in enumerate(log):
        d = np.degrees(np.arccos(np.clip((nw*Y).sum(1), -1, 1))); q = be > .5; print('  ступень %d: доверие>.5 у %4.1f%%, ошибка медиана %.3f 75%% %.3f 90%% %.3f' % (i, 100*q.mean(), *np.percentile(d[q], (50, 75, 90)))); mx = mx+(left*be)[:, None]*nw; left = left*(1-be)
    d = np.degrees(np.arccos(np.clip((geo.unit(mx)*Y).sum(1), -1, 1))); q = left < .5; print('  итог: у %4.1f%% вершин, ошибка медиана %.3f 75%% %.3f 90%% %.3f' % (100*q.mean(), *np.percentile(d[q], (50, 75, 90))))
