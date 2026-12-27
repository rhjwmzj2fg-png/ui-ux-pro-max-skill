"""Дверь багажника: зазоры с крылом и бампером, надписи X5 и xDrive40i, шильдик, камера, подсветка номера"""
import numpy as np, geo, lib as L, emblem
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
DEPS = ('emblem', 'front', 'asm')
TAKES = (413, 414, 565, 807, 986, 1267, 1323)+tuple(range(1201, 1214))
A3 = np.array([[0, 1., 0], [0, 0, 1.], [1., 0, 0]])                              # местные оси: y вправо, z вверх, наружу x; мм
def loc(P): return np.asarray(P, float) @ A3.T*1e3
def out(D): D = dict(D); D['P'] = D['P']*1e-3; D['uv'] = D['uv']*1e-3; return L.put(D, (np.zeros(3), A3))
def two(O, name, mat, D): O.add(name+'_R', mat, out(D)); O.add(name+'_L', mat, L.mirror(out(D)))

# --- гранёные буквы ---
def crisp(V, F, w=.16, seg=2, flat=2.5, ang=12.):
    """плоские грани без сглаживания, рёбра острее ang скруглены узкой фаской w"""
    import bmesh
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]
    for f in F:
        if len(set(f)) == 3:
            try: bm.faces.new([vs[i] for i in f])
            except ValueError: pass
    bm.normal_update(); bmesh.ops.dissolve_limit(bm, angle_limit=np.radians(flat), use_dissolve_boundaries=False, verts=bm.verts[:], edges=bm.edges[:], delimit=set()); bm.normal_update()
    E = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle() > np.radians(ang)]
    bmesh.ops.bevel(bm, geom=E, offset=w, offset_type='OFFSET', segments=seg, profile=.5, affect='EDGES', clamp_overlap=True, loop_slide=True); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    P = np.array([[v.co[:] for v in f.verts] for f in bm.faces], float); bm.free(); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); a = np.linalg.norm(n, axis=1); P, n, a = P[a > 1e-7], n[a > 1e-7], a[a > 1e-7]; n /= a[:, None]
    w_, U = geo.weld(P, 1e-5); I = np.asarray(w_).reshape(-1, 3); at = [[] for _ in U]; [at[i].append(t) for t, f in enumerate(I) for i in f]; N = np.zeros_like(P)          # нормаль угла: соседние грани в пределах 34 градусов, вес = площадь
    for t, f in enumerate(I):
        for k, i in enumerate(f): q = [s for s in at[i] if n[s]@n[t] > .83]; m = (n[q]*a[q][:, None]).sum(0); N[t, k] = m/np.linalg.norm(m)
    return dict(P=P, N=N, uv=P[..., :2].copy())
def cad(c, n, K):
    """буквы BMW в координатах (y, z основания, высота над панелью)"""
    w, V = geo.weld(np.asarray(c.raw(n)['P']), 3e-5); R = []
    for v in V: p, m = [np.asarray(x).ravel() for x in K.near(v)[:2]]; R.append((p[1]*1e3, p[2]*1e3, (v-p)@m*1e3))
    return np.array(R), np.asarray(w).reshape(-1, 3)
def skirt(V, F, h=-.7):
    """нижний край букв доводится до панели"""
    E = {}
    for f in F:
        for i in range(3): E.setdefault(tuple(sorted((f[i], f[(i+1) % 3]))), []).append((f[i], f[(i+1) % 3]))
    B = [e[0] for e in E.values() if len(e) == 1]; V = list(map(list, V)); lo = {}; F = [list(f) for f in F]
    for a, b in B:
        for i in (a, b):
            if i not in lo: lo[i] = len(V); V.append([V[i][0], V[i][1], h])
        F += [[b, a, lo[a]], [b, lo[a], lo[b]]]
    return np.array(V), np.array(F)
def clip(P, a):
    """часть выпуклого многоугольника, где a·(y, z, 1) > 0"""
    if len(P) < 3: return P
    d = P @ a[:2]+a[2]; R = []
    for i in range(len(P)):
        j = (i+1) % len(P)
        if d[i] > 0: R.append(P[i])
        if (d[i] > 0) != (d[j] > 0): R.append(P[i]+(P[j]-P[i])*d[i]/(d[i]-d[j]))
    return np.array(R).reshape(-1, 2)
