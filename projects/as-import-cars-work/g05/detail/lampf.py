# Передние фары. Стекло, чёрный кант, корпус и «бровь» из чертежа BMW; начинка лазерной фары построена по замерам снимков (мм: x, a = |y|, z).
import numpy as np, lib as L, emblem, lampl
from scipy.interpolate import RBFInterpolator
from shapely.geometry import Polygon, MultiPoint, box
TAKES = tuple(range(1162, 1188))+(1199, 1200)+tuple(range(1216, 1220))+tuple(range(1235, 1259))+tuple(range(1271, 1287))+tuple(range(1289, 1299))+(1309, 1310)
DEPS = ('emblem', 'lampl')
A = lambda *p: np.array(p, float)
FRONT = np.array([-.80, -.58, .12]); FRONT = FRONT/np.linalg.norm(FRONT)
def W(x, a, z): return np.stack(np.broadcast_arrays(np.asarray(x, float), -np.asarray(a, float), np.asarray(z, float)), -1)*1e-3
def mm(D): D = dict(D); D['P'] = D['P']*1e-3; D['uv'] = D['uv']*1e-3; return D
def lerp(a, b, t): return a+(b-a)*t
def unit(v): return v/np.linalg.norm(v, axis=-1, keepdims=True)
def face(D, d=FRONT): return L.facing(D, d)
def bead(P, r, n=8): return L.tube(P, r, n)
# --- световоды: лежат в двух вертикальных плоскостях; пары (наружный край, внутренний край) = (a, z)
FI = L.F((-.744, -.575, 0), (.615, -1, 0), (0, 0, 1)); KI = np.hypot(.615, 1); AI = 575.
FO = L.F((-.641, -.736, 0), (.769, -1, 0), (0, 0, 1)); KO = np.hypot(.769, 1); AO_ = 736.
GI = [((568.5, 800), (578.5, 800)), ((580, 780), (587.2, 785)), ((585.7, 773.6), (592.5, 779)), ((591.5, 770), (597.5, 776.3)), ((600, 768.7), (604, 775.6)), ((632, 768.6), (632, 775.4)), ((664, 768.7), (660.5, 775.6)), ((675.5, 770.8), (669.5, 779)), ((682.5, 777.2), (676.5, 785)), ((690, 792), (683.3, 797)), ((698, 808.5), (690, 811.5)), ((704, 822), (694.6, 823)), ((706.3, 830), (695.3, 830.5)), ((704.3, 838.5), (692.3, 837.5)), ((690.5, 867), (677, 865))]
GO = [((730, 801), (739.5, 801)), ((740.8, 783.5), (747.6, 787.4)), ((746.3, 777), (753, 782.4)), ((753, 774.2), (758.5, 781.1)), ((765, 773.7), (768, 780.8)), ((790, 773.7), (790, 780.9)), ((818, 774.2), (814, 781.7)), ((838, 778), (831.5, 785.6)), ((849.5, 783.8), (841.5, 793)), ((858, 791.5), (847, 803)), ((865, 808), (853.3, 819)), ((870.5, 829), (858.2, 836)), ((871.8, 841), (859.2, 844)), ((868, 853), (856, 852.5)), ((852, 884), (837.5, 884))]
SEG = [7, 5, 5, 5, 9, 9, 5, 5, 7, 8, 7, 5, 5, 9]
def edges(G, k=1): O = np.array([g[0] for g in G], float); I = np.array([g[1] for g in G], float); n = [k*q for q in SEG]; return L.curve(O, n, False), L.curve(I, n, False)
def loc(p, a0, k): return np.stack([(p[:, 0]-a0)*k, p[:, 1]], -1)
def guide(O, S, G, f, a0, k, deep=7.5):
    o, i = (loc(q, a0, k) for q in edges(G, 2)); d = unit(i-o); wd = np.linalg.norm(i-o, axis=1)[:, None]; R = lambda p, w: np.concatenate([p, np.full((len(p), 1), w)], 1); n = 9; t = np.linspace(0, 1, n); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff((o+i)/2, axis=0), axis=1))]
    top = np.stack([R(o+d*(.8+(wd-1.6)*q), .35*(1-(2*q-1)**4)) for q in t], 1); uv = np.stack([np.broadcast_to(s[:, None], (len(s), n)), .8+(wd-1.6)*t], -1); lit = f'{S}_DRL'
    O.add(lit, 'drl', L.put(mm(face(L.surf(top, uv=uv), (0, 0, 1))), f))
    for p, q in ((o, d), (i, -d)): O.add(lit, 'drl_edge', L.put(mm(face(L.surf(np.stack([R(p, -deep), R(p, -.8), R(p+q*.25, -.25), R(p+q*.8, 0)], 1)), (0, 0, 1))), f))
    for j in (0, -1): e = np.array([R(o, -deep)[j], R(o, 0)[j], R(i, 0)[j], R(i, -deep)[j]]); O.add(lit, 'drl_edge', L.put(mm(quad(e, unit(o[j]-o[j+(1 if j == 0 else -1)]))), f))
