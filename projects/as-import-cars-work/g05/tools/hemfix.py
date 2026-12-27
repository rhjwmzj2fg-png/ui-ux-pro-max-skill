"""вершины у кромки двери багажника (563): нормаль, ушедшая на загиб, заменяется продолжением лицевой поверхности; печатает таблицу для geo.FIX"""
import car as C, numpy as np
c = C.Car(); D = c.raw(563); P = D['P'].reshape(-1, 3); N = D['N'].reshape(-1, 3); N = N/np.linalg.norm(N, axis=1)[:, None]; T = np.arange(len(P))//3; tot = []
for s in (-1, 1):
    a = lambda n: np.degrees(np.arctan2(n[:, 1]*s, n[:, 2])); f = lambda n: np.degrees(np.arcsin(-n[:, 0])); q = (P[:, 0] < 3.45) & (P[:, 1]*s > .50) & (P[:, 2] > 1.30) & (N[:, 2] > -.1); X, Y = P[q], N[q]; _, u = np.unique(np.round(np.c_[X*1e4, Y*200]), axis=0, return_index=True); X, Y = X[u], Y[u]; A, F = a(Y), f(Y)
    good = np.abs(F+8.2) < .7; z = X[:, 2]; print('сторона', s, 'вершин', len(X), 'верных', good.sum(), 'вперёд у верных %.2f…%.2f' % (F[good].min(), F[good].max()))
    o = np.argsort(-z[good]); zg, Ag, Fg = z[good][o], A[good][o], F[good][o]; zu, ui = np.unique(-np.round(zg, 4), return_index=True); zg, Ag, Fg = zg[ui], Ag[ui], Fg[ui]
    for z_, a_, f_ in zip(zg, Ag, Fg): print('  верная z %.4f вбок %.1f вперёд %.1f' % (z_, a_, f_))
    for i in np.nonzero(~good & (np.abs(F+8.2) < 19) & (A > 30) & (A < 75))[0]:
        ea = np.interp(-z[i], -zg, Ag); ef = np.interp(-z[i], -zg, Fg)
        if abs(ea-A[i]) < 13: tot.append((X[i], Y[i], ea, ef, s)); print('   правка %s вбок %.1f вперёд %.1f -> %.1f %.1f' % (X[i].round(4), A[i], F[i], ea, ef))
np.save('hemfix.npy', np.array([np.r_[x, n, ea, ef, s] for x, n, ea, ef, s in tot]))
