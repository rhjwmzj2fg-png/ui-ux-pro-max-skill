# Противотуманные фары: линза, рамка-воронка, четыре чаши-параболоида вдоль оси машины (диод спрятан над окном), полированные перегородки, металлизированный потолок.
# Местные оси, мм: a = |y| (левая сторона), z вверх, h к носу (−x). Правая сторона зеркальна.
import numpy as np, lib as L
from front import seat, out, two, ring, LENS
DEPS = ('front',)
# окно рамки: снято с телеснимка c06, сдвинуто на глубину кромки (0.208 мм на мм)
WIN = ([(707., 600.8), (738., 601.), (789.5, 602.6), (846., 603.8), (851.6, 604.3), (852., 611.), (850., 619.), (843., 623.8), (803., 624.), (773., 622.8), (746., 620.3), (725., 617.), (714., 612.5)], [2.5, 0, 0, 0, 2.5, 0, 4, 4, 0, 0, 0, 5, 4])
A0, PIT, N = 700.5, 41., 4                      # начало первой ячейки, шаг, число
ZB, ZT, FOC = 596., 627.5, 8.                   # низ чаши, потолок с диодом, фокусное расстояние
BACK = 47.                                      # вершина чаши позади линзы (по внешнему краю ячейки)
def tri(ol, w, area=3.):
    """кольцо между контурами: вершины, треугольники, гармоническая функция t (0 на ol, 1 на w)"""
    import triangle; from scipy.sparse import coo_matrix, diags; from scipy.sparse.linalg import spsolve; from shapely.geometry import LinearRing, Point; import shapely
    n, m = len(ol), len(w); s = lambda n, o: np.c_[np.arange(n), np.roll(np.arange(n), -1)]+o; R = triangle.triangulate(dict(vertices=np.vstack([ol, w]), segments=np.vstack([s(n, 0), s(m, n)]), holes=[w.mean(0)]), f'pq28a{area}'); V, T = R['vertices'], R['triangles']; I, J, K = [], [], []
    for k in range(3): i, j, o = T[:, k], T[:, (k+1) % 3], T[:, (k+2) % 3]; u, v = V[i]-V[o], V[j]-V[o]; c = .5*(u*v).sum(1)/np.maximum(np.abs(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0]), 1e-9); I += [i, j]; J += [j, i]; K += [c, c]
    G = coo_matrix((np.concatenate(K), (np.concatenate(I), np.concatenate(J))), (len(V),)*2).tocsr(); G = diags(np.asarray(G.sum(1)).ravel())-G; q = shapely.points(V); d0, d1 = shapely.distance(LinearRing(ol), q), shapely.distance(LinearRing(w), q); b0, b1 = d0 < 1e-4, d1 < 1e-4; t = np.where(b1, 1., 0.); f = ~(b0 | b1); t[f] = spsolve(G[f][:, f], -(G[f][:, ~f]@t[~f])); return V, T, t
def solid(X, T):
    """треугольники со сглаженными нормалями вершин, лицом к носу"""
    e = np.cross(X[T[:, 1]]-X[T[:, 0]], X[T[:, 2]]-X[T[:, 0]]); T = np.where(e[:, 2:] < 0, T[:, ::-1], T); e = e*np.sign(e[:, 2:]); n = np.zeros_like(X); [np.add.at(n, T[:, k], e) for k in range(3)]; n = n/np.linalg.norm(n, axis=1, keepdims=True); return L.soup(X[T], n[T], X[T][..., :2])
