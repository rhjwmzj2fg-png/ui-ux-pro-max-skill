"""Lettering as polygons: font outlines and the stroke-built bezel numerals; printing and engraving."""
import math, os, functools
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, LineString, MultiPolygon, Point
from shapely.ops import unary_union
from shapely import affinity
from cadkit import Mesh, DEG, TAU
from plate import cap, rounded, simplify_ring

# the three font files the lettering is cut from (see README.md); WATCH_FONTS points at their folder
FD = os.environ.get('WATCH_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'))
FONTS = {'inter': os.path.join(FD, 'Inter.woff2'), 'cormorant': os.path.join(FD, 'CormorantGaramond.woff2'), 'cormorant-i': os.path.join(FD, 'CormorantGaramond-Italic.woff2')}


@functools.lru_cache(None)
def font(name, wght):
    f = TTFont(FONTS[name])
    if 'fvar' in f:
        ax = {a.axisTag: a.defaultValue for a in f['fvar'].axes}
        ax['wght'] = wght
        f = instancer.instantiateVariableFont(f, ax)
    return f


def _flatten(rec, step):
    rings, cur = [], []
    def bez(p, n):
        t = np.linspace(0, 1, n + 1)[1:, None]
        p = [np.array(q, float) for q in p]
        if len(p) == 3:
            return (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2]
        return (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]
    for op, a in rec:
        if op == 'moveTo': cur = [np.array(a[0], float)]
        elif op == 'lineTo': cur.append(np.array(a[0], float))
        elif op == 'qCurveTo':
            pts = list(a)
            for i in range(len(pts) - 1):
                c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else tuple((np.array(pts[i]) + np.array(pts[i + 1])) / 2)
                cur.extend(bez([cur[-1], c, e], step))
        elif op == 'curveTo': cur.extend(bez([cur[-1], *a], step))
        elif op in ('closePath', 'endPath'): rings.append(np.array(cur))
    return rings


def text(s, height, name='inter', wght=600, track=0.0, step=4, ref='H', skew=0.0):
    """polygons of a line of text, cap height = height mm, centred on x, baseline y = 0"""
    f = font(name, wght); gs = f.getGlyphSet(); cm = f.getBestCmap()
    b = DecomposingRecordingPen(gs); gs[cm[ord(ref)]].draw(b)
    H = max(p[1] for _, a in b.value for p in a)
    k = height / H
    x, out = 0.0, []
    for ch in s:
        g = gs[cm[ord(ch)]]
        pen = DecomposingRecordingPen(gs); g.draw(pen)
        rings = [r for r in _flatten(pen.value, step) if len(r) > 2]
        # outer contours run one way, holes the other: overlapping strokes of a glyph add up instead of cancelling
        area = lambda r: 0.5 * np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1])
        shape = None
        if rings:
            sg = np.sign(area(max(rings, key=lambda r: abs(area(r)))))
            shape = unary_union([Polygon(r).buffer(0) for r in rings if area(r) * sg > 0]).difference(unary_union([Polygon(r).buffer(0) for r in rings if area(r) * sg < 0]))
        if shape is not None:
            out.append(affinity.translate(shape, x, 0))
        x += g.width + track * H
    x -= track * H
    u = unary_union(out)
    u = affinity.scale(affinity.translate(u, -x / 2, 0), k, k, origin=(0, 0))
    if skew:
        u = affinity.skew(u, xs=skew, origin=(0, 0))
    return u.simplify(height * .007)


def bend(poly, r, top_out=True):
    """wrap a line of text around the circle r (baseline on the circle), centred at the top"""
    from shapely import transform, segmentize
    poly = segmentize(poly, .25)
    if top_out:
        return transform(poly, lambda c: np.c_[(r + c[:, 1]) * np.sin(c[:, 0] / r), (r + c[:, 1]) * np.cos(c[:, 0] / r)])
    return transform(poly, lambda c: np.c_[(r - c[:, 1]) * np.sin(c[:, 0] / r), -(r - c[:, 1]) * np.cos(c[:, 0] / r)])


# ---------------------------------------------------------------- bezel numerals: plain strokes with softly rounded corners
STROKES = {
    '0': [[(-.70, 0), (-.70, 1.345), (.70, 1.345), (.70, -1.345), (-.70, -1.345), (-.70, .01)]],
    '1': [[(0, -1.55), (0, 1.55)]],
    '2': [[(-.70, .84), (-.70, 1.345), (.70, 1.345), (.70, .52), (-.62, -1.345), (.905, -1.345)]],
    '3': [[(-.70, .84), (-.70, 1.345), (.70, 1.345), (.70, -1.345), (-.70, -1.345), (-.70, -.84)], [(.70, 0), (-.18, 0)]],
    '4': [[(.36, -1.55), (.36, 1.42), (-.76, -.66), (.905, -.66)]],
    '5': [[(.80, 1.345), (-.60, 1.345), (-.60, -.16)], [(-.60, .10), (.70, .10), (.70, -1.345), (-.70, -1.345), (-.70, -.86)]],
}
W2 = .205


