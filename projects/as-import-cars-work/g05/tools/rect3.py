import numpy as np, lib as L, car as C
c = C.Car()
for i, lo, hi in ((3, (2.30, -.83, .70), (2.60, -.70, .95)), (118, (1.50, -.83, .70), (1.62, -.70, .90))):
    D = c.raw(i); P = np.asarray(D['P'], float).reshape(-1, 3, 3); q = np.round(P.reshape(-1, 3), 5); u, inv = np.unique(q, axis=0, return_inverse=True); t = inv.reshape(-1, 3); e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); ue, n = np.unique(e, axis=0, return_counts=True); b = ue[n == 1]; m = u[b].mean(1); k = ((m > lo) & (m < hi)).all(1); b = b[k]; v = np.unique(b); print(i, 'краевых рёбер', len(b))
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; g = coo_matrix((np.ones(len(b)), (b[:, 0], b[:, 1])), shape=(len(u),)*2); _, lab = connected_components(g, directed=False)
    for l in np.unique(lab[v]): w = v[lab[v] == l]; p = u[w]; print('  петля', len(w), 'x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % tuple(np.stack([p.min(0), p.max(0)], 1).ravel()), np.round(p, 4).tolist() if len(w) < 9 else '')
