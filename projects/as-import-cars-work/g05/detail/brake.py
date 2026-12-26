# Тормоза X5: вентилируемые диски, колодки, суппорты. Базовые (спереди 348x36, сзади 330x20) и M (синие, спереди 395x36).
# Размеры сняты со снимков через спицы. В файле BMW задний суппорт стоит за осью, на снимках перед ней.
# Оси как у дисков (alloy.py), мм; z наружу от привалочной плоскости ступицы.
import numpy as np, lib as L, emblem, alloy
DEPS = ('emblem', 'alloy')
TAKES = (1060, 1061, 1062, 1063, 1083, 1084, 1085, 1086, 1190, 1191, 1192, 1193)
FACE = dict(F=.868, R=.8825)                                   # привалочная плоскость от оси машины, м
pol = lambda r, a: np.c_[np.atleast_1d(r)*np.cos(np.radians(a)), np.atleast_1d(r)*np.sin(np.radians(a))]
cap = lambda r, z, n=64, h=.6, inv=False: L.revolve([(r, z-h), (r, z-.25), (r-.3, z), (0, z)], n, 40, out=None)
def rounded(pts, r, step=6.): return L.dense(L.rnd(np.array(pts, float), r, 6), step)
def disc(R, r, zf, th, t, hat, holes=0, rivets=0, n=128):
    """R, r: наружный и внутренний радиус кольца; zf: рабочая плоскость; th: толщина; t: толщина одной щеки"""
    O = {}; add = lambda k, *d: O.setdefault(k, []).extend(d); c = 1.2; g = lambda r0, a, b: [(r0+c, a), (R-c, a), (R, a+c), (R, b-c), (R-c, b), (r0+c, b), (r0, b-c), (r0, a+c), (r0+c, a)]
    add('disc', L.revolve(g(r, zf-t, zf), n, 25, out=None), L.revolve(g(r, zf-th, zf-th+t), n, 25, out=None)); V = []
    for i in range(46):                                         # рёбра между щеками, изогнутые по ходу вращения
        q = np.linspace(0, 1, 5); a = 360*i/46+q*q*11; rr = R-52+49*q; m = pol(rr, a); d = L.unit(np.gradient(m, axis=0)); s = np.c_[-d[:, 1], d[:, 0]]*2.4; V.append(L.slab(np.vstack([m-s, (m+s)[::-1]]), zf-t+.2, zf-th+t-.2, .05, 1))
    add('disc_hat', *V); zb = zf-th+t*.5; zs = zf-t-1. if holes else zb
    if rivets:                                                  # составной диск: алюминиевая «шляпа» приклёпана к кольцу
        p = [(r+9, zf-t-.4), (r-1, zf-t-.4), (r-1.6, zf-3.2), (r-2.4, zf-2.4), (hat+3.2, zf-2.4), (hat+1, zf-1.4), (hat, zf+1), (hat, -5), (hat-1.4, -1.6), (hat-5, 0), (34, 0)]
        for i in range(rivets): D = L.revolve([(4.6, -.1), (4.6, 1.0), (3.9, 1.7), (2.6, 2.1), (0, 2.2)], 16, 40, out=None); D['P'] = D['P']+[*pol((hat+r)/2+.2, 360*i/rivets+4)[0], zf-2.4]; add('steel', D)
    else: p = [(r+7, zs), (hat+6, zs), (hat+2, zs+1.6), (hat, zs+6)]+[(hat-9*(1-np.cos(a)), -9+9*np.sin(a)) for a in np.linspace(0, np.pi/2, 7)]+[(34, 0)]
    add('disc_hat', L.revolve(p, n, 28, out=None))
    for i in range(holes): D = L.revolve([(3., 0), (0, 0)], 14, 40, out=None); D['P'] = D['P']+[*pol((hat+r)/2+2.5, 360*(i+.5)/holes)[0], zs+.12]; add('black', D)
    add('rim_dark', L.revolve([(R+6, zf-th-20), (R+6, zf-th-14), (R+3, zf-th-12), (62, zf-th-12)], 96, 30, out=None))    # щит
    add('steel', L.revolve([(37, -2), (37, 3.4), (36, 4.4), (0, 4.4)], 48, 40, out=None)); return O
def cast(poly, z1, z0, r=5., bev=3.5, dome=None, step=7., k='caliper'):
    """литая деталь: контур, скругления, при желании выпуклость верха dome(x, y); снизу фаска для вида с торца"""
    q = rounded(poly, r); D = L.plate(q, z1, z0+1.2, bev, (), None, step, 5); E = L.slab(q[::-1]*[1, 1], -z0, -z0-1.2, 1.1, 2); E['P'] = E['P']*[1, 1, -1]; E['N'] = E['N']*[1, 1, -1]; E = L.fixwind(E)
    if dome is not None: zz = z1-bev*1.05; D = L.warp(D, lambda P: np.c_[P[:, :2], P[:, 2]+np.clip((P[:, 2]-zz)/bev, 0, 1)*dome(P[:, 0], P[:, 1])], 2e-2)
    return [D, E]
