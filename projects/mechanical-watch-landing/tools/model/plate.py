"""Flat parts cut from a 2D outline with real bevels: bridges, wheels, hands, markers.
Outlines are shapely polygons; every edge gets a bevel facet (or a rounded one) and exact normals."""
import math
import numpy as np
import triangle as tri_
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity
from cadkit import Mesh, TAU, DEG


def circle(x, y, r, n=None):
    n = n or max(24, int(18 * math.sqrt(max(r, .05)) * 2.4))
    a = np.arange(n) / n * TAU
    return Polygon(np.c_[x + r * np.cos(a), y + r * np.sin(a)])


def arc_pts(x, y, r, a0, a1, step=2.0):
    n = max(2, int(math.ceil(abs(a1 - a0) / step)))
    a = np.linspace(a0, a1, n + 1) * DEG
    return np.c_[x + r * np.cos(a), y + r * np.sin(a)]


def rounded(p, convex=0.0, concave=0.0, q=6):
    """round outward corners with radius `convex`, inward ones with `concave`"""
    if concave:
        p = p.buffer(concave, join_style=2, mitre_limit=12).buffer(-concave, quad_segs=q)
    if convex:
        p = p.buffer(-convex, join_style=2, mitre_limit=12).buffer(convex, quad_segs=q)
    return p


def simplify_ring(c, tol=2e-4, short=0.004):
    c = np.asarray(c)[:, :2]
    if np.allclose(c[0], c[-1]):
        c = c[:-1]
    keep = [0]
    for i in range(1, len(c)):
        if np.hypot(*(c[i] - c[keep[-1]])) > short:
            keep.append(i)
    if np.hypot(*(c[keep[-1]] - c[keep[0]])) < short and len(keep) > 3:
        keep.pop()
    return c[keep]


def ring_frames(P, hard):
    """P: closed ring with the material on its left. Per corner: is it hard, the inset direction (scaled so an
    inset by d keeps every edge parallel), and the edge normals pointing out of the material"""
    n = len(P)
    e = np.roll(P, -1, axis=0) - P
    e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-12)
    out = np.c_[e[:, 1], -e[:, 0]]          # normal of edge i (i -> i+1), out of the material
    prev = np.roll(out, 1, axis=0)
    m = out + prev
    L = np.linalg.norm(m, axis=1, keepdims=True)
    m = m / np.maximum(L, 1e-9)
    k = 1 / np.maximum((m * out).sum(1), .25)
    is_hard = (out * prev).sum(1) < math.cos(hard * DEG)
    return -m * k[:, None], m, out, prev, is_hard


def inset_ring(c, ins, d):
    """parallel inset by d; edges that would turn inside out collapse to a point"""
    p = c + ins * d
    if d <= 0:
        return p
    e0 = np.roll(c, -1, axis=0) - c
    for _ in range(40):
        q = np.roll(p, -1, axis=0)
        bad = np.nonzero((e0 * (q - p)).sum(1) < -1e-12)[0]
        if len(bad) == 0:
            break
        for i in bad:
            j = (i + 1) % len(p); m = (p[i] + p[j]) / 2
            p[i] = m; p[j] = m
    return p


def tidy(c, eps=1e-6):
    d = np.linalg.norm(c - np.roll(c, 1, axis=0), axis=1)
    return c[d > eps] if (d > eps).sum() > 2 else c


def cap(poly, z, up, mat, mesh, area=None, q=22):
    """triangulated face of a polygon with holes; boundary points stay as they are"""
    if not poly.is_valid:   # the inset closed a narrow web: the triangulator would crash on it
        from shapely.validation import explain_validity
        raise ValueError('cap: ' + explain_validity(poly) + f' area {poly.area:.3f}')
    vs, segs, holes = [], [], []
    for r in [poly.exterior, *poly.interiors]:
        c = np.asarray(r.coords)[:-1, :2]
        o = len(vs)
        vs.extend(c.tolist()); segs.extend([[o + i, o + (i + 1) % len(c)] for i in range(len(c))])
    for r in poly.interiors:
        holes.append(list(Polygon(r).representative_point().coords[0]))
    d = dict(vertices=np.array(vs), segments=np.array(segs))
    if holes:
        d['holes'] = np.array(holes)
    opt = 'pYYQ' + (f'q{q}a{area:.5f}' if area else '')
    t = tri_.triangulate(d, opt)
    V = np.c_[t['vertices'], np.full(len(t['vertices']), z)]
    T = np.array(t['triangles'])
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    ccw = np.cross(b - a, c - a)[:, 2] > 0
    T[ccw != up] = T[ccw != up][:, ::-1]
    N = np.tile([0, 0, 1.0 if up else -1.0], (len(V), 1))
    mesh.add(mat, V, N, T)