def hip(parts, he=2.7, s=.46):
    """вальмовая крыша буквы из перекрывающихся выпуклых полос: каждая грань поднимается от своего края с уклоном s"""
    import triangle
    R = []
    for p in parts:
        P = L.ccw(np.array(p, float)); Q = np.roll(P, -1, 0); t = (Q-P)/np.linalg.norm(Q-P, axis=1)[:, None]; R.append((P, np.c_[-t[:, 1]*s, t[:, 0]*s, (t[:, 1]*P[:, 0]-t[:, 0]*P[:, 1])*s+he]))
    G = []
    for i, (P, E) in enumerate(R):
        for k in range(len(E)):
            q = P
            for l in range(len(E)): q = clip(q, E[l]-E[k]) if l != k else q
            if len(q) < 3: continue
            g = Polygon(q)
            for j, (W, H) in enumerate(R):
                if j == i: continue
                w = W
                for a in H: w = clip(w, a-E[k]+[0, 0, 1e-3 if j < i else -1e-3])
                if len(w) > 2: g = g.difference(Polygon(w))
            G += [h.boundary for h in getattr(g, 'geoms', [g]) if h.area > .004]
    U = unary_union([Polygon(P) for P, _ in R]); S = unary_union([g.simplify(1e-3) for g in G]+[U.boundary]); key, V, seg = {}, [], []
    def vid(p):
        k = (round(p[0]*200), round(p[1]*200))
        if k not in key: key[k] = len(V); V.append((k[0]/200, k[1]/200))
        return key[k]
    for l in getattr(S, 'geoms', [S]):
        q = [vid(p) for p in l.coords]; seg += [(a, b) for a, b in zip(q[:-1], q[1:]) if a != b]
    T = triangle.triangulate(dict(vertices=np.array(V), segments=np.array(sorted({tuple(sorted(e)) for e in seg}))), 'p'); V, F = T['vertices'], T['triangles']; m = V[F].mean(1); F = F[[U.contains(geo_pt(x)) for x in m]]; h = np.full(len(V), -9.)
    for P, E in R: r = (V @ E[:, :2].T+E[:, 2]); h = np.maximum(h, np.where((r > he-2e-2).all(1), r.min(1), -9.))
    d = (V[F[:, 1], 0]-V[F[:, 0], 0])*(V[F[:, 2], 1]-V[F[:, 0], 1])-(V[F[:, 1], 1]-V[F[:, 0], 1])*(V[F[:, 2], 0]-V[F[:, 0], 0]); F = np.where(d[:, None] < 0, F[:, ::-1], F); return np.c_[V, np.maximum(h, he)], F
def geo_pt(x):
    from shapely.geometry import Point
    return Point(x)
FOUR = [[(557.4, 876.1), (582.7, 877.3), (584.1, 879.7), (558.9, 879.3)], [(572.6, 873.7), (579.6, 873.7), (585.1, 888.0), (578.1, 887.9)], [(557.4, 876.1), (562.2, 876.5), (567.1, 879.5), (577.4, 885.2), (582.6, 886.2), (585.1, 888.0), (575.8, 887.8), (559.5, 880.7)]]
FOUR = [[(574.7+(y-557.4)*1.043, z+.5) for y, z in p] for p in FOUR]
EYE = [[(637.9, 874.7), (644.9, 874.8), (649.2, 885.6), (642.2, 885.5)], [(642.7, 886.8), (649.7, 886.9), (651.1, 890.4), (644.1, 890.3)]]
def cham(p, *lines):
    for a, b in lines: p = clip(np.array(p, float), np.array([a[1]-b[1], b[0]-a[0], a[0]*b[1]-b[0]*a[1]]))
    return p
