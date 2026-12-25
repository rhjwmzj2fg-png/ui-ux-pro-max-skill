# Центральная консоль: панель с клавишами, рычаг с кристаллом, контроллер iDrive, крышка лотка, кожа со строчкой, световоды.
import numpy as np, lib as L, geo, car as K
from dash import sew
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import points, distance
m = .001; C = L.F((1.278, 0, .8329), (0, 1, 0), (-.99, 0, -.14))        # рамка панели: u вправо, v вперёд, w вверх (мм)
TAKES = (835, 857, 858, 859, 862, 863, 864, 865, 868, 870, 873, 874, 875, 876, 877, 878, 439, 446, 447, 853, 854); DEPS = ('dash',)
mm = lambda D: {k: (v*m if k in ('P', 'uv') else v) for k, v in D.items() if k != 'J'}
sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1))
HALF = [(34, 101.4, 60), (83.4, 84.2, 13), (84.6, 54, 200), (80.8, -12.4, 200), (77.9, -42, 150), (71.2, -82, 22), (54, -100, 14)]        # проём панели (контур BMW)
pt = [(0, 102.6, 60)]+HALF+[(0, -102.3, 300)]+[(-a, b, r) for a, b, r in HALF[::-1]]; OPEN = Polygon(L.ccw(L.rnd([p[:2] for p in pt], [min(p[2], 45) for p in pt], 10)))
wb = lambda u, v: -2.95+.0052*v-1.1*(u/76)**2                             # высота вставки вокруг проёма
pl = lambda p, r=0., seg=8: Polygon(L.ccw(L.rnd(np.array(p, float), r, seg))) if np.any(np.array(r) > 0) else Polygon(p)
big = lambda g: max(g.geoms, key=lambda q: q.area) if hasattr(g, 'geoms') else g
ring = lambda r, s: np.array(r.segmentize(s).coords)[:-1]
def pol(g, s=1.5): g = big(g).simplify(.01); return ring(g.exterior, s), [ring(h, s) for h in g.interiors]
A_KEYS = pl([(-92, 9.4), (-53.6, 42.8), (-53.6, 95.4), (-57, 101), (-57, 125), (-110, 125), (-110, 9.4)], [0, 6.5, 2.2, 1, 0, 0, 0])
LEFT = pl([(-46.5, 130), (-46.5, 1.4), (-57.5, -7), (-68, -16), (-77.5, -25), (-110, -25), (-110, 130)], [0, 1.2, 9, 14, 2, 0, 0]); TOPW = pl([(-60, 80.6), (-35, 87.8), (-20, 91), (-7.2, 90.2), (6, 95.6), (16, 97.4), (16, 130), (-60, 130)], [0, 20, 16, 3, 14, 6, 0, 0])
KNOB = (43., 17.); TONGUE = unary_union([Point(KNOB).buffer(29.5, 48), pl([(38.4, -40), (38.2, -31), (36.6, -23.5), (33, -15), (25, -4), (30, 20), (56, 20), (62, -2.6), (52.4, -12), (48.2, -22), (46.8, -31), (46.6, -40)], [0, 6, 14, 12, 8, 4, 4, 6, 12, 14, 6, 0])]).buffer(4).buffer(-4)
MAIN = OPEN.buffer(-3.4).difference(LEFT).difference(TOPW)
P0 = lambda u, v: wb(u, v)+1.1
def trough(u, v): s = np.clip((-36.5-v)/32.8, 0, 1); return -3.8*np.sin(np.pi*s**.72)
def tongue(u, v): d = distance(points(np.stack([np.ravel(u), np.ravel(v)], -1)), TONGUE).reshape(np.shape(u)); return 1.35*(1-sm(d/3.4))
def plates():
    """плитки панели: имя -> (контур, высота)"""
    b = lambda x0, y0, x1, y1: MAIN.intersection(box(x0, y0, x1, y1)); g = .17; idr = pl([(-6.75, -33.8), (7, -31.4), (39, -32.4), (100, -39), (100, 130), (-6.75, 130)], [0, 3, 8, 0, 0, 0])
    r = dict(lever=(b(-46.5+g, -38.2, -7.1, 130), P0), modes=(MAIN.intersection(box(-120, -120, -46.5-g, 130)), P0), idrive=(MAIN.intersection(idr), lambda u, v: P0(u, v)+tongue(u, v)), trl=(b(-46.5+g, -69.2, -7.1, -38.9), lambda u, v: P0(u, v)+trough(u, v)-.25),
        epb=(b(-46.5+g, -120, -9.1, -69.6), lambda u, v: P0(u, v)-.1+.9*sm((-69.6-v)/-3)*0), hdc=(b(-8.6, -120, 8.3, -70.), P0), blank=(MAIN.intersection(pl([(9.9, -120), (9.9, -70.4), (24, -69.2), (31.9, -65.6), (31.9, -120)], [0, .6, 9, 1, 0])), lambda u, v: P0(u, v)+1.7*sm((u-18)/13)*sm((v+84)/14)), height=(b(53, -120, 120, -130).union(MAIN.intersection(pl([(53, -120), (53, -36.6), (120, -42), (120, -120)]))), P0), rock=(b(33, -65.6, 52.4, -35.2), lambda u, v: P0(u, v)-.5-1.1*sm((-40-v)/24)))
    r['trr'] = (b(-6.75, -69.4, 32.3, -20).difference(idr.buffer(.35)).difference(r['blank'][0].buffer(.3)), lambda u, v: P0(u, v)+trough(u, v)*(1-.55*sm((u-20)/12))-.25); return r
