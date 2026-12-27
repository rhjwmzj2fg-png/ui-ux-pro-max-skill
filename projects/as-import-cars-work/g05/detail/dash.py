# Торпедо: экраны, швы и строчка, центральный динамик, камера водителя, световые линии. Линии сняты с фото и лежат на поверхности BMW.
import numpy as np, lib as L, geo
from car import planar
m = .001; TAKES = (585, 592, 599)
HOOD = [(.9650, -.3085, 1.2463), (.9623, -.2822, 1.2434), (.9568, -.2627, 1.2409), (.9476, -.2461, 1.2350), (.9242, -.2259, 1.2238), (.8966, -.2053, 1.2105), (.8661, -.1840, 1.1957), (.8326, -.1616, 1.1799), (.8188, -.1495, 1.1730), (.8115, -.1324, 1.1674), (.8110, -.0670, 1.1653), (.8163, .0316, 1.1634), (.8209, .1290, 1.1612), (.8231, .1657, 1.1597), (.8257, .2349, 1.1584), (.8307, .3370, 1.1548), (.8360, .4719, 1.1499), (.8397, .5718, 1.1453), (.8427, .6373, 1.1412), (.8440, .6630, 1.1390)]
ARC = [(.8864, .1772, 1.1280), (.8921, .2246, 1.1246), (.8976, .3060, 1.1205), (.9039, .3863, 1.1147), (.9085, .4499, 1.1094), (.9141, .4965, 1.1034), (.9220, .5261, 1.0957), (.9342, .5474, 1.0836), (.9432, .5606, 1.0717), (.9490, .5685, 1.0615)]
def sew(O, obj, sk, P, step=.004, gap=.0033, leather='dash_top', thread='stitch_dash', closed=False, w=.0105, lip=.00065, pitch=.0041, ln=.0032, n=0, double=False, r=.00036):
    """шов с двойной строчкой по линии P на поверхности sk"""
    c, N = L.onskin(L.spline(P, n or max(40, 6*len(P)), closed), sk, step); N = L.unit(np.array([N[max(0, i-2):i+3].mean(0) for i in range(len(N))])); O.add(obj, leather, L.seam2(c, N, w, lip, closed) if double else L.seam(c, N, w, lip, closed=closed)); [O.add(obj, 'black', L.sweep(L.side(c, N, q, closed)+N*.00012, L.rect(.0006, .0003), N, closed)) for q in ((-.0016, .0016) if double else (0,))]; 
    for s in (-1, 1): O.add(obj, thread, L.stitches(L.side(c, N, s*gap, closed)+N*lip*(.62 if not double else .8), N, pitch, ln, r, closed=closed))
    return c, N
def screens(car, O, ic):
    # щиток приборов: стекло, рамка, изображение 292 x 109,5 мм
    D = car.smooth(585, k=4); n0 = geo.unit(np.array([.92, 0, .38])); fr = geo.unit(np.cross(D['P'][:, 1]-D['P'][:, 0], D['P'][:, 2]-D['P'][:, 0])); g = (fr@n0 > .985) & (D['P'][..., 0].max(1) < .8855); t = lambda k: {a: b[k] for a, b in D.items()}; O.add('Dash_Cluster', 'glass_black', dict(t(g), uv=None)); O.add('Dash_Cluster', 'plastic_smooth', dict(t(~g), uv=None)); q = D['P'][g].reshape(-1, 3); d = np.median(q@n0); u = np.array([0, 1., 0]); v = np.cross(n0, u); o = np.array([(d-1.1065*n0[2])/n0[0], -.3945, 1.1065]); f = L.F(o, u, v); s = L.ondisplay(L.Skin(t(g)), f, .292, .1095, lift=.00035); s['N'] = geo.unit(s['N']); O.add('Screen_Cluster', 'scr_cluster', s); f = L.shift(f, (0, 0, .001))
    # камера водителя на верхней кромке щитка
    c = L.shift(f, (-.002, .0585, .004)); b = np.array([(-30, -9), (29, -9), (37, 1.5), (33, 9), (-33, 9), (-37, 1.5)]); O.add('Dash_Cluster', 'alu_dark', L.put(L.slab(L.rnd(b*m, 2.2*m, 6), .017, -.002, .0022, 5), c)); O.add('Dash_Cluster', 'glass_black', L.put(L.slab(L.rnd(b*np.array([.86, .72])*m, 1.6*m, 5), .0174, .012, .0003, 2), c))
    # центральный экран
    D = car.smooth(592, k=3); O.add('Dash_Screen', 'glass_black', dict(D, uv=None)); q = D['P'].reshape(-1, 3); c = q.mean(0); w = np.linalg.svd(q-c, full_matrices=False)[2][2]; w = w*np.sign(w[0]); E = car.raw(599); z = (E['P']-c)@w; ok = z.min(1) > -.0085; O.add('Dash_Screen', 'alu', {k_: v_[ok] for k_, v_ in E.items()}); u = geo.unit(np.cross([0, 0, 1.], w)); v = np.cross(w, u); f = L.F(c, u, v); a = (q-c)@f[1].T; print('экран: неплоскость, мм', (a[:, 2].min()*1e3).round(2), (a[:, 2].max()*1e3).round(2)); B_ = [b_ for b_ in L.borders(car.raw(592)) if b_[2]][0][0]; uv_ = (B_-c)@f[1].T; e_ = L.rndk(L.ccw(uv_[:, :2]), .0005, 3, 1) if 0 else None; hull = __import__('scipy.spatial', fromlist=['x']).ConvexHull(uv_[:, :2]); pl = L.ccw(uv_[hull.vertices][:, :2]); O.add('Dash_Screen', 'plastic', L.put(L.slab(L.inset(pl, .003), -.0005, -.016, .0005, 2), (c, f[1])), L.put(L.slab(L.inset(pl, .018), .004, 0, .003, 3), (c-w*.0155, np.stack([-f[1][0], f[1][1], -f[1][2]])))) ; p = np.array([.9115, -.0235, 1.119])+.0125*geo.unit(np.array([.18, .98, 0]))+.002*np.array([-.31, .05, .94]); h = a[:, 2].max()+.0003; o = p+w*(((c-p)@w)+h)/(w@w); s = L.flat(L.rect(.292, .1095)); s['uv'] = s['uv']/np.array([.292, .1095])+.5; O.add('Screen_Center', 'scr_center', L.put(s, (o, f[1])))
