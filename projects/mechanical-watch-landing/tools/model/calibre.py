"""Hand-wound calibre by the dimensions of the 6497. Space (u, v, w): seen from the back, w towards the viewer,
w = 0 is the top of the main plate. Every moving part sits on its own axis."""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union, split
from shapely import affinity
from cadkit import *
from plate import *
from letters import text, bend, engrave, walls, norm_poly, _place

P = dict(barrel=(-6.8, 5.6), centre=(0, 0), third=(5.66, -.69), fourth=(8.2, -5.9), escape=(4.6, -9.4), pallet=(1.0, -10.2), balance=(-4.0, -10.0), crown=(-13.43, -.48))
R_PLATE, R_BR = 18.3, 17.95
W_BR0, W_BR1 = 1.9, 3.1
pol = lambda r, a, c=(0, 0): (c[0] + r * math.cos(a * DEG), c[1] + r * math.sin(a * DEG))


def curve(pts, n=14):
    """Catmull-Rom through the points"""
    P_ = np.array([2 * np.array(pts[0]) - pts[1], *pts, 2 * np.array(pts[-1]) - pts[-2]], float); out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1:i + 3]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return np.vstack([*out, P_[-2]])


def strip(pts, widths):
    """a band along a path with a changing width"""
    p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.c_[-d[:, 1], d[:, 0]]; w = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(widths)), widths)[:, None] / 2
    return Polygon(np.vstack([p + n * w, (p - n * w)[::-1]])).buffer(0)


# ---------------------------------------------------------------- small hardware
def screw(r=1.02, h=.5, slot=.25, mat='blue'):
    """a flat polished head with a bevel and a slot; its seat is at z = 0, the shank below"""
    m = Mesh()
    bv = min(.1, r * .1)
    head = rounded(circle(0, 0, r, 44).difference(box(-3, -slot / 2, 3, slot / 2)), bv + .03)
    bevel_extrude(head, 0, h, top=(bv, bv), mats=(mat,) * 4, mesh=m, caps=(True, False), hard=20)
    cap(circle(0, 0, r - .02, 32), h * .42, True, 'slot', m)
    m.merge(lathe([(r * .52, -1.5), (r * .52, 0)][::-1], 'steel', 20))
    return m


def jewel(r=.72, chaton=0, z=0, hole=.13):
    """a pierced ruby with an oil sink; chaton: width of a gold setting"""
    p = [(hole, z - .12), (r * .52, z), (r, z)]
    m = lathe([(hole, z - .5), (hole, z - .1), (hole + .02, z - .09), (r * .62, z + .012), (r - .05, z + .012), (r, z - .03)][::-1], 'ruby', 40, hard=50)
    m.merge(lathe([(.0, z - .16), (hole + .01, z - .16)][::-1], 'steel', 12))
    if chaton:
        a, b = r, r + chaton
        m.merge(lathe([(a, z - .04), (a + .05, z + .03), (b - .07, z + .03), (b, z - .04)][::-1], 'gold', 48, hard=20))
    return m


def gear_ring(r, n, h, inset=0.0):
    """points of a toothed rim with rounded cycloid-like teeth; inset: the same points for a bevelled face"""
    d = TAU / n; pts = []
    e = min(inset / (r * d), .05)
    for k in range(n):
        for f, q in ((-.27, 0), (-.215, .62), (-.07, 1), (.07, 1), (.215, .62), (.27, 0)):
            a = (k + f - math.copysign(min(e, abs(f) * .8), f)) * d; q = r - h + h * q - inset
            pts.append((q * math.cos(a), q * math.sin(a)))
    return np.array(pts)


def gear(r, n, h):
    return Polygon(gear_ring(r, n, h))


def gear_body(r, n, h, holes, w0, w1, bev, mats, bbot=.03, area=None):
    p = Polygon(gear_ring(r, n, h), [np.array(g.exterior.coords)[:-1] for g in holes])
    return bevel_extrude(p, w0, w1, top=(bev, bev), bot=(bbot, bbot), mats=mats, hard=32, area=area, outer=(gear_ring(r, n, h), gear_ring(r, n, h, bev), gear_ring(r, n, h, bbot)))


def spokes(r_in, r_out, n, w0, w1, turn=0, fil=.16):
    """windows between the arms"""
    ringp = circle(0, 0, r_out, 144).difference(circle(0, 0, r_in, 64))
    arms = unary_union([affinity.rotate(Polygon([(0, -w0 / 2), (r_out + 1, -w1 / 2), (r_out + 1, w1 / 2), (0, w0 / 2)]), turn + 360 * k / n, origin=(0, 0)) for k in range(n)])
    return [rounded(g, fil) for g in ringp.difference(arms).geoms]


