"""Фара светодиодная (базовая комплектация, вид BMW X5 (G05) China 31): модули и корпус BMW, скобы световодов, зеркальные пластины, прозрачные рейки, рёбра заднего угла."""
import numpy as np, lib as L
A = lambda *q: np.array(q, float)
def W(x, a, z): return np.stack(np.broadcast_arrays(np.asarray(x, float), -np.asarray(a, float), np.asarray(z, float)), -1)*1e-3
def mm(D): D = dict(D); D['P'] = D['P']*1e-3; D['uv'] = D['uv']*1e-3; return D
def cutd(D, s): return {k: D[k][s] for k in ('P', 'N', 'uv') if k in D}
FRONT = np.array([-.80, -.58, .12]); S = 'Lamp_FL_LED'
def face(D, d=FRONT): return L.facing(D, d)
def bead(P, r, n=6): return L.tube(P, r, n)
def hull(D, x):   # контур плоского торца скобы: (a, z)
    from shapely.geometry import MultiPoint
    P = D['P'].reshape(-1, 3)*1e3; P = P[np.abs(P[:, 0]-x) < 1.]; return np.array(MultiPoint(np.c_[-P[:, 1], P[:, 2]]).convex_hull.exterior.coords)[:-1]
def bracket(car, O, i, x):
    D = car.smooth(i, k=3); n = D['N'].mean(1); fr = n[:, 0] < -.6; out = ~fr & (n[:, 1] < -.25) & (D['P'].mean(1)[:, 1]*-1e3 > (690 if x < -650 else 852)-45)
    F = cutd(D, fr); F['uv'] = np.stack([F['P'][..., 2], F['P'][..., 1]], -1); O.add(S+'_DRL', 'drl_led', F); O.add(S, 'lamp_refl', cutd(D, out)); O.add(S, 'chrome_dark', cutd(D, ~fr & ~out))
    h = hull(car.raw(i), x); h = L.ccw(h); a1 = h[:, 0].max(); k = int(np.argmax(h[:, 0]+h[:, 1]*.2)); h = np.roll(h, -k, 0); h = h if h[1][1] < h[0][1] else np.r_[h[:1], h[1:][::-1]]; m = int(np.argmax(h[:, 0]*-1+h[:, 1]*.2)); run = h[:m+1]; e = L.resample(W(x-.3, run[:, 0], run[:, 1]), .0015); w = e[:, 1]*-1e3 > a1-34
    O.add(S, 'chrome', bead(e[w], .0006, 8)); O.add(S, 'lamp_silver', bead(e[~w], .00035, 6))
def plate(car, O, g):   # зеркальная пластина справа от скобы + светлая кромка сверху и наискось
    D = car.smooth(1176, k=3); q = np.abs(D['N'].mean(1)[:, 1]) > .45; T = lambda P: np.stack([g[0](P[..., 0]*1e3), -g[1](-P[..., 1]*1e3), g[2](P[..., 2]*1e3)], -1)*1e-3
    E = dict(D, P=T(D['P'])); O.add(S, 'lamp_refl', L.autosmooth(face(cutd(E, q), (0, -1, 0)), 40)); O.add(S, 'lamp_black', cutd(E, ~q))
    top = W(*A((-568, 851.5, 827.5), (-545, 856.5, 829.2), (-520.4, 859.6, 832.8)).T); sl = W(*A((-520.4, 859.6, 832.8), (-526.2, 857.4, 822.6), (-532.2, 853.6, 813), (-538.3, 849, 803.9), (-543.5, 844, 796), (-549, 839.6, 790)).T)
    O.add(S, 'chrome', bead(L.spline(T(top), 30), .0005), bead(L.spline(T(sl), 40), .0006)); s2 = sl+W(17, 2, -3); O.add(S, 'lamp_grey', bead(L.spline(T(s2), 40), .0004))