def text(ic, O, nm, u, v, g, k=1., rot=0., n=4, lift=.10, obj='Console_Icons'): q = ic(nm, L.F((0, 0, 0), (1, 0, 0), (0, 1, 0)), (u*m, v*m), k, 0, rot, n=n); q = dict(q, P=q['P']*1e3+[0, 0, lift]); q = L.drape(q, g, 1e-2); O.add(obj, 'icons', L.put(dict(q, P=q['P']*m), C))
def panel(car, O, ic):
    A = lambda o, k, *D: O.add(o, k, *[L.put(mm(x), C) for x in D]); T = plates(); I = lambda nm, u, v, g, **q: text(ic, O, nm, u, v, g, **q)
    # серебристая рамка с «крылом» под кнопку пуска
    st = (-64.5, 8.6); fr = OPEN.buffer(.5).difference(A_KEYS.buffer(.3)).difference(MAIN.buffer(.25)).difference(Point(st).buffer(12.05, 48)); e, h = pol(fr, 1.4); up = LineString([(-9.5, 80), (7.5, 104)])
    side = lambda u, v: (u+1)*24-(v-92)*17; gf = lambda u, v: wb(u, v)+1.75+.55*(1-sm((side(u, v)+60)/120))*sm((v-84)/5)*sm((u+46)/6); ob = OPEN.buffer(.5).exterior
    bev = lambda p: np.where(distance(points(p), ob) < .02, 1.35, .45); A('Console_Frame', 'satin_silver', L.drape(L.plate(e, 0, -7, bev, h, .45, 1.5, 5), gf, 1e-2))
    # чёрные плитки
    for k, (p, g) in T.items():
        e, h = pol(p, 1.3)
        if k == 'lever': h = [L.circle(14.3, 72, (-32, 37))]
        if k == 'idrive': h = [L.circle(27.2, 90, KNOB)]
        A('Console_Panel', 'piano', L.drape(L.plate(e, 0, -6, .32, h, .5, 1.6, 4), g, 1e-2, fast=k in ('idrive',)))
    e, h = pol(OPEN.buffer(-.3).intersection(A_KEYS), 1.3); A('Console_Panel', 'piano', L.drape(L.plate(e, 0, -6, .5, h, step=1.6), P0, 1e-2)); A('Console_Panel', 'black', L.drape(L.flat(ring(OPEN.buffer(.2).exterior, 6), 0), lambda u, v: wb(u, v)-4.6, 1e-2))
    # хромированная кромка плиты рычага, выступы между клавишами, красный индикатор тормоза
    A('Console_Panel', 'chrome', L.drape(L.plate(L.rnd(np.array([(-46., -39.4), (-7.4, -39.2), (-7.4, -38.1), (-46., -38.3)]), .3, 3), -.1, -2, .25, step=2.), P0, 1e-2)); bar = lambda u, v, w=15., g=P0: A('Console_Panel', 'piano', L.drape(L.plate(L.rect(w, 1.5, .74, (u, v), 5), .5, -.6, .45, step=.8, seg=4), g, 1e-2))
    for u, v in ((-67.6, 70.6), (-67.2, 57), (-66, 43.2), (-61.6, -27.4), (-61.2, -42.8)): bar(u, v)
    gi = T['idrive'][1]; bar(62.4, 57.6, 12., gi); A('Console_Panel', 'red', L.drape(L.plate(L.rect(7.6, .9, .4, (-25.8, -93.4), 4), .12, -.4, .1, step=2), P0, 1e-2))
    for nm, u, v in (('dsc', -68.6, 77.4), ('cam', -68.8, 64), ('pdc', -67.4, 49.8), ('aoff', -68.6, 36.2), ('sport', -57.2, -19.4), ('comfort', -59.3, -35.4), ('ecopro', -58, -50.6), ('adaptive', -57.7, -64.6), ('autoh', -55.8, -77.2)): I(nm, u, v, P0)
    I('gate', -29.3, -5.8, P0, k=.97, n=6); I('epb', -25.8, -82.6, P0); I('hdc', .6, -83, P0); I('lift', 65, -51.5, P0, k=.95)
    for nm, u, v in (('home', 43.5, 74), ('map', 63.8, 65.6), ('nav', 63.6, 49.6), ('media', 23.6, 68), ('back', 27, -21), ('option', 62.4, -22.4)): I(nm, u, v, gi, n=6)
    # кнопка пуска: хромированный ободок, гранёное стекло, чёрное дно с надписью
    S = L.shift(C, (st[0]*m, st[1]*m, (wb(*st)+1.6)*m)); put = lambda k, *D: O.add('Button_Start', k, *[L.put(mm(x), S) for x in D]); put('chrome', L.revolve([(10.9, -2), (10.95, .35), (11.25, .7), (11.6, .62), (11.85, .2), (11.9, -3)], 96)); put('piano', L.revolve([(1e-4, .35), (7.6, .33), (9.2, .2), (10.95, -.5)], 24, 6.)); q = ic('start', S, (0, 0), .92, .00038, n=2); O.add('Console_Icons', 'icons', q); O.piv['Button_Start'] = tuple(S[0])
    # рифлёная качалка пневмоподвески
    pr = [(-65.7, -3.5), (-65.7, 3.0), (-66.3, 3.8), (-67.3, 4.0)]; n = 96; A('Console_Rocker', 'chrome', L.facing(dict(L.surf(np.stack([np.stack([np.full(4, u), [p[0] for p in pr], [p[1] for p in pr]], -1) for u in (33.3, 52.1)]))), (0, .6, .8)))
    u, v = np.meshgrid(np.linspace(33.3, 52.1, 133), np.linspace(-67.2, -96.4, 205), indexing='ij'); f = lambda x: 1-np.abs(((x) % 1)-.5)*2; p_ = 1.72; d = np.minimum(f((u-33.3)/p_+(v+67)/p_), f((u-33.3)/p_-(v+67)/p_)); ed = np.minimum(np.minimum(u-33.3, 52.1-u), np.minimum(-67.2-v, v+96.4)); w = 3.9-1.9*sm((-70-v)/20)-3.2*sm((-84-v)/13)-.62*(1-np.clip(d*1.5, 0, 1))*np.clip(ed/.6, 0, 1); A('Console_Rocker', 'alu', L.facing(L.surf(np.stack([u, v, w], -1)), (0, 0, 1)))
    for s, u in ((-1, 33.3), (1, 52.1)): v = np.linspace(-65.7, -96.4, 30); w = np.where(v > -67.2, 3.5, 3.9-1.9*sm((-70-v)/20)-3.2*sm((-84-v)/13)); A('Console_Rocker', 'alu', L.facing(L.surf(np.stack([np.stack([0*v+u, v, w], -1), np.stack([0*v+u, v, 0*v-4], -1)], 1)), (s, 0, 0)))
    O.piv['Console_Rocker'] = tuple(L.put(dict(P=np.array([[[42.7, -80, -6]]*3])*m, N=np.zeros((1, 3, 3))+[0, 0, 1]), C)['P'][0, 0])