def wheel(r, n, w, t, rim=.62, hub=.95, arms=5, mat='brass', tooth=None, bore=.3, arm=(.52, .40), bev=.05):
    tooth = tooth or 2.1 * math.pi * r / n * .42
    return gear_body(r, n, tooth, [*spokes(hub, r - tooth - rim, arms, *arm), circle(0, 0, bore, 24)], w - t / 2, w + t / 2, bev, (mat, mat, 'gold' if mat == 'brass' else mat, mat))


def pinion(r, n, w0, w1, arbor=(.24, .1, 1.9), z_piv=None):
    """steel leaves with an arbor through the wheel"""
    m = gear_body(r, n, r * .42, [], w0, w1, .05, ('steel',) * 4, .05)
    a, lo, hi = arbor
    m.merge(lathe([(0, lo), (a * .5, lo + .02), (a * .5, lo + .2), (a, lo + .24), (a, hi - .24), (a * .5, hi - .2), (a * .5, hi - .02), (0, hi)][::-1], 'steel', 20, hard=20))
    return m


# ---------------------------------------------------------------- outlines
def outlines():
    D = circle(0, 0, R_BR, 300)
    B = P['balance']
    open_ = circle(*B, 7.15, 160)
    cut = curve([(19.5, 5.9), (15.4, 4.7), (10.8, 4.75), (6.5, 4.35), (3.4, 2.4), (2.55, -.6), (1.35, -2.75), (-1.2, -4.1), (-3.5, -4.6)])
    groove = LineString(cut).buffer(.27, cap_style=2)
    whole = D.difference(open_).difference(groove)
    # window over the pallet fork and the escape wheel
    pal = unary_union([circle(.72, -10.6, 2.2, 80), strip(curve([(.6, -10.6), (.7, -12.4), (1.3, -14.6), (1.2, -19)]), [4.3, 4.0, 4.4, 5.4])])
    parts = sorted(whole.difference(pal).geoms, key=lambda g: -g.area)
    barrel = max(parts, key=lambda g: g.contains(Point(-6.8, 5.6)))
    train = max(parts, key=lambda g: g.contains(Point(8.2, -5.9)))
    # the barrel bridge ends before the balance cock's foot
    barrel = barrel.difference(Polygon([(-19, -5.6), (-11.4, -5.9), (-8, -8), (-8, -20), (-20, -20)]))
    barrel = rounded(max(barrel.geoms, key=lambda g: g.area) if isinstance(barrel, MultiPolygon) else barrel, .85, 0)
    train = rounded(max(train.geoms, key=lambda g: g.area) if isinstance(train, MultiPolygon) else train, .85, 0)
    # balance cock: a round head over the balance, a waisted neck, a wide foot at the rim
    F = 214
    foot = Polygon([*arc_pts(0, 0, R_BR, 213, 249, 2), *arc_pts(0, 0, 12.75, 249, 213, 2)])
    fx, fy = pol(14.4, 231)
    neck = strip(curve([(B[0] + .2, B[1] + .1), (-6.4, -11.05), (-8.2, -11.6), (fx - .1, fy + .1)]), [4.6, 3.7, 4.2, 6.2])
    cock = unary_union([circle(*B, 2.45, 96), neck, foot]).intersection(D)
    cock = rounded(cock, .6, .9)
    pb = unary_union([circle(1.0, -10.2, 1.05, 48), strip(curve([(1.0, -10.2), (.9, -12.2), (1.5, -14.3)]), [1.75, 1.5, 2.6]), circle(1.6, -14.5, 1.45, 48)])
    pb = rounded(pb, .4, .5)
    return dict(barrel=barrel, train=train, cock=cock, pallet=pb, groove=groove)


SCREWS = dict(barrel=[pol(16.1, 118), pol(16.1, 27), pol(16.0, 196.5)], train=[pol(15.9, -8), pol(15.9, -58)], cock=[pol(15.35, 227.5)], pallet=[(1.65, -14.55)])
PINS = dict(barrel=[pol(16.4, 100), pol(16.4, 40), (-14.9, -2.9)], train=[pol(16.3, 3.5), pol(16.2, -47)], cock=[pol(16.5, 244.5), pol(16.2, 218)])
SC_R = 1.02


