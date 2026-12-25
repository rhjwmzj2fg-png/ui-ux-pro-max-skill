# Руль: обод и спицы BMW без шва посередине, подушка со строчкой, V-спица, блоки кнопок, колёсико, лепестки, шильдик.
import numpy as np, lib as L, geo, emblem
m = .001; F0 = L.F((1.1082, -.3981, 1.0967), (0, 1, 0), (-.4318, 0, .902)); TAKES = tuple(range(549, 563))
def halves(car, a, b, f=F0, k=4, **q):
    """две зеркальные половины BMW сшиваются по оси: лишний нахлёст прижат к плоскости симметрии"""
    out = []
    for i in (a, b):
        D = dict(car.raw(i)); u = (D['P']-f[0])@f[1][0]; s = np.sign(u.mean()); c = u*s < 1e-5; N = D['N'].copy(); D['P'] = D['P']-np.where(c, u, 0)[..., None]*f[1][0]; N[c] = N[c]-(N[c]@f[1][0])[:, None]*f[1][0]; D['N'] = geo.unit(N); out.append(D)
    return geo.tess(geo.join(out), k, **q)
def sym(P): P = np.array(P, float); return np.vstack([P, (P*[-1]+[0] if P.ndim == 1 else P*np.r_[-1, np.ones(P.shape[1]-1)])[::-1][(1 if abs(P[-1, 0]) < 1e-9 else 0):]])
def cover(car, O, ic):
    dish = lambda r: 1.3*(1-np.clip((r-23)/13, 0, 1)**2*(3-2*np.clip((r-23)/13, 0, 1)))
    R = [(0, -89.5), (20, -88.3), (35, -84.8), (47, -77.5), (56, -67), (64, -52), (72, -36), (78, -22), (82.5, -8), (84, 5), (81, 19), (74, 33), (66, 43.5), (57, 50.5), (44, 55.5), (22, 59.8), (0, 61)]; C = L.spline(np.array(R+[(-x, y) for x, y in R[-2:0:-1]], float), 176, True); c0 = np.array([0, -10.]); th = np.unwrap(np.arctan2(*(C-c0).T[::-1])); rr = np.linalg.norm(C-c0, axis=1); o_ = np.argsort(th); th, rr = th[o_], rr[o_]; Rt = lambda t: np.interp((t-th[0]) % (2*np.pi)+th[0], np.r_[th, th[0]+2*np.pi], np.r_[rr, rr[0]])
    def H(q):
        q = np.asarray(q, float); d = q-c0; r = np.linalg.norm(d, axis=1); e = np.clip(Rt(np.arctan2(d[:, 1], d[:, 0]))-r, 0, None); t = 1-np.clip(e/38, 0, 1); return 49.2-10*t**12-14*t**2.5-5.5*np.clip((q[:, 1]-22)/39, 0, 1)**2*(1-t**8)-.0002*(q**2).sum(1)-dish(np.hypot(*q.T))
    s = np.r_[np.linspace(0, .8, 22), np.linspace(.83, 1, 12)]; G = c0+(C-c0)[None]*s[:, None, None]; Z = H(G.reshape(-1, 2)).reshape(G.shape[:2]); X = np.concatenate([G, Z[..., None]], -1)
    n = L.unit(np.roll(C, -1, 0)-np.roll(C, 1, 0)); n = np.c_[n[:, 1], -n[:, 0]]; e = X[-1]; ex = [np.c_[e[:, :2]+n*a, e[:, 2]-b] for a, b in ((.9, 1.2), (1.6, 3.2), (1.7, 9), (.2, 22), (-2, 40))]; X = np.concatenate([X, np.array(ex)])*m; D = L.surf(X[1:].transpose(1, 0, 2), cu=True); q = np.vstack([X[1], X[1][:1]]); tip = np.r_[c0, H([c0])[0]]*m; n0 = np.array([0, 0, 1.]); f = np.stack([np.broadcast_to(tip, (len(q)-1, 3)), q[:-1], q[1:]], 1); D = L.cat(D, L.fixwind(L.soup(f, np.broadcast_to(n0, f.shape), f[..., :2]))); D['uv'] = np.where((np.abs(D['N'][..., 2:]) > .35).all(1, keepdims=True), D['P'][..., :2], D['uv']); D = L.facing(L.put(D, F0), F0[1][2]); O.add('Wheel', 'leather_rim', D); sk = L.Skin(D)
    w = lambda P: (np.c_[np.asarray(P, float), H(P)]*m)@F0[1]+F0[0]
    from dash import sew
    for s in (1, -1): sew(O, 'Wheel', sk, w(np.array([(43.5, 60), (50, 49), (57, 37), (62, 25), (65, 12), (65, 0), (62.5, -13), (57.5, -28), (51, -43), (42.5, -60), (34, -75), (28.5, -84.5)])*[s, 1]), step=.003, gap=.0040, leather='leather_rim', thread='stitch_dash', w=.0115, lip=.0007, pitch=.0032, ln=.0022)
    bk = L.ccw(L.inset(L.ccw(C), -7.)*m); O.add('Wheel', 'plastic', L.put(L.slab(bk, -9*m, -20*m, 3*m, 4, back=True), F0))   # заглушка за ступицей
    core = L.ccw(L.inset(L.ccw(C), 3.)*m); O.add('Wheel', 'plastic_smooth', L.put(L.slab(core, 6*m, -44*m, 3*m, 3), F0))
    h = float(H([(0, 0)])[0]); f = L.shift(F0, (0, 0, h*m))
    for k, d in emblem.roundel(21*m).items(): O.add('Wheel', k, *[L.put(q, L.shift(f, (0, 0, .5*m))) for q in d])
    O.add('Wheel', 'black', L.put(L.revolve(np.array([(20.8, .9), (22.6, .35), (23.2, -.3)])*m, 96), f))
    lay = lambda D, l=.0001: L.warp(D, lambda P: np.c_[P[:, :2], H(P[:, :2]/m)*m+P[:, 2]+l]); 
    for s, r in ((-1, 0), (1, 0)): a = ic('horn', L.F((0, 0, 0), (1, 0, 0), (0, 1, 0)), (s*49.5*m, 9*m), .92, 0, r, n=6); a = L.mirror(a, 0) if s > 0 else a; a = a if s < 0 else L.put(a, L.F((99*m, 0, 0), (1, 0, 0), (0, 1, 0))); O.add('Wheel', 'icons_dark', L.put(lay(a), F0))
    O.add('Wheel', 'icons_dark', L.put(lay(ic('airbag', L.F((0, 0, 0), (1, 0, 0), (0, 1, 0)), (0, -60*m), .95, 0, n=8)), F0)); return H