def cover():
    """крышка динамика у лобового стекла: поверхность z(x, y) по точкам BMW и контур в плане"""
    B = [(.6162, -.1649, 1.1956), (.5834, -.1010, 1.1944), (.5808, .0002, 1.1950), (.5823, .0828, 1.1950), (.5893, .1642, 1.1945), (.6977, .1298, 1.1894), (.7459, .1052, 1.1832), (.7667, .0835, 1.1802), (.7738, .0327, 1.1793), (.7752, .0024, 1.1792), (.7725, -.0483, 1.1796), (.7666, -.0729, 1.1805), (.7507, -.0944, 1.1829), (.7099, -.1246, 1.1882)]; B = np.array(B); q = lambda x, y: np.stack([np.ones_like(x), x, x*x, x**3, y*y], -1); k = np.linalg.lstsq(q(B[:, 0], B[:, 1]), B[:, 2], rcond=None)[0]; print('динамик: отклонение поверхности, мм', (np.abs(q(B[:, 0], B[:, 1])@k-B[:, 2]).max()*1e3).round(2)); surf = lambda x, y: q(x, y)@k
    o = L.rnd(np.array([(586, -164), (612, -168.5), (735, -111), (775.5, -62), (775.5, 62), (735, 111), (612, 168.5), (586, 164)])*m, [10*m, 6*m, 60*m, 34*m, 34*m, 60*m, 6*m, 10*m], 10); return surf, L.ccw(o)
def speaker(car, O, ic):
    """динамик у лобового стекла, базовая система: трапеция с веером отверстий"""
    surf, o = cover(); i = L.inset(o, .0042); fan = lambda P: np.c_[P[:, 0], P[:, 1]*(1-.42*np.exp(-(P[:, 1]/.075)**2)*np.clip((.76-P[:, 0])/.17, 0, 1.1)**1.2)]; r = lambda c: .00098+.00074*np.exp(-((np.abs(c[:, 1])-.082)/.036)**2-((c[:, 0]-.675)/.05)**2)+.0002*np.exp(-(c[:, 1]/.05)**2-((c[:, 0]-.72)/.05)**2)
    pl = L.perf(i, .0043, r, .0009, .0016, fan, (np.array([.58, -.30]), np.array([.78, .30]))); pl['P'] = pl['P']+[0, 0, .0004]; rim = L.slab(o, .0007, -.004, .0006, 4, [i]); O.add('Speaker_Center_HiFi', 'speaker', L.drape(pl, surf), L.drape(rim, surf)); O.add('Speaker_Center_HiFi', 'black', L.drape(dict(L.flat(L.inset(o, .001)), uv=None), lambda x, y: surf(x, y)-.0035), L.drape(L.flat(L.inset(o, -.0007), 0, [L.inset(o, .0002)]), lambda x, y: surf(x, y)+.00012))