CH = [((614.4, 889.), (607.2, 884.2)), ((623.6, 874.0), (631.2, 879.2)), ((603.5, 875.7), (605.0, 873.9)), ((634.6, 887.0), (633.2, 889.1))]      # срезы углов нуля: точка слева и справа по ходу
NIL = [cham(p, *CH) for p in ([(603.3, 874.3), (609.2, 874.3), (614.9, 888.6), (609.0, 888.6)], [(623.3, 874.4), (629.2, 874.5), (634.9, 888.7), (629.0, 888.7)], [(607.9, 885.7), (633.7, 885.8), (634.9, 888.7), (609.0, 888.6)], [(603.3, 874.3), (629.2, 874.5), (630.4, 877.5), (604.5, 877.4)])]
SM = [('D', [(494.6, 885.1), (509.6, 885.1), (505.6, 875.3), (490.2, 875.1)], [.4, 2.6, 2.2, .4], [(496.9, 882.4), (505.0, 882.4), (502.6, 877.7), (494.9, 877.6)], [.3, 1.1, .9, .3]), ('r', [(510.6, 882.4), (518.5, 882.4), (517.5, 880.3), (513.1, 880.2), (510.9, 875.1), (507.6, 875.1)], [1., .3, .3, .6, .2, .2], None, None),
      ('i', [(519.2, 882.1), (522.4, 882.1), (519.6, 875.2), (516.4, 875.2)], [.2]*4, None, None), ('i.', [(520.8, 885.3), (524.0, 885.3), (523.0, 882.9), (519.8, 882.9)], [.4]*4, None, None), ('v', [(524.2, 882.4), (527.2, 882.5), (528.5, 878.0), (532.6, 882.5), (535.9, 882.4), (529.8, 875.3), (525.6, 875.3)], [.3, .2, .3, .2, .3, .3, .3], None, None),
      ('e', [(537.0, 882.6), (548.9, 882.6), (547.0, 878.3), (538.6, 878.3), (538.2, 877.4), (547.4, 877.4), (546.5, 875.4), (534.1, 875.4)], [1.5, 1.6, .8, .3, .3, .3, .3, 1.2], [(539.2, 880.6), (544.6, 880.6), (544.1, 879.7), (538.8, 879.7)], [.25]*4)]
def panel(K, s):
    """гладкая поверхность двери под надписью: высота x(y, z) и нормаль"""
    from scipy.interpolate import RectBivariateSpline
    y = np.linspace(440, 664, 46)*s; y.sort(); z = np.linspace(864, 906, 12); X = np.array([[K.ray((4.3, a*1e-3, b*1e-3), (-1., 0, 0))[0][0]*1e3 for b in z] for a in y]); f = RectBivariateSpline(y, z, X, s=X.size*.02**2)
    def go(P): a, b, h = np.asarray(P, float).T; n = np.stack([-f.ev(a, b, dx=1), -f.ev(a, b, dy=1), np.ones(len(a))], -1); n /= np.linalg.norm(n, axis=1)[:, None]; return np.stack([a, b, f.ev(a, b)], -1)+n*h[:, None]
    return go
DY = 16.                                                                        # xDrive40i на фото правее, чем xDrive30d в файле BMW
def letters(c, O):
    K = L.Skin(c.smooth(564, k=3)); rise = lambda P: P+np.array([DY, DY*.013, 0]); lay = lambda D, g: out(L.warp(L.refine(D, 7.), g, 1e-2)); B = {}
    for s, name, ns in ((-1, 'Badge_X5', (1206, 1201)), (1, 'Badge_Type', (1203,))):
        g = panel(K, s)
        for n in ns: D = crisp(*skirt(*cad(c, n, K))); D['P'] = rise(D['P']) if s > 0 else D['P']; O.add(name, 'chrome', lay(D, g))
        if s < 0: continue
        for p in (FOUR, NIL, EYE): O.add('Badge_40i', 'chrome', lay(crisp(*skirt(*hip(p))), g))
        for k, o, r, h, q in SM: D = L.plate(L.rnd(L.ccw(np.array(o)), r[::-1] if L.area2(np.array(o)) < 0 else r, 4), 3.25, 2., .32, holes=[L.rnd(np.array(h), q, 3)] if h else [], hbev=.3, step=1.2, seg=2); D['P'] = rise(D['P']); O.add(name, 'chrome', lay(D, g))
        D = L.slab(L.ccw(np.array([(477.5, 879.6), (493.0, 887.0), (555.0, 887.4), (549.5, 873.3), (488.3, 872.8)])), 2.25, -.5, .05, 1); D['P'] = rise(D['P']); O.add(name, 'gloss', lay(D, g))
def roundel(c, O):
    """шильдик на двери: по плоскости основания BMW"""
    P = np.asarray(c.raw(807)['P']); N = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); a = np.linalg.norm(N, axis=1); g = N[:, 0]/(a+1e-12) > .8; n = N[g].sum(0); n[1] = 0; n /= np.linalg.norm(n); C = (P[g].mean(1)*a[g][:, None]).sum(0)/a[g].sum(); C[1] = 0; f = L.F(C-n*.0004, (0, 1., 0), np.cross(n, (0, 1., 0)))
    for m, D in emblem.roundel(.0411, 'chrome', ring=39.3, dome=5.7, skirt=-3.4).items(): O.add('Badge_Gate', m, *[L.put(d, f) for d in (D if isinstance(D, list) else [D])])