def idrive(O, ic):
    """контроллер: основание, накатка, фаска и сенсорное стекло со стрелками"""
    z0 = wb(*KNOB)+1.1; S = L.shift(C, (KNOB[0]*m, KNOB[1]*m, z0*m)); A = lambda k, *D: O.add('iDrive', k, *[L.put(mm(x), S) for x in D]); O.piv['iDrive'] = tuple(S[0]); h0, h1 = 5.6, 17.9
    A('piano', L.revolve([(25.2, 2.2), (26.0, 1.9), (27.2, .7), (27.6, -2)], 120)); A('alu_dark', L.revolve([(24.6, 6.4), (24.6, 3.6), (25.3, 2.4), (25.4, 1.2)], 120)); A('alu', L.revolve([(25, 5.3), (29.4, 5.3), (29.9, 5.45), (30.1, h0+.1)], 120))
    k = L.knurl(30.55, h1-h0, 112, .62, 1., k=6, bev=.35); k['P'] = k['P']+[0, 0, h0]; A('alu', k); A('satin_silver', L.revolve([(30.1, h1-.15), (30.35, h1+.1), (30.4, h1+.5), (30.05, h1+1.25), (29.2, h1+1.85), (27.9, h1+2.1), (27.2, h1+2.0), (26.9, h1+1.6), (26.9, h1+.6)], 160))
    top = h1+1.62; A('glass_black', L.revolve([(1e-4, top-.55), (12, top-.42), (22, top-.12), (26.2, top+.05), (26.85, top-.1), (26.9, top-1)], 120)); [O.add('Console_Icons', 'icons', ic('chev', S, (np.sin(np.radians(-a))*21.6*m, np.cos(np.radians(a))*21.6*m), .95, (top-.02)*m, a, n=2)) for a in (0, 90, 180, 270)]