def rod(x, y, r, z1, z0): D = L.revolve([(r, z0), (r, z1-1.5), (r-1.5, z1), (0, z1)], 28, 35, out=None); D['P'] = D['P']+[x, y, 0]; return D
def pads(r0, r1, a0, a1, zf, th):
    a = np.linspace(a0, a1, 15); s = lambda r0, r1, da: L.rnd(np.vstack([pol(np.full(15, r1), a+da), pol(np.full(15, r0), a-da)[::-1]]), 4, 4); O = []
    for sg in (1, -1):
        m = (lambda z: z) if sg > 0 else (lambda z: 2*(zf-th/2)-z); l = L.slab(s(r0+2, r1-1, -1), zf+11, zf+.3, 1., 2); b = L.slab(s(r0-3, r1+1, 0), zf+17, zf+11, .8, 2)
        for D in (l, b):
            if sg < 0: D = dict(D); D['P'] = np.stack([D['P'][..., 0], D['P'][..., 1], m(D['P'][..., 2])], -1); D['N'] = D['N']*[1, 1, -1]; D = L.fixwind(D)
            O.append(D)
    return O
def base_f():
    O = disc(174., 110.5, -33.7, 36., 11., 91.); add = lambda k, *d: O.setdefault(k, []).extend(d); out = [(148, -101), (167, -101), (167.5, -81), (188, -67), (191, -52), (190.5, 38), (182, 47.5), (171.5, 48.5), (171, 69), (154, 69), (149.5, 58), (147, 30), (146.5, -70)]
    add('caliper', *cast(out, 5.3, -15.5, 5, 3.6, lambda x, y: -1.6*((y+16)/70)**2-.0016*np.clip(x-168, 0, 99)**2*4)); add('caliper', *cast([(177.5, -60), (188.5, -64), (190, -52), (189.6, 36), (182, 45), (177.5, 44)], -4, -98, 3, 2, step=20)); add('caliper', *cast([(118, -52), (150, -70), (188, -64), (190, 36), (150, 50), (118, 34)], -84, -120, 9, 5, step=20)); add('caliper', rod(146, -9, 33, -86, -150))
    for y in (57, -88): add('rubber', rod(158, y, 8.5, -20, -86)); add('bolt', rod(158, y, 6.5, -9.5 if y > 0 else -9.5, -30))
    for s in (1, -1): add('caliper', *cast(np.array([(140, 40), (176, 40), (172, 66), (146, 68)][::1])*[1, s]+[0, -15], -24, -84, 4, 2, step=20))
    add('pad', *pads(113, 172, -26, 15, -33.7, 36.)); add('steel', *[L.slab(L.rnd(np.array([(150, y-5), (171, y-5), (171, y+5), (150, y+5)], float), 2, 3), 6.0, 2, .4, 2) for y in ()]); return O
def base_r():
    O = disc(165., 111., -38., 20., 6.5, 90., holes=20); add = lambda k, *d: O.setdefault(k, []).extend(d); out = [(-107, 55), (-150, 74), (-159, 66), (-173, 50), (-184, 20), (-187, -10), (-184, -45), (-174, -60), (-163, -53), (-160, -42), (-140, -40), (-128, -20), (-124, 10), (-117, 40)]
    add('caliper', *cast(out, 0., -19.5, 5, 3.6, lambda x, y: -1.8*((y-7)/60)**2-.005*np.clip(-160-x, 0, 99)**2)); add('caliper', *cast([(-169, 46), (-181, 20), (-184, -10), (-181, -40), (-169, -44)], -6, -80, 3, 2, step=20)); add('caliper', *cast([(-114, 44), (-150, 60), (-181, 20), (-184, -10), (-181, -40), (-120, -36)], -72, -100, 8, 4, step=20)); add('caliper', rod(-146, 4, 27, -80, -130)); add('rim_dark', rod(-150, -34, 26, -84, -165))
    for y in (64, -50): add('rubber', rod(-157 if y > 0 else -168, y, 7.5, -24, -80))
    add('pad', *pads(114, 163, 163, 197, -38., 20.)); return O