def recess(c, O):
    """верхняя панель двери с ровным круглым углублением под шильдик: у BMW его край гранёный"""
    import asm, uph; from front import ruled; from scipy.ndimage import gaussian_filter1d as gf
    D = asm.smooth(c, (565,), 4, True); n = np.array([1., 0, -.1275]); n /= np.linalg.norm(n); o = np.array([3904.07, 0, 1121.]); u, v = np.array([0, 1., 0]), np.cross(n, (0, 1., 0)); R = np.stack([u, v, n]); P = (np.asarray(D['P'], float)*1e3-o)@R.T; N = np.asarray(D['N'], float)@R.T; uv = geo.boxuv(dict(P=np.asarray(D['P']), N=np.asarray(D['N']))); S = L.Skin(dict(P=P, N=N))
    r0 = 48.6; t = np.linspace(0, 2*np.pi, 120, endpoint=False); ring = lambda r: gf(np.array([S.ray((r*np.cos(a), r*np.sin(a), 40.), (0, 0, -1.))[0][2] for a in t]), 1., mode='wrap'); h0, h1 = ring(r0), ring(r0+3)
    near = (np.abs(P[..., 2].mean(1)) < 14) & (N[..., 2].mean(1) > .5); E = uph.punch(dict(P=P*1e-3, N=N, uv=uv), np.c_[np.cos(t), np.sin(t)]*r0*1e-3, (0, 1), sel=lambda X: (np.abs(X[..., 2].mean(1)) < .014) & (np.hypot(X[..., 0], X[..., 1]).min(1) < .07))
    rr = np.r_[r0+1.8, r0+.9, r0, 48.2, np.arange(47.8, 42.3, -.35), 42., 41., 38., 34.]; k = sm((rr-42.6)/4.9); X = np.stack([np.c_[r*np.cos(t), r*np.sin(t), (h0+(h1-h0)*(r-r0)/3)*q-.03*max(r-r0, 0)] for r, q in zip(rr, k)]); V = np.gradient(X, axis=0); H = L.facing(ruled(X[1:], V[1:], True), (0, 0, 1.)); H['uv'] = geo.boxuv(dict(P=H['P']*1e-3, N=H['N']))
    for Q in (dict(E, P=E['P']*1e3), H): O.add('Tailgate', 'paint', dict(P=(Q['P']@R+o)*1e-3, N=Q['N']@R, uv=Q['uv']))
def camera(c, O):
    """объектив камеры заднего вида на скошенной грани корпуса BMW: ступенчатая воронка, оправа и маленькая выпуклая линза"""
    K = L.Skin(c.smooth(1050, k=3)); n = np.array([.832, 0, -.555]); p = K.ray((4.3, .0532, 1.0380), (-1., 0, 0))[0]; f = L.F(p, (0, 1., 0), np.cross(n, (0, 1., 0)))
    R = lambda q: L.put(L.revolve(np.array(q)*1e-3, 64), f); O.add('Camera_R', 'lamp_black', R([(9.5, -1.2), (9.4, .5), (9.0, .9), (8.2, .9), (7.9, .55), (6.4, -.25), (6.1, -.25), (5.9, .05), (4.9, -.45), (4.7, -.45)]))
    O.add('Camera_R', 'lamp_grey', R([(4.75, -.8), (4.65, .15), (4.4, .4), (3.6, .4), (3.25, .05), (2.95, -.6)])); O.add('Camera_R', 'gloss', R([(3.0, -.7), (2.7, .15), (2.1, .85), (1.2, 1.35), (.001, 1.5)]))