def corner(car, O):   # задний угол: наклонные планки уступами, тонкие светлые кромки
    o, m = A(-405.3, -907.1, 882.4)*1e-3, A(-.264, -.815, .515); m /= np.linalg.norm(m); u = W(-380.5, 918.9, 876.4)-W(-446.3, 903.6, 867.); u = u-m*(u@m); u /= np.linalg.norm(u); f = L.F(o, u, np.cross(m, u)); t2 = lambda *p: (((W(*A(*p).T)-o)@f[1].T)*1e3)[:, :2]
    top = t2((-416.6, 891.6, 901), (-402, 895, 903), (-388.6, 899.2, 903.5)); a = t2((-424.7, 898.6, 885.9), (-399.9, 904, 890.1), (-377.7, 910, 892)); b = t2((-435.4, 901, 876.7), (-415.9, 905.7, 879.1), (-408.1, 907.6, 880.2), (-371.2, 916.3, 885.3)); c = t2((-446.3, 903.6, 867), (-413, 911.4, 871.6), (-380.5, 918.9, 876.4)); d = t2((-456.9, 905.9, 857.7), (-428, 912.4, 861.8), (-400.1, 919.1, 866.1)); e = t2((-468, 908, 847), (-440, 914.5, 851.5), (-421, 918.4, 856.))
    rs = lambda q: np.stack([np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(q)), q[:, i]) for i in range(2)], -1); R = [rs(q) for q in (top, a, b, c, d, e)]; P3 = lambda q, h: L.put(dict(P=(np.c_[q, np.full(len(q), h)]*1e-3)[None], N=np.zeros((1, len(q), 3)), uv=np.zeros((1, len(q), 2))), f)['P'][0]
    for i in range(5):
        for lo, hi, z in ((0., .5, 0.), (.5, 1., -1.1)):   # планка с уступом посередине
            p, q = R[i]+(R[i+1]-R[i])*lo, R[i]+(R[i+1]-R[i])*hi; O.add(S, 'lamp_panel', face(L.surf(np.stack([P3(p, -2.6+z), P3(q, .0+z)], 1)), m), face(L.surf(np.stack([P3(q, .0+z), P3(q+(p-q)*.05, -3.7)], 1)), (0, 0, -1)))
        O.add(S, 'chrome', bead(P3(R[i+1], .1), .00065 if i else .0005))
    l1, l2 = (rs(t2(*q)) for q in (((-422.5, 892.9, 896), (-463.3, 903.7, 858)), ((-417.3, 893.6, 897.7), (-457.1, 905.3, 858.7)))); O.add(S, 'gloss', face(L.surf(np.stack([P3(l1, .3), P3(l2, .3)], 1)), m)); O.add(S, 'chrome', bead(P3(l1, .5), .0004), bead(P3(l2, .5), .0005))
    rt = L.ccw(t2((-388.6, 899.2, 903.5), (-372.8, 902.9, 905.7), (-354.2, 919, 889.8), (-370.5, 917.7, 883.4))); O.add(S, 'gloss', L.put(mm(L.slab(rt, .2, -3., .3, 2)), f)); O.add(S, 'lamp_grey', bead(P3(rs(t2((-388.6, 899.2, 903.5), (-370.5, 917.7, 883.4))), .4), .0005))
    bk = L.ccw(np.vstack([R[0], R[5][::-1]])); O.add(S, 'lamp_black', L.put(mm(L.flat(bk, -4.2)), f))
def sticks(O):   # прозрачные рейки с насечкой
    q = A(-487, -900, 843); 
    for k, (p0, p1, pm) in enumerate((((-519, 885, 846.6), (-437, 912.2, 858.8), (-471, 900, 852)), ((-521.5, 888, 840.6), (-438, 914.8, 853.2), (-476, 903.4, 846.2)), ((-524, 891.4, 834.2), (-444.5, 917, 845), (-487, 904, 838.4)))):
        P0, P1, PM = W(*p0), W(*p1), W(*pm); u = (P1-P0)/np.linalg.norm(P1-P0); w = np.array([-.36, -.90, .24]); w = w-u*(w@u); w /= np.linalg.norm(w); f = L.F(P0, u, np.cross(w, u)); n = np.linalg.norm(P1-P0)*1e3; c = (PM-P0)@u*1e3
        bar = lambda x0, x1, h, z1, z0, y=0., r=1.2: L.put(mm(L.slab(L.rnd(A((x0, y-h/2), (x1, y-h/2), (x1, y+h/2), (x0, y+h/2)), r, 4), z1, z0, .5, 3)), f)
        O.add(S+'_DRL', 'drl_edge', bar(4, n, 2.6, 2.2, -3., 1.)); O.add(S, 'lamp_pipe', bar(4, c, 2., .6, -3., -1.7, .6)); O.add(S, 'chrome', bar(c-1, n, 2.2, .9, -3., -1.6, .8)); O.add(S+'_DRL', 'drl_edge', bar(-2.5, 1., 4.6, 1.2, -4.), bar(1.6, 3.4, 4.2, 2.4, -4.))
    O.add(S, 'lamp_silver', bead(W(*A((-519.3, 894.5, 831.5), (-512.8, 901.5, 823.9)).T), .0009, 8))
def build(car, O, rail, I, N):
    O.add(S, 'lamp_black', car.smooth(1162, 1164, 1166, k=3)); O.add(S, 'gloss', car.smooth(1168, 1170, 1182, 1237, 1239, 1241, k=3)); O.add(S, 'lamp_panel', car.smooth(1172, 1174, 1178, 1180, 1184, 1186, 1291, k=3)); O.add(S, 'lamp_seal', car.smooth(1243, 1245, 1247, 1249, 1251, 1253, 1255, 1257, k=2)); O.add(S, 'chrome_dark', car.smooth(1273, 1275, 1293, k=3)); O.add(S, 'chrome', car.smooth(1279, 1281, 1283, 1285, k=3)); O.add(S, 'lamp_silver', car.smooth(1295, 1297, k=3))
    bracket(car, O, 1216, -604); bracket(car, O, 1218, -711); i = lambda v: v
    plate(car, O, (i, i, i)); plate(car, O, (lambda x: x-107, lambda a: 547+(a-696)*142/155, lambda z: 770+(z-779)*40/46)); corner(car, O); sticks(O)
    O.add(S, 'chrome', L.tube(rail+I*.0016+N*.0004, .0005, 6, closed=True) if 'closed' in L.tube.__code__.co_varnames else bead(np.vstack([rail, rail[:1]])+np.vstack([I, I[:1]])*.0016+np.vstack([N, N[:1]])*.0004, .0005))