def bridge(poly, w0, w1, holes, sinks, mesh, bev=.34, lettering=None, area=.8, face='bridge'):
    """holes: (x, y, r) pierced and countersunk; sinks: (x, y, r, depth) flat-bottomed seats"""
    cut = unary_union([circle(x, y, r, max(28, int(44 * r))) for x, y, r in holes] + [circle(x, y, r, max(32, int(40 * r))) for x, y, r, _ in sinks])
    body = poly.difference(cut)
    # the outer edge gets a wide bevel, the holes a narrower one
    outer = bevel_extrude(Polygon(poly.exterior), w0, w1, top=(bev, bev), bot=(.06, .06), mats=('x', 'bside', 'bevel', 'x'), caps=(False, False))
    mesh.merge(outer)
    hb = .15
    inset = Polygon(ring_inset(poly.exterior, bev))
    face_poly = inset.difference(unary_union([circle(x, y, r + hb, max(28, int(44 * r))) for x, y, r in holes] + [circle(x, y, r + hb, max(32, int(40 * r))) for x, y, r, _ in sinks]))
    if lettering is not None:
        mesh.merge(engrave(face_poly, lettering, .07, (face, 'gilt', 'gilt'), area).moved(trans(0, 0, w1)))
    else:
        cap(face_poly, w1, True, face, mesh, area)
    low = Polygon(ring_inset(poly.exterior, .06)).difference(unary_union([circle(x, y, r, max(28, int(44 * r))) for x, y, r in holes] + [circle(x, y, .62, 24) for x, y, r, _ in sinks]))
    cap(low, w0, False, 'bunder', mesh, None)
    for x, y, r in holes:
        n = max(28, int(44 * r))
        mesh.merge(lathe([(r, w0), (r, w1 - hb), (r + hb, w1)][::-1], ['bevel', 'bevel'], n).moved(trans(x, y, 0)))
    for x, y, r, d in sinks:
        n = max(32, int(40 * r))
        mesh.merge(lathe([(.62, w0), (.62, w1 - d), (r, w1 - d), (r, w1 - hb), (r + hb, w1)][::-1], ['bevel', 'bevel', 'sink', 'bside'], n).moved(trans(x, y, 0)))
    return mesh


def ring_inset(r, d):
    c = simplify_ring(r.coords)
    a = 0.5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
    if a < 0: c = c[::-1]
    return tidy(inset_ring(c, ring_frames(c, 28)[0], d))


def build_plate():
    m = Mesh()
    B = P['balance']
    outer = circle(0, 0, R_PLATE, 300)
    # pockets milled into the top: (polygon, depth)
    pockets = [(circle(*P['barrel'], 8.0, 140), .22), (circle(*B, 6.7, 130), .55), (rounded(box(-19.5, -1.75, -11.7, .85), .3).intersection(circle(0, 0, 20)), .75),
               (circle(*P['centre'], 1.5, 40), .2), (circle(*P['third'], 1.3, 40), .2), (circle(*P['fourth'], 1.3, 40), .2), (circle(*P['escape'], 2.75, 72), .25)]
    base = outer.buffer(0); taken = None; rest = []
    for p, d in pockets:
        q = p if taken is None else p.difference(taken.buffer(.12))
        q = max(q.geoms, key=lambda g: g.area) if isinstance(q, MultiPolygon) else q
        rest.append((q, d)); taken = q if taken is None else unary_union([taken, q])
    holes = [circle(x, y, .55, 24) for k in SCREWS for x, y in SCREWS[k]]
    inset = Polygon(ring_inset(outer.exterior, .3))
    face = inset.difference(taken).difference(unary_union(holes))
    for g in (face.geoms if isinstance(face, MultiPolygon) else [face]): cap(g, 0, True, 'plate', m, 1.0)
    jew = [(x, y) for x, y in (P['centre'], P['third'], P['fourth'], P['escape'], P['balance'], P['pallet'])]
    for q, d in rest:
        q = norm_poly(q)
        pl = q.difference(unary_union([circle(x, y, .72, 40) for x, y in jew] + [circle(x, y, .55, 24) for x, y in []]))
        for g in (pl.geoms if isinstance(pl, MultiPolygon) else [pl]): cap(g, -d, True, 'plate', m, 1.0)
        walls(q, -d, 0, 'bevel', m, outward=False)
    for x, y in (h for k in SCREWS for h in SCREWS[k]): m.merge(lathe([(.55, -1.2), (.55, 0)], 'slot', 24).moved(trans(x, y, 0))); 
    m.merge(lathe([(R_PLATE, -1.05), (R_PLATE, -.3), (R_PLATE - .3, 0)][::-1], ['bevel', 'bside'], 300))
    m.merge(lathe([(17.4, -1.4), (17.4, -1.05), (R_PLATE, -1.05)][::-1], 'bside', 300))
    dial_side(m)
    for (x, y), d in zip(jew[:5], (.2, .2, .2, .25, .55)): m.merge(jewel(.72, 0, -d + .01).moved(trans(x, y, 0)))
    m.merge(jewel(.72, 0, -.54).moved(trans(*P['pallet'], 0)))
    for k in PINS:
        for x, y in PINS[k]: m.merge(lathe([(.42, 0), (.42, .5), (.3, .62), (0, .62)][::-1], 'steel', 20).moved(trans(x, y, 0)))
    # winding stem with its pinion
    st = lathe([(0, 0), (.5, 0), (.5, 2.2), (.34, 2.3), (.34, 2.7), (.55, 2.8), (.55, 7.6), (0, 7.6)][::-1], 'steel', 28)
    st.merge(gear_body(1.12, 16, .3, [], 3.7, 5.0, .07, ('steel',) * 4, .07))
    m.merge(st.moved(trans(-11.8, -.48, .1) @ rot('y', -math.pi / 2)))
    return m