# --- рычаг: линии в плоскости симметрии (v, w), мм. R - тыльная кромка кристалла, E - граница кристалла и металла, F - передняя кромка; HE, HM - полуширины
R_ = [(23.4, 5.4), (22, 13), (21.6, 21), (21.8, 28), (22.5, 36), (24.3, 47.5), (27.4, 58.4), (33.8, 66.8), (45, 73), (59, 76.4), (72, 78.4), (80.2, 78.6)]
E_ = [(29.6, 6.6), (30, 13.4), (30.8, 21), (32.4, 27.6), (34.4, 33.6), (37.8, 45), (41.6, 54.6), (47.4, 61.6), (55.6, 65.6), (64.4, 68.8), (73.6, 72.2), (81.2, 75.6)]
F_ = [(53.4, 5), (54.6, 12), (58.4, 19), (64.6, 25.4), (72.6, 31.2), (80.4, 42), (83.6, 51), (85, 59), (85.2, 64.6), (84.9, 69.6), (84, 73.4), (82.6, 76.4)]
HE = [6.6, 8.6, 11.2, 13.6, 16, 20, 22.4, 23.2, 22.8, 21, 18.6, 15.6]; HM = [8.2, 10, 12.2, 14.8, 17.4, 21.4, 23.2, 23.4, 22.4, 20.4, 18, 15.2]; HF = [5.4, 6.6, 8.2, 10, 11.8, 14.6, 16, 16.4, 15.6, 14.4, 13.4, 12.8]
def lever(O, ic):
    S = L.shift(C, (-32*m, 0, 0)); A = lambda o, k, *D: O.add(o, k, *[L.put(mm(x), S) for x in D]); R, E, F = (np.array(x, float) for x in (R_, E_, F_)); he, hm, hf = (np.array(x)[:, None] for x in (HE, HM, HF)); X = lambda h, p: np.concatenate([np.broadcast_to(h, (len(p), 1)), p], 1); O.piv['Shifter'] = O.piv['Shifter_Crystal'] = O.piv['Shifter_P'] = tuple(S[0]+np.array([0, 37, -20])*m@S[1])
    # кристалл: плоская тыльная грань, две боковые фаски, скругление к металлу; внутри гранёное дно
    t = np.arange(12); out = [X(-he, E), X(-he*.985, E+(R-E)*.34), X(-he*.80, E+(R-E)*.76), X(-he*.46, E+(R-E)*.985), X(0*he, R), X(he*.46, E+(R-E)*.985), X(he*.80, E+(R-E)*.76), X(he*.985, E+(R-E)*.34), X(he, E)]
    G = np.stack(out); D = L.quilt(G, 1.6, [3, 3, 3, 4, 4, 3, 3, 3], closed=False, crease=(2, 3, 5, 6), ang=24); A('Shifter_Crystal', 'crystal', L.facing(D, lambda P: P-np.array([0, 48, 38]))); 
    a = np.stack([X(-he, E), X(-he*.33, E+(R-E)*.10), X(he*.33, E+(R-E)*.10), X(he, E)]); q = []
    for i in range(11):
        for j in range(3):
            c = np.array([a[j, i], a[j+1, i], a[j+1, i+1], a[j, i+1]]); nn = np.cross(c[1]-c[0], c[3]-c[0]); nn /= np.linalg.norm(nn); nn *= np.sign(nn@np.r_[0, R[i]-E[i]]) or 1.; k = 1.1 if (i+j) % 2 else -.9; c = c+nn*np.array([k, -k, -k*.5, k*.5])[:, None] if 3 < i else c; q += [c[[0, 1, 2]], c[[0, 2, 3]]]
    q = np.array(q); N = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None]; inner = L.soup(q, np.repeat(N[:, None], 3, 1), q[..., :2]); A('Shifter_Crystal', 'crystal', L.facing(inner, lambda P: -(P*0+[0, -.6, .6]))); b = dict(inner); b['P'] = b['P']-np.array([0, -.55, .55]); A('Shifter', 'glass_black', L.facing(b, lambda P: P*0+[0, -.6, .6]))
    # золотистые знаки X на дне кристалла
    f = lambda s: np.array([np.interp(s, t, E[:, i]+(R[:, i]-E[:, i])*.11) for i in (0, 1)]); 
    for s, us in ((7.2, (-12.5, -1.5, 9.5)), (8.5, (-7, 4.2, 14.5))):
        c = f(s); d = f(s+.6)-f(s-.6); d /= np.linalg.norm(d); o = np.array([0, c[0], c[1]]); vv = np.array([0, *d]); uu = np.array([1., 0, 0]); ww = np.cross(uu, vv); ww *= np.sign(ww@np.r_[0, R[int(s)]-E[int(s)]])
        for u0 in us:
            for a_, b_ in (((-2.9, -1.5), (2.9, 1.5)), ((-2.9, 1.5), (2.9, -1.5)), ((-1.5, -1.9), (.6, 1.9)), ((-.5, -1.9), (1.6, 1.9))): p = [o+uu*(u0+x)+vv*y+ww*.35 for x, y in (a_, b_)]; A('Shifter', 'gold', L.sweep(np.array(p), L.rect(.22, .1), ww))
    # металл: боковины, передняя кромка
    mid = lambda k: E+(F-E)*k; G = np.stack([X(-he*.97, E+(R-E)*.02), X(-he*1.004, mid(.03)), X(-hm, mid(.32)), X(-(hm*.55+hf*.45)*1.03, mid(.70)), X(-hf, mid(.93)), X(-hf*.45, mid(1.)), X(hf*.45, mid(1.)), X(hf, mid(.93)), X((hm*.55+hf*.45)*1.03, mid(.70)), X(hm, mid(.32)), X(he*1.004, mid(.03)), X(he*.97, E+(R-E)*.02)])
    D = L.quilt(G, 1.6, [1, 4, 5, 4, 3, 4, 3, 4, 5, 4, 1], closed=False, ang=40); D = L.facing(D, lambda P: P-np.array([0, 52, 40])); J = D.pop('J', None); A('Shifter', 'satin_silver', D); sk = L.Skin({k: v for k, v in D.items() if k in 'PN'})
    A('Shifter', 'satin_silver', L.facing(L.soup(np.array([[G[k, -1], G[k+1, -1], G[11-k, -1]] for k in range(5)]+[[G[k+1, -1], G[10-k, -1], G[11-k, -1]] for k in range(5)]), np.zeros((10, 3, 3))+[0, .3, .95], np.zeros((10, 3, 2))), (0, .3, 1)))
    # кожаные вставки по бокам с канавкой
    ins = pl([(34.2, 31.8), (37.4, 43), (41.4, 53.2), (45.6, 58.4), (54, 62), (68, 66.4), (77.2, 68.8), (78.4, 63), (76.6, 55), (71.8, 48.6), (62, 42.8), (48, 37.4)], [.8, 8, 7, 6, 8, 12, 2, 5, 6, 8, 14, 12]); gr = LineString([(41.8, 32), (46.6, 45), (50.2, 63)]).buffer(.38)
    for g in ins.difference(gr).geoms:
        e = ring(g.simplify(.02).exterior, 1.2); D = L.plate(e, .42, -1.2, .4, step=1.5)
        for s in (-1, 1):
            P = D['P'].reshape(-1, 3); hit = np.array([sk.t.ray_cast((s*40., p[0], p[1]), (-s*1., 0, 0))[0] or (s*20., p[0], p[1]) for p in P]); nr = sk.near(hit)[1]; nr = nr*np.sign(nr[:, :1]*s); X_ = (hit+nr*P[:, 2:]).reshape(-1, 3, 3); o = slice(None, None, s); A('Shifter', 'leather_shift', L.facing(L.autosmooth(dict(P=X_[:, o], N=X_*0, uv=D['P'][:, o, :2]), 40), (s, 0, 0)))
    # клавиша P на тыльной грани
    k = 4.6; o2, d2 = (np.array([np.interp(q_, t, R[:, i]) for i in (0, 1)]) for q_ in (k, k+.5)); vv = np.r_[0, d2-o2]; vv /= np.linalg.norm(vv); uu = np.array([1., 0, 0]); ww = np.cross(uu, vv); H = (np.r_[0, o2]+ww*0, np.stack([uu, vv, ww])); hp = lambda D: dict(D, P=D['P']@H[1]+H[0], N=D['N']@H[1])
    q = L.rnd(np.array([(-6.9, -7.4), (6.9, -7.4), (7.5, 7.2), (-7.5, 7.2)]), 2.6, 8); A('Shifter_P', 'chrome', hp(L.slab(L.inset(L.ccw(q), -.55), .75, -3, .4, 4, [L.inset(L.ccw(q), .05)]))); A('Shifter_P', 'piano', hp(L.drape(L.plate(L.inset(L.ccw(q), .1), 1.25, -3, .9, step=1.1, seg=5), lambda x, y: -.018*(x*x+y*y)*0-.45*(1-sm(np.hypot(x, y)/6.4)), 1e-2)))
    j = ic('bigp', L.F((0, 0, 0), (1, 0, 0), (0, 1, 0)), (0, 0), .74, 0, 0, n=3); j = dict(j, P=j['P']*1e3+[0, 0, 1.33]); j['P'][..., 2] += -.45*(1-sm(np.hypot(j['P'][..., 0], j['P'][..., 1])/6.4)); j = hp(j); O.add('Console_Icons', 'icons', L.put(dict(j, P=j['P']*m), S))
    # чехол у основания
    B = L.shift(C, (-32*m, 37*m, wb(-32, 37)*m)); O.add('Shifter_Boot', 'rubber', L.put(mm(L.revolve([(8.6, 8.4), (10.6, 8.2), (11.2, 7.4), (11.4, 4.6), (12, 2.6), (13.1, 1.1), (13.9, .3), (14.2, -1.5)], 72, 12.)), B)); O.add('Shifter_Boot', 'chrome', L.put(mm(L.revolve([(14.15, -1), (14.2, 1.15), (14.5, 1.32), (14.75, 1.1)], 90)), B))
