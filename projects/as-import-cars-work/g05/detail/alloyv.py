# Диск 19" из модели BMW: объём CAD сохранён, гладкие грани, настоящие болты, обод, закраина, вентиль и колпачок со знаком.
import numpy as np, lib as L, geo, uph, alloy as A
from scipy.ndimage import gaussian_filter1d
from alloy import place, lip, turned
DEPS = ('emblem', 'alloy', 'uph')
TAKES = A.TAKES
F = 258.6
def collar(D, c, r0, prof, n=72, sg=1.2):
    """круглое гнездо вместо гранёного: вырез радиусом r0 вокруг c, кромка по высоте поверхности; prof: (радиус, глубина от кромки, доля перехода к плоскости z0)"""
    a = np.linspace(0, 2*np.pi, n, endpoint=False); u = np.c_[np.cos(a), np.sin(a)]; sk = L.Skin(D); s = np.array([sk.ray((*(c+q*(r0+.02)), 20.), (0, 0, -1.))[0][2] for q in u]); s = gaussian_filter1d(s, sg, mode='wrap')
    E = uph.punch({k: D[k]*(1e-3 if k == 'P' else 1) for k in ('P', 'N', 'uv')}, (c+u*r0)*1e-3, (0, 1)); E['P'] = E['P']*1e3; X = [np.c_[c+u*q, (s-d)*(1-w)+z0*w] for q, d, w, z0 in prof]
    return E, L.facing(L.loft(X, soft=tuple(range(1, len(X)-1))), lambda P: (np.r_[c, 0]-P)*[1, 1, 0]+[0, 0, .5])
def v19(car, O, ic):
    D = geo.tess(car.raw(915), 4, crease=16, corner=40); P, N = D['P'], D['N']; P = np.stack([P[..., 0]+.0635, P[..., 2]-.3765, -P[..., 1]-.931], -1)*[990.5, 990.5, 1000.]; N = np.stack([N[..., 0], N[..., 2], -N[..., 1]], -1); face = L.soup(P, N, P[..., :2]*1e-3)
    r = np.hypot(P[..., 0], P[..., 1]); k = ~((r.max(1) < 29) & (P[..., 2].min(1) < -30.)); face = {q: face[q][k] for q in ('P', 'N', 'uv')}                                  # дно гнезда колпачка закрывает колпачок
    lips = []; dirs = lambda a: np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
    for q in range(5):
        for a, R, r0, prof in ((90+72*q, 56., 18.4, [(18.4, 0, 0, 0), (17.9, .1, 0, 0), (17.3, .5, 0, 0), (16.9, 1.3, 0, 0), (16.7, 2.6, 0, 0), (16.5, 0, 1, -44.), (16.4, 0, 1, -60.)]), (-90+72*q, 59.6, 5.9, [(5.9, 0, 0, 0), (5.4, .1, 0, 0), (4.9, .5, 0, 0), (4.6, 1.2, 0, 0), (4.5, 2.6, 0, 0), (4.4, 0, 1, -42.), (4.3, 0, 1, -56.)])): face, g = collar(face, dirs(a)*R, r0, prof); lips.append(g)
    for ax, y in (('F', lip('F', 9.)), ('R', .8825+.0933)):
        W = -(9*25.4+28); seat = -79.9; T = {k: [] for k in ('rim', 'rim_dark', 'bolt', 'rubber', 'steel', 'brass')}; T['rim'] = [face]+lips+[A.barrel(217.5, -38.6, W, F), L.revolve(np.array([(F-15.5, -17.), (F-13, -13.5), (F-6, -12.6), (F-1.2, -11.2), (F, -9.), (F+.2, -3.4)]), 180, 30)]
        for q in range(5):
            f = lambda d: turned(L.put(d, (np.array([0, 56., 0]), np.eye(3))), 72*q); T['rim_dark'] += [f(L.facing(L.revolve(np.array([(16.45, -46.), (16.2, seat+3), (15.4, seat), (0, seat-.1)]), 48, 30, out=None), lambda P: -P*[1, 1, 0]+[0, 0, .1])), turned(L.put(L.facing(L.revolve(np.array([(4.6, -38.), (4.4, -56.), (0, -56.2)]), 28, 30, out=None), lambda P: -P*[1, 1, 0]+[0, 0, .1]), (np.array([0, 59.6, 0]), np.eye(3))), 72*q+36)]; T['bolt'] += [f(d) for d in A.bolt(seat, q == 2)]
        T['rim_dark'].append(L.revolve(np.array([(80, -56.), (78, -70), (75, -93.3)]), 120, 30))
        for g, v in A.valve(231., -27, -90+36., n=30).items(): T[g] += v
        for g, v in A.cap(27.3).items(): T.setdefault(g, []).extend(L.put(q, (np.array([0, 0, -30.4]), np.eye(3))) for q in v)
        for left in (True, False):
            n = 'Wheel19_%s%s' % (ax, 'L' if left else 'R'); O.piv[n] = (A.AX[ax][0], (-1 if left else 1)*A.AX[ax][1], A.HZ)
            for g, v in T.items():
                if v: O.add(n, g, *[place(d, ax, left, y) for d in v])