def trim(O):
    """серебристая V-спица: наружная фаска, широкая грань, скруглённый внутренний край"""
    S = np.array([[(-66, 58, -18), (-64.5, 56.5, -7), (-62, 55.5, -5.5), (-57, 54, -7), (-54, 55, -18)], [(-75, 46, 4), (-74, 40, 18), (-71, 40.5, 18.5), (-66, 41, 17), (-62, 44, 6)], [(-84, 30, 12), (-82.5, 29, 19), (-80, 28.5, 20.5), (-74, 27, 20), (-70, 26, 10)], [(-93, 8, 14), (-91, 8, 20.5), (-88.5, 8, 21.7), (-82, 6.5, 20.5), (-80, 6, 10)], [(-91, -18, 15), (-88.5, -17, 20.8), (-85.5, -16.5, 22.4), (-78, -14.5, 22), (-76, -14, 10)], [(-84, -37, 16), (-81.5, -36, 22), (-78.3, -35, 23.8), (-70.5, -33, 23), (-68.5, -32.5, 10)], [(-78, -55, 18), (-75.5, -54, 23.5), (-71.5, -52.5, 25.4), (-59.5, -48.5, 23.6), (-57.5, -48, 11)], [(-69, -76, 21.5), (-66.5, -75, 26.8), (-61.7, -73, 28.2), (-43.5, -68, 21.8), (-42.2, -69, 12)], [(-59, -96, 24.5), (-56.5, -95, 29.8), (-51.8, -93, 30.8), (-35.5, -90, 22.6), (-37, -91, 14)], [(-46, -119, 29.5), (-43.5, -117.5, 34.4), (-39.2, -115.5, 34.8), (-27.6, -113, 25.6), (-29, -114, 16.5)], [(-36, -137, 33), (-33.6, -135.5, 37.6), (-29.8, -133, 38), (-20.2, -131, 28.6), (-21.6, -132, 19)], [(-26.5, -150.5, 36.6), (-24.6, -148.4, 41.2), (-21.6, -145.4, 41.2), (-14.4, -139.6, 30), (-15.8, -141.4, 20)], [(-13, -156.6, 38), (-12.4, -153.6, 42.4), (-11.6, -149.8, 41.8), (-8.4, -142.8, 30.4), (-9, -144.8, 20)], [(0, -158, 38), (0, -155, 42.8), (0, -151, 42), (0, -143.6, 30.4), (0, -145.6, 20)]], float)
    S = np.concatenate([S, S[-2::-1]*[-1, 1, 1]]); from scipy.interpolate import CubicSpline
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S[:, 2], axis=0), axis=1)**.5)]; q = np.interp(np.linspace(0, 1, 200), np.linspace(0, 1, len(t)), t); A, B, C, D, E = [CubicSpline(t, S[:, k], bc_type='natural')(q) for k in range(5)]; u = L.unit
    def rd(P, Q, R, r): a, b = u(P-Q), u(R-Q); c = (a+b)*r*.42; return [Q+a*r, Q+a*r*.45+b*r*.12+c*.0, Q+c*.55, Q+b*r*.45+a*r*.12, Q+b*r]
    rows = [A+(A-B)*.6]+rd(A, B, C, .9)+rd(B, C, D, .8)+rd(C, D, E, 1.6)+[E]; O.add('Wheel', 'alu', L.put(L.orient(L.loft([r*m for r in rows], soft=range(1, len(rows)-1), closed=False), (0, -40*m, -40*m)), F0))