def dial_side(m):
    """what the dial covers: motion works in a milled recess, the setting parts by the stem, the lower jewels.
    The visible side looks towards -w, everything stays above w = -1.43 where the dial begins"""
    F, FL = -1.4, -.95
    flip = lambda x, y, w: trans(x, y, w) @ rot('x', math.pi)
    mx, my = pol(4.5, -118)
    works = rounded(unary_union([circle(0, 0, 4.4, 140), circle(mx, my, 4.12, 130)]), 0, .7)
    key = rounded(Polygon([(-16.3, -1.9), (-13.4, -3.3), (-9.6, -3.5), (-7.3, -2.2), (-7.0, 1.2), (-7.4, 5.4), (-10.2, 6.2), (-13.4, 5.2), (-16.0, 2.6)]), 1.1, .6)
    J = [P['third'], P['fourth'], P['escape'], P['pallet']]
    face = circle(0, 0, 17.4, 300).difference(unary_union([works, key, *[circle(x, y, .72, 40) for x, y in J], circle(*P['balance'], 1.05, 56)]))
    for g in (face.geoms if isinstance(face, MultiPolygon) else [face]): cap(g, F, False, 'plate', m, 1.0)
    for q in (works, key):
        q = norm_poly(q)
        for g in (q.geoms if isinstance(q, MultiPolygon) else [q]): cap(g, FL, False, 'plate', m, 1.0)
        walls(q, F, FL, 'bevel', m, outward=False)
    for x, y in J: m.merge(jewel(.72, 0, -.01).moved(flip(x, y, F)))
    b = lathe([(1.05, -.3), (1.05, .0), (.97, .025), (.80, .025), (.72, -.05)][::-1], 'gold', 56, hard=20)
    b.merge(lathe([(.70, -.09), (.52, -.03), (.3, .0), (0, .01)][::-1], 'ruby', 40, hard=60))
    m.merge(b.moved(flip(*P['balance'], F)))
    # hour wheel on its pipe, cannon pinion through it, minute wheel with its pinion
    hw = gear_body(3.8, 48, .34, [circle(0, 0, .60, 32)], -1.38, -1.18, .03, ('brass', 'brass', 'gold', 'brass'), .05)
    hw.merge(lathe([(.60, -.96), (.60, -1.41), (.92, -1.41), (.98, -1.38)], 'gold', 40, hard=20)); m.merge(hw)
    m.merge(lathe([(0, -2.55), (.40, -2.55), (.5, -2.45), (.5, -.95)][::-1], 'steel', 32, hard=20))
    mw = gear_body(3.6, 44, .34, [*spokes(1.0, 2.75, 4, .55, .42, 20), circle(0, 0, .2, 20)], -1.14, -.98, .03, ('gilt', 'brass', 'gold', 'gilt'), .05)
    mw.merge(gear_body(.72, 10, .3, [], -1.38, -1.14, .03, ('steel',) * 4, .04)); mw.merge(lathe([(0, -1.42), (.22, -1.42), (.26, -1.38)][::-1], 'steel', 20)); m.merge(mw.moved(trans(mx, my, 0)))
    # setting lever, yoke and its spring: bevelled steel, blued screws
    lever = rounded(unary_union([strip(curve([(-9.2, 4.5), (-11.3, 4.0), (-13.2, 2.5), (-14.3, .5)]), [1.9, 1.5, 1.2, .8]), circle(-9.2, 4.5, 1.15, 48)]), .12, .5)
    yoke = rounded(unary_union([strip(curve([(-8.6, -1.6), (-10.4, -2.35), (-12.4, -1.7), (-13.6, -.55)]), [1.7, 1.2, .85, .5]), circle(-8.6, -1.6, 1.0, 44)]), .1, .5)
    wire = strip(curve([(-8.3, 1.6), (-9.8, 1.9), (-11.4, 1.1), (-11.9, -.5), (-11.6, -1.5)]), [1.0, .42, .3, .24, .22])
    wire = rounded(unary_union([wire, circle(-8.3, 1.6, .8, 36)]), .08, .3)
    for q, t in ((lever, .24), (yoke, .24), (wire, .18)): bevel_extrude(q, FL - t, FL, bot=(.06, .06), mats=('bside', 'steel', 'bevel', 'bside'), mesh=m, caps=(False, True))
    for (x, y), r, t, a in (((-9.2, 4.5), .74, .24, .5), ((-8.6, -1.6), .66, .24, 2.0), ((-8.3, 1.6), .5, .18, 1.1)): m.merge(screw(r, .2, .19).moved(flip(x, y, FL - t) @ rot('z', a)))