def quad(e, d):
    n = np.cross(e[1]-e[0], e[2]-e[0]); n = n/np.linalg.norm(n); d = np.asarray(d, float); d = d if len(d) == 3 else np.r_[d, 0]; n = n if n@d > 0 else -n; P = np.array([e[[0, 1, 2]], e[[0, 2, 3]]]); return L.fixwind(L.soup(P, np.broadcast_to(n, P.shape), P[..., :2]))
# --- модуль: рамка (a-a0, z-z0, вперёд); оба модуля одинаковые
MI, MO = L.F((-.675, -.6367, .8195), (0, -1, 0), (0, 0, 1)), L.F((-.567, -.7935, .8275), (0, -1, 0), (0, 0, 1))
def bracket():
    """синяя скоба: перемычка и четыре лопасти, уходящие назад"""
    hr = A((0, 2.1), (29.3, 2.1), (40.6, 27.4), (44.6, 26.6), (33.3, .4), (39.6, -10.8), (36.4, -13.4), (29.0, -2.3), (0, -2.3)); hr = np.vstack([hr, (hr[1:-1]*[-1, 1])[::-1]]); p = L.dense(L.rnd(hr, [0, 3., .9, .9, 2.2, .9, .9, 3., 0]+[3., .9, .9, 2.2, .9, .9, 3.], 5), 1.2); p = L.ccw(L.dedup(p, 1e-4)); x, y = p.T
    back = lambda x, y: np.where(np.abs(x) > 27, 44*np.clip((y-2.6)/24.5, 0, 1.03)+38*np.clip((-y-2.6)/10.5, 0, 1.03), 0.); wf = -back(x, y); m, kk = L.vn2(p); rows = []
    up = np.where((y > 1.) & (np.abs(x) < 42), 1., 0.); D = 52.
    for b, w in ((1., 0.), (.55, .18), (.2, .55), (0., 1.)): rows.append(np.c_[p-m*(kk*.7*b)[:, None], wf-w*.7+.0])
    for t in (.12, .3, .55, .8, 1.): rows.append(np.c_[p+np.c_[0*x+np.sign(x)*4*t*(np.abs(x) > 27), 4.5*t*up], np.minimum(lerp(wf-.7, -D, t), wf-.7-3*t)])
    q = rows[0]; V, T = L.tri(q[:, :2]); top = flatcap(q, T)
    return L.cat(mm(top), mm(outward(L.loft(rows, soft=(1, 2, 3, 4, 5, 6, 7)), p)))
def flatcap(q, T): P = q[T]; n = unit(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])); s = np.sign(n[:, 2]); n = n*s[:, None]; return L.autosmooth(L.fixwind(L.soup(P, np.repeat(n[:, None], 3, 1), P[..., :2])), 50)
def outward(D, p):
    """нормали боковой поверхности наружу от контура p"""
    m, _ = L.vn2(p); C = D['P'].mean(1); i = np.argmin(((C[:, None, :2]-p[None])**2).sum(-1), 1); fl = (D['N'].mean(1)[:, :2]*m[i]).sum(1) < 0; D = dict(D); D['N'] = D['N'].copy(); D['N'][fl] *= -1; return L.fixwind(D)
