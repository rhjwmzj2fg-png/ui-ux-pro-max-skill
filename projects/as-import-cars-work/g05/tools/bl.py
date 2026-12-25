# открытые края деталей в местной рамке, мм: bl.py "(o)" "(u)" "(v)" <номера> [шаг мм] [мин. длина мм]
import sys; sys.path.insert(0, '/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, lib as L
from car import Car
f = L.F(*[eval(q) for q in sys.argv[1:4]]); c = Car(); st = float(sys.argv[5]) if len(sys.argv) > 5 else 10; mn = float(sys.argv[6]) if len(sys.argv) > 6 else 60
for i in eval('['+sys.argv[4]+']'):
    for P, N, cl in L.borders(c.raw(i)):
        q = (P-f[0])@f[1].T*1e3; ln = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
        if ln < mn: continue
        r = L.resample(q, st, cl); print(i, 'замкнут' if cl else 'открыт', 'длина %.0f, вершин %d' % (ln, len(P))); print('  ', ' '.join('%.0f,%.0f,%.0f' % tuple(x) for x in r))