def bevel_extrude(poly, z0, z1, top=(0.0, 0.0), bot=(0.0, 0.0), mats=('top', 'side', 'bevel', 'side'), hard=28, segs=1, area=None, caps=(True, True), mesh=None, outer=None):
    """poly from z0 to z1. top/bot: (width, height) of the bevel. mats: top face, walls, bevels, bottom face.
    segs > 1 rounds the bevel. area: largest triangle of the faces, mm2.
    outer: (ring, inset ring, inset ring below) for outlines too fine for a parallel inset, such as teeth"""
    mesh = mesh if mesh is not None else Mesh()
    polys = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    for pg in polys:
        if pg.is_empty or pg.area < 1e-6:
            continue
        rings = []
        for k, r in enumerate([pg.exterior, *pg.interiors]):
            c = simplify_ring(r.coords)
            if len(c) < 3:
                continue
            a = 0.5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
            if (a > 0) != (k == 0):
                c = c[::-1]
            rings.append(c)
        tops, bots = [], []
        if outer is not None:
            c0, c1, c2 = outer
            rings = rings[1:]
            zs = [(c2, z0, c0, z0 + bot[1], mats[2]), (c0, z0 + bot[1], c0, z1 - top[1], mats[1]), (c0, z1 - top[1], c1, z1, mats[2])]
            n = len(c0)
            for a, za, b, zb, mat in zs:
                if zb - za < 1e-6: continue
                an, bn = np.roll(a, -1, axis=0), np.roll(b, -1, axis=0)
                V = np.vstack([np.c_[a, np.full(n, za)], np.c_[an, np.full(n, za)], np.c_[bn, np.full(n, zb)], np.c_[b, np.full(n, zb)]])
                i = np.arange(n)
                f = np.cross(V[i + n] - V[i], V[i + 2 * n] - V[i]) + np.cross(V[i + 2 * n] - V[i], V[i + 3 * n] - V[i])
                f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
                mesh.add(mat, V, np.tile(f, (4, 1)), np.vstack([np.c_[i, i + n, i + 2 * n], np.c_[i, i + 2 * n, i + 3 * n]]))
            tops.append(c1); bots.append(c2)
        for c in rings:
            ins, m, out, prev, is_hard = ring_frames(c, hard)
            n = len(c)
            # wall profile: list of (inset, z, normal lean 0 = wall .. 1 = flat up/down)
            prof = []
            bw, bh = bot; tw, th = top
            strips = []
            if bw > 0:
                strips.append(([(bw * (1 - math.sin(t)), z0 + bh * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, segs + 1)] if segs > 1 else [(bw, z0), (0, z0 + bh)], mats[2], -1))
            zl, zh = z0 + (bh if bw > 0 else 0), z1 - (th if tw > 0 else 0)
            if zh - zl > 1e-6:
                strips.append(([(0, zl), (0, zh)], mats[1], 0))
            if tw > 0:
                strips.append(([(tw * (1 - math.cos(t)), zh + th * math.sin(t)) for t in np.linspace(0, math.pi / 2, segs + 1)] if segs > 1 else [(0, zh), (tw, z1)], mats[2], 1))
            for pts, mat, _ in strips:
                pts = np.array(pts)
                dd = np.diff(pts, axis=0)
                fl = np.c_[dd[:, 1], dd[:, 0]]     # (outward, up) normal of each segment: inset grows inwards
                fl /= np.linalg.norm(fl, axis=1, keepdims=True)
                if segs > 1 and len(pts) > 2:
                    vn = np.vstack([fl[:1], fl[:-1] + fl[1:], fl[-1:]]); vn /= np.linalg.norm(vn, axis=1, keepdims=True)
                for s in range(len(pts) - 1):
                    n0, n1 = (vn[s], vn[s + 1]) if (segs > 1 and len(pts) > 2) else (fl[s], fl[s])
                    # corners: soft ones share one normal, hard ones get one per side
                    A = np.where(is_hard[:, None], out, m)                       # normal at the start of edge i
                    B = np.where(np.roll(is_hard, -1)[:, None], out, np.roll(m, -1, axis=0))   # at its end
                    p0a = inset_ring(c, ins, pts[s, 0]); p1a = inset_ring(c, ins, pts[s + 1, 0])
                    p0b, p1b = np.roll(p0a, -1, axis=0), np.roll(p1a, -1, axis=0)
                    def V3(p, z): return np.c_[p, np.full(n, z)]
                    V = np.vstack([V3(p0a, pts[s, 1]), V3(p0b, pts[s, 1]), V3(p1b, pts[s + 1, 1]), V3(p1a, pts[s + 1, 1])])
                    def N3(h, q):
                        h = h / np.maximum(np.linalg.norm(h, axis=1, keepdims=True), 1e-9)
                        return np.c_[h * q[0], np.full(n, q[1])]
                    N = np.vstack([N3(A, n0), N3(B, n0), N3(B, n1), N3(A, n1)])
                    i = np.arange(n)
                    T = np.vstack([np.c_[i, i + n, i + 2 * n], np.c_[i, i + 2 * n, i + 3 * n]])
                    mesh.add(mat, V, N, T)
            tops.append(tidy(inset_ring(c, ins, tw))); bots.append(tidy(inset_ring(c, ins, bw)))
        if caps[0]:
            cap(Polygon(tops[0], tops[1:]), z1, True, mats[0], mesh, area)
        if caps[1]:
            cap(Polygon(bots[0], bots[1:]), z0, False, mats[3], mesh, area)
    return mesh