LENS = L.rnd(A((-31, 8.6), (24.5, 8.6), (24.5, 27), (19.5, 37.4), (-27, 37.4), (-31, 30)), [3, 4, 5, 5, 4, 4], 6)
REFL = L.rnd(A((-36, -5.5), (31, -5.5), (34.5, -20), (30.5, -40), (-26, -40), (-38, -21)), [2, 3, 8, 8, 6, 4], 6)
PANEL = L.rnd(A((-66, -45), (47, -45), (50, -20), (50, 25), (44, 45), (-66, 45)), 6, 5)
BLOCK = L.ccw(np.array(MultiPoint(np.vstack([L.inset(LENS, -3.4), L.inset(REFL, -2.6)])).convex_hull.exterior.coords)[:-1])
def module(O, S, f, low):
    put = lambda D: L.put(D, f); lit = f'{S}_Low' if low else f'{S}_High'
    O.add(S, 'laser_blue', put(bracket()))
    # щиток с двумя окнами
    h1, h2 = L.inset(LENS, -1.4), L.inset(REFL, -1.); O.add(S, 'lamp_black', put(mm(L.slab(BLOCK, -15., -54., 1., 3, [h1, h2]))), put(mm(L.slab(PANEL, -52., -54., .6, 2))))
    for h, d in ((h1, 34.), (h2, 34.)): r = L.ccw(h); O.add(S, 'lamp_black', put(mm(inward(L.loft([np.c_[r, np.full(len(r), z)] for z in (-15.6, -15-d)]), r))), put(mm(L.flat(r, -15.-d))))
    # проекционная линза: прозрачный блок, за ним светодиоды и зеркала
    b_ = L.slab(LENS, -9.5, -26., 1.8, 5, dome=2.6); up = b_['N'][:, :, 2].mean(1) > .3; O.add(S, 'lens', put(mm({k: v[up] for k, v in b_.items()}))); O.add(S, 'lamp_glass', put(mm({k: v[~up] for k, v in b_.items()})))
    for x0, x1, z0, z1, w, mat, nx, nz in ((-29.5, -9, 10., 36., -27, 'lamp_grey', 3, 3), (-6.5, 23, 23.5, 36., -30, 'lamp_refl', 1, 1), (-6.5, 23, 10., 22.5, -28, 'lamp_refl', 2, 1)): O.add(S, mat, put(mm(cells(x0, x1, z0, z1, w, nx, nz))))
    O.add(S, 'lamp_grey', put(mm(L.slab(L.rect(58, 31, 0, (-3, 23)), -31.5, -33, .2, 2)))); O.add(lit, 'lamp_beam', put(mm(L.slab(L.rnd(A((-3, 11), (20, 11), (21, 24), (17, 35.6), (-6, 35.6)), 1.5, 3), -25.6, -26.2, .2, 2))))
    for x in (-8.4, -6.2): O.add(S, 'drl_edge', put(mm(bead(A((x-.3, 9.6, -20), (x-1.2, 23, -14), (x+1.2, 36.4, -20)), .5, 6))))
    arc = L.spline(A((29.8, 35.6, -16), (32.6, 30, -15), (33.2, 21, -15)), 14); O.add(S, 'chrome', put(mm(bead(arc, .6, 6))))
    # нижняя секция: у ближнего света вертикальные рёбра, у лазерного дальнего гладкая чаша с наклонным зеркалом
    if low:
        for j in range(7):
            x = -34.5+j*9.6; t = np.linspace(0, 1, 9); mid = np.c_[x+6.4*t, -5.0-34.5*t]; hw = 3.3; X = [np.c_[mid[:, 0]+q*hw, mid[:, 1], -19.-5*(1-t)-.7*q*q] for q in np.linspace(-1, 1, 7)]; O.add(S, 'lamp_refl', put(mm(clip(face(L.surf(np.stack(X, 0)), (0, 0, 1)), h2))))
            x += 4.8; bk = [np.c_[mid[:, 0]+4.8+q*1.6, mid[:, 1], -27.-0*t] for q in (-1, 0, 1)]; O.add(S, 'lamp_grey', put(mm(clip(face(L.surf(np.stack(bk, 0)), (0, 0, 1)), h2))))
    else:
        P1 = A((-37, -8), (-12, -6), (-6.5, -40), (-27, -40)); O.add(S, 'lamp_grey', put(mm(L.slab(L.rnd(P1, 1.2, 3), -18., -20., .3, 2)))); a, b = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(-1, 1, 21), indexing='ij'); O.add(S, 'chrome_dark', put(mm(clip(face(L.surf(np.stack([11+a*25, -22+b*19, -20-15*np.clip(1-.7*a*a-.7*b*b, 0, 1)], -1)), (0, 0, 1)), h2))))
        for q in (A((-10, -17), (4, -21), (24, -21)), A((3, -30), (12, -34), (27, -33))): O.add(S, 'lamp_refl', put(mm(bead(np.c_[L.spline(q, 12), np.full(12, -18.)], .7, 6))))
    p = L.ccw(L.inset(REFL, .8)); O.add(S, 'lens', put(mm(L.flat(p, -12.4)))); k = (p[:, 0] > 28.) & (p[:, 1] < -9); e = p[k]; e = e[np.argsort(-e[:, 1])]; O.add(S, 'drl_edge', put(mm(L.sweep(np.c_[e, np.full(len(e), -12.4)], L.rect(1.3, 2.4), (0, 0, 1)))))
    # чёрный носик с маркерным огнём
    sn = L.rnd(A((-70, -15), (-39, -15), (-36, -8), (-36, 5), (-41, 15), (-70, 15)), [2, 3, 2, 2, 3, 2], 4); O.add(S, 'lamp_black', put(mm(L.slab(sn, 6., -53., 1.2, 3)))); mk = L.rnd(A((-44.6, -3.6), (-38.6, -3.6), (-38.2, .4), (-40, .8), (-44.8, .8)), .7, 3); O.add(lit.replace('_Low', '_Mark').replace('_High', '_Mark'), 'lamp_mark', put(mm(L.slab(mk, 6.5, 5.9, .2, 2))))