def high(c, O):
    """верхний стоп-сигнал: прозрачная линза BMW, за ней чёрная рамка и красная полоса с мягкими краями"""
    import shapely
    D = c.smooth(1323, k=4); O.add('Lamp_Rear_High_Lens', 'lens', dict(D, uv=geo.boxuv(D))); K = L.Skin(c.raw(1323)); y, z = np.meshgrid(np.linspace(-168, 168, 25), np.linspace(1558.5, 1576.5, 7)); q = [(a, b, K.ray((4.4, a*1e-3, b*1e-3), (-1., 0, 0))[0]) for a, b in zip(y.ravel(), z.ravel())]; F = L.tps(np.array([(a, b, p[0]*1e3) for a, b, p in q if p is not None and p[0] > 3.56]), 2.); n = np.array([.8, 0, -.6])
    lay = lambda D: L.warp(dict(D, uv=D['uv']*1e-3), lambda P: np.stack([F(P[..., 0], P[..., 1])+n[0]*P[..., 2], P[..., 0], P[..., 1]+n[2]*P[..., 2]], -1)*1e-3, 1e-2)
    b = max(L.borders(c.raw(1323)), key=lambda x: len(x[0]))[0]*1e3; rim = Polygon([(-181, 1580.5), (-146, 1557.2), (-139, 1555.8), (139, 1555.8), (146, 1557.2), (181, 1580.5)]); O.add('Lamp_Rear_High', 'gloss', lay(L.facing(dict(L.gridfill(L.dense(np.array(rim.exterior.coords)[:-1], 6.), step=5., z=-3.4)), (0, 0, 1.))))
    r = L.rnd([(-139, 1562.6), (139, 1562.6), (161, 1574.8), (-161, 1574.8)], [5., 5., 2., 2.], 5); D = L.plate(L.dense(r, 5.), -1.6, -3.2, .5, step=4., seg=2); q = D['P'][..., :2].reshape(-1, 2); v = np.minimum(shapely.distance(shapely.points(q), Polygon(r).exterior)/3.4, 1); w = lay(D); w['uv'] = np.stack([np.full(len(v), .5), np.clip(v, .01, .99)], -1).reshape(D['P'].shape[:2]+(2,)); O.add('Lamp_Rear_High_Light', 'brake', w)
def lamps(c, O):
    """подсветка номера: чёрный корпус в прорези козырька, чуть выступает вниз, посередине утопленный плафон с двумя светодиодами"""
    for s, n in ((-1, 'L'), (1, 'R')):
        f = L.F((3.8528, s*.1425, 1.0549), (0, 1., 0), (1., 0, 0)); mm = lambda D: L.put(dict(D, P=D['P']*1e-3, uv=D['uv']*1e-3), f); r = lambda w, h, q: L.rect(w, h, q, (0, 0), 4)          # ось w вниз
        O.add('Plate_Light_'+n, 'plastic_smooth', mm(L.plate(r(76.4, 37., 2.4), 1.5, -.3, 1.1, holes=[r(46., 17., 2.6)], hbev=.35, hz0=-1.3, step=6., seg=3))); O.add('Plate_Light_'+n, 'lamp_black', mm(L.facing(dict(L.flat(r(48., 19., 2.6)), P=L.flat(r(48., 19., 2.6))['P']+[0, 0, -1.2]), (0, 0, 1.))))
        O.add('Plate_Light_'+n, 'lens', mm(L.plate(r(45.6, 16.6, 2.4), .7, .1, .25, step=4., seg=2))); [O.add('Plate_Light_'+n, 'drl_led', mm(dict(D, P=D['P']+[d, 0, -1.15]))) for d in (-3.4, 3.4) for D in [L.slab(r(3., 3., .6), .5, 0, .2, 2)]]
# --- зазоры ---
CEN = np.array([(960, 687.6), (930, 687.9), (900, 687.6), (870, 687.2), (850, 686.9), (830, 686.2), (815, 685.5), (800, 684.8), (780, 683.9), (765, 682.5), (750, 680.3), (735, 676.9), (720, 672.3), (700, 665.5), (685, 660.0), (670, 654.0), (655, 647.8), (640, 641.3), (620, 632.6), (600, 623.9)])          # середина зазора с крылом на фото: z, |y|
GAP = 4.; OFF = -.9; T3 = np.array([-.29, 0, .957])                                        # ширина щели между видимыми кромками; скругление крыла на фото тёмное, поэтому её середина на .9 ближе к середине машины; касательная панели наружу (x, z, |y|)
def edge(K, z, inner):
    """кромка панели при виде сзади: |y|, где видимая поверхность уходит вглубь (inner: идём к середине машины), и глубина x рядом"""
    hit = lambda y, b: (lambda q: np.nan if q is None else q[0]*1e3)(K.ray((4.3, -y*1e-3, b*1e-3), (-1., 0, 0))[0]); E, X = [], []
    for b in z:
        m = np.interp(b, CEN[::-1, 0], CEN[::-1, 1]); y = np.arange(m+16, m-14, -.25) if inner else np.arange(m-16, m+14, .25); h = np.array([hit(a, b) for a in y]); d = np.diff(h); i = np.where(~(d > (-.45 if inner else -.6)))[0]
        i = i[0] if len(i) else len(y)-1; E.append(y[i]); X.append(h[max(i-6, 0)])
    return np.array(E), np.array(X)
