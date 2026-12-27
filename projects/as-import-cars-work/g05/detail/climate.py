# Климатический блок и аудиополоса. Размеры в мм: разрезы деталей BMW 584/596 и снимок салона, приведённый к плоскости панели.
import numpy as np, lib as L
from car import planar, world
f0 = L.F((.985, 0, 1.013), (.148, .989, 0), (-.574, .086, .809)); m = .001; R = L.rnd; S = L.slab
crown = lambda u: np.interp(u, [-.23, -.17, -.10, 0, .10, .17, .24], [-.0045, -.0024, -.0009, 0, -.0021, -.0048, -.0085])  # выпуклость блока по раме BMW
def smoothcrown(u, _=[None]):
    from scipy.interpolate import CubicSpline
    if _[0] is None: x = np.array([-.23, -.17, -.10, 0, .10, .17, .24]); _[0] = CubicSpline(x, crown(x))
    return _[0](u)
def bend(P): Q = P.copy(); Q[:, 2] += smoothcrown(P[:, 0]); return Q
key = lambda v: .0072+np.maximum(-.026-v, 0)*.395     # плоскость клавиш: низ выступает вперёд
def onkeys(h=0.):
    def g(P): Q = P.copy(); Q[:, 2] += key(P[:, 1])+h+smoothcrown(P[:, 0]); return Q
    return g