def inward(D, p): D = outward(D, p); D = dict(D); D['N'] = -D['N']; return L.fixwind(D)
def clip(D, p):
    """оставить треугольники, чьи центры внутри контура p (x, y)"""
    from matplotlib.path import Path
    ok = Path(p).contains_points(D['P'].mean(1)[:, :2]); return {k: (v[ok] if hasattr(v, 'shape') and len(v) == len(ok) else v) for k, v in D.items()}
def cells(x0, x1, z0, z1, w, nx, nz):
    """ячейки отражателя: выпуклые зеркальные подушки"""
    out = []
    for i in range(nx):
        for j in range(nz): a, b = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 9), indexing='ij'); dx, dz = (x1-x0)/nx, (z1-z0)/nz; out.append(face(L.surf(np.stack([x0+dx*(i+.5)+a*dx/2*.96, z0+dz*(j+.5)+b*dz/2*.96, w-1.6*(a*a+b*b)], -1)), (0, 0, 1)))
    return L.cat(*out)
def polar(p, c, th):
    """точки контура p на лучах из центра c: воронка между контурами разной формы"""
    p = np.asarray(p, float); q = np.roll(p, -1, 0); out = []
    for t in th:
        d = np.array([np.cos(t), np.sin(t)]); e = q[:, :2]-p[:, :2]; r = p[:, :2]-c; den = d[0]*e[:, 1]-d[1]*e[:, 0]; den = np.where(np.abs(den) < 1e-9, 1e-9, den); s = (r[:, 0]*e[:, 1]-r[:, 1]*e[:, 0])/den; u = (r[:, 0]*d[1]-r[:, 1]*d[0])/den; ok = (s > 0) & (u >= -1e-6) & (u <= 1+1e-6); i = np.where(ok, s, 1e9).argmin(); out.append(p[i]+(q[i]-p[i])*np.clip(u[i], 0, 1))
    return np.array(out)