B_, C_ = .357, -.1316; W = lambda x, y: -12.98+B_*x+C_*y   # плоскость блока кнопок, мм (x от оси наружу)
def pods(O, ic):
    from shapely.geometry import Polygon, box; from shapely.affinity import translate
    nn = lambda x, y: L.unit(np.stack([np.full_like(x, -B_), np.full_like(x, -C_), np.ones_like(x)], -1)); lay = lambda D: L.warp(D, lambda P: (np.c_[P[:, :2]/m, W(P[:, 0]/m, P[:, 1]/m)]*m+nn(P[:, 0]/m, P[:, 1]/m)*P[:, 2:]))
    plate = L.rnd(L.ccw(np.array([(90, 19.8), (104, 15.6), (124, 10.6), (141, 3), (149.5, -9), (153, -22), (152.5, -34), (148, -41.5), (141, -45), (106, -53.5), (77.6, -58.8), (77.6, -55), (83.2, -38), (90.2, -18), (93.2, 4)])*m), [m*r for r in (1, 20, 30, 14, 14, 14, 9, 9, 12, 60, 1.5, 6, 30, 30, 20)][::1], 6); F_ = np.array([(103.5, 6.5), (123, 2.6), (134.5, -1.6), (140.3, -7), (142.8, -20), (142, -29), (138.5, -35.5), (131, -38.8), (98, -44.8), (88, -46.2), (95.5, -16.5), (101.2, 3.5)]); fld = L.ccw(L.rnd(L.ccw(F_*m), 3.2*m, 5)); PF = Polygon(fld/m)
    def pieces(poly, r=.9): g = poly.buffer(-r).buffer(r, quad_segs=5); return [np.array(q.exterior.coords)[:-1]*m for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.area > 2]
    top = lambda x: -10.4-(x-97)*.0909; bot = lambda x: -29.1+(x-91)*.0784; X = np.array([60, 170]); up = Polygon([(60, top(60)+.35), (170, top(170)+.35), (170, 60), (60, 60)]); dn = Polygon([(60, bot(60)-.35), (170, bot(170)-.35), (170, -90), (60, -90)]); mid = Polygon([(60, top(60)-.25), (170, top(170)-.25), (170, bot(170)+.25), (60, bot(60)+.25)]); G = PF.buffer(-.3); sl = lambda x0, y0, a: Polygon([(x0-.17+a*30, y0+30), (x0+.17+a*30, y0+30), (x0+.17-a*30, y0-30), (x0-.17-a*30, y0-30)])
    for s in (1, -1):
        w = lambda D: L.put(D if s > 0 else L.mirror(D, 0), F0); O.add('Wheel', 'plastic_smooth', w(lay(L.slab(plate, 0, -13*m, 1.9*m, 6, [fld])))); O.add('Wheel', 'black', w(lay(L.flat(fld, -1.2*m)))); bp = Polygon(plate/m).buffer(6, join_style='mitre').difference(Polygon([(60, -90), (60, -59), (80, -56.5), (106, -51.5), (141, -43), (165, -36), (165, -90)])).buffer(-1).buffer(1); bp = max(bp.geoms, key=lambda q: q.area) if hasattr(bp, 'geoms') else bp; O.add('Wheel', 'plastic', w(lay(L.slab(L.ccw(np.array(bp.exterior.coords)[:-1])*m, -7*m, -15*m, 1.5*m, 3, back=True))))
        bt = G.intersection(up).difference(sl(115.5, -5, .06)); bb = G.intersection(dn).difference(sl(106.5, -36, .14)).difference(sl(124, -33, .08))
        for g in (bt, bb): O.add('Wheel', 'button', *[w(lay(L.slab(p, .35*m, -1.2*m, .45*m, 4))) for p in pieces(g)])
        hole = L.rect(20.5*m, 10.4*m, 1.6*m, (117.3*m, -20.0*m)) if s > 0 else L.rect(16*m, 9.4*m, 2.2*m, (117.0*m, -20.0*m)); bar = pieces(mid.intersection(PF.buffer(-.2)), 1.)[0]; O.add('Wheel', 'alu', w(lay(L.slab(bar, 1.15*m, -1.2*m, .7*m, 5, [L.ccw(hole)])))); O.add('Wheel', 'black', w(lay(L.flat(hole, -1.0*m))))
        ax = L.F((0, 0, 0), (0, 0, 1), (0, 1, 0)); at = lambda D, x, z: w(lay(L.warp(D, lambda P: P+np.array([x, -20.0, z])*m)))
        if s > 0: k = L.put(L.knurl(6.2*m, 13.6*m, 22, .5*m, 1., k=8, bev=.8*m), L.F((-6.8*m, 0, 0), (0, 0, 1), (0, 1, 0))); k = L.put(L.knurl(6.2*m, 13.6*m, 22, .55*m, 1., k=8, bev=.8*m), (np.zeros(3), np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]))); O.add('Wheel_Scroll', 'piano', at(k, 113.8, -2.6)); c = L.put(L.revolve(np.array([(0, 4.4), (5.6, 4.4), (6.3, 3.7), (6.3, .5), (5.6, 0), (0, 0)])*m, 48, 40), (np.zeros(3), np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]))); O.add('Wheel_Scroll', 'satin_silver', at(c, 107.6, -2.7), at(c, 127.9-4.6, -2.7) if 0 else at(c, 107.6, -2.7))
        else: O.add('Wheel', 'piano', at(L.warp(L.slab(L.rect(14.6*m, 8.2*m, 1.8*m), 1.6*m, -1.5*m, .9*m, 5), lambda P: np.c_[P[:, :2], P[:, 2]+(P[:, 1]/(4.1*m))**2*.9*m]), 117, 0))
        f = L.F((0, 0, 0), (1, 0, 0), (0, 1, 0)); 
        def lab(name, x, y, k=1., rot=0, h=.42, mat='icons'):
            d = ic(name, f, (0, 0), k, 0, 0, n=3); d = d if s > 0 else L.mirror(d, 0); r = np.radians(rot); R = np.array([[np.cos(r), np.sin(r), 0], [-np.sin(r), np.cos(r), 0], [0, 0, 1]]); d = L.put(d, (np.array([x, y, h])*m, R)); O.add('Wheel', mat, w(lay(d)))
        if s > 0: lab('minus', 106, -4.2, 1, -5); lab('plus', 128, -6, 1, -5); lab('phone', 97.6, -36.6, .95, 5); lab('list', 115.4, -34, .9, 5); lab('mic', 132.6, -31.2, .95, 5); lab('tril', 99.5, -19.8, 1, 0, 1.2); lab('trir', 136, -19.6, 1, 0, 1.2)
        else: lab('cancel', 107.3, -4.4, .92, -5); lab('resume', 127, -6.4, .92, -5); lab('lim', 97.2, -36.6, .95, 5); lab('spd', 115.4, -34, 1., 5); lab('set', 132, -31.3, .95, 5); lab('dist', 105.3, -20.2, .9, 0, 1.2, 'icons_dark')
        # хромированная нить по верхней кромке
        q = np.array([(91, 19.4), (104, 15.2), (124, 10.2), (140.6, 2.8), (147.6, -6)]); q = L.spline(q, 60); z = W(q[:, 0], q[:, 1])+nn(q[:, 0], q[:, 1])[:, 2]*.35; O.add('Wheel', 'chrome', w(L.sweep(np.c_[q, z]*m, L.rect(1.5*m, 1.5*m, .5*m), nn(q[:, 0], q[:, 1]))))
