# Рулевая колонка: кожух без шва посередине, рычаги поворотников и дворников со значками.
import numpy as np, lib as L, geo
from wheel import halves
m = .001; TAKES = (597, 598, 602, 603, 606, 607, 609, 610, 612)
def main(car, O, ic):
    f = L.F((1.0, -.3981, 1.05), (0, 1, 0), (-.4318, 0, .902)); O.add('Column', 'dash_low', halves(car, 602, 603, f)); O.add('Column', 'plastic', halves(car, 606, 607, f), halves(car, 609, 610, f)); a, b = car.smooth(597, k=5), car.smooth(598, 612, k=5); O.add('Stalk_L', 'plastic_smooth', a); O.add('Stalk_R', 'plastic_smooth', b); O.piv['Stalk_L'] = (.99, -.505, 1.035); O.piv['Stalk_R'] = (.99, -.292, 1.035)
    for D, s, L_ in ((a, 1, (('bc', .13, .5, 1.05), ('high', .50, .52, .9))), (b, -1, (('wiper', .42, .55, .95), ('aw', .12, .5, 1.)))):
        sk = L.Skin(D); P = D['P'].reshape(-1, 3); q = P[np.abs(P[:, 1]+.3981) > .135]; lo, hi = q.min(0), q.max(0); w = L.unit(np.array([.86, -.10*s, .50])); u = L.unit(np.cross([0, 0, 1.], w)); v = np.cross(w, u); c = (lo+hi)/2; U = (q-c)@u; V = (q-c)@v; print('рычаг', s, lo.round(3), hi.round(3), 'u', U.min().round(3), U.max().round(3), 'v', V.min().round(3), V.max().round(3))
        for nm, x, y, k in L_:
            x = U.min()+(U.max()-U.min())*(x if s > 0 else 1-x); r = np.abs(U-x) < .006; y = V[r].min()+(V[r].max()-V[r].min())*y; fr = L.F(c+u*x+v*y, u, v); O.add('Dash_Icons', 'icons', L.stick(ic(nm, (np.zeros(3), np.eye(3)), (0, 0), k, 0, -8*s, n=6), fr, sk))