def sm(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
UP = 1.2
def side(c, O):
    """кромки крыла и нижней части двери сдвигаются по касательной к линии зазора с фото; за зазором чёрное дно"""
    import asm; from scipy.interpolate import UnivariateSpline as US; from front import ruled
    o = np.argsort(CEN[:, 0]); C = US(CEN[o, 0], CEN[o, 1], s=len(CEN)*.25**2); zq, zg = np.arange(638., 984, 6.), np.arange(604., 984, 6.); Q = L.Skin(asm.smooth(c, (413,), 4, True)); G = L.Skin(asm.smooth(c, (1267,), 4, True)); G2 = L.Skin(c.smooth(564, k=3))
    eq, xq = edge(Q, zq, True); a = zg < 832; eg, xg = [np.r_[u, v] for u, v in zip(edge(G, zg[a], False), edge(G2, zg[~a], False))]; ok = np.isfinite(eq); fq = US(zq[ok], eq[ok], s=ok.sum()*.12**2); okg = np.isfinite(eg) & (np.abs(zg-836) > 7); fg = US(zg[okg], eg[okg], s=okg.sum()*.12**2)
    up = lambda z: sm((805-z)/30); sq = lambda z: (C(np.clip(z, 640, 960))+OFF+GAP/2-fq(np.clip(z, 638, 980)))*up(z); sg = lambda z: (C(np.clip(z, 620, 960))+OFF-GAP/2-fg(np.clip(z, 606, 980)))*up(z)*sm((z-606)/26)
    side.log = dict(z=zq, q=eq, sq=sq(zq), zg=zg, g=eg, sg=sg(zg))
    def move(D, f, e, s):
        """s=+1: крыло (от кромки наружу), -1: дверь (к середине)"""
        D = dict(D); P = np.array(D['P']); y = np.abs(P[..., 1])*1e3; z = P[..., 2]*1e3; d = s*(y-e(np.clip(z, 606 if s < 0 else 638, 980)))/.957; w = sm((46-d)/40)*(P[..., 0] > 3.6); k = f(z)*w/.957*1e-3; P[..., 0] += k*T3[0]; P[..., 1] += k*T3[2]*np.sign(P[..., 1]); D['P'] = P; D['uv'] = P[..., 1:].copy() if 'uv' not in D else D['uv']; return D
    for n in (413, 414): O.add('Body', 'paint', move(asm.smooth(c, (n,), 4, True), sq, fq, 1))
    D = move(asm.smooth(c, (1267,), 4, True), sg, fg, -1); D['P'][..., 2] += UP*1e-3*sm((D['P'][..., 2]*1e3-806)/22); O.add('Tailgate_Low', 'paint', D)          # верхняя кромка чуть выше: стык на фото 2.6 мм, в файле 3.8
    # дно зазора: под кромкой двери, за щелью, под крылом
    z = np.arange(597., 992., 4.); yg = fg(np.clip(z, 606, 980))+sg(z)+np.minimum(z-606, 0)*.43; yq = np.where(z > 640, fq(np.clip(z, 638, 980))+sq(z), yg+GAP+.4); xs = US(zg[okg & np.isfinite(xg)], xg[okg & np.isfinite(xg)], s=okg.sum()*.3**2); x0 = xs(np.clip(z, 606, 980)); w = 3.2
    X = np.stack([np.c_[yg-9, z, x0+9*.3-w-2.5], np.c_[yg-.5, z, x0-w], np.c_[yq+.5, z, x0-GAP*.3-w], np.c_[yq+9, z, x0-(GAP+9)*.3-w-2.5]]); two(O, 'Gap_Gate', 'gap', L.facing(ruled(X, np.gradient(X, axis=0)), (0, 0, 1.)))
def cross(c, O):
    """чёрное дно в стыке верхней и нижней частей двери и под её нижней кромкой"""
    from front import ruled; y = np.arange(-690., 691., 10.); ip = lambda t: np.interp(np.abs(y), *np.array(t).T)
    zf = ip([(0, 833.2), (300, 833.7), (500, 834.4), (620, 835.1), (670, 835.5), (690, 835.7)])+UP; K = L.Skin(*[dict(P=np.concatenate([q[0] for q in O.d['Tailgate_Low'][m]]), N=np.concatenate([q[1] for q in O.d['Tailgate_Low'][m]])) for m in O.d['Tailgate_Low']]); hit = lambda a, z: (lambda p: np.nan if p is None else p[0]*1e3)(K.ray((4.3, a*1e-3, z*1e-3), (-1., 0, 0))[0]); W = np.array([[hit(a, z+d) for d in (1., 2., 3., 4.2)] for a, z in zip(y, zf)]); ok = np.isfinite(W).all(1); xw = np.interp(y, y[ok], W[ok].max(1))+.35; cross.wall = np.c_[y, xw]
    row = lambda dz: np.c_[y, zf+dz, xw]; X = np.stack([row(.12), row(2.5), row(5.2)]); O.add('Gap_Gate_Split', 'gap', out(L.facing(ruled(X, np.gradient(X, axis=0)), (0, 0, 1.))))          # лента перед стенкой нижней части двери
    y = np.arange(-640., 641., 10.); xl = ip([(0, 3877.), (154, 3874.), (300, 3864.), (400, 3853.), (500, 3838.), (542, 3829.), (600, 3816.), (640, 3805.)]); X = np.stack([np.c_[y, 0*y+611., xl-9.], np.c_[y, 0*y+600., xl-6.5], np.c_[y, 0*y+594., xl-6.5], np.c_[y, 0*y+584., xl-9.]]); O.add('Gap_Gate_Low', 'gap', out(L.facing(ruled(X, np.gradient(X, axis=0)), (0, 0, 1.))))
# щели выше фонарей: опорные линии по левому борту (мм), от фонаря до угла стекла, вдоль стойки до спойлера и между спойлером и крышей
UPA = [(3793, -677, 1166), (3791, -676.5, 1174), (3768, -672, 1207), (3740, -667.5, 1229), (3713, -663.3, 1247)]
UPB = [(3703, -668, 1252), (3697, -674, 1254.5), (3671, -687.5, 1263.5), (3627.5, -696, 1282), (3577.5, -694.5, 1315), (3497, -683, 1382), (3416, -666, 1449), (3355, -650, 1500), (3301, -635, 1545), (3277, -625, 1570), (3257, -606, 1600), (3246, -577, 1629), (3245, -567, 1634)]
UPC = [(3244, -505, 1639.3), (3243, -480, 1641), (3241, -425, 1645), (3240.5, -352, 1651), (3240, -247, 1657.3), (3239.5, -127, 1661.6), (3239, 0, 1663), (3239, 20, 1663)]
def slit(P, S, g, step=8., w=13., ds=.25):
    """щель между панелями вдоль опорной линии g: в каждой точке строится нормаль наружу, поперёк лучами ищутся видимые кромки. Отдаёт точки, касательные, нормали, поперечные и таблицу (кромка слева, справа, высоты поверхности у них), мм"""
    g = L.resample(L.spline(np.asarray(g, float)*1e-3, 400), step*1e-3); u = lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True); T = u(np.gradient(g, axis=0)); C = np.array([2.2, 0, .9]); m = P.mean(1); N = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); x = np.arange(-w, w+.01, ds); R, F = [], []
    for p, t in zip(g, T):
        o = u(p-C); v = N[((m-p)**2).sum(1) < .028**2]; v = v*np.sign(v@o)[:, None]; k = (v@o)/np.linalg.norm(v, axis=1).clip(1e-15) > .55; n = v[k].sum(0); n = u(n-t*(n@t)); s = np.cross(n, t); h = np.array([(lambda r: -99. if r is None else ((np.asarray(r)-p)@n)*1e3)(S.ray(p+(n*25+s*a)*1e-3, -n)[0]) for a in x])
        fit = []
        for side in (x < -7, x > 7):   # уровень панели с каждой стороны, продолженный прямой до щели
            q = side & (h > -20); q &= np.abs(h-np.median(h[q])) < 6 if q.any() else q; fit.append(np.polyfit(x[q], h[q], 1) if q.sum() > 5 else np.array([0, 0.]))
        a, b = (np.polyval(f, x) for f in fit); bad = h < np.where(x < 0, a, b)-1.3; bad &= np.abs(x) < 8; i = np.where(bad)[0]
        if not len(i): R.append([np.nan]*4); F.append(n); continue
        j = i[np.argmin(np.abs(x[i]))]; l = r = j
        while bad[l-1]: l -= 1
        while bad[r+1]: r += 1
        R.append([x[l-1], x[r+1], np.polyval(fit[0], x[l-1]), np.polyval(fit[1], x[r+1])]); F.append(n)
    R = np.array(R); ok = np.isfinite(R[:, 0]); k = np.arange(len(R)); from scipy.ndimage import gaussian_filter1d, median_filter
    R = np.stack([gaussian_filter1d(median_filter(np.interp(k, k[ok], R[ok, j]), 5), 1.2) for j in range(4)], 1); F = np.array(F); return g*1e3, T, F, np.cross(F, T), R