def paddles(O, ic):
    for s in (1, -1):
        p = L.rnd(np.array([(100, -24), (109, 8), (109, 42.5), (112, 46), (118.5, 45), (130, 37.5), (136.5, 26), (139, 12), (134, -14)])*m, [m*r for r in (4, 20, 3, 3, 6, 10, 12, 12, 8)], 6); D = L.warp(L.slab(p, 2*m, -2*m, 1.4*m, 5, back=True), lambda P: np.c_[P[:, :2], P[:, 2]+(-11+.0016*((P[:, 0]/m-109)**2)*1.6)*m]); w = lambda D: L.put(D if s > 0 else L.mirror(D, 0), F0); O.add('Wheel', 'satin_silver', w(D)); d = ic('plusd' if s > 0 else 'minusd', L.F((0, 0, 0), (1, 0, 0), (0, 1, 0)), (0, 0), .9); d = L.warp(d, lambda P: P+np.array([121, 31, -8.55+.0016*144*1.6])*m); O.add('Wheel', 'icons', w(d))
def stitch(car, O, rim):
    """шов обода с внутренней стороны, отдельными дугами между спицами"""
    sk = L.Skin(rim); P0 = (rim['P'].reshape(-1, 3)-F0[0])@F0[1].T; q = P0[(np.abs(P0[:, 0]) < .02) & (P0[:, 1] > .14)]; wc, rc = (q[:, 2].max()+q[:, 2].min())/2, (q[:, 1].max()+q[:, 1].min())/2; print('обод: центр сечения r %.1f w %.1f, толщина %.1f x %.1f мм' % (rc*1e3, wc*1e3, np.ptp(q[:, 1])*1e3, np.ptp(q[:, 2])*1e3))
    for a0, a1 in ((13, 167), (195, 250), (290, 345)):
        X, N = [], []
        for a in np.radians(np.linspace(a0, a1, int((a1-a0)*1.5))):
            e = np.array([np.cos(a), np.sin(a)]); o = np.r_[e*(rc-.045), wc+.020]; t = np.r_[e*rc, wc+.001]; p, n = sk.ray(o@F0[1]+F0[0], (t-o)@F0[1])
            if p is not None: X.append(p); N.append(n)
        from scipy.ndimage import gaussian_filter1d
        X, N = gaussian_filter1d(np.array(X), 2, axis=0), geo.unit(gaussian_filter1d(np.array(N), 3, axis=0)); q = np.arange(len(X)); X = X-N*(.0012*np.clip(1-np.minimum(q, len(X)-1-q)/6, 0, 1)**2)[:, None]; O.add('Wheel', 'leather_rim', L.seam(X, N, .0062, .0005)); O.add('Wheel', 'black', L.sweep(X+N*.0001, L.rect(.0006, .0004), N)); st = L.stitches(X+N*.00045, N, .0040, .0050, .00034, 52); O.add('Wheel', 'stitch_rim', st)
def main(car, O, ic):
    rim = halves(car, 549, 550); O.add('Wheel', 'leather_rim', rim); O.add('Wheel', 'plastic', halves(car, 557, 558)); cover(car, O, ic); trim(O); pods(O, ic); paddles(O, ic); stitch(car, O, rim); O.piv['Wheel'] = tuple(F0[0]); O.piv['Wheel_Scroll'] = tuple(F0[0])