# --- вставка, крышка лотка, боковины
EDGE = [(1.392, .0890, .8405), (1.38, .0915, .8394), (1.36, .0957, .8374), (1.34, .0993, .8353), (1.32, .1032, .8322), (1.30, .1070, .8290), (1.28, .1105, .8258), (1.26, .1138, .8226), (1.24, .1170, .8194), (1.22, .1200, .8163), (1.20, .1230, .8130), (1.18, .1260, .8101), (1.16, .1287, .8069), (1.14, .1313, .8054), (1.12, .1337, .8060), (1.10, .1360, .8083), (1.08, .1383, .8135), (1.06, .1405, .8194), (1.04, .1420, .8257), (1.02, .1434, .8321), (1.0, .1449, .8387), (.98, .1464, .8453), (.96, .1478, .8520), (.945, .1488, .8570)]
SEAM = [(1.4262, .1238, .8300), (1.40, .1245, .8256), (1.372, .1255, .8208), (1.345, .1272, .8160), (1.318, .1293, .8115), (1.29, .1318, .8068), (1.262, .1345, .8024), (1.232, .1376, .7979), (1.204, .1402, .7938), (1.175, .1431, .7893), (1.153, .1454, .7865), (1.131, .1478, .7850), (1.114, .1496, .7860), (1.096, .1516, .7882), (1.083, .1530, .7913), (1.060, .1553, .7967), (1.038, .1577, .8035), (1.016, .1597, .8108), (.988, .1619, .8208), (.964, .1636, .8290), (.945, .1652, .8352)]     # боковина: x, y, z по фото c8 и c9
SEAM_LID = [(1.4300, .1232, .8280), (1.45, .1230, .8313), (1.474, .1222, .8352), (1.51, .1214, .8406), (1.55, .1206, .8482), (1.60, .1192, .8566), (1.65, .1172, .8642), (1.69, .1144, .8690), (1.71, .112, .8712)]
OLD = np.array([(.945, 834), (.96, 829), (1.0, 807), (1.04, 795), (1.08, 786), (1.12, 778.5), (1.16, 782), (1.20, 788.5), (1.24, 794.8), (1.28, 801), (1.32, 806.5), (1.36, 816), (1.40, 824.5), (1.43, 829)]); OLD_LID = np.array([(1.43, 822), (1.45, 827), (1.50, 837), (1.55, 845.5), (1.60, 853.5), (1.65, 861.5), (1.70, 866), (1.76, 868)])       # где шов стоял у BMW
def plain(D, old, band=11.5, ramp=5., out=34.):
    """грубый рельеф шва BMW убран: полоса вокруг линии old заменена гладкой поверхностью y(x, z), снятой с соседних участков"""
    P = D['P'].copy(); s = np.sign(P[..., 1]); q = P[..., 2]*1e3-np.interp(P[..., 0], old[:, 0], old[:, 1]); fn = np.abs(D['N'][..., 1]) > .55; ok = fn & (np.abs(q) > band) & (np.abs(q) < out) & (P[..., 0] > old[0, 0]) & (P[..., 0] < old[-1, 0]); X = np.stack([P[..., 0][ok]*1e3, q[ok]*1.6, np.abs(P[..., 1][ok])*1e3], -1); X = np.unique(X.round(1), axis=0); X = X[np.random.default_rng(1).permutation(len(X))[:1400]]; f = L.tps(X, 60.); w = np.where(fn | (np.abs(q) < 3), 1-sm((np.abs(q)-band)/ramp), 0)*(np.abs(P[..., 1]) > .095); k = w > 0; y = P[..., 1].copy(); y[k] = y[k]*(1-w[k])+s[k]*f(P[..., 0][k]*1e3, q[k]*1.6)*1e-3*w[k]; P[..., 1] = y; return L.autosmooth(dict(D, P=P), 34)