def build_barrel():
    r = 7.6
    m = Mesh()
    m.merge(gear_body(r, 96, .42, [circle(0, 0, .8, 32)], .28, .72, .05, ('brass', 'brass', 'gold', 'brass'), .04))
    m.merge(lathe([(6.95, .7), (6.95, 1.62), (6.8, 1.78), (5.9, 1.78), (5.85, 1.7), (5.75, 1.7), (5.7, 1.78), (1.9, 1.78), (1.75, 1.66), (.8, 1.66)][::-1], ['brass', 'gold', 'brass', 'slot', 'slot', 'slot', 'brass', 'gold', 'brass'][::-1], 200))
    m.merge(lathe([(.8, 1.3), (.8, 2.6), (.66, 2.74), (0, 2.74)][::-1], 'steel', 32))
    return m


def build_wheels():
    out = {}
    c = wheel(4.85, 80, 1.42, .26, rim=.5, hub=1.15, arms=5); c.merge(pinion(1.02, 12, .15, 1.2, (.32, -.1, 3.05))); out['centre'] = c
    t = wheel(5.0, 75, .98, .24, rim=.46, hub=.95, arms=5); t.merge(pinion(.8, 10, 1.15, 1.85, (.24, -.1, 2.95))); out['third'] = t
    f = wheel(4.3, 72, .42, .22, rim=.42, hub=.85, arms=5); f.merge(pinion(.66, 10, .6, 1.3, (.22, -.1, 2.95))); out['fourth'] = f
    pts = []
    for k in range(15):
        for r, a in ((1.66, 0), (1.80, 4.6), (2.06, 7.2), (2.30, 8.8), (2.42, 12.6), (2.34, 13.1), (2.16, 11.6), (1.92, 11.4), (1.72, 13.6), (1.655, 18.5)):
            q = (k * 24 + a) * DEG; pts.append((r * math.cos(q), r * math.sin(q)))
    e = Polygon(pts).difference(unary_union([*spokes(.55, 1.36, 4, .3, .26, 45, .09), circle(0, 0, .2, 20)]))
    em = bevel_extrude(e, .8, 1.0, top=(.03, .03), bot=(.02, .02), mats=('steel',) * 4)
    em.merge(pinion(.5, 7, .3, .75, (.18, -.05, 2.95))); out['escape'] = em
    return out


def build_pallet():
    """fork on its own axis, lever along +u' towards the balance"""
    px, py = P['pallet']; ex, ey = P['escape']; bx, by = P['balance']
    ab = math.degrees(math.atan2(by - py, bx - px)); dist = math.hypot(bx - px, by - py)
    e2p = math.degrees(math.atan2(py - ey, px - ex))
    S = [np.array(pol(2.33, e2p + s * 32, (ex, ey))) - (px, py) for s in (-1, 1)]
    lever = strip([(0, 0), pol(1.6, ab), pol(3.3, ab)], [.86, .46, .40])
    horns = affinity.rotate(affinity.translate(unary_union([box(-.35, -.42, .62, .42)]).difference(box(.12, -.17, 1, .17)), 3.55, 0), ab, origin=(0, 0))
    arms = [strip(curve([(0, 0), tuple(s * .55 + np.array([-s[1], s[0]]) * (.13 if i else -.13)), tuple(s * .98)]), [.95, .56, .62]) for i, s in enumerate(S)]
    body = rounded(unary_union([lever, horns, *arms, circle(0, 0, .62, 40)]), .06, .16).difference(circle(0, 0, .16, 20))
    m = bevel_extrude(body, .8, 1.06, top=(.04, .04), bot=(.02, .02), mats=('steel',) * 4)
    for i, s in enumerate(S):
        a = e2p + (-1, 1)[i] * 32 + (8 if i else -8)
        st = affinity.translate(affinity.rotate(box(-.5, -.15, .42, .15), a, origin=(0, 0)), *s)
        bevel_extrude(st, .74, 1.14, top=(.03, .03), bot=(.03, .03), mats=('ruby',) * 4, mesh=m)
    m.merge(lathe([(0, -.05), (.08, -.03), (.08, .15), (.17, .2), (.17, 1.35), (.08, 1.4), (.08, 1.9), (0, 1.92)][::-1], 'steel', 18, hard=20))
    return m


