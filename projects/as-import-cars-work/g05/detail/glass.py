"""Стёкла: чёрная керамическая кайма с точечной печатью, окно камеры, надпись, штампы, нити обогрева. Стекло BMW остаётся, печать лежит под ним отдельными деталями.
Размеры в мм сняты с фото China (6), (27), (28), (31), (32), Mineral White (3), (7), (8) и салонных 1, 8, 9, развёрнутых на стекло (orw.py)"""
import numpy as np, geo, lib as L, emblem, shapely
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from scipy.interpolate import RectBivariateSpline
DEPS = ('emblem',); TAKES = (1188, 1189)
U = lambda v: np.array(v, float)/np.linalg.norm(v)
def frame(o, u, v): u, v = U(u), np.array(v, float); v = U(v-u*(u@v)); return np.array(o, float), np.stack([u, v, np.cross(u, v)])
FRONT = frame((774, 0, 1360), (0, -1, 0), (.857, 0, .515)); TAIL = frame((3660, 0, 1410), (0, 1, 0), (-.748, 0, .664))     # u вправо, v вверх, w наружу (взгляд снаружи)
def flank(c, n):
    """оси бокового стекла: u назад вдоль машины, v вверх, w наружу (как в orw.py)"""
    P = np.asarray(c.raw(n)['P']).reshape(-1, 3); q = P-P.mean(0); w = np.linalg.svd(q[::max(1, len(q)//4000)], full_matrices=False)[2][2]; w = -w*np.sign(w[1]); u = U(np.array([1., 0, 0])-w*w[0]); return (P.min(0)+P.max(0))*500, np.stack([u, np.cross(w, u), w])
class Pane:
    """поверхность стекла как высота w(u, v) над плоскостью"""
    def __init__(s, c, n, f, bx, step=20.):
        s.o, s.R = f; s.n = n; K = L.Skin(c.smooth(n, k=4)); u0, u1, v0, v1 = bx; us, vs = np.arange(u0, u1+step, step), np.arange(v0, v1+step, step); P = []
        for a in us:
            for b in vs:
                q = K.ray((s.o+s.R[0]*a+s.R[1]*b+s.R[2]*150)*1e-3, -s.R[2])[0]
                if q is not None: P.append((a, b, (np.array(q)*1e3-s.o)@s.R[2]))
        F = L.tps(np.array(P), .5); a, b = np.meshgrid(us, vs, indexing='ij'); s.g = RectBivariateSpline(us, vs, F(a.ravel(), b.ravel()).reshape(a.shape)); s.edge = Polygon(s.rim(c, n)).buffer(0)
    def on(s, D, d=0.):
        """плоская деталь (u, v, w) в мм -> на стекло со сдвигом d по нормали"""
        def w(P):
            u, v = P[:, 0], P[:, 1]; gu, gv = s.g.ev(u, v, dx=1), s.g.ev(u, v, dy=1); n = np.stack([-gu, -gv, np.ones_like(gu)], -1); n /= np.linalg.norm(n, axis=1, keepdims=True); Q = np.stack([u, v, s.g.ev(u, v)], -1)+n*(P[:, 2:]+d); return (s.o+Q@s.R)*1e-3
        return L.warp(dict(D, uv=D['uv']*1e-3), w, 1e-2)
    def rim(s, c, n, k=0): b = sorted(L.borders(c.raw(n)), key=lambda b: -np.linalg.norm(np.diff(b[0], axis=0), axis=1).sum()); return ((np.asarray(b[k][0])*1e3-s.o)@s.R.T)[:, :2]
    def lay(s, O, name, mat, D, d=-1.2, mir=False):
        for q in (D if isinstance(D, list) else [D]): q = s.on(q, d); O.add(name, mat, L.mirror(q) if mir else q)
def wall(G, O, name, mat='frit', d=(-.03, -1.2, -7.)):
    """чёрный торец стекла: стенка от кромки внутрь, чтобы сбоку под печать не было видно"""
    e = L.dense(L.ccw(np.array(G.edge.buffer(-.15).simplify(.02).exterior.coords)[:-1]), 6.); m = e.mean(0); R = np.stack([np.c_[e, np.full(len(e), z)] for z in d]); O.add(name, mat, G.on(L.facing(L.loft(R), lambda P: P-np.r_[m, 0])))
def sheet(g, step=18., z=0.):
    """область shapely -> плоские детали лицом к +w"""
    return [L.facing(L.gridfill(L.ccw(np.array(p.exterior.coords)[:-1]), [L.ccw(np.array(h.coords)[:-1]) for h in p.interiors], step, z), (0, 0, 1.)) for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > .4]
def soften(g, step=2.5, s=1.7):
    """снять грани с контура BMW: точки через step мм, сглаживание по длине"""
    from scipy.ndimage import gaussian_filter1d; q = L.resample(np.array(g.exterior.coords)[:-1], step, True); return Polygon(gaussian_filter1d(q, s, axis=0, mode='wrap'))
def curve(p, step=3., closed=False): return L.resample(L.spline(np.array(p, float), 40*len(p), closed), step, closed)
TOP = .15    # нити, светлая кромка и штампы: чуть выше стекла, сами блестят как стекло (под тонировкой были бы не видны, на фото видны)
half = lambda p: np.vstack([np.array(p, float), (np.array(p, float)*[-1, 1])[::-1]])          # правая половина -> симметричный контур
def dots(zone, solid, clear, p=1.94, r0=.68, rmin=.26, grow=6.):
    """точечная печать: квадратная сетка под 45 градусов, к краю точки мельчают; крайние сливаются с каймой и дают её зубчатый край"""
    Z = zone.difference(solid.buffer(-.8)); shapely.prepare(Z); x0, y0, x1, y1 = Z.bounds; q = p/np.sqrt(2); i, j = np.meshgrid(np.arange(int(x0/q)-1, int(x1/q)+2), np.arange(int(y0/q)-1, int(y1/q)+2), indexing='ij'); g = (i+j) % 2 == 0; P = np.stack([i[g]*q, j[g]*q], -1); P = P[shapely.contains_xy(Z, P[:, 0], P[:, 1])]; d = shapely.distance(shapely.points(P), clear); P, d = P[d > .25], d[d > .25]; r = np.minimum(rmin+(r0-rmin)*d/grow, r0)
    t = np.arange(8)*np.pi/4+.39; C = P[:, None]+r[:, None, None]*np.stack([np.cos(t), np.sin(t)], -1)[None]; T = np.array([(0, k, k+1) for k in range(1, 7)]); X = C[:, T].reshape(-1, 3, 2); return dict(P=np.concatenate([X, np.zeros(X.shape[:2]+(1,))], -1), N=np.tile((0., 0, 1), (len(X), 3, 1)), uv=X.copy())
def stamp(O, G, name, x, y, rows, k=1., mir=False, d=TOP):
    """штамп стекла: кружок с эмблемой и строки, без названий производителей"""
    disc = lambda r: Polygon(L.circle(r, 40)); R = sheet(disc(4.4).difference(disc(3.9)), 9.)+sheet(disc(2.7).difference(disc(2.35)), 9.)+sheet(disc(2.35).intersection(unary_union([box(0, 0, 3, 3), box(-3, -3, 0, 0)])), 9.)
    for i, t in enumerate(rows): T, w = emblem.glyphs(t, 'bold'); h = 2.5; g = lambda q: np.asarray(q)*h+[-w*h/2, -9.-i*4.1]; R += [q for o, hs in T for q in sheet(Polygon(g(o), [g(z) for z in hs]).buffer(0), 9.)]
    for D in R: D = L.facing(dict(D, P=D['P']*[-k if mir else k, k, 1]+[x, y, 0]), (0, 0, 1.)); G.lay(O, name, 'glass_mark', D, d, mir)
# ---- лобовое: прозрачная зона (правая половина снизу вверх, затем вокруг камеры к середине)
CLEAR = [(0, -352), (72, -350.5), (145, -346.5), (212, -341), (280, -334), (345, -325), (410, -314), (481, -301), (540, -287.5), (585, -275), (620, -263.5), (657, -250), (682, -239), (701, -229), (716, -217.5), (727, -203.5), (734.5, -187), (738.7, -169), (739.5, -150), (737, -125), (731, -97), (721.5, -45), (712, 5), (702.5, 53), (693, 101), (684, 150), (675, 199), (666, 243), (657, 283), (648, 311), (637, 334), (623, 353), (606, 367.5), (588, 377.5), (568, 384), (545, 387.7), (512, 388.3), (480, 386.7), (400, 379.5), (300, 370), (250, 364.7), (222, 361), (209, 356.5), (198, 348), (190, 336), (184, 320), (179.7, 303), (174, 290), (165, 282.5), (150, 278), (128, 274), (113, 268), (99, 261.6), (80, 258.5), (56, 256), (47.5, 251), (43, 238), (39, 213), (34, 188), (29, 174), (20, 169.7), (0, 169)]
# сплошная кайма у камеры; между ней и прозрачной зоной точки («уши»)
SOLID = [(0, 173.5), (19, 174), (25.5, 177.5), (30, 190), (35, 214), (38.8, 239), (43, 253), (53, 259.8), (80, 262.8), (98, 265.7), (109, 271.7), (116, 282), (120, 303), (123.5, 330), (131, 346), (146, 358), (168, 365), (195, 368.5), (222, 371), (250, 373), (300, 376.2), (350, 380), (400, 383.9)]
WINDOW = [(91.5, 291.5), (91.5, 309.5), (44, 332), (-44, 332), (-91.5, 309.5), (-91.5, 291.5)]
def front(c, O):
    G = Pane(c, 1268, FRONT, (-840, 840, -520, 520)); add = lambda n, m, D, d=-1.2: G.lay(O, n, m, D, d); clear = Polygon(half(curve(CLEAR))).buffer(0); edge = G.edge.buffer(-.15); wall(G, O, 'Glass_Front_Frit'); w = L.dense(L.rnd(WINDOW, 5., 6), 6.); win = Polygon(w); s = curve(SOLID, 2.)
    cam = Polygon(half(np.vstack([s, [(400, 600)]]))).buffer(0); solid = unary_union([edge.difference(clear.buffer(4.4)).difference(box(-400, 160, 400, 600)), cam.intersection(edge)]).buffer(.05).difference(win); add('Glass_Front_Frit', 'frit', sheet(solid.segmentize(6.))); add('Glass_Front_Frit', 'frit', dots(edge.difference(clear).difference(win.buffer(4.)), solid, clear), -1.16)
    # окно тройной камеры: чёрная воронка со ступеньками, сзади три объектива
    m = np.array([0, 306.]); rows = [np.c_[(w-m)*k+m, np.full(len(w), z)] for k, z in ((1.01, -.2), (.985, -8.), (.965, -8.2), (.955, -17.))]; to = lambda P: np.c_[-P[:, 0], 306-P[:, 1], 0*P[:, 0]+4]; add('Glass_Front_Camera', 'lamp_black', L.facing(L.loft(np.array(rows)), to), 0.); add('Glass_Front_Camera', 'lamp_black', sheet(Polygon(rows[-1][:, :2]), 14., -17.), 0.)
    for x in (-31., 0., 31.):
        for prof, mat in (([(7., -17.), (7., -11.5), (6.4, -10.9), (5.4, -10.9), (4.4, -13.2)], 'lamp_grey'), ([(4.4, -13.2), (3.4, -11.9), (1.8, -11.3), (.001, -11.1)], 'gloss')): D = L.revolve(np.array(prof), 32, 35); add('Glass_Front_Camera', mat, dict(D, P=D['P']+[x, 319.5, 0]), 0.)
    for k in range(3): add('Glass_Front_Camera', 'lamp_grey', L.plate(L.dense(L.rect(170-k*4, 1.1, .3, (0, 296+k*4.4), 2), 12.), -10-k*1.6, -14-k*1.6, .2, step=20., seg=1), 0.)
    T, a = emblem.glyphs('ConnectedDrive', 'regular'); g = lambda q: np.asarray(q)*5.2+[-a*2.6, 267.2]; add('Glass_Front_Text', 'plate_ink', [q for o, hs in T for q in sheet(Polygon(g(o), [g(x) for x in hs]).buffer(0), 9.)], -1.05)
    r = curve([(-36, 265.2), (-33.5, 263), (-29, 261.9), (-15, 261.2), (0, 261), (15, 261.2), (29, 261.9), (33.5, 263), (36, 265.2)], 1.); add('Glass_Front_Text', 'plate_ink', sheet(LineString(r).buffer(.5, quad_segs=3), 9.), -1.05); stamp(O, G, 'Glass_Front_Stamp', 614., -231., ('LAMINATED', 'E1  43R', 'AS1  M7'))
# ---- заднее: 15 нитей обогрева, v = a+b(u/500)^2+e(u/500)^4 по фото China (32), и 4 поперечные
HEAT = [(a, -7.5+3.43*i, 2.3) for i, a in enumerate((180., 152.4, 124.8, 97.6, 70., 42.2, 14.8, -12.4, -39.3, -66.4, -93.7, -121., -148., -175.8, -204.5))]; VERT = ((181., 179.), (372.5, 379.))
def tail(c, O):
    G = Pane(c, 1082, TAIL, (-700, 700, -290, 270)); add = lambda n, m, D, d=-1.2: G.lay(O, n, m, D, d); inn = min((Polygon(G.rim(c, 1189, k)).buffer(0) for k in (0, 1)), key=lambda g: g.area); inn = soften(inn.buffer(-14).buffer(28).buffer(-14)); out = inn.buffer(3.2)
    add('Glass_Tail_Frit', 'frit', sheet(G.edge.buffer(-.15).difference(out).segmentize(8.))); wall(G, O, 'Glass_Tail_Frit'); add('Glass_Tail_Frit', 'frit_rim', sheet(out.difference(inn).segmentize(6.), 30.), TOP); Z = inn.buffer(.15); wire = lambda p, w: sheet(LineString(p).buffer(w/2, cap_style=2).intersection(Z), 14.); x = np.linspace(-600, 600, 121); at = lambda k, x: k[0]+k[1]*(x/500)**2+k[2]*(x/500)**4
    for k in HEAT: add('Glass_Tail_Heat', 'heat', wire(np.c_[x, at(k, x)], .75), TOP)
    for t, b in VERT:
        for s in (-1, 1): v = np.linspace(at(HEAT[0], t), -260, 60); add('Glass_Tail_Heat', 'heat', wire(np.c_[s*np.interp(v, (-195, 185), (b, t)), v], 1.1), TOP+.03)
    stamp(O, G, 'Glass_Tail_Stamp', -480., -129., ('TEMPERED', 'E1  43R', 'AS2  M9'), 1.3)
# ---- боковые: глухая часть задней двери и форточка; светлая линия = край печати
DOOR = [(230, 221.8), (262, 219.5), (290, 212), (315, 196), (333, 172), (350, 136), (375, 76), (400, 14), (420, -42), (434, -90), (441, -140), (445, -195)]
QUART = [(-163, 146), (-157, 159), (-140, 164.5), (-88, 157), (-30, 148), (2, 138.5), (47, 116), (86, 83), (140, 26), (195, -31), (203.5, -52), (195, -80), (177, -115), (156, -136), (116, -146), (32, -161), (-28, -168.5), (-43, -165), (-49, -148), (-58, -104), (-88, -20), (-124, 68)]
def ring(p, s):
    """замкнутый контур без граней: точки через 1 мм, сглаживание вдоль линии на s мм"""
    from scipy.ndimage import gaussian_filter1d as gf; p = np.asarray(p, float); q = np.vstack([p, p[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(d[-1]); u = np.linspace(0, d[-1], n, endpoint=False); return gf(np.stack([np.interp(u, d, q[:, k]) for k in (0, 1)], -1), s*n/d[-1], axis=0, mode='wrap')[::3]
def sides(c, O):
    for n, box_ in ((1194, (-540, 540, -320, 300)), (1269, (-330, 330, -230, 230))):
        G = Pane(c, n, flank(c, n), box_); e = G.edge.buffer(-.8)
        for s, mir in (('L', False), ('R', True)):
            if n == 1194: p = curve(DOOR); inn = Polygon(np.vstack([p, [(230, -400)]])); black = Polygon(np.vstack([p, [(560, -200), (560, 340), (230, 340)]])).buffer(0); line = LineString(p).buffer(1.1); nm = f'DoorB_{s}_Glass'; at, k = [(400., -150.), (-340., -214.)], 1.25
            else: inn = Polygon(ring(QUART, 7.)); black = box(-500, -400, 500, 400).difference(inn); line = inn.exterior.buffer(1.1); nm = f'Glass_Quarter_{s}'; at, k = [(-8., -132.)], 1.1
            G.lay(O, nm+'_Frit', 'frit', sheet(black.intersection(e).difference(line).segmentize(8.)), -1.2, mir); G.lay(O, nm+'_Frit', 'frit_rim', sheet(line.intersection(e).segmentize(6.), 30.), TOP, mir)
            for a in at: stamp(O, G, nm+'_Stamp', *a, ('TEMPERED', 'E1  43R', 'AS2  M9'), k, mir)
def main(c, O, ic): front(c, O); tail(c, O); sides(c, O)
