"""Bracelet: unit links in flat space (x, s along the band, h up), end links and clasp in head space.
The loop is a circle, links are bent along it: see place()."""
import math
import cadquery as cq
import numpy as np
from cadkit import *
from case_ import lug_top, TIP_XI, TIP_Y

R_LOOP = 31.0
PHI0 = math.asin(23.4 / R_LOOP)
ZC = 3.05 + R_LOOP * math.cos(PHI0)      # the loop's centre sits at z = -ZC
T = 2.7                                    # link thickness
PITCH_DEG, ROWS = 16.35, 6
PITCH = PITCH_DEG * DEG * R_LOOP
PHI_S = 51.0                               # side rows start here (degrees from the dial normal)
PHI_C = PHI_S + 5.4                        # the centre row is offset by about a third of the pitch
XC, XG, XO = 4.68, 4.76, 10.93             # centre row half width, side row from .. to
PHI_CLASP = 150.6
GAP = .1


def taper(phi):
    """band width factor along the loop, phi in degrees from the dial normal"""
    u = np.clip((np.abs(phi) - 54) / (150 - 54), 0, 1)
    return 1 - .215 * u * u * (3 - 2 * u) * .55 - .215 * u * .45


def place(phi0, side=1, tap=True):
    """flat (x, s, h) -> head space for the 12h half; the 6h half is its mirror image in y"""
    def f(p):
        ph = phi0 * DEG + p[:, 1] / R_LOOP
        r = R_LOOP + p[:, 2]
        k = taper(ph / DEG) if tap else 1
        return np.c_[p[:, 0] * k * side, r * np.sin(ph), -ZC + r * np.cos(ph)]
    return f


def subdivide(mesh, axis, step):
    """cut triangles by planes so a later bend stays smooth"""
    out = Mesh()
    for m, (V, N, F) in mesh.prims.items():
        lo, hi = V[:, axis].min(), V[:, axis].max()
        n = max(1, int(math.ceil((hi - lo) / step)))
        for c in np.linspace(lo, hi, n + 1)[1:-1]:
            d = V[F][:, :, axis] - c
            cross = (d.max(1) > 1e-6) & (d.min(1) < -1e-6)
            keep = F[~cross]; cut = F[cross]
            if len(cut) == 0: continue
            nv, nn, nt = [V], [N], [keep]; o = len(V); cache = {}
            def mid(a, b):
                nonlocal o
                k = (min(a, b), max(a, b))
                if k not in cache:
                    t = (c - V[a, axis]) / (V[b, axis] - V[a, axis])
                    q = N[a] + t * (N[b] - N[a])
                    nv.append((V[a] + t * (V[b] - V[a]))[None]); nn.append((q / np.linalg.norm(q))[None]); cache[k] = o; o += 1
                return cache[k]
            tl = []
            for tr in cut:
                s = V[tr, axis] - c
                for r in range(3):       # rotate so vertex 0 is alone on its side (or on the plane)
                    a, b, e = tr[r], tr[(r + 1) % 3], tr[(r + 2) % 3]
                    sa, sb, se = s[r], s[(r + 1) % 3], s[(r + 2) % 3]
                    if abs(sa) <= 1e-6 and sb * se < 0:
                        q = mid(b, e); tl += [[a, b, q], [a, q, e]]; break
                    if abs(sb) > 1e-6 and abs(se) > 1e-6 and sa * sb < 0 and sa * se < 0:
                        q, w = mid(a, b), mid(a, e); tl += [[a, q, w], [q, b, e], [q, e, w]]; break
            nt.append(np.array(tl, int))
            V, N, F = np.vstack(nv), np.vstack(nn), np.vstack(nt)
        out.add(m, V, N, F)
    return out


def link(x0, x1, L, edge_out=None, ends=(.62, .62)):
    """a block with rolled ends; edge_out: the outer flank gets a polished bevel"""
    w = x1 - x0
    b = cq.Workplane('XY').box(w, L, T).translate(((x0 + x1) / 2, 0, 0))
    b = b.edges('|X').edges('>Z').fillet(ends[0]).edges('|X').edges('<Z').fillet(.45)
    def side(e, x):
        bb = e.BoundingBox(); return abs(bb.xmin - x) < 1e-4 and abs(bb.xmax - x) < 1e-4
    if edge_out:
        b = b.newObject([e for e in b.edges().vals() if side(e, x1)]).chamfer(.26)
        b = b.newObject([e for e in b.edges().vals() if side(e, x0)]).fillet(.09)
    else:
        b = b.newObject([e for e in b.edges().vals() if side(e, x0) or side(e, x1)]).fillet(.09)
    def mat(f):
        if f.n[0] > .5 and edge_out: return 'polish'
        if abs(f.n[0]) > .5: return 'polish'
        return 'satin'
    m = clean(tess(b, mat, .02, .42))
    return subdivide(m, 1, PITCH / 7)


def link_pin(x):
    """a slotted link screw in the outer flank: the head, and the shadow of its seat on the steel"""
    from plate import circle, box, bevel_extrude, lathe
    m = Mesh()
    bevel_extrude(circle(0, 0, .70, 36).difference(box(-1, -.105, 1, .105)), 0, .05, top=(.035, .035), mats=('polish',) * 4, mesh=m, caps=(True, False))
    m.merge(lathe([(.80, .006), (0, .006)], 'dark', 36))
    return m.moved(trans(x, 0, 0) @ rot('y', math.pi / 2) @ rot('z', .7))


