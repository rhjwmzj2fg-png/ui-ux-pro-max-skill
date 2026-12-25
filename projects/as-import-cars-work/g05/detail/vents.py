# Боковые дефлекторы: ламели, хромированная скоба, язычок, колёсико с рёбрами. Корпуса и серебристые рамки BMW остаются.
import numpy as np, lib as L
m = .001; TAKES = (588, 590, 613, 615, 617, 619, 623, 624, 594, 628, 637, 656, 657, 664, 667)
FR = L.F((.9435, .676, 1.048), (-.2, .974, .105), (-.6, -.1, .79)); FL = L.F((.9336, -.688, 1.0515), (.044, .993, -.105), (-.637, .109, .7635))
A = lambda *p: np.array(p, float)*m
def slat(a, b, w, h, d, tilt, r=None, hb=None):
    """ламель от a до b (u,v): лицо высотой h на глубине w, хорда d уходит назад и вверх под углом tilt"""
    hb = hb or h*.55; r = r or h*.42; p = L.rnd(np.array([(-h/2, 0), (h/2, 0), (hb/2, -d), (-hb/2, -d)]), [r, r, hb*.4, hb*.4], 6); t = np.radians(tilt); q = np.c_[p[:, 0]*np.cos(t)-p[:, 1]*np.sin(t), p[:, 0]*np.sin(t)+p[:, 1]*np.cos(t)]; return L.sweep(np.array([(*a, w), (*b, w)]), np.c_[-q[:, 0], q[:, 1]], (0, 0, 1), sharp=60)
def bar(P, w, h, t, r=None):
    """планка вдоль ломаной P (u,v): ширина h, толщина t"""
    P = np.asarray(P); return L.sweep(np.c_[P, np.full(len(P), w)], L.rect(h, t, r or min(h, t)*.42, seg=6), (0, 0, 1), sharp=60)
def one(O, side, S):
    fr = FR if side == 'R' else FL; put = (lambda D: L.put(D, fr)) if side == 'R' else (lambda D: L.put(L.mirror(D, 0), fr)); add = lambda mat, *D: O.add('Dash_Vents', mat, *[put(d) for d in D])
    s1, s2, p1, p2, s4, s3, dx, dy, well = S
    # колодец за ламелями
    o = L.ccw(A(*well)); n = len(o); R = [np.c_[L.inset(o, -.8*m), np.full(n, -1.2*m)], np.c_[o, np.full(n, -20*m)], np.c_[L.inset(o, 5*m), np.full(n, -46*m)]]; D = L.loft(R); c = np.r_[o.mean(0), -.02]; add('plastic_smooth', L.orient(D, c, False)); b = L.flat(L.inset(o, 5*m), -46*m); add('black', b)
    # тёмные ламели и хромированные кромки
    add('satin_dark', slat(A(*s1[0]), A(*s1[1]), -2.6*m, 3.0*m, 13*m, 34)); add('plastic_smooth', slat(A(s1[0][0]-14, s1[0][1]-.3), A(s1[0][0]-.6, s1[0][1]), -4.4*m, 2.0*m, 11*m, 34), slat(A(s3[0][0]-12, s3[0][1]+.4), A(s3[0][0]-.6, s3[0][1]), -4.4*m, 2.0*m, 11*m, 34)); tab0, tab1 = dx-24, dx+17
    add('satin_dark', slat(A(*s3[0]), A(tab0+3, s3[0][1]), -2.8*m, 2.8*m, 13*m, 34), slat(A(tab1, s3[1][1]+.2), A(*s3[1]), -2.8*m, 2.8*m, 13*m, 34))
    line = L.rnd(A(s2[1], s2[0], p1, p2, s4[0], s4[1]), [0, 60*m, 4.5*m, 7*m, 60*m, 0], 9); 
    def part(x0, x1, up): q = [p for p in line if x0 <= p[0]/m <= x1 and (p[1] > (p1[1]+p2[1])/2*m) == up]; return np.array(q)
    j2, j4 = s2[0][0], s4[0][0]; iu = np.array([p for p in line]); 
    add('chrome', bar(A(s2[1], (j2+.25, s2[0][1])), -1.5*m, 3.2*m, 2.6*m), bar(A((j4+.25, s4[0][1]), s4[1]), -1.5*m, 3.2*m, 2.6*m)); k0 = int(np.argmin(np.linalg.norm(iu-A(j2, s2[0][1]), axis=1))); k1 = int(np.argmin(np.linalg.norm(iu-A(j4, s4[0][1]), axis=1))); q = iu[k0+1:k1]; q = np.vstack([A(j2-.25, s2[0][1])[None], q[(q[:, 0] < (j2-.6)*m) | (q[:, 1] < s2[0][1]*m-2*m)], A(j4-.25, s4[0][1])[None]]); q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-5]]; add('chrome', bar(q, -1.5*m, 3.2*m, 2.6*m))
    add('plastic_smooth', slat(A(s2[0][0]-6, s2[0][1]), A(*s2[1]), -2.6*m, 2.7*m, 13*m, 34), slat(A(s4[0][0]-6, s4[0][1]), A(*s4[1]), -2.6*m, 2.7*m, 13*m, 34))
    # язычок
    t = np.array([(-23.6, -.2), (-12.6, .6), (10.4, .6), (18.4, -3.2), (18.9, -11), (16.4, -14.2), (-5.6, -14.4), (-12.6, -10.2), (-23.6, -6.7)])+[dx+2.3, dy]; add('satin_dark', L.slab(L.rnd(t*m, [2*m, 4*m, 3*m, 2.5*m, 2.5*m, 2*m, 3*m, 4*m, 2*m], 5), 4.2*m, -9*m, 1.5*m, 5)); a = np.array([(-12.5, -4.3), (14.2, -5.3), (12.6, -8.6), (-6.6, -8.6)])+[dx+2.3, dy]; a = L.rnd(a*m, [.8*m]*4, 4); add('chrome', L.slab(a, 4.55*m, 3.9*m, .25*m, 2, [L.inset(L.ccw(a), .75*m)])); add('piano', L.flat(L.inset(L.ccw(a), .7*m), 4.24*m))