def edge(car, mine, others, guide, E, reach=.03, n=260, step=.0004):
    """линия, где глаз из точки E видит переход от соседей к детали mine; идём снаружи внутрь поперёк guide"""
    from mathutils.bvhtree import BVHTree; from scipy.ndimage import gaussian_filter1d; Q = [car.smooth(i, k=3) for i in list(mine)+list(others)]; P = np.concatenate([d['P'] for d in Q]); N = np.concatenate([d['N'] for d in Q]); K = np.concatenate([np.full(len(d['P']), j < len(mine)) for j, d in enumerate(Q)]); t = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(len(P)*3).reshape(-1, 3).tolist(), all_triangles=True); E = np.asarray(E, float); g = L.spline(guide, n); T = L.tangents(g); X, M, ok = [], [], []
    for p, q in zip(g, T):
        d = L.unit(p-E); s = L.unit(np.cross(q, d)); was = False; hit = None
        for a in np.arange(reach, -reach, -step):
            r = L.unit(p+s*a-E); h, _, i, _ = t.ray_cast(E.tolist(), r.tolist())
            if h is None: was = True; continue
            if not K[i]: was = True
            elif was: hit = (np.array(h), N[i].mean(0)); break
        ok.append(hit is not None); X.append(hit[0] if hit else p); M.append(hit[1] if hit else -d)
    ok = np.array(ok); X, M = np.array(X), np.array(M); k = np.arange(n); X = np.stack([np.interp(k, k[ok], X[ok, i]) for i in range(3)], 1); print('кромка: найдено %d из %d' % (ok.sum(), n)); return gaussian_filter1d(X, 2., axis=0, mode='nearest'), L.unit(gaussian_filter1d(M, 4., axis=0, mode='nearest'))
def light(car, O, ic):
    """синие световоды: видимая линия над декором и скрытая лента под нижней кромкой"""
    P, N, cl = L.borders(car.raw(595))[0]; near = lambda q: int(np.argmin(np.linalg.norm(P-q, axis=1))); run = lambda a, b: np.arange(a, b+1) if a < b else np.r_[np.arange(a, len(P)), np.arange(0, b+1)]; a, b = near([.912, -.184, 1.056]), near([.963, .591, 1.005]); r1, r2 = run(a, b), run(b, a)[::-1]; up = max((r1, r2), key=lambda j: P[j, 2].mean()); E = np.array([1.95, -.1, 1.40]); q, n = edge(car, [595], [581, 583, 580, 584, 590, 592, 599], P[up], E); v = L.unit(E-q); O.add('Ambient_Dash', 'ambient', L.sweep(q+v*.0005, L.rect(.0019, .0012, .0004), v)); O.piv['Ambient_Dash'] = (0, 0, 0)
LOW = {'R': [(.2100, 1.0195, .9868), (.24, 1.0171, .9869), (.32, 1.0074, .9896), (.40, .9968, .9926), (.48, .9852, .9960), (.56, .9729, .9998), (.60, .9668, 1.0020), (.64, .9633, 1.0016), (.68, .9567, 1.0036), (.72, .9496, 1.0060), (.755, .9424, 1.0088)],
       'C': [(-.160, .9969, .9681), (-.12, 1.0047, .9669), (-.04, 1.0177, .9668), (.04, 1.0290, .9668), (.12, 1.0385, .9669), (.172, 1.0432, .9676)],
       'L': [(-.755, .9414, 1.0089), (-.72, .9450, 1.0066), (-.68, .9475, 1.0050), (-.64, .9484, 1.0044), (-.60, .9461, 1.0057), (-.56, .9448, 1.0063)]}      # нижние кромки накладок торпедо по сечениям BMW: y, x, z
def under(O):
    """вторая, скрытая лента под нижними кромками накладок: подсвечивает панель под ними (фото 11 и 6)"""
    for n, p in LOW.items():
        q = np.array(p)[:, [1, 0, 2]]; c = L.spline(q, 90); t = L.unit(np.gradient(c, axis=0)); b = L.unit(np.cross(t, [0, 0, 1.])); b = b*np.sign(b[:, :1]); O.add('Ambient_Dash_Low', 'ambient_wash', L.sweep(c-b*.0042+[0, 0, .0012], L.rect(.0026, .0012, .0004), b))
    O.piv['Ambient_Dash_Low'] = (0, 0, 0)
def main(car, O, ic):
    sk = L.Skin(car.smooth(579, 580, k=4)); sew(O, 'Dash_Top', sk, HOOD); sew(O, 'Dash_Top', sk, ARC); screens(car, O, ic); speaker(car, O, ic); light(car, O, ic); under(O)
    for P in ([(.5311, 0, 1.1965), (.5795, 0, 1.1958)], [(.7770, 0, 1.1788), (.7950, 0, 1.1735), (.8080, 0, 1.1680)]): c, N = L.onskin(P, sk, .004); O.add('Dash_Top', 'black', L.sweep(c+N*.0001, L.rect(.0009, .0004), N))