def lathe(profile, mats, n=96, hard=28, close=False):
    """profile [(r, z)] with the material on its left when walked; one material per segment (or one for all)"""
    P = np.array(profile, float)
    k = len(P) if close else len(P) - 1
    if isinstance(mats, str):
        mats = [mats] * k
    mesh = Mesh()
    seg = []
    for i in range(k):
        a, b = P[i], P[(i + 1) % len(P)]
        d = (b - a) / max(np.linalg.norm(b - a), 1e-12)
        seg.append(np.array([d[1], -d[0]]))
    for i in range(k):
        a, b = P[i], P[(i + 1) % len(P)]
        if np.linalg.norm(b - a) < 1e-9 or mats[i] is None:
            continue
        def corner(j0, j1):
            if j0 < 0 or j1 >= k:
                if not close:
                    return None
            m, o = seg[j0 % k], seg[j1 % k]
            return (m + o) / np.linalg.norm(m + o) if m @ o > math.cos(hard * DEG) else None
        na = corner(i - 1, i); nb = corner(i, i + 1)
        na = seg[i] if na is None else na; nb = seg[i] if nb is None else nb
        th = np.arange(n + 1) / n * TAU
        cs = np.c_[np.cos(th), np.sin(th)]; cs[-1] = cs[0]
        V = np.vstack([np.c_[cs * a[0], np.full(n + 1, a[1])], np.c_[cs * b[0], np.full(n + 1, b[1])]])
        N = np.vstack([np.c_[cs * na[0], np.full(n + 1, na[1])], np.c_[cs * nb[0], np.full(n + 1, nb[1])]])
        j = np.arange(n)
        T = []
        if a[0] > 1e-9: T.append(np.c_[j, j + 1, j + n + 1])
        if b[0] > 1e-9: T.append(np.c_[j + 1, j + n + 2, j + n + 1])
        T = np.vstack(T)
        f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        w = np.einsum('ij,ij->i', f, N[T].sum(1)) < 0
        T[w] = T[w][:, ::-1]
        mesh.add(mats[i], V, N, T)
    return mesh