def body_m(c, R, Ro, zf, th, z1, a0, a1, w0, w1):
    """суппорт M: сплошная оболочка по дуге вокруг диска, вырез над колодками, знак M; c: 0 справа от оси, 180 слева"""
    O = {}; add = lambda k, *d: O.setdefault(k, []).extend(d); arc = lambda r, a, b, n=22: pol(np.full(n, r), np.linspace(a, b, n)); e = 16 if c else 0
    ri, rw = Ro-79, Ro-47; out = np.vstack([arc(ri+6, a0+1, w0-3, 8), arc(rw, w0, w1, 14), arc(ri+6, w1+3, a1-1, 8), arc(ri+32, a1+1.5, a1+1.5, 1), arc(Ro-16, a1+.8, a1+.8, 1), arc(Ro, a1-3, a0+3, 30), arc(Ro-16, a0-.8, a0-.8, 1), arc(ri+32, a0-1.5, a0-1.5, 1)]); mid = (a0+a1)/2
    def f(x, y):
        r, a = np.hypot(x, y), np.degrees(np.arctan2(y, x)); b = sum(np.exp(-(((r-(ri+30))/23)**2+((a-q)*np.pi/180*r/27)**2)**1.4) for q in (mid-30, mid+30)); return 3.6*b-.0085*np.clip(r-(Ro-34), 0, 99)**2-3.*(np.abs(a-mid)/50)**4
    turn = lambda D: D
    if c: turn = lambda D: dict(D, P=D['P']*[-1, -1, 1], N=D['N']*[-1, -1, 1])
    q = out[::-1] if L.area2(out) < 0 else out; add('caliper_m', *[turn(d) for d in cast(q, z1, zf+17.6, 6, 6., f, 5.)]); add('caliper_m', *[turn(d) for d in cast(q, zf-th-18, zf-th-46, 6, 3., None, 24.)])
    for a, b in ((a0+7, w0-1), (w1+1, a1-7), ((w0+w1)/2-3.2, (w0+w1)/2+3.2)): add('caliper_m', *[turn(d) for d in cast(np.vstack([arc(Ro-1.2, a, b, 12), arc(R+3.5, b, a, 12)]), z1-7, zf-th-40, 2, 1., None, 24.)])
    for a in (w0+4.5, w1-4.5): x, y = pol(rw-9, a)[0]; add('steel', turn(rod(x, y, 3.4, z1-9, zf-th-20)))                       # штифты колодок
    add('steel', *[turn(L.slab(L.rnd(np.vstack([pol(rw-17, w0+3), pol(rw-17, w1-3), pol(rw-3, w1-3), pol(rw-3, w0+3)]), 3, 3), z1-13, z1-14, .3, 1))])
    xc, yc = pol(Ro-22, mid-8)[0]*(-1 if c else 1)
    for right in (0, 1):                                        # знак верхом к ступице; справа не зеркальный, а поставлен заново
        sx = -1 if right else 1; h = lambda x, y: z1+f(x*sx*(-1 if c else 1), y*(-1 if c else 1))+.02; X, t = xc*sx, -np.sign(xc*sx)
        for k, D in emblem.mlogo(19., .25, .05).items(): add(k+('/R' if right else '/L'), L.warp(L.subdiv(D, 3), lambda P: (lambda u, v: np.c_[u, v, P[:, 2]+h(u, v)])(P[:, 1]*t+X, -P[:, 0]*t+yc), 2e-2))
    add('pad', *[turn(d) for d in pads(ri-6, R-2, mid-27, mid+27, zf, th)]); return O
def m_f(): return merge(disc(197.5, 98., -33.4, 36., 11., 82., rivets=20, n=144), body_m(0, 197.5, 220., -33.4, 36., 13., -45, 57, -16, 12))
def m_r(): return merge(disc(185., 111., -38., 24., 8., 90., holes=20, n=144), body_m(180, 185., 206., -38., 24., 4., -38, 38, -13, 13))
def merge(*S):
    O = {}
    for s in S: [O.setdefault(k, []).extend(v) for k, v in s.items()]
    return O
def make(O, name, F, R):
    for ax, f in (('F', F), ('R', R)):
        S = f()
        for left in (True, False):
            n = f'{name}_{ax}{"L" if left else "R"}'; O.piv[n] = (alloy.AX[ax][0], (-1 if left else 1)*alloy.AX[ax][1], alloy.HZ)
            for k, v in S.items():
                k, side = (k.split('/')+[None])[:2]
                if side and side != ('L' if left else 'R'): continue
                for D in v:
                    fix = k in ('caliper', 'caliper_m', 'pad', 'rubber', 'bolt')
                    if not left and (fix or k in ('steel', 'rim_dark')): D = L.mirror(D, 0)       # справа суппорт с другой стороны, если смотреть снаружи
                    O.add(n, k, alloy.place(D, ax, left, FACE[ax]))
def base(car, O, ic): make(O, 'Brake', base_f, base_r)
def m(car, O, ic): make(O, 'BrakeM', m_f, m_r)
