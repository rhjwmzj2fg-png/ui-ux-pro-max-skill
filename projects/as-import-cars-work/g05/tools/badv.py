"""неверные нормали в файле: вершины, чья нормаль расходится с надёжным предсказанием по соседям: badv.py <номера python> [порог градусов]"""
import sys, car as C, geo, numpy as np
c = C.Car(); lim = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5; tot = 0
for n in eval(sys.argv[1]):
    try: D0 = c.smooth(n, k=4, strips=True); r = geo.fair3(D0, 4, loo=True)
    except Exception as e: print(n, 'пропуск:', repr(e)[:80]); continue
    X, Y, log = r; mx = 0; left = np.ones(len(X)); rs1 = np.full(len(X), 9.)
    for i, (nw, rs, be) in enumerate(log[:3]): mx = mx+(left*be)[:, None]*nw; left = left*(1-be); rs1 = np.where((be > .5) & (rs1 > 8), rs, rs1)
    m = geo.unit(mx); d = np.degrees(np.arccos(np.clip((m*Y).sum(1), -1, 1))); q = np.nonzero((left < .3) & (d > lim))[0]; tot += len(q); f = lambda v: 'x %6.2f z %6.2f' % (np.degrees(np.arctan2(v[0], abs(v[1]))), np.degrees(np.arctan2(v[2], abs(v[1])))) if abs(v[1]) > .5 else '(%.3f %.3f %.3f)' % tuple(v)
    print(n, 'вершин', len(X), 'проверено', int((left < .3).sum()), 'подозрительных', len(q))
    for i in q[np.argsort(-d[q])][:14]: print('    %s %5.2f° файл %s ждём %s остаток %.2f' % (X[i].round(4), d[i], f(Y[i]), f(m[i]), rs1[i]))
print('всего', tot)