def upper(c, O):
    """чёрное корытце в щелях выше фонарей: иначе между дверью, стойкой и крышей видно улицу и загнутые кромки цвета кузова"""
    import asm; from front import ruled
    for g, ids, name in ((UPA, (408, 565, 891), 'Gap_Gate_Up'), (UPB, (408, 409, 563, 565, 891), 'Gap_Gate_Up'), (UPC, (409, 418, 563), 'Gap_Gate_Roof')):
        D = [asm.smooth(c, (i,), 4, True) for i in ids]; P = np.concatenate([np.asarray(d['P'], float) for d in D]); S = L.Skin(*[dict(P=np.asarray(d['P']), N=np.asarray(d['N'])) for d in D]); p, T, n, s, R = slit(P, S, g); upper.log = getattr(upper, 'log', {}); upper.log[name+str(len(p))] = R
        row = lambda e, h: p+s*e[:, None]+n*h[:, None]; X = np.stack([row(R[:, 0]-1.4, R[:, 2]-2.7), row(R[:, 0]+.15, R[:, 2]-1.5), row(R[:, 0]+.8, R[:, 2]-2.5), row(R[:, 1]-.8, R[:, 3]-2.5), row(R[:, 1]-.15, R[:, 3]-1.5), row(R[:, 1]+1.4, R[:, 3]-2.7)]); D = L.facing(ruled(X*1e-3, np.gradient(X, axis=0)), n.mean(0)); D = {k: v for k, v in D.items() if v is not None}; O.add(name+'_L', 'gap', D); O.add(name+'_R', 'gap', L.mirror(D if 'uv' in D else dict(D, uv=np.zeros(D['P'].shape[:2]+(2,)))))