def main(car, O, ic):
    import asm; q_ = asm.smooth(car, (1309,), 4, True); lens = dict(P=q_['P'], N=q_['N'], A=q_['A']); g = [(a, z) for a in range(495, 926, 15) for z in range(757, 936, 12)]; sk = L.Skin(car.raw(1309)); H = [(a, z, h[0]*1e3) for a, z in g for h, n in [sk.ray((-2., -a*1e-3, z*1e-3), (1., 0, 0))] if h is not None]; H = np.array(H); rb = RBFInterpolator(H[:, :2], H[:, 2], kernel='thin_plate_spline', smoothing=.05); xl = lambda a, z: rb(np.c_[np.ravel(a), np.ravel(z)]).reshape(np.shape(a))
    # край стекла -> «рельс»: внутренняя граница чёрного канта
    B = sorted(L.borders(lens), key=lambda b: -len(b[0]))[0]; P = np.array(B[0]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]; t = np.linspace(0, s[-1], 401)[:-1]; P = np.stack([np.interp(t, s, np.r_[P[:, i], P[:1, i]]) for i in range(3)], -1); C = P.mean(0)
    from scipy.ndimage import gaussian_filter1d as gf
    # у стекла есть отбортовка назад: видимую кромку и нормаль берём с гладкой передней поверхности
    ga, gz = -P[:, 1]*1e3, P[:, 2]*1e3; P[:, 0] = np.where(ga < 905, xl(ga, gz)*1e-3, P[:, 0]); ca, cz = np.clip(ga+(720-ga)*.06, 500, 912), np.clip(gz+(845-gz)*.10, 766, 924); N = np.stack([-np.ones(400), -(xl(ca+2, cz)-xl(ca-2, cz))/4, (xl(ca, cz+2)-xl(ca, cz-2))/4], -1)
    P = gf(P, 1.5, axis=0, mode='wrap'); T = unit(np.roll(P, -2, 0)-np.roll(P, 2, 0)); N = unit(gf(unit(N), 4, axis=0, mode='wrap')); I = unit(np.cross(N, T)); I = I*np.sign(((C-P)*I).sum(1))[:, None]; I = unit(gf(I, 2, axis=0, mode='wrap'))
    off = np.interp(ga, [560, 640], [.0116, .0098])*(gz < 852)+.0098*(gz >= 852); off = gf(off, 6, mode='wrap')[:, None]; rail = P+I*off-N*.0085; key = lambda q: int(np.argmin(np.linalg.norm(rail-W(*q), axis=1))); i0, i1, i2 = key((-812, 503, 849)), key((-790, 562, 769)), key((-372, 913, 880)); fwd = ((i1-i0) % 400) < 200; seq = [(i0+(j if fwd else -j)) % 400 for j in range(((i2-i0) if fwd else (i0-i2)) % 400+1)]
    R0, RI, RN = gf(rail[seq], 2, axis=0, mode='nearest'), I[seq], N[seq]; sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R0, axis=0), axis=1))]*1e3; e1 = sl[seq.index(i1)]; wd = np.interp(sl, [0, e1*.75, e1+15, e1+70, sl[-1]-160, sl[-1]-60, sl[-1]], [9.4, 9., 5., 3.2, 3.2, 4.6, 6.])
    prof = [(0, -3.), (0, .5), (.05, .9), (.2, .9), (.28, .1), (.72, .1), (.8, .9), (.95, .9), (1, .5), (1, -6)]
    fr = np.stack([R0+RI*(wd*1e-3*u)[:, None]+RN*(h*1e-3) for u, h in prof], 1); S = 'Lamp_FL_Laser'; O.add(S, 'lamp_silver', L.autosmooth(face(L.surf(fr)), 38)); inner = fr[:, -2]
    # общие детали обеих версий
    O.add('Lamp_FL_Lens', 'lens', lens); 
    seal = np.stack([P-N*.0004, P+I*.004-N*.0016, P+I*(off-.001)-N*.0026, P+I*off-N*.0042, rail+I*.0002], 1); O.add('Lamp_FL', 'lamp_seal', L.autosmooth(face(L.surf(seal, cu=True)), 40))
    wx = np.interp(-rail[:, 1], [.60, .85], [1., .45])[:, None]; back = unit(wx*[1, 0, 0]+(1-wx)*[.1, .99, 0]); dp = np.interp(-rail[:, 1], [.50, .62], [.055, .13])[:, None]; bowl = [rail-N*0, rail+back*dp*.5, rail+back*dp]; O.add('Lamp_FL', 'lamp_black', L.orient(L.surf(np.stack(bowl, 1), cu=True), C+unit(back.mean(0))*.05, out=False)); e2 = bowl[-1]; cc = e2.mean(0); O.add('Lamp_FL', 'lamp_black', face(L.surf(np.stack([e2+(cc-e2)*k*[0, 1, 1]*0+(np.c_[e2[:, 0], e2[:, 1], np.full(400, .846)]-e2)*k for k in np.linspace(0, 1, 5)], 1), cu=True)))
    q_ = asm.smooth(car, (1199,), 4, True); O.add('Lamp_FL', 'lamp_silver', dict(P=q_['P'], N=q_['N'], A=q_['A'])); O.add('Lamp_FL', 'lamp_pipe', car.smooth(1289, k=3))
    guide(O, S, GI, FI, AI, KI); guide(O, S, GO, FO, AO_, KO); module(O, S, MI, True); module(O, S, MO, False)
    # щиток левого отсека: от рамы до светлой кромки
    E = L.spline(A((-757, 556.6, 856), (-754, 557, 843), (-745, 559, 832), (-737, 561.5, 822), (-729, 564.3, 811), (-720, 568, 799)), 40); FL = [i for i in range(len(inner)) if inner[i][2]*1e3 > 789 and sl[i] < e1]; F0 = L.resample(inner[FL], .0012); F0 = np.stack([np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(F0)), F0[:, i]) for i in range(3)], -1); E3 = W(*E.T); G = np.stack([F0+(E3-F0)*q for q in np.linspace(0, 1, 30)], 1); W1 = face(L.surf(G))
    # кристалл поворотного света в кармане
    o = W(-745, 553, 812); u = unit(W(-757, 557, 848)-W(-812, 506, 848)); fw = L.F(o, u, (0, 0, 1)); fw = fw if fw[1][2]@FRONT > 0 else (fw[0], fw[1]*[[-1], [1], [-1]]); q = lambda x, a, z: ((W(x, a, z)-fw[0])@fw[1].T)[:2]*1e3; pk = np.array([q(-792, 512, 818), q(-751, 552, 828), q(-742, 554, 812), q(-741, 547, 791), q(-772, 519, 792)]); pk = L.ccw(L.rnd(pk, 2.2, 5))
    loc1 = lambda D: dict(D, P=(D['P']-fw[0])@fw[1].T, N=D['N']@fw[1].T); D = loc1(L.subdiv(W1, 2)); from matplotlib.path import Path
    ok = ~Path(pk*1e-3).contains_points(D['P'].mean(1)[:, :2]); O.add(S, 'lamp_panel', L.put({k: v[ok] for k, v in D.items() if hasattr(v, 'shape') and len(v) == len(ok)}, fw)); hz = L.tps(np.concatenate([D['P'].reshape(-1, 3)[::97]])*1e3, 1e-3); zz = lambda p: np.array(hz(p[:, 0], p[:, 1])).ravel()
    rim = [np.c_[L.inset(pk, d), zz(pk)+h] for d, h in ((-1.3, -.1), (-1., .5), (-.2, .5), (.1, 0))]; O.add(S, 'lamp_grey', L.put(mm(inward(L.loft(rim, soft=(1, 2)), pk)), fw)); O.add(S, 'lamp_black', L.put(mm(inward(L.loft([np.c_[L.inset(pk, d), zz(pk)+h] for d, h in ((.1, 0), (.6, -26))]), pk)), fw), L.put(mm(L.flat(L.inset(pk, .3), zz(pk).min()-26)), fw)); x0, x1 = pk[:, 0].min(), pk[:, 0].max(); z0, z1 = pk[:, 1].min(), pk[:, 1].max(); zb = zz(pk).mean()-13
    for j in range(6): a, b = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 14), indexing='ij'); w = (x1-x0)/6; X = np.stack([x0+w*(j+.5)+a*w*.47+1.6*np.sin(b*3), z0+(z1-z0)*b, zb+3.2*np.cos(a*1.45)-3+2.5*np.cos(b*5+j)], -1); O.add(S, 'chrome', L.put(mm(clip(face(L.surf(X), (0, 0, 1)), L.inset(pk, .6))), fw))
    O.add(S, 'lens', L.put(mm(L.slab(L.inset(pk, .5), zz(pk).mean()-1.2, zz(pk).mean()-2.2, .3, 2)), fw)); O.add(S, 'chrome', bead(E3+FRONT*.0004, .0005, 6))
    # пол: от рамы до нижнего края световодов
    gi, go = edges(GI, 2)[0], edges(GO, 2)[0]; pi = lambda p, d=0.: W(-744+.615*(p[:, 0]-575)+d, p[:, 0], p[:, 1]); po = lambda p, d=0.: W(-641+.769*(p[:, 0]-736)+d, p[:, 0], p[:, 1])
    def strip(A_, B_, n=60, m=8, bow=0.): A_, B_ = (np.stack([np.interp(np.linspace(0, 1, n), np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]/np.linalg.norm(np.diff(q, axis=0), axis=1).sum(), q[:, i]) for i in range(3)], -1) for q in (A_, B_)); t = np.linspace(0, 1, m); return np.stack([A_+(B_-A_)*k-np.array([0, 0, bow*1e-3*4*k*(1-k)]) for k in t], 1)
    ai = -inner[:, 1]*1e3; c0 = FL[-1]; c3 = int(np.argmin(np.abs(ai-872)+(sl < e1)*999)); lo = gi[(gi[:, 0] < 688) & (gi[:, 1] < 801)]; lg = go[(go[:, 0] > 744) & (go[:, 0] < 864) & (go[:, 1] < 812)]
    BL = np.vstack([pi(lo, 1.5), W(*A((-664, 700, 772), (-652, 722, 775.5)).T), po(lg, 1.5)]); aa = np.linspace(ai[c0], 866, 90); im = np.arange(c0, c3+1); fa = np.stack([np.interp(aa, ai[im], inner[im, k]) for k in range(3)], -1); ab = np.clip(aa, 568.6, 863.8); fb = np.stack([np.interp(ab, -BL[:, 1]*1e3, BL[:, k]) for k in range(3)], -1); FLOOR = np.stack([fa+(fb-fa)*q-np.array([0, 0, .0012*4*q*(1-q)]) for q in np.linspace(0, 1, 9)], 1); O.add(S, 'lamp_floor', face(L.surf(FLOOR)))
    # воронки: от внутреннего края световода к щитку модуля
    th = np.linspace(0, 2*np.pi, 181)[:-1]
    for G_, f, pl, cen, left, a00, k0 in ((GI, MI, pi, (636.7, 819.5), [(-745, 559, 832), (-754, 557, 846), (-752, 558, 862)], 575, .615), (GO, MO, po, (793.5, 827.5), [(-634, 727, 826), (-640, 723, 850), (-640, 716, 868)], 736, .769)):
        e = edges(G_, 2)[1]; Q = np.vstack([pl(e, 2.), W(*np.array(left, float)[::-1].T)])*1e3; Q = np.c_[-Q[:, 1], Q[:, 2], Q[:, 0]]; a_ = polar(Q, np.array(cen), th); out = PANEL; b_ = polar(np.c_[out+cen, np.full(len(out), f[0][0]*1e3+52.5)], np.array(cen), th); X = np.stack([lerp(a_, b_, k) for k in np.linspace(0, 1, 9)], 1); O.add(S, 'lamp_black', L.orient(L.surf(W(X[..., 2], X[..., 0], X[..., 1]), cu=True), W(f[0][0]*1e3-40, *cen), out=False))
    # вторая кромка у ножек световодов и тёмные зеркала между ними
    f1 = L.spline(A((-652, 712, 868), (-641, 726, 842), (-640, 727.5, 832), (-641, 725.5, 816), (-647, 719, 799), (-656, 706, 781), (-666, 694, 771)), 60); f2 = L.spline(A((-548, 872.5, 896), (-516, 879.8, 855), (-512, 880.6, 842), (-516, 880, 828), (-535, 875.6, 799), (-541, 873, 789)), 60)
    for q, G_, pl in ((f1, GI, pi), (f2, GO, po)):
        e = edges(G_, 2)[0]; Z = q[:, 2]; m_ = (e[:, 1] <= Z.max()) & (np.arange(len(e)) > len(e)*.52); leg = e[m_][::-1]; O.add(S, 'chrome_dark', face(L.surf(strip(pl(leg, 1.), W(*q.T), 60, 7)))); O.add(S, 'chrome', bead(W(*q.T)+FRONT*.0005, .0009, 8))
    # средний щиток: от кромки внутреннего модуля к воронке внешнего
    wl = L.spline(A((-641, 716, 868), (-640, 723, 850), (-634, 727.4, 826), (-640, 729, 806), (-646, 728, 797), (-640, 736, 789), (-634, 745, 777)), 60); O.add(S, 'lamp_grey', face(L.surf(strip(W(*f1.T), W(*wl.T), 60, 6))))
    # рифлёное зеркало сбоку: плоскость через раму и задний угол
    fr_ = L.F(W(-515, 880, 800), W(-375, 912, 800)-W(-515, 880, 800), (0, 0, 1)); fr_ = fr_ if fr_[1][2]@FRONT > 0 else (fr_[0], fr_[1]*[[-1], [1], [-1]]); tl = lambda P_: ((P_-fr_[0])@fr_[1].T)*1e3; V0 = tl(W(*f2.T))[:, :2]; br = [i for i in range(c3, len(inner))]; low_ = tl(inner[br])[:, :2]; cor = tl(W(-378, 911.5, 879))[:2]; tp = tl(W(-414, 903, 909))[:2]
    low_ = low_[(low_[:, 1] < cor[1]-2)]; fld = Polygon(np.vstack([V0[::-1][8:], [tp], [cor], low_[::-1][::3]])).buffer(0); fld = max(fld.geoms, key=lambda g: g.area) if hasattr(fld, 'geoms') else fld; fp = L.ccw(np.array(fld.exterior.coords)[:-1]); O.add(S, 'chrome_dark', L.put(mm(L.flat(fp, -3.2)), fr_)); y0 = fp[:, 1].min(); core = fld.buffer(-3.)
    for j in range(19):
        z = y0+2.5+j*6.2; g_ = core.intersection(box(-500, z, 500, z+3.4))
        for h in (g_.geoms if hasattr(g_, 'geoms') else [g_]):
            if h.area < 14: continue
            r = L.ccw(np.array(h.exterior.coords)[:-1]); r = L.dedup(np.array(Polygon(r).simplify(.15).exterior.coords)[:-1], .1); O.add(S, 'gloss', L.put(mm(L.slab(r, .4, -3.3, .5, 2)), fr_))
    # серебристая V-рама: от поля рёбер до чёрного канта
    vs = np.vstack([low_[::1], [cor], [tp]]); vb = lambda p, w: L.put(dict(P=np.c_[p, np.full(len(p), w)][None]*1e-3, N=np.zeros((1, len(p), 3)), uv=np.zeros((1, len(p), 2))), fr_)['P'][0]
    k3 = key((-430, 897, 921)); sq = [(i2+(j if fwd else -j)) % 400 for j in range(((k3-i2) if fwd else (i2-k3)) % 400+1)]; O.add(S, 'lamp_silver', face(L.surf(strip(rail[sq], vb(np.vstack([L.resample(np.array([cor, tp]), 1.)]), 0.), 40, 8, 0.))), face(L.surf(strip(inner[br], vb(np.vstack([low_, [cor]]), 0.), 60, 5))))
    O.add(S, 'chrome', bead(vb(L.resample(np.vstack([low_, [cor], [tp]]), 1.5), .4), .0007, 6))
    # надпись
    bs = L.Skin(dict(P=q_["P"], N=q_["N"]))
    for sd in (1, -1):
        p0, p1 = W(-492.2, 850.8, 908.7), W(-448.1, 863.9, 913.7); h, n = (v[0] for v in bs.near((p0+p1)/2)); n = n*np.sign(n@FRONT); ft = L.F(h, p1-p0, np.cross(n, p1-p0)); t1, t2 = emblem.text('BMW', .0033, .00012, 'regular', .00004, center=False), emblem.text('Laser', .0036, .00012, 'bold', .00004, .06, center=False); t2 = L.warp(t2, lambda P: np.c_[P[:, 0]*1.12+P[:, 1]*.24, P[:, 1:]]); t1['P'] = t1['P']+[-.0222, -.0017, 0]; t2['P'] = t2['P']+[.0222-t2['P'][..., 0].max(), -.0017, 0]; D = L.cat(t1, t2)
        if sd > 0: O.add(S+'_Text', 'print_dark', L.stick(D, ft, bs, .0003, .02))
        else:
            D = dict(D); D['P'] = (D['P']*[-1, 1, 1])[:, ::-1]; D['N'] = (D['N']*[-1, 1, 1])[:, ::-1]; D['uv'] = D['uv'][:, ::-1]; O.add('Lamp_FR_Laser_Text', 'print_dark', L.mirror(L.stick(D, ft, bs, .0003, .02)))
    # светодиодная фара базовой комплектации: детали BMW
    lampl.build(car, O, rail, I, N)
    for o_ in [q for q in O.d if q.startswith('Lamp_FL') and not q.endswith('_Text')]:
        for m_, l_ in O.d[o_].items():
            for p in l_: D = L.mirror(dict(P=p[0], N=p[1], uv=p[2])); O.add(o_.replace('Lamp_FL', 'Lamp_FR'), m_, dict(D, A=p[3][:, ::-1]))
