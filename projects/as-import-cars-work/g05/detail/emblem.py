# Круглый шильдик и объёмные надписи: буквы как геометрия из контуров шрифта, чёткие при любом приближении.
import os, numpy as np, lib as L
m = .001; LIB = '/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'; HERE = os.path.dirname(os.path.abspath(__file__)); _F = {}
def glyphs(s, font='bold', n=5):
    """буквы строки: список (контур, [отверстия]) в долях высоты прописной, и общая ширина"""
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen; from shapely.geometry import Polygon; from shapely.ops import unary_union
    p = {'bold': LIB % 'Bold', 'regular': LIB % 'Regular'}.get(font) or os.path.join(HERE, 'fonts', font+'.woff2'); f = _F.setdefault(p, TTFont(p)); G = f.getGlyphSet(); cm = f.getBestCmap(); cap = getattr(f['OS/2'], 'sCapHeight', 0) or f['head'].unitsPerEm*.7; x = 0; out = []
    for ch in s:
        g = G[cm[ord(ch)]]; pen = DecomposingRecordingPen(G); g.draw(pen); C = []; c = []
        for op, a in pen.value:
            if op == 'moveTo': c = [a[0]]
            elif op == 'lineTo': c.append(a[0])
            elif op == 'qCurveTo':
                q = [c[-1]]+list(a); P = [q[0]]
                for i in range(1, len(q)-1): e = q[i+1] if i == len(q)-2 else ((q[i][0]+q[i+1][0])/2, (q[i][1]+q[i+1][1])/2); P.append((q[i], e))
                s0 = q[0]
                for ctl, e in P[1:]:
                    for t in np.linspace(0, 1, n+1)[1:]: c.append(((1-t)**2*s0[0]+2*t*(1-t)*ctl[0]+t*t*e[0], (1-t)**2*s0[1]+2*t*(1-t)*ctl[1]+t*t*e[1]))
                    s0 = e
            elif op == 'curveTo':
                p0 = c[-1]; p1, p2, p3 = a
                for t in np.linspace(0, 1, n+1)[1:]: c.append(tuple((1-t)**3*p0[k]+3*t*(1-t)**2*p1[k]+3*t*t*(1-t)*p2[k]+t**3*p3[k] for k in (0, 1)))
            elif op in ('closePath', 'endPath'):
                if len(c) > 2: C.append(np.array(c)/cap)
        pol = None
        for c in sorted(C, key=lambda q: -abs(L.area2(q))): q = Polygon(c).buffer(0); pol = q if pol is None else pol.symmetric_difference(q)
        if pol is not None:
            for q in (pol.geoms if hasattr(pol, 'geoms') else [pol]):
                if q.area > 1e-4: out.append((np.array(q.exterior.coords)[:-1]+[x, 0], [np.array(h.coords)[:-1]+[x, 0] for h in q.interiors]))
        x += g.width/cap
    return out, x
def text(s, h, z=.0004, font='bold', bev=.00012, sp=0., center=True, bend=None):
    """объёмная надпись высотой h; bend: радиус дуги, по которой стоят буквы"""
    D = []; x = 0
    for ch in s:
        if ch == ' ': x += .33+sp; continue
        G, w = glyphs(ch, font); D.append((G, x, w)); x += w+sp
    X = x-sp; out = []
    for G, x0, w in D:
        for o, hs in G:
            k = lambda q: (q+[x0-(X/2 if center else 0), -.5 if center else 0])*h; o = L.dedup(k(o)); hs = [L.dedup(k(q)) for q in hs]; out.append(L.slab(o, z, 0, bev, 2, hs))
    return L.cat(out)
def roundel(r, chrome='chrome', ring=36.4, thin=False):
    """шильдик радиусом r в плоскости (x,y), лицом к +z: {материал: деталь}; ring: внутренний край наружного ободка (из 41); thin: печатный знак на колпачке, внутренний ободок тоньше"""
    mm = r/41.; R = lambda p: L.revolve(np.array(p)*mm, 96, 30); T = {}
    w = (41-ring)/4.6; T[chrome] = [R([(ring, .3), (ring+.3*w, .3+.65*w), (ring+.9*w, .3+1.*w), (41-1.4*w, .3+1.*w), (41-.4*w, .3+.6*w), (41, 0), (41, -1.6)]), R([(23.5, .3), (23.6, .5), (23.8, .6), (24.1, .6), (24.3, .5), (24.4, .3)] if thin else [(22.2, .3), (22.4, .75), (22.9, .95), (23.5, .95), (24.0, .75), (24.2, .3)])]; qr = 23.6 if thin else 22.4
    T['roundel_black'] = [L.revolve(np.array([(24.0, .42), (30, .55), (ring+.1, .42)])*mm, 96, 30)]
    for i, c in enumerate(('roundel_white', 'roundel_blue', 'roundel_white', 'roundel_blue')):
        a = np.radians(np.linspace(90*i, 90*i+90, 25)); o = np.vstack([[0, 0], np.c_[np.cos(a), np.sin(a)]*qr])*mm; T.setdefault(c, []).append(L.warp(L.flat(o), lambda P: np.c_[P[:, :2], P[:, 2]+.55*mm*(1-(P[:, 0]**2+P[:, 1]**2)/(24*mm)**2)+.25*mm]))
    for a in (0, 90): f = L.F((0, 0, .45*mm), (np.cos(np.radians(a)), np.sin(np.radians(a)), 0), (-np.sin(np.radians(a)), np.cos(np.radians(a)), 0)); T[chrome].append(L.put(L.warp(L.slab(L.rect(2*qr*mm, (.45 if thin else .75)*mm), .42*mm, 0, .12*mm, 2), lambda P: np.c_[P[:, :2], P[:, 2]+.5*mm*(1-(P[:, 0]/(23*mm))**2)]), f))
    for ch, a in (('B', 50), ('M', 0), ('W', -50)):
        t = text(ch, 9.9*mm, 1.05*mm, 'bold', .2*mm); t['P'][..., 0] *= 1.12; q = np.radians(a); c = np.array([-np.sin(q), np.cos(q), 0]); y = t['P'][..., 1]; f = L.F(c*30.3*mm, (np.cos(q), np.sin(q), 0), c); T[chrome].append(L.put(t, f))
    return T
def mlogo(h, z=.3, bev=.05):
    """знак M высотой h: три наклонные полосы и буква; словарь материал -> деталь, середина в нуле"""
    k = .36; w = .30; o = .10; q = lambda p: L.dedup(np.array([((x+k*y)*h, y*h) for x, y in p]))
    M = [(0, 0), (.29, 0), (.29, .60), (.50, .17), (.66, .17), (.87, .60), (.87, 0), (1.16, 0), (1.16, 1), (.84, 1), (.58, .47), (.32, 1), (0, 1)]; x0 = 3*w+o; W = x0+1.16+k; R = {}
    for i, n in enumerate(('m_light', 'm_navy', 'm_red')): R[n] = L.slab(q([(i*w, 0), ((i+1)*w-.025, 0), ((i+1)*w-.025, 1), (i*w, 1)]), z, 0, bev, 2)
    R['m_white'] = L.slab(q([(x0+x, y) for x, y in M]), z, 0, bev, 2)
    for D in R.values(): D['P'] = D['P']-[W*h/2, h/2, 0]
    return R