def build_pallet_bridge(o):
    m = Mesh()
    x, y = SCREWS['pallet'][0]
    bridge(o['pallet'], 1.35, 1.98, [(*P['pallet'], .56)], [(x, y, .92, .22)], m, bev=.2, face='bridge', area=.4)
    m.merge(jewel(.55, 0, 1.97).moved(trans(*P['pallet'], 0)))
    m.merge(screw(.8, .36, .2).moved(trans(x, y, 1.77) @ rot('z', .7)))
    foot = circle(1.65, -14.55, 1.2, 40)
    bevel_extrude(foot, 0, 1.36, mats=('bunder', 'bside', 'bevel', 'bunder'), mesh=m, caps=(False, True))
    return m


def build_barrel_bridge(o):
    m = Mesh()
    sc = [(x, y, SC_R + .12, .42) for x, y in SCREWS['barrel']]
    holes = [(0, 0, .98), (*P['barrel'], 1.5)] + [(x, y, .44) for x, y in PINS['barrel']]
    t1 = bend(text('CALIBRE 6497', .98, 'cormorant', 600, .16), 13.4)
    t2 = bend(text('17 JEWELS', .98, 'cormorant', 600, .16), 11.75)
    let = affinity.rotate(unary_union([t1, t2]), -43, origin=(0, 0))
    bridge(o['barrel'], W_BR0, W_BR1, holes, sc, m, lettering=let)
    for (x, y), a in zip(SCREWS['barrel'], (.5, 1.9, 2.6)): m.merge(screw().moved(trans(x, y, W_BR1 - .42) @ rot('z', a)))
    for x, y in PINS['barrel']: m.merge(lathe([(.42, W_BR1 - .3), (.42, W_BR1 - .06), (.34, W_BR1 + .02), (0, W_BR1 + .02)][::-1], 'steel', 20).moved(trans(x, y, 0)))
    m.merge(jewel(.68, .3, W_BR1 - .02).moved(trans(0, 0, 0)))
    # feet at the rim, inside the bridge outline
    rim = circle(0, 0, R_BR - .35, 200).difference(circle(0, 0, 15.1, 160))
    for a0, a1 in ((100, 137), (8, 48), (186, 200)):
        sec = Polygon([(0, 0), *[pol(30, a) for a in np.linspace(a0, a1, 12)]])
        f = rim.intersection(sec).intersection(o['barrel'].buffer(-.3))
        f = max(f.geoms, key=lambda g: g.area) if isinstance(f, MultiPolygon) else f
        bevel_extrude(rounded(f, .3), 0, W_BR0 + .01, mats=('bunder', 'bside', 'bevel', 'bunder'), mesh=m, caps=(False, True))
    # ratchet wheel, crown wheel, click
    rx, ry = P['barrel']
    r_ = gear_body(6.2, 60, .5, [circle(0, 0, .9, 32)], W_BR1 + .03, W_BR1 + .43, .09, ('snail', 'steel', 'steel', 'steel'), area=.8)
    r_.merge(screw(1.75, .42, .34, 'blue').moved(trans(0, 0, W_BR1 + .43) @ rot('z', .35)))
    r_.merge(lathe([(2.35, W_BR1 + .432), (1.9, W_BR1 + .432)][::-1], 'steel', 60))
    m.merge(r_.moved(trans(rx, ry, 0)))
    cx, cy = P['crown']
    c_ = gear_body(2.85, 28, .48, [circle(0, 0, .6, 24)], W_BR1 + .03, W_BR1 + .43, .08, ('snail', 'steel', 'steel', 'steel'), area=.5)
    c_.merge(screw(1.15, .3, .26, 'steel').moved(trans(0, 0, W_BR1 + .43) @ rot('z', 1.2)))
    m.merge(c_.moved(trans(cx, cy, 0) @ rot('z', .06)))
    k = pol(7.55, 58, P['barrel'])
    beak = np.array(pol(6.0, 73, P['barrel'])) - k
    click = unary_union([circle(0, 0, .95, 40), strip([(0, 0), tuple(beak * .55), tuple(beak)], [1.5, .8, .22]), strip([(0, 0), (1.5, -.9)], [1.2, .5])])
    cl = bevel_extrude(rounded(click, .09, .3), W_BR1 + .02, W_BR1 + .40, top=(.07, .07), mats=('steel',) * 4)
    cl.merge(screw(.72, .26, .2, 'blue').moved(trans(0, 0, W_BR1 + .40) @ rot('z', 2.2)))
    m.merge(cl.moved(trans(*k, 0)))
    sp = strip(curve([pol(16.35, 82), pol(15.5, 76), pol(14.1, 72), pol(12.6, 75), (k[0] + 1.55, k[1] - .4)]), [.9, .3, .2, .17, .17])
    s_ = bevel_extrude(rounded(unary_union([sp, circle(*pol(16.1, 83), .72, 32)]), .05, .1), W_BR1 + .02, W_BR1 + .24, top=(.04, .04), mats=('steel',) * 4)
    s_.merge(screw(.55, .22, .17, 'blue').moved(trans(*pol(16.1, 83), W_BR1 + .24) @ rot('z', .3)))
    m.merge(s_)
    return m


