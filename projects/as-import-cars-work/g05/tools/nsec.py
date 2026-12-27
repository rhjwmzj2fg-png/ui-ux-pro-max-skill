"""нормаль вдоль линии на сглаженной панели: nsec.py <номера> <z> <x0,x1> <шаг мм> [знак y]"""
import sys, asm, car as C, numpy as np, lib as L
def sec(P, N, z, x0, x1, s=-1):
    d = P[:, :, 2]-z; q = np.nonzero((d.min(1) < 0) & (d.max(1) > 0) & (P[:, :, 0].min(1) < x1) & (P[:, :, 0].max(1) > x0) & (P[:, :, 1].mean(1)*s > .5))[0]; R = []
    for t in q:
        for i in range(3):
            a, b = d[t, i], d[t, (i+1) % 3]
            if a*b < 0: f = a/(a-b); p = P[t, i]*(1-f)+P[t, (i+1) % 3]*f; n = N[t, i]*(1-f)+N[t, (i+1) % 3]*f; R.append(np.r_[p, n/np.linalg.norm(n)])
    R = np.array(R); R = R[R[:, 4]*s > .3]; R = R[np.argsort(R[:, 0])]; return R[np.r_[True, np.diff(R[:, 0]) > 1e-6]]
if __name__ == '__main__':
    ids = tuple(eval('range(%s)' % sys.argv[1].replace('-', ',')) if '-' in sys.argv[1] else map(int, sys.argv[1].split(','))); z = float(sys.argv[2]); x0, x1 = map(float, sys.argv[3].split(',')); st = float(sys.argv[4])*1e-3; s = float(sys.argv[5]) if len(sys.argv) > 5 else -1
    c = C.Car(); D = asm.smooth(c, ids, 4, True); R = sec(D['P'], D['N'], z, x0, x1, s); g = np.arange(x0, x1, st); A = [np.degrees(np.arcsin(np.interp(g, R[:, 0], R[:, 3+i]))) for i in (0, 2)]
    print('точек', len(R)); k = [np.gradient(a, st) for a in A]
    for i in range(0, len(g), 1): print('%.3f' % g[i], ' '.join('%8.3f %8.1f' % (a[i], b[i]) for a, b in zip(A, k)))