def top(O, side):
    """верхняя часть: ламели над панелью и колёсико; координаты правого дефлектора, левый зеркальный"""
    f0 = FR; toL = lambda D: L.put(D, f0) if side == 'R' else L.put(L.warp(L.mirror(D, 0), lambda P: P+np.array([22.4, 8, 0])*m), FL); inv = lambda P: (np.asarray(P)-f0[0])@f0[1].T; add = lambda mat, *D: O.add('Dash_Vents', mat, *[toL(d) for d in D])
    for P in ([(.8659, .6500, 1.1276), (.8645, .6800, 1.1222), (.8625, .7120, 1.1168)], [(.8792, .6540, 1.1194), (.8770, .6860, 1.1142), (.8744, .7178, 1.1092)]):
        q = L.spline(inv(P), 14); n = L.unit(np.array([0, .33, .94])); add('plastic_smooth', L.sweep(q-n*5*m, L.rnd(np.array([(-1.1, -5), (1.1, -5), (1.1, 5), (-1.1, 5)])*m, .8*m, 4), n, sharp=60))
    c = inv((.9136, .7046, 1.0840)); w = L.F(c, (1, 0, 0), (0, .987, -.161)); r = 19*m; h = lambda D: L.put(D, w); ax = L.F((0, 0, -13.2*m), (0, 0, 1), (1, 0, 0))   # ось колеса вдоль v
    ring = lambda p: h(L.put(L.revolve(np.array(p)*m, 96, 40, -60, 60), ax)); add('chrome', ring([(16, 5.2), (18.6, 5.2), (19.2, 4.7), (19.3, 3.6), (18.9, 2.5), (18.2, 2.2), (17, 2.2)]), ring([(17, -3.4), (18.4, -3.4), (18.8, -3.7), (18.8, -4.3), (18.3, -4.7), (16, -4.7)])); add('piano', ring([(17.6, 2.3), (17.6, -3.5)])); 
    for i in range(-4, 5): a = np.radians(i*17.5); u = np.array([np.sin(a), 0, np.cos(a)]); g = L.F(np.array([0, -.55*m, -13.2*m])+u*17.4*m, (np.cos(a), 0, -np.sin(a)), (0, 1, 0)); add('chrome', h(L.put(L.slab(L.rect(3.4*m, 2.7*m, .9*m), 1.1*m, 0, .7*m, 4), g)))
    s = L.rect(29*m, 11.2*m, 2.2*m); add('black', h(L.put(L.flat(s, -.0004), L.F((0, .25*m, 0), (1, 0, 0), (0, 1, 0))))); add('piano', h(L.put(L.slab(L.inset(L.ccw(s), -1.1*m), .75*m, -1.5*m, .5*m, 4, [s]), L.F((0, .25*m, 0), (1, 0, 0), (0, 1, 0)))))
def main(car, O, ic):
    O.add('Dash_Vents', 'piano', car.smooth(588, 590, k=4))
    one(O, 'R', (((-57, 17), (71.4, 18.2)), ((-57.6, 5.6), (71.4, 5.0)), (-76.1, 6.4), (-64.6, -14.8), ((-48.6, -14.9), (70.4, -19.8)), ((-52, -5.5), (70, -7)), 0, 0, [(-86, 21), (-50, 24.5), (-20, 25.5), (20, 27), (66, 28.3), (71, 26), (71, -33), (20, -31), (-20, -27), (-50, -25), (-68, -20)]))
    one(O, 'L', (((-47, 19), (46, 22)), ((-48, 6.6), (48, 7.6)), (-66, 7), (-55, -16.6), ((-39, -18.2), (49, -21)), ((-43, -6.3), (49, -6.5)), 6.5, 1, [(-76, 26), (-50, 28.2), (-30, 29.7), (0, 32.5), (30, 36), (52, 36), (56, 30), (56, -36), (30, -34), (0, -33), (-30, -31), (-50, -29), (-66, -8)]))
    top(O, 'R'); top(O, 'L')