def build_train_bridge(o):
    m = Mesh()
    sc = [(x, y, SC_R + .12, .42) for x, y in SCREWS['train']]
    J = [P['third'], P['fourth'], P['escape']]
    inside = [j for j in J if o['train'].buffer(-1.3).contains(Point(j))]
    print('train jewels inside', len(inside))
    holes = [(x, y, .98 if i < 2 else .9) for i, (x, y) in enumerate(J)] + [(x, y, .44) for x, y in PINS['train']]
    bridge(o['train'], W_BR0, W_BR1, holes, sc, m)
    for (x, y), a in zip(SCREWS['train'], (1.1, .2)): m.merge(screw().moved(trans(x, y, W_BR1 - .42) @ rot('z', a)))
    for x, y in PINS['train']: m.merge(lathe([(.42, W_BR1 - .3), (.42, W_BR1 - .06), (.34, W_BR1 + .02), (0, W_BR1 + .02)][::-1], 'steel', 20).moved(trans(x, y, 0)))
    for i, (x, y) in enumerate(J): m.merge(jewel(.68 if i < 2 else .62, .3 if i < 2 else .28, W_BR1 - .02).moved(trans(x, y, 0)))
    rim = circle(0, 0, R_BR - .35, 200).difference(circle(0, 0, 14.6, 160))
    sec = Polygon([(0, 0), *[pol(30, a) for a in np.linspace(-66, 9, 24)]])
    f = rim.intersection(sec).intersection(o['train'].buffer(-.3)); f = max(f.geoms, key=lambda g: g.area) if isinstance(f, MultiPolygon) else f
    f = f.difference(circle(*P['fourth'], 4.6, 60)); f = max(f.geoms, key=lambda g: g.area) if isinstance(f, MultiPolygon) else f
    bevel_extrude(rounded(f, .3), 0, W_BR0 + .01, mats=('bunder', 'bside', 'bevel', 'bunder'), mesh=m, caps=(False, True))
    return m


W_CK0, W_CK1 = 2.95, 3.6


def build_cock(o):
    m = Mesh(); B = P['balance']
    sx, sy = SCREWS['cock'][0]
    bridge(o['cock'], W_CK0, W_CK1, [(*B, 1.0)] + [(x, y, .42) for x, y in PINS['cock']], [(sx, sy, SC_R + .12, .34)], m, bev=.26, area=.4)
    m.merge(screw(1.02, .42).moved(trans(sx, sy, W_CK1 - .34) @ rot('z', .9)))
    for x, y in PINS['cock']: m.merge(lathe([(.4, W_CK1 - .3), (.4, W_CK1 - .06), (.32, W_CK1 + .02), (0, W_CK1 + .02)][::-1], 'steel', 20).moved(trans(x, y, 0)))
    ft = o['cock'].intersection(circle(0, 0, R_BR - .3, 200).difference(circle(0, 0, 13.1, 160))).buffer(-.25)
    ft = max(ft.geoms, key=lambda g: g.area) if isinstance(ft, MultiPolygon) else ft
    bevel_extrude(rounded(ft, .3), 0, W_CK0 + .01, mats=('bunder', 'bside', 'bevel', 'bunder'), mesh=m, caps=(False, True))
    # shock setting: gold ring, cap jewel, lyre spring
    s = lathe([(.98, W_CK1 - .3), (.98, W_CK1 + .04), (.9, W_CK1 + .1), (.72, W_CK1 + .1), (.66, W_CK1 + .02)][::-1], 'gold', 48, hard=20)
    s.merge(lathe([(.64, W_CK1 - .02), (.5, W_CK1 + .05), (.3, W_CK1 + .085), (0, W_CK1 + .095)][::-1], 'ruby', 40, hard=60))
    lyre = unary_union([strip(curve([(-.62, .34), (-.36, .16), (-.3, -.1), (-.42, -.36), (-.2, -.62)]), [.1, .1]), strip(curve([(.62, .34), (.36, .16), (.3, -.1), (.42, -.36), (.2, -.62)]), [.1, .1]), strip([(-.34, -.06), (.34, -.06)], [.09, .09])])
    bevel_extrude(lyre.buffer(.004), W_CK1 + .1, W_CK1 + .15, mats=('gold',) * 4, mesh=s)
    m.merge(s.moved(trans(*B, 0) @ rot('z', .6)))
    # regulator: an index round the setting, pushed by a screw against a swan-neck spring
    w = W_CK1 + .015
    ia = SWAN_A
    idx = unary_union([circle(0, 0, 1.62, 64), strip([(0, 0), pol(2.4, ia), pol(4.3, ia)], [1.5, .56, .34]), strip([(0, 0), pol(2.5, ia + 168)], [1.4, .6])]).difference(circle(0, 0, 1.12, 48))
    i_ = bevel_extrude(rounded(idx, .07, .3), w, w + .2, top=(.06, .06), mats=('steel',) * 4)
    m.merge(i_.moved(trans(*B, 0)))
    m.merge(swan_neck(w).moved(trans(*B, 0) @ rot('z', ia * DEG)))
    return m