def end_link():
    """solid end piece between the lugs, seated on the case; 12h side"""
    C = (0, -ZC)
    P = lambda ph, h: (C[0] + (R_LOOP + h) * math.sin(ph * DEG), C[1] + (R_LOOP + h) * math.cos(ph * DEG))
    drop = .14
    def prof(ph, y1):
        ys = np.linspace(17.0, y1, 8)
        top = [(y, lug_top(y) - drop) for y in ys]
        a, b = P(ph, T / 2), P(ph, -T / 2)
        extra = [P(p, T / 2) for p in np.linspace(PHI_S - .6, ph, 4)[:-1]] if ph > PHI_S + 1 else []
        return top, extra + [a], b
    out = []
    for x0, x1, ph in ((-XC, XC, PHI_C), (XG, XO, PHI_S), (-XO, -XG, PHI_S)):
        top, a, b = prof(ph - .12, 24.6)
        w = cq.Workplane('YZ', origin=(x0, 0, 0)).moveTo(*top[0]).spline([*top[1:], *a][:], includeCurrent=True) if ph > PHI_S + 1 else cq.Workplane('YZ', origin=(x0, 0, 0)).moveTo(*top[0]).spline([*top[1:], a[-1]], includeCurrent=True)
        bot = P(ph - 6, -T / 2)
        w = w.lineTo(*b).lineTo(*bot).lineTo(21.0, -4.9).lineTo(17.0, -4.9).close()
        s = w.extrude(x1 - x0)
        ex = [e for e in s.edges('|X').vals() if math.hypot(e.Center().y - P(ph - .12, T / 2)[0], e.Center().z - P(ph - .12, T / 2)[1]) < .05]
        s = s.newObject(ex).fillet(.62)
        def side(e):
            bb = e.BoundingBox(); return abs(bb.xmax - bb.xmin) < 1e-4 and bb.zmax - bb.zmin > .2 and bb.zmax > -4.4 and bb.ymax > 19
        try: s = s.newObject([e for e in s.edges().vals() if side(e)]).fillet(.09)
        except Exception as ex_: print('end link edge', ex_)
        out.append(s)
    seat = cq.Workplane('XY', origin=(0, 0, -9)).circle(19.72).extrude(12)
    bez = cq.Workplane('XY', origin=(0, 0, 1.0)).circle(22.2).extrude(4)
    m = Mesh()
    for s in out:
        s = s.cut(seat).cut(bez)
        m.merge(tess(s, lambda f: 'satin' if abs(f.n[0]) < .5 and f.n[2] > -.35 else 'polish', .012, .3))
    return clean(m)


def clasp():
    """folding clasp: the cover and the flip lock over its end, two bevelled plates with a hairline between them. Flat
    space, centred at the bottom of the loop; place() bends it"""
    L = 2 * (180 - PHI_CLASP) * DEG * R_LOOP
    W, H, top, seam = 17.5, 3.5, 2.1, -L / 2 + 10.6
    def plate(y0, y1, end):
        """a plate from y0 to y1, its free end rounded"""
        b = cq.Workplane('XY').box(W, y1 - y0, H).translate((0, (y0 + y1) / 2, top - H / 2))
        b = b.newObject([e for e in b.edges('|Z').vals() if abs(e.Center().y - end) < .01]).fillet(.6)
        def rim(e):
            c, bb = e.Center(), e.BoundingBox(); return abs(bb.zmin - top) < 1e-4 and abs(bb.zmax - top) < 1e-4 and abs(c.y - end) > 1.2
        far = b.newObject([e for e in b.edges().vals() if e.BoundingBox().zmin > top - 1e-4 and not rim(e)]).fillet(.42)
        return far.newObject([e for e in far.edges().vals() if rim(e)]).chamfer(.26)
    cover, lock = plate(seam + .07, L / 2, L / 2), plate(-L / 2, seam - .07, -L / 2)
    # a scoop in the cover for the fingernail that opens the lock, and the lip it catches
    cover = cover.cut(cq.Workplane('XY').sphere(4.2).translate((0, seam, top + 3.15)))
    lip = cq.Workplane('YZ', origin=(-2.7, 0, 0)).center(seam - .95, top - .30).circle(.62).extrude(5.4).faces('<X or >X').edges().fillet(.28)
    # the row of holes for fine adjustment, in both flanks
    for k in range(4):
        cover = cover.cut(cq.Workplane('YZ', origin=(-W, 0, 0)).center(L / 2 - 4.4 - k * 2.5, .55).circle(.46).extrude(2 * W))
    m = Mesh()
    for b in (cover, lock, lip): m.merge(tess(b, lambda f: 'satin' if f.n[2] > .97 and f.type == 'PLANE' else 'polish', .012, .3))
    return subdivide(clean(m), 1, 1.3)


def build_bracelet():
    """-> unit pieces (for instancing) and the assembled 12h half"""
    Lk = PITCH - GAP
    side = link(XG, XO, Lk, True)
    centre = link(-XC, XC, Lk)
    pin = link_pin(XO)
    units = {'side': side, 'centre': centre, 'pin': pin}
    half = Mesh()
    for k in range(ROWS):
        for s in (1, -1):
            half.merge(side.map(place(PHI_S + PITCH_DEG * (k + .5), s)))
        half.merge(centre.map(place(PHI_C + PITCH_DEG * (k + .5))))
    e = end_link()
    cl = clasp()
    return units, half, e, cl


if __name__ == '__main__':
    import time
    from look import save, load
    t = time.time()
    u, half, e, cl = build_bracelet()
    print({k: (m.verts, m.tris) for k, m in u.items()}, 'half', half.tris, 'end', e.tris, 'clasp', cl.tris, round(time.time() - t, 1))
    parts = load('out/head.npz')
    my = mirror('y')
    parts['br12'] = half; parts['br6'] = half.moved(my)
    parts['e12'] = e; parts['e6'] = e.moved(my)
    parts['clasp'] = cl.map(place(180, 1, False))
    save('out/watch.npz', parts)