def trim(car, O):
    """вставка, крышка лотка с кромкой, серебристые накладки, световоды"""
    O.add('Console_Trim', 'decor', K.planar(car.smooth(835, k=4), C))
    O.add('Console_TrayLid', 'decor', K.planar(car.smooth(873, k=2), C)); lip = L.rnd(np.array([(-85, 127.8), (-45, 125.7), (0, 125.1), (45, 125.7), (85, 127.8), (72, 136.5), (52, 146.6), (30, 149.6), (0, 150.4), (-30, 149.6), (-52, 146.6), (-72, 136.5)]), [.8, 60, 60, 60, .8, 30, 22, 40, 60, 40, 22, 30], 8); lz = lambda u, v: -1.9+2.6*sm((v-124)/30)*.95-.0002*u*u-.7*np.sin(np.pi*np.clip((v-125)/25, 0, 1)); O.add('Console_TrayLid', 'satin_silver', L.put(mm(L.drape(L.plate(L.ccw(lip), .5, -3, .9, step=2., seg=5), lz, 1e-2)), C))
    sk = L.Skin(car.smooth(835, 873, k=3)); e = np.array([(.955, .1052), (1.0, .1052), (1.06, .1052), (1.12, .1050), (1.137, .1040), (1.1465, .1005), (1.1512, .0940), (1.1525, .0860)]); 
    for s in (-1, 1): p = L.spline(np.c_[e*[1, s], np.interp(e[:, 0], [.96, 1.02, 1.06, 1.10, 1.14, 1.155], [.8604, .8416, .8275, .8150, .8096, .8118])], 90); c, N = L.onskin(p, sk, .003); N = L.unit(np.array([N[max(0, i-3):i+4].mean(0) for i in range(len(N))])); O.add('Console_Trim', 'satin_silver', L.sweep(c+N*.0003, L.rect(.0026, .0016, .0005, (0, 0), 4), N)); O.piv['Console_TrayLid'] = (.966, 0, .8617)
    for s in (-1, 1):
        O.add('Console_Trim', 'satin_silver', dict(car.smooth(858 if s < 0 else 859, k=5), uv=None)); P = L.spline(np.array(EDGE)*[1, s, 1], 160); up = L.unit(np.array([.12, s*.35, .93])); w = P[:, 0] < 1.372; O.add('Ambient_Console', 'ambient', L.sweep(P[w]+up*.0004, L.rect(.0021, .0016, .0005, (0, 0), 4), up)); O.add('Ambient_Console', 'ambient_core', L.sweep(P[w]+up*.00115, L.rect(.0008, .0004, .0002, (0, 0), 3), up))
    O.piv['Ambient_Console'] = (0, 0, 0); O.add('Console_End', 'satin_silver', dict(car.smooth(862, k=5), uv=None))