silver = lambda v: np.where(v > -.0305, .0081+(-.0264-v)*.62, .01064+(-.0305-v)*.352)
def onsilver(P): Q = P.copy(); Q[:, 2] += silver(P[:, 1])+smoothcrown(P[:, 0]); return Q
def cutv(D, v): return D
def climate(car, O, ic):
    put = lambda D, w=bend: L.put(L.warp(D, w), f0); A = lambda mat, *D, **q: O.add(q.get('o', 'Dash_Climate'), mat, *[put(d, q.get('w', bend)) for d in D])
    # серебристая рама: внутренний край, гребень, наружный край (точки по разрезам детали BMW 584)
    I_ = [(-155.5, 33.8), (-194.5, -17), (-151.5, -46.5), (156.5, -46), (206.5, -16), (169, 34.5)]; C_ = [(-162.2, 36.5), (-206, -18.2), (-149, -51.3), (161.5, -50.2), (216.8, -18), (173.4, 37)]; O_ = [(-166.5, 38.8), (-217.6, -19.3), (-162.2, -57.6), (170, -57.0), (230, -18.5), (177, 39.5)]
    K = lambda P, r: L.rndk(np.array(P)*m, (np.array(r)*m).tolist(), 12, 12); a, b, c = K(I_, [11, 4.5, 14, 14, 4.5, 13]), K(C_, [14, 6, 15, 15, 6, 15]), K(O_, [17, 2.2, 17, 17, 2.2, 17]); w1 = lambda p, a0, k: np.c_[p, a0+k*p[:, 1]]
    top = np.clip((c[:, 1]+.030)/.06, 0, 1); wo = .0125+.0032*top-.0052*np.exp(-((np.abs(c[:, 0]+.006)-.223)/.014)**2)*np.exp(-((c[:, 1]+.019)/.012)**2); ia, ib, ic_ = w1(a, .0133, .028), w1(b, .01685, .010), np.c_[c, wo]; mix = lambda p, q, t: p*(1-t)+q*t; dn = ia.copy(); dn[:, 2] = -.012; bk = np.c_[c*1.0+(c-b)*.18, wo-.011]
    def e(p, q, d): n = np.linalg.norm(q-p, axis=1)[:, None]; return p+(q-p)*np.minimum(d/n, .45)
    fr = L.loft([dn, ia-[0, 0, .0005], e(ia, ib, .0005), e(ib, ia, .0007), ib+[0, 0, .00012], e(ib, ic_, .0007), e(ic_, ib, .0008), ic_-[0, 0, .00035], e(ic_, bk, .0011), bk], soft=(1, 2, 3, 4, 5, 6, 7, 8)); O.add('Dash_Climate', 'alu', L.put(L.warp(L.orient(fr, (0, 0, -1)), bend), f0))
    # основание: матовые углы и чёрный глянец вокруг дефлекторов
    IN = [(-191.5, -18.5), (-151, -45), (-138, -48), (150, -48), (164, -45.2), (204, -18), (173.5, 29.5), (152, 34.4), (0, 36.6), (-150, 34.8), (-163, 28)]; REC = [(-186, -15.5), (-178, -18.8), (-150, -25), (-132.6, -26.0), (-139.4, -45.2), (150.8, -45.2), (144, -26.0), (152, -25), (180, -21.5), (197.5, -12.5), (171.5, 26), (153, 31), (0, 32.3), (-151, 31), (-159, 27)]
    def ends(P): Q = P.copy(); v = P[:, 1]; lo = .0070+np.maximum(-.018-v, 0)*.385; Q[:, 2] += np.where(v < -.018, lo, .0070+np.clip((v+.018)/.045, 0, 1)*.0072)+smoothcrown(P[:, 0]); return Q
    def dense(D, k=3): 
        import geo; q = geo.tess(dict(P=D['P'], N=np.broadcast_to([0, 0, 1.], D['P'].shape).copy(), A=np.ones(D['P'].shape[:2]), I=np.zeros(len(D['P']), int)), k); return dict(P=q['P'], N=q['N'], uv=q['P'][..., :2])
    base = L.flat(R(np.array(IN)*m, [4*m, 9*m, 8*m, 8*m, 9*m, 4*m, 8*m, 10*m, 0, 10*m, 8*m], 8), 0, [R(np.array(REC)*m, [3*m, 5*m, 5*m, .5*m, 1*m, 1*m, .5*m, 5*m, 5*m, 3*m, 6*m, 8*m, 0, 8*m, 6*m], 8)]); O.add('Dash_Climate', 'plastic_smooth', L.put(L.warp(dense(base, 6), ends), f0))
    r = R(np.array(REC)*m, [3*m, 5*m, 5*m, .5*m, 1*m, 1*m, .5*m, 5*m, 5*m, 3*m, 6*m, 8*m, 0, 8*m, 6*m], 8); top = np.c_[r, np.zeros(len(r))]; top = ends(top); q = r*np.array([.985, .96]); wall = np.stack([np.c_[r, top[:, 2]-smoothcrown(r[:, 0])], np.c_[r*np.array([.997, .99]), np.full(len(r), -.002)], np.c_[q, np.full(len(r), -.022)]], 1); wall = L.surf(wall, cu=True); n = wall['N'].reshape(-1, 3); c = -wall['P'].reshape(-1, 3)*[1, 1, 0]; 
    if (n*c).sum() < 0: wall['N'] = -wall['N']; wall = L.fixwind(wall)
    A('plastic', wall); A('black', L.flat(q, -.0219)); A('black', L.flat(np.array([(-140, -46), (152, -46), (145, -25.6), (-133, -25.6)])*m, -.0035), w=onkeys())
    # дефлекторы: s = -1 левый, 1 правый; координаты по снимку
    for s, ring_top, ring_bot, sl, xs, knob, ringx in ((-1, [(-143, 19.6), (-41, 20.6)], [(-160, -11.9), (-41, -11.9)], [(-179.4, -13.9, 1.6), (-161.5, -13.9, .3), (-161.5, -9.9, .3), (-164.9, -9.7, .8), (-150.2, 14.6, 9), (-143.8, 18.3, .3), (-143.8, 21.3, .3), (-155.5, 21.0, 14)], (-162, -41), (-38.6, -30.4), (-30.4, -27.6)), (1, [(50, 20.4), (154, 19.4)], [(50, -12.2), (171, -12.0)], [(171.8, -14.0, .3), (191.9, -14.0, 1.6), (166.5, 20.6, 14), (155, 21.0, .3), (155, 18.0, .3), (163.4, 13.4, 9), (176.9, -9.9, .8), (171.8, -10.1, .3)], (52, 172), (41.0, 49.2), (38.2, 41.0))):
        bar = R(np.array([(-1.5, -2.6), (1.5, -2.6), (1.5, 1.2), (.75, 2.2), (-.75, 2.2), (-1.5, 1.2)])*m, .5*m, 4); lowbar = bar*np.array([1.32, 1.])
        for (a, b), prof in ((ring_top, bar), (ring_bot, lowbar)): t = np.linspace(0, 1, 24)[:, None]; p = np.array(a)*(1-t)+np.array(b)*t; A('chrome', L.sweep(np.c_[p*m, np.full(24, .0112)], prof, (0, 0, 1)))
        sl = np.array(sl, float); A('alu', L.slab(R(sl[:, :2]*m, (sl[:, 2]*m).tolist(), 12), .0131, .0070, .0009, 5))
        # переход к колёсику
        e = np.array([(-41, 20.6), (-36.5, 20.6), (-32.4, 19.0), (-28.6, 15.6)]) if s < 0 else np.array([(50, 20.4), (45.2, 20.4), (41.4, 18.9), (37.9, 15.6)]); e2 = np.array([(-41, -11.9), (-36, -12.4), (-31.5, -11.8), (-27.8, -10.0)]) if s < 0 else np.array([(50, -12.2), (45.4, -12.7), (41, -12.0), (37.4, -10.2)])
        for q_, pr in ((e, bar), (e2, lowbar)): c_ = L.spline(q_*m, 14); A('chrome', L.sweep(np.c_[c_, np.full(14, .0109)], pr, (0, 0, 1), scale=np.c_[np.linspace(1, .8, 14), np.linspace(1, .8, 14)]))
        # колёсико с накаткой, ось вдоль блока
        fk = (np.array([knob[0]*m, 2.7*m, -.0004]), np.array([[0, 1., 0], [0, 0, 1.], [1., 0, 0]])); w = (knob[1]-knob[0])*m; A('chrome', L.put(L.knurl(.0127, w, 46, .00045, 1., k=6, bev=.0005), fk)); fr = (np.array([ringx[0]*m, 2.7*m, -.0004]), fk[1]); rw = (ringx[1]-ringx[0])*m; z = lambda a: np.array(a)*m
        A('alu', L.put(L.revolve([(0, 0), (.0131, 0), (.0135, .0004), (.0135, rw-.0004), (.0131, rw), (.0118, rw+.0002), (0, rw+.0002)][::1], 96), fr)); A('chrome', L.put(L.revolve([(.0122, w-.0002), (.0131, w-.0002), (.0131, w+.0004), (.0122, w+.0004)], 96), fk))
        xp = (-41.6, -39.0) if s < 0 else (43.0, 51.0); A('chrome', L.slab(L.ccw([(xp[0]*m, -24.5*m), (xp[1]*m, -24.5*m), (xp[1]*m, 30.5*m), (xp[0]*m, 30.5*m)]), .0005, -.021, .0004, 2)) if s > 0 else None
        # средняя ламель, вертикальные перья, флажок
        x0, x1 = xs; lens = R(np.array([(-.15, 7.2), (.5, 6.4), (1.05, 1), (.9, -8), (.3, -14), (-.3, -14), (-.9, -8), (-1.05, 1), (-.5, 6.4)])*m, .3*m, 3); p = np.c_[np.linspace(x0, x1, 12)*m, np.full(12, 1.2*m), np.zeros(12)]; A('plastic_smooth', L.sweep(p, lens, (0, 0, 1))); A('alu_dark', L.sweep(p+[0, .12*m, .0071], R(np.array([(-.35, -.3), (.35, -.3), (.35, .35), (-.35, .35)])*m, .18*m, 3), (0, 0, 1)))
        for x in np.arange(x0+9, x1-3, 14.5): A('plastic_smooth', L.slab(L.rect(.0011, .030, .0003, (x*m, 4.2*m)), -.0015, -.021, .0004, 2))
        cx = -101.5 if s < 0 else 111.; T = np.array([(-18.4, 5.0), (-12.6, -7.0), (10.6, -7.0), (18.8, -1.0), (18.6, 6.0), (-16, 7.0)]); body = L.slab(R(T*m, 1.1*m, 5), .0232, .0, .0012, 5)
        def lean(P, cx=cx): Q = P.copy(); z = P[:, 2]; k = 1-.10*np.clip(z/.0232, 0, 1); Q[:, 0] = P[:, 0]*k+cx*m; Q[:, 1] = P[:, 1]*k+.0024-.0022*np.clip(z/.0232, 0, 1); return Q
        A('plastic_smooth', L.warp(body, lean)); ac = np.array([(-14.0, 2.2), (-9.8, -2.0), (8.8, -2.0), (13.2, 2.2)]); A('chrome', L.warp(L.sweep(np.c_[ac*m, np.full(4, .0233)], R(np.array([(-.42, -.3), (.42, -.3), (.3, .3), (-.3, .3)])*m, .1*m, 2), (0, 0, 1)), lean)); side = L.slab(R(np.array([(11.2, -6.8), (19.1, -1.0), (18.9, 5.8), (16.0, 5.8), (16.0, .4), (9.8, -4.4)])*m, .5*m, 4), .0228, .004, .0008, 4); A('alu_dark', L.warp(side, lean))
    # чёрный экран климата и клавиши над ним
    A('glass_black', L.slab(R(np.array([(-27.6, -25.6), (38.2, -25.6), (38.2, 16.9), (-27.6, 16.9)])*m, .6*m, 3), .0052, -.02, .0003, 2)); sc = L.flat(L.rect(.0618, .0386, 0, (5.3*m, -4.4*m)), .00526); sc['uv'] = (sc['uv']-np.array([5.3*m-.0309, -4.4*m-.0193]))/np.array([.0618, .0386]); A('scr_climate', sc)
    for a, b in ((-27.6, 3.85), (4.75, 38.2)): A('piano', L.slab(R(np.array([(a, 17.2), (b, 17.2), (b, 32.6), (a, 32.6)])*m, .8*m, 4), .0079, -.02, .0004, 3))
    A('alu', L.slab(L.rect(.0007, .0152, .0002, (4.3*m, 24.9*m)), .0082, -.01, .0001, 2)); fi = lambda h: (lambda P: bend(P)+[0, 0, h]); D = lambda n, c, w, k=1.: O.add('Dash_Icons', 'icons', L.put(L.warp(dict(ic(n, (np.zeros(3), np.eye(3)), (c[0]*m, c[1]*m), k, .00005)), w), f0))
    D('hazard', (-10.4, 24.4), fi(.0079), .92); D('safety', (20.3, 24.2), fi(.0079), .95)
    # ряд клавиш
    xl = [(-130.6, -137.4), (-116, -116), (-98, -98), (-80, -80), (-61.8, -61.8), (-39.8, -46.6)]; xr = [(50.6, 57.6), (73.4, 73.4), (91.5, 91.5), (110, 110), (128.2, 128.2), (142.2, 149)]; g = .28
    for X, o in ((xl, 0), (xr, 0)):
        for (a, a2), (b, b2) in zip(X, X[1:]): A('button', S(R(np.array([(a2+g, -43.6), (b2-g, -43.6), (b-g, -30.4), (a+g, -30.4)])*m, .45*m, 4), .0010, -.004, .0003, 3), w=onkeys(-.0003))
        a, b = X[0][0], X[-1][0]; A('piano', S(R(np.array([(a-.4, -30.0), (b+(.9 if X is xl else .5), -30.0), (b+(2.0 if X is xl else -.6), -26.6), (a+(1.6 if X is xl else -1.2), -26.6)])*m, .7*m, 4), .0016, -.004, .0006, 4), w=onkeys(-.0003))
    xs = [(-38.2, -45.9), (-23.1, -23.1), (-4.7, -4.7), (13.6, 13.6), (32.2, 32.2), (49.2, 56.8)]
    for i, ((a, a2), (b, b2)) in enumerate(zip(xs, xs[1:])):
        p = np.array([(a2+g, -44.0), (b2-g, -44.0), (b-g, -26.7), (a+g, -26.7)]); d = S(R(p*m, .5*m, 4), .0006, -.006, .00045, 4); import geo; q = geo.tess(dict(P=d['P'], N=d['N'], A=np.ones(d['P'].shape[:2]), I=np.zeros(len(d['P']), int)), 4, crease=5.); q = dict(P=q['P'], N=q['N'], uv=q['P'][..., :2]); A('alu', q, w=onsilver)
        if i in (0, 4): sgn = -1 if i == 0 else 1; e0, e1 = ((a, -26.9), (a2, -43.9)) if i == 0 else ((b, -26.9), (b2, -43.9)); t = np.linspace(0, 1, 14)[:, None]; pp = np.array(e0)*(1-t)+np.array(e1)*t; A('chrome', L.sweep(np.c_[(pp+[sgn*-.4, 0])*m, np.full(14, .0002)], R(np.array([(-1.0, -1.2), (1.0, -1.2), (.7, .75), (-.7, .75)])*m, .3*m, 3), (0, 0, 1)), w=onsilver)
    y = -37.0; hk = onkeys(.0007)
    for n, x, k in (('seatheat', -125.6, .78), ('airflow', -70.6, .72), ('auto', -53.0, .92), ('auto', 63.6, .92), ('airflow', 82.4, .72), ('recirc', 100.7, .92), ('maxac', 119.2, .92), ('seatheat', 137.2, .78)): D(n, (x, y), hk, k)
    for a, b, x in (('max', 'defrost', -107), ('rear', 'reardef', -88.9)): D(a, (x, y+2.35), hk, .95); D(b, (x, y-1.95), hk, .78)
    hs = lambda P: onsilver(P)+[0, 0, .0006]
    for n, x, k in (('temp', -32.4, .8), ('fanl', -13.6, .92), ('menuac', 4.6, .95), ('fanr', 22.6, .92), ('temp', 42.4, .8)): D(n, (x, -37.2), hs, k)