def knot(c, O, A=(3707., -672., 1252.), B=(3734., -616., 1232.)):
    """чёрная подложка в углу, где сходятся стойка, крыло окна, стекло и дверь: в файле там сквозная дыра"""
    import asm; ids = (408, 565, 891, 1082, 892); K = L.Skin(*[(lambda d: dict(P=np.asarray(d['P']), N=np.asarray(d['N'])))(asm.smooth(c, (i,), 4, True)) for i in ids]); A, B = np.array(A), np.array(B); u = geo.unit(B-A); n = geo.unit(np.array([.66, -.36, .66])); n = geo.unit(n-u*(n@u)); v = np.cross(n, u); a, b = np.arange(-12., 52.1, 1.6), np.arange(-13., 13.1, 1.3); H = np.array([[(lambda q: np.nan if q is None else (np.asarray(q)*1e3-A)@n)(K.ray((A+u*i+v*j+n*30)*1e-3, -n)[0]) for j in b] for i in a]); ga, gb = np.meshgrid(a, b, indexing='ij'); X = np.stack([np.ones_like(ga), ga, gb, ga*gb, ga**2, gb**2], -1).reshape(-1, 6); h = H.ravel(); w = np.isfinite(h) & (np.abs(h) < 25); r = np.nan_to_num(h)
    for _ in range(25): k = np.linalg.lstsq(X*w[:, None], r*w, rcond=None)[0]; e = r-X@k; w = np.where(np.isfinite(h), np.where(e > 0, 1., 1/(1+(e/.8)**2)), 0)      # огибающая: провалы в щелях отбрасываются
    from scipy.ndimage import gaussian_filter, minimum_filter
    F = (X@k).reshape(ga.shape); G = np.where(np.isfinite(H) & (H > F-4), H, F); Z = gaussian_filter(minimum_filter(np.minimum(G, F+.5), 7), 1.6)-2.6; Q = L.Skin(*[(lambda d: dict(P=np.asarray(d['P']), N=np.asarray(d['N'])))(asm.smooth(c, (i,), 4, True)) for i in (1082, 891)]); g = np.array([[(lambda q: 99. if q is None else (np.asarray(q)*1e3-A)@n)(Q.ray((A+u*i+v*j+n*30)*1e-3, -n)[0]) for j in b] for i in a]); Z = np.minimum(Z, minimum_filter(np.minimum(G, g), 3)-2.2)      # ниже всех соседних панелей
    P = (A+ga[..., None]*u+gb[..., None]*v+Z[..., None]*n)*1e-3; D = L.facing(L.surf(P), n); [O.add(f'Gap_Gate_Corner_{s}', 'gap', q) for s, q in (('L', D), ('R', L.mirror(D)))]
def main(c, O, ic): letters(c, O); recess(c, O); roundel(c, O); camera(c, O); lamps(c, O); high(c, O); side(c, O); cross(c, O); upper(c, O); knot(c, O)