def sides(car, O):
    """кожа боковин и крышек подлокотника с двойной строчкой, торцевая накладка"""
    D = plain(car.smooth(439, k=5), OLD); O.add('Console_Side', 'leather', dict(D, uv=None)); sk = L.Skin(D); O.add('Console_Low', 'dash_low', dict(car.smooth(853, 854, k=4), uv=None)); D = plain(car.smooth(446, 447, k=5), OLD_LID); O.add('Console_Lid', 'leather', dict(D, uv=None)); sl = L.Skin(D)
    for s in (-1, 1):
        for obj, sk_, S in (('Console_Side', sk, SEAM), ('Console_Lid', sl, SEAM_LID)): sew(O, obj, sk_, [(a, s*b, c) for a, b, c in S], .0045, .0040, 'leather', 'stitch', w=.0135, lip=.0007, n=240, double=True, r=.00042)
    a = np.array([(1394.7, 838), (1395.4, 848), (1400.5, 858.5), (1405.6, 872), (1412, 884.4), (1422, 890), (1426.4, 888.4), (1427.6, 882), (1427.8, 868)]); b = np.array([(1392.4, 837), (1393.2, 846), (1397, 857), (1401.8, 868), (1410.8, 881.6), (1421.2, 887), (1425.4, 885.4), (1426.6, 879), (1426.8, 865)]); c = np.array([(1390.6, 836), (1391.2, 845), (1394.2, 855), (1399.2, 864), (1408.8, 877.6), (1419.4, 882.8), (1424, 881.2), (1425.2, 875), (1425.4, 861)])
    row = lambda y, p: np.c_[p[:, 0], np.full(len(p), y), p[:, 1]]*m; R = [row(-75, c), row(-50, b), row(-25, a*.72+b*.28), row(0, a), row(25, a*.72+b*.28), row(50, b), row(75, c)]; D = L.quilt(np.stack(R), .0016, 6, closed=False, ang=40); D.pop('J'); O.add('Console_End', 'satin_silver', L.facing(D, (-.6, 0, .8)))
    for y, q in ((-75, c), (75, c)): O.add('Console_End', 'satin_silver', L.facing(L.put(L.flat(np.r_[q, [(1410, 850)]]*m), (np.array([0, y*m, 0]), np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]))), (0, y, 0)))
def main(car, O, ic): trim(car, O); panel(car, O, ic); idrive(O, ic); lever(O, ic); sides(car, O)