def main(c, O, ic):
    f = seat(c); from shapely.geometry import Polygon; import shapely
    shr = lambda p, d: L.ccw(np.array(Polygon(p).buffer(-d, join_style=1).exterior.coords)[:-1]); ol = L.ccw(ring(LENS, 3.)); w = L.dense(L.ccw(L.rnd(WIN[0], WIN[1], 5)), 2.); put = lambda D: L.facing(L.drape(D, f, 1e-2), (0, 0, 1)); at = lambda q, d: np.c_[q, f(q[:, 0], q[:, 1])+d]
    two(O, 'Fog_Lens', 'lens', out(put(L.plate(shr(ol, .3), .7, -1.2, 1.1, step=5., seg=4))))
    # рамка: от края линзы уходит внутрь, у верхней кромки глубже
    dw = lambda z: -9.-4.5*np.clip((z-600.8)/23., 0, 1); V, T, t = tri(L.dense(shr(ol, .4), 2.), w); X = np.c_[V, f(V[:, 0], V[:, 1])-1.9+(dw(V[:, 1])+1.9)*t**1.35]; R = [solid(X, T)]; q = L.dense(w, 1.); z = q[:, 1]; w2, w3 = shr(q, -.35), shr(q, -.5)
    pl = lambda p, d: np.c_[p, f(p[:, 0], p[:, 1])+dw(p[:, 1])+d]; m = L.resample(q, 1.2, True); n = L.vn2(m)[0]; n = n*np.sign(((m-m.mean(0))*n).sum(1).mean()); rows = [pl(m+n*u, v) for u, v in ((0, 0), (.12, -.25), (.4, -.55), (.5, -1.2), (.5, -5.))]; cen = np.r_[m.mean(0), 0]; W = L.loft(rows, soft=(1, 2, 3)); W = L.facing(W, lambda P: np.c_[(cen[:2]-P[:, :2])*[.2, 1], 0*P[:, 0]+.5]); R.append(W); two(O, 'Fog', 'fog_rim', out(L.cat(*R)))
    # отражатели: вертикальные выпуклые грани на параболоиде
    pg = Polygon(shr(ol, 1.)); shapely.prepare(pg); cut = lambda D: (lambda k: {i: D[i][k] for i in ('P', 'N', 'uv')})(shapely.contains_xy(pg, *D['P'][..., :2].mean(1).T)); g1 = lambda a, z=612.: float(f(np.array([a]), np.array([z]))[0]); B, C, K, E = [], [], [], []; zz = np.linspace(ZB, ZT, 22)
    for i in range(N):
        a, b = A0+PIT*i, A0+PIT*(i+1); ac = (a+b)/2; hv = g1(b)-BACK; g = lambda u, z: hv+((u-ac)**2+(z-ZT)**2)/(4*FOC); k = np.linspace(a+.5, b-.5, 9)
        for u, v in zip(k[:-1], k[1:]): s = np.linspace(0, 1, 6)[:, None]; H = g(u, zz)*(1-s)+g(v, zz)*s+1.4*s*(1-s); A = u+(v-u)*s+0*zz; B.append(L.facing(L.surf(np.stack([A, 0*A+zz, H], -1)), (0, 0, 1)))
        # потолок с диодом
        ce = np.array([[(a, ZT, hv-3), (b, ZT, hv-3)], [(a, ZT, g1(a)-11.), (b, ZT, g1(b)-11.)]]); C.append(L.facing(L.surf(ce), (0, -1, 0))); bd = np.array([[(ac-4.5, ZT-.1, hv+FOC-4), (ac+4.5, ZT-.1, hv+FOC-4)], [(ac-4.5, ZT-.1, hv+FOC+4), (ac+4.5, ZT-.1, hv+FOC+4)]]); K.append(L.facing(L.surf(bd), (0, -1, 0))); e = np.array([[(ac-2.4, ZT-.15, hv+FOC-1.6), (ac+2.4, ZT-.15, hv+FOC-1.6)], [(ac-2.4, ZT-.15, hv+FOC+1.6), (ac+2.4, ZT-.15, hv+FOC+1.6)]]); E.append(L.facing(L.surf(e), (0, -1, 0)))
    for i in range(N+1):                        # перегородки: передняя кромка внизу у рамки, кверху уходит назад
        a = A0+PIT*i; y = (zz-ZB)/(ZT-ZB); fr = np.array([g1(a, z_) for z_ in zz])-10.5-18.*y; hb = g1(min(a+PIT, A0+PIT*N))-BACK-3; row = lambda da, h: np.c_[0*zz+a+da, zz, h]
        for s in (-1, 1): C.append(L.facing(L.surf(np.stack([row(s*.7, fr-.55), row(s*.7, 0*zz+hb)])), (s, 0, 0)))
        C.append(L.facing(L.surf(np.stack([row(-.7, fr-.55), row(-.42, fr-.09), row(0, fr), row(.42, fr-.09), row(.7, fr-.55)])), (0, 0, 1)))
    two(O, 'Fog', 'fog_refl', out(cut(L.cat(*B)))); two(O, 'Fog', 'chrome', out(cut(L.cat(*[L.subdiv(D, 1) for D in C])))); two(O, 'Fog', 'lamp_black', out(L.cat(*K))); two(O, 'Fog_LED', 'lamp_beam', out(L.cat(*E)))
    bx = shr(ol, .8); bk = L.gridfill(bx, (), 8.); bk = put(bk); bk['P'] = bk['P']+np.array([0, 0, -72.]); S = L.loft([at(bx, -2.5), at(bx, -73.)]); S = L.facing(S, lambda P: np.c_[(cen[:2]-P[:, :2])*[.2, 1], 0*P[:, 0]]); two(O, 'Fog', 'lamp_black', out(L.cat(bk, S)))