def build_balance():
    """rim with timing screws, three arms, staff, roller with its impulse pin; on its own axis"""
    m = Mesh()
    R0, R1 = 5.55, 4.95
    out = circle(0, 0, R0, 200).difference(unary_union([rounded(g, .22) for g in spokes(1.05, R1, 3, .95, .62, 90, .22)]))
    bevel_extrude(out.difference(circle(0, 0, .3, 24)), 2.1, 2.52, top=(.07, .07), bot=(.05, .05), mats=('balance', 'gold', 'gold', 'balance'), mesh=m)
    for k in range(18):
        a = 360 * k / 18 + 10
        if min(abs((a - b + 180) % 360 - 180) for b in (90, 210, 330)) < 7: continue
        s = lathe([(.12, -.35), (.12, 0), (.235, 0), (.235, .2), (.19, .25), (0, .25)][::-1], 'gold', 16, hard=20)
        m.merge(s.moved(rot('z', a * DEG) @ trans(R0 - .02, 0, 2.31) @ rot('y', math.pi / 2)))
    m.merge(lathe([(0, .0), (.07, .02), (.07, .25), (.2, .3), (.2, 1.4), (.62, 1.42), (.62, 1.62), (.3, 1.64), (.3, 2.1)][::-1], 'steel', 28, hard=20))
    m.merge(lathe([(.62, 2.5), (.62, 2.66), (.5, 2.72), (.2, 2.74), (.09, 2.8), (.07, 3.2), (0, 3.22)][::-1], 'steel', 32, hard=20))
    m.merge(lathe([(.09, .95), (.09, 1.45)][::-1], 'ruby', 12).moved(trans(.44, 0, 0)))
    return m


SWAN_A = 200.5


def swan_neck(w):
    """fine-adjustment spring: x runs along the index, the tip presses on its side, a screw answers from the other"""
    m = Mesh()
    path = curve([(6.9, 1.4), (6.1, 1.98), (5.1, 1.98), (4.25, 1.5), (3.82, .86), (3.9, .38), (4.05, .2)], 10)
    neck = strip(path, [1.0, .74, .5, .34, .25, .19, .2, .24])
    body = rounded(unary_union([neck, circle(6.95, 1.3, .76, 40)]), .055, .2)
    bevel_extrude(body, w, w + .22, top=(.05, .05), mats=('steel',) * 4, mesh=m)
    m.merge(screw(.6, .2, .17, 'blue').moved(trans(6.95, 1.3, w + .22) @ rot('z', .8)))
    bevel_extrude(rounded(box(3.6, -1.7, 4.42, -1.02), .08), w, w + .42, top=(.06, .06), mats=('steel',) * 4, mesh=m)
    s = lathe([(0, 0), (.09, .06), (.09, 1.7), (.26, 1.72), (.26, 2.0), (.2, 2.06), (0, 2.06)][::-1], 'steel', 20, hard=20)
    m.merge(s.moved(trans(4.01, -.17, w + .2) @ rot('x', math.pi / 2)))
    return m


def build_calibre():
    o = outlines()
    parts = {'plate': build_plate(), 'barrel': build_barrel(), **build_wheels(), 'pallet': build_pallet(), 'palletBridge': build_pallet_bridge(o),
             'barrelBridge': build_barrel_bridge(o), 'trainBridge': build_train_bridge(o), 'balance': build_balance(), 'cock': build_cock(o)}
    return {k: clean(v) for k, v in parts.items()}


AXES = {'barrel': 'barrel', 'centre': 'centre', 'third': 'third', 'fourth': 'fourth', 'escape': 'escape', 'pallet': 'pallet', 'balance': 'balance'}


def assembled(parts):
    return {k: (m.moved(trans(*P[AXES[k]], 0)) if k in AXES else m) for k, m in parts.items()}


if __name__ == '__main__':
    import time
    from look import save
    t = time.time()
    c = build_calibre()
    print({k: (m.verts, m.tris) for k, m in c.items()}, sum(m.tris for m in c.values()), round(time.time() - t, 1), 's')
    save('out/calibre.npz', assembled(c))