def bent(p, r):
    """a stroke path with its corners turned into arcs of radius r"""
    closed = np.allclose(p[0], p[-1]) or math.dist(p[0], p[-1]) < .02
    q = [np.array(x, float) for x in p]; out = [q[0]]
    for i in range(1, len(q) - 1):
        u = q[i - 1] - q[i]; v = q[i + 1] - q[i]; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv
        h = math.acos(np.clip(u @ v, -1, 1)) / 2; t = min(r / math.tan(h), lu * .45, lv * .45); R = t * math.tan(h)
        c = q[i] + (u + v) / np.linalg.norm(u + v) * R / math.sin(h); a = q[i] + u * t - c; b = q[i] + v * t - c; w = math.acos(np.clip(a @ b / R / R, -1, 1))
        out += [c + (a * math.sin((1 - k) * w) + b * math.sin(k * w)) / math.sin(w) for k in np.linspace(0, 1, 7)]
    return out + [q[-1]]


def digit(c):
    clip = Polygon([(-.905, -1.55), (.905, -1.55), (.905, 1.55), (-.905, 1.55)])
    ps = [bent(p, .02 if c == '4' else .2) if len(p) > 2 else p for p in STROKES[c]]
    s = unary_union([LineString(p).buffer(W2, cap_style=2, join_style=1, quad_segs=6) for p in ps]).intersection(clip)
    if c == '3': s = s.difference(Polygon([(1, .13), (.80, 0), (1, -.13)]))
    return rounded(s, .04, .03, q=3)


def numeral(txt, gap=.30, k=.93):
    ds = [digit(c) for c in txt]
    w = [d.bounds[2] - d.bounds[0] for d in ds]
    W = sum(w) + gap * (len(ds) - 1); x = -W / 2; out = []
    for d, wi in zip(ds, w):
        out.append(affinity.translate(d, x - d.bounds[0], 0)); x += wi + gap
    return affinity.scale(unary_union(out), k, k, origin=(0, 0))


# ---------------------------------------------------------------- putting art on a surface z(r)
def _place(m, z, slope):
    """lift flat pieces onto the cone z(r); slope = dz/dr"""
    out = Mesh()
    c = 1 / math.sqrt(1 + slope * slope)
    for k, (V, N, T) in m.prims.items():
        r = np.hypot(V[:, 0], V[:, 1]); e = V[:, :2] / np.maximum(r, 1e-6)[:, None]
        V2 = V.copy(); V2[:, 2] += z(r)
        N2 = N.copy()
        flat = np.abs(N[:, 2]) > .9
        N2[flat] = np.c_[-slope * c * e[flat] * np.sign(N[flat, 2])[:, None], c * np.sign(N[flat, 2])]
        out.add(k, V2, N2, T)
    return out


def walls(poly, z0, z1, mat, mesh, outward=True):
    """vertical walls of a polygon; outward: visible from outside (print) or from inside (engraving)"""
    for p in (poly.geoms if isinstance(poly, MultiPolygon) else [poly]):
        for k, r in enumerate([p.exterior, *p.interiors]):
            c = simplify_ring(r.coords, short=.003)
            a = 0.5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
            if (a > 0) != (k == 0): c = c[::-1]
            d = np.roll(c, -1, axis=0) - c; L = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
            n = np.c_[d[:, 1], -d[:, 0]] / L * (1 if outward else -1)
            q = np.roll(c, -1, axis=0); m = len(c)
            V = np.vstack([np.c_[c, np.full(m, z0)], np.c_[q, np.full(m, z0)], np.c_[q, np.full(m, z1)], np.c_[c, np.full(m, z1)]])
            N = np.tile(np.c_[n, np.zeros(m)], (4, 1)); i = np.arange(m)
            T = np.vstack([np.c_[i, i + m, i + 2 * m], np.c_[i, i + 2 * m, i + 3 * m]])
            f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
            w = np.einsum('ij,ij->i', f, N[T].sum(1)) < 0
            T[w] = T[w][:, ::-1]
            mesh.add(mat, V, N, T)


def norm_poly(p, short=.003):
    """the same vertex cleanup the walls use, so faces and walls share their edge points"""
    out = []
    for g in (p.geoms if isinstance(p, MultiPolygon) else [p]):
        if g.area < 1e-5: continue
        out.append(Polygon(simplify_ring(g.exterior.coords, short=short), [simplify_ring(i.coords, short=short) for i in g.interiors if Polygon(i).area > 1e-5]))
    return MultiPolygon(out)


def engrave(base, art, depth, mats, area=.35, z=lambda r: 0 * r, slope=0.0, up=True):
    """base face with the art sunk into it. mats: face, floor, wall"""
    m = Mesh()
    art = norm_poly(unary_union(art) if isinstance(art, (list, tuple)) else art)
    face = base.difference(art)
    for p in (face.geoms if isinstance(face, MultiPolygon) else [face]):
        if p.area > 1e-5: cap(p, 0, up, mats[0], m, area)
    s = -depth if up else depth
    for p in art.geoms: cap(p, s, up, mats[1], m, area)
    walls(art, min(0, s), max(0, s), mats[2], m, outward=False)
    return _place(m, z, slope)


def printed(art, h, mat, area=None, z=lambda r: 0 * r, slope=0.0):
    m = Mesh()
    art = norm_poly(unary_union(art) if isinstance(art, (list, tuple)) else art)
    for p in art.geoms: cap(p, h, True, mat, m, area)
    walls(art, 0, h, mat, m)
    return _place(m, z, slope)
