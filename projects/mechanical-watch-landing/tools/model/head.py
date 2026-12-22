"""Bezel, insert, crystal, rehaut, dial, markers, hands, crown, case back."""
import math
import cadquery as cq
import numpy as np
from cadkit import *
from plate import *
from letters import text, bend, numeral, engrave, printed
from shapely.geometry import box as sbox

R_BEZ = 22.0
INS_RO, INS_RI = 20.72, 17.03
INS_ZO, INS_ZI = 2.93, 3.27     # the insert falls outwards by about 5 degrees
ins_z = lambda r: INS_ZI + (INS_ZO - INS_ZI) * (r - INS_RI) / (INS_RO - INS_RI)
FLUTES = 60


def build_flute():
    ringp = [(16.72, 1.1), (21.6, 1.1), (22.0, 1.5), (22.0, 2.16), (20.95, 3.0), (20.76, 2.97), (20.76, 2.3), (16.99, 2.6), (16.99, 3.26), (16.86, 3.34), (16.72, 3.2)]
    r = revolve(ringp)
    a = math.pi / FLUTES
    wedge = cq.Workplane('XY', origin=(0, 0, 0)).polyline([(0, 0), (30 * math.cos(a), -30 * math.sin(a)), (30 * math.cos(a), 30 * math.sin(a))]).close().extrude(6)
    s = r.intersect(wedge)
    # a flute: a slightly leaning round cutter, so it opens towards the bottom edge
    cut = cq.Workplane('XY', origin=(22.16, 0, 0)).circle(.90).extrude(6)
    s = s.cut(cut)
    es = []
    for e in s.edges().vals():
        bb = e.BoundingBox(); m = e.positionAt(.5)
        if abs(math.hypot(m.x - 22.16, m.y) - .9) < 2e-2 and bb.xmin > 20.9:
            es.append(e)
    print('flute edges', len(es))
    for c in (.09, .06, .04):
        try:
            q = s.newObject(es).fillet(c)
            if q.val().isValid():
                s = q; print('flute fillet', c); break
        except Exception as ex:
            print('flute fillet failed', c, ex)
    # the floor of the groove lies under the insert for good: left out
    hidden = lambda f: 2.2 < f.c[2] < 2.7 and 17.5 < math.hypot(f.c[0], f.c[1]) < 20.4
    m = tess(s, lambda f: None if hidden(f) or (abs(abs(math.atan2(f.c[1], f.c[0])) - a) < 1e-4 and f.type == 'PLANE') else 'polish', .018, .42)
    return clean(m).moved(rot('z', math.pi / 2 + a))


def build_bezel():
    f = build_flute(); out = Mesh()
    for k in range(FLUTES): out.merge(f.moved(rot('z', k * TAU / FLUTES)))
    return out


def bezel_art():
    """the 60-minute scale: plain tens, bars at the fives, ticks for the first quarter, a triangle at zero"""
    out = []
    at = lambda p, m: affinity.rotate(p, -m * 6, origin=(0, 0))
    for m in range(1, 15):
        if m % 5: out.append(at(sbox(-.25, 17.55, .25, 18.95), m))
    for m in (5, 15, 25, 35, 45, 55): out.append(at(rounded(sbox(-.56, 17.5, .56, 20.3), .08), m))
    for m in (10, 20, 30, 40, 50): out.append(at(affinity.translate(numeral(str(m)), 0, 18.9), m))
    out.append(rounded(Polygon([(-2.4, 20.28), (0, 17.35), (2.4, 20.28)]), .1).difference(circle(0, 19.15, 1.25, 64)))
    return unary_union(out)


def build_insert():
    c = .07
    m = lathe([(INS_RI, 2.62), (INS_RI, INS_ZI - c), (INS_RI + c, INS_ZI)][::-1], 'ceramic', 360, hard=12)
    m.merge(lathe([(INS_RO - c, INS_ZO), (INS_RO, INS_ZO - c), (INS_RO, 2.32)][::-1], 'ceramic', 360, hard=12))
    base = circle(0, 0, INS_RO - c, 360).difference(circle(0, 0, INS_RI + c, 360))
    slope = (INS_ZO - INS_ZI) / (INS_RO - INS_RI)
    m.merge(engrave(base, bezel_art(), .06, ('ceramic', 'platinum', 'platinum'), 1.6, ins_z, slope))
    return m


def build_pearl():
    m = Mesh()
    z = ins_z(19.15)
    # a steel ring with a domed lume capsule at zero
    m.merge(lathe([(1.22, z - .3), (1.22, z + .1), (1.12, z + .2), (.98, z + .2), (.93, z + .12)], 'hand', 48))
    prof = [(.94 * math.cos(t), z + .1 + .3 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 10)]
    m.merge(lathe(prof, 'lume', 48, hard=60))
    return m.moved(trans(0, 19.15, 0))


CR_R, CR_Z0, CR_Z1 = 16.55, 1.78, 4.02


def build_crystal():
    c = .42
    return lathe([(0, CR_Z0), (CR_R - .2, CR_Z0), (CR_R, CR_Z0 + .2), (CR_R, CR_Z1 - c), (CR_R - c, CR_Z1), (0, CR_Z1)], ['glass'] * 5, 192)


DIAL_R = 15.7
REH_RI, REH_RO = 14.72, 16.1


def build_rehaut():
    """the sloped steel flange between dial and crystal; it lifts off with the dial"""
    return lathe([(16.7, -.35), (16.7, 1.72), (REH_RO + .12, 1.72), (REH_RO, 1.66), (REH_RI + .05, .1), (REH_RI, .02), (REH_RI, -.02), (DIAL_R + .1, -.02), (DIAL_R + .1, -.35)],
                 ['polish', 'polish', 'dark', 'polish', 'rehaut', 'polish', 'polish', 'polish'], 240)


def dial_print():
    at = lambda p, m: affinity.rotate(p, -m * 6, origin=(0, 0))
    out = [at(sbox(-(.105 if m % 5 == 0 else .05), 13.62 if m % 5 == 0 else 13.72, .105 if m % 5 == 0 else .05, 14.42), m) for m in range(60)]
    out.append(affinity.translate(text('SUBMARINE', .92, 'inter', 640, .13), 0, -4.55))
    out.append(affinity.translate(text('300 m / 1000 ft', .66, 'inter', 520, .055, skew=9), 0, -5.92))
    return out


def build_dial():
    m = Mesh()
    m.merge(lathe([(r, 0) for r in (DIAL_R, 15.2, 14.72, 14.35, 13.9, 13.2, 12.2, 10.6, 8, 4.5, .55)], 'dial', 180))
    m.merge(lathe([(.55, 0), (.55, -.4)], 'dark', 32))
    m.merge(lathe([(DIAL_R, 0), (DIAL_R, -.4)][::-1], 'brass', 240))
    cap(circle(0, 0, DIAL_R, 240).difference(circle(0, 0, .55, 32)), -.4, False, 'brass', m)
    m.merge(printed(dial_print(), .014, 'print'))
    # two dial feet
    for a in (28, 208):
        x, y = 14.2 * math.cos(a * DEG), 14.2 * math.sin(a * DEG)
        m.merge(lathe([(.45, -.4), (.45, -1.5), (.35, -1.6), (0, -1.6)][::-1], 'brass', 24).moved(trans(x, y, 0)))
    return m


def tray(outer, lume, h=.46, mesh=None, dome=0):
    """an applied marker: a bevelled steel frame round a lume fill"""
    m = Mesh()
    bevel_extrude(outer.difference(lume), 0, h, top=(.085, .085), mats=('hand', 'hand', 'hand', 'hand'), mesh=m, caps=(True, False))
    bevel_extrude(lume.buffer(.004), 0, h - .1 + dome, top=(.09, .06 + dome), mats=('lume', 'lume', 'lume', 'lume'), mesh=m, caps=(True, False), segs=4)
    return m


def marker_units():
    tri = Polygon([(-1.80, 13.12), (0, 8.72), (1.80, 13.12)]); bat = Polygon([(-.865, 8.98), (.865, 8.98), (.865, 13.38), (-.865, 13.38)])
    r = lambda p: rounded(p, .10)
    return (clean(tray(r(tri), r(tri.buffer(-.21, join_style=2)))), clean(tray(r(bat), r(bat.buffer(-.21, join_style=2)))),
            clean(tray(circle(0, 11.92, 1.34, 64), circle(0, 11.92, 1.12, 56), dome=.03)))


def build_markers():
    out = Mesh()
    rnd = lambda p, r=.05: rounded(p, r)
    tri = Polygon([(-1.80, 13.12), (0, 8.72), (1.80, 13.12)])
    bat = Polygon([(-.865, 8.98), (.865, 8.98), (.865, 13.38), (-.865, 13.38)])
    for h in range(12):
        if h == 0:
            o, l = rounded(tri, .10), rounded(tri.buffer(-.21, join_style=2), .10)
        elif h % 3 == 0:
            o, l = rounded(bat, .10), rounded(bat.buffer(-.21, join_style=2), .10)
        else:
            o, l = circle(0, 11.92, 1.34, 64), circle(0, 11.92, 1.12, 56)
        out.merge(tray(o, l, dome=.03 if h % 3 else 0).moved(rot('z', -h * 30 * DEG)))
    return out


# ---------------------------------------------------------------- hands (pointing to 12)
def hand(outline, windows, z, h, bev=.07):
    m = Mesh()
    body = outline.difference(unary_union(windows)) if windows else outline
    bevel_extrude(body, z, z + h, top=(bev, bev), bot=(.03, .03), mats=('hand', 'hand', 'hand', 'hand'), mesh=m, hard=24)
    if windows:
        for w in windows:
            bevel_extrude(w.buffer(.004), z + .03, z + h - .04, top=(.045, .03), mats=('lume', 'lume', 'lume', 'lume'), mesh=m, segs=3)
    return m


def sym(right):
    r = [tuple(p) for p in right]
    return Polygon(r + [(-x, y) for x, y in reversed(r) if abs(x) > 1e-6])


def build_hands():
    # hour: an arm, a ring with three spokes, a pointed tip
    cy, R = 5.36, 1.52
    hour = unary_union([circle(0, 0, 1.24, 64), sym([(.60, 0), (.56, 1.4), (.54, cy)]), circle(0, cy, R, 80), sym([(0, 8.75), (.80, cy + 1.22), (.80, cy + .9)])])
    hour = rounded(hour, .085, .14)
    hub = circle(0, 0, .62, 40)
    inner = circle(0, cy, R - .26, 72)
    spokes = unary_union([LineString([(0, cy), (2.4 * math.sin(a), cy + 2.4 * math.cos(a))]).buffer(.125, cap_style=2) for a in (math.pi, math.pi / 3, -math.pi / 3)])
    win = [rounded(p, .07) for p in inner.difference(spokes).geoms]
    win.append(rounded(sym([(.27, 1.72), (.27, cy - R - .14)]), .06))
    win.append(rounded(sym([(0, 8.02), (.36, cy + R + .18)]), .055))
    H = hand(hour.difference(hub), win, .5, .2)
    # minute: a long baton that narrows at the hub and ends in a point
    minute = unary_union([circle(0, 0, 1.08, 64), sym([(.46, 0), (.46, 1.05), (.66, 2.35), (.66, 11.35), (0, 13.62)])])
    minute = rounded(minute, .085, .15)
    mw = [rounded(sym([(.37, 2.75), (.37, 11.15), (0, 12.35)]), .06)]
    M = hand(minute.difference(circle(0, 0, .5, 40)), mw, .84, .18)
    # seconds: a needle with a lume dot and a small counterweight
    sec = unary_union([circle(0, 0, .98, 56), sym([(.12, -4.9), (.12, 0), (.105, 7.0), (.062, 14.0)]), circle(0, 7.9, .82, 56), circle(0, -4.95, .5, 40)])
    S = hand(rounded(sec, 0, .1), [circle(0, 7.9, .6, 48)], 1.17, .13, bev=.035)
    C = lathe([(.52, 1.28), (.52, 1.36), (.40, 1.44), (0, 1.47)][::-1], 'hand', 40, hard=20)
    # tubes under the hubs
    H.merge(lathe([(.62, .1), (.62, .7)][::-1], 'hand', 32)); M.merge(lathe([(.5, .1), (.5, 1.02)][::-1], 'hand', 32))
    return H, M, S.merge(C)


def build_crown():
    """axis +x, modelled along +z and turned"""
    n = 18
    body = revolve([(0, 0), (3.35, 0), (3.72, .35), (3.72, 3.05), (3.45, 3.32), (3.05, 3.44), (2.9, 3.62), (0, 3.92)])
    a = math.pi / n
    wedge = cq.Workplane('XY', origin=(0, 0, -1)).polyline([(0, 0), (9 * math.cos(a), -9 * math.sin(a)), (9 * math.cos(a), 9 * math.sin(a))]).close().extrude(7)
    s = body.intersect(wedge)
    s = s.cut(cq.Workplane('XY', origin=(3.92, 0, -1)).circle(.44).extrude(7))
    es = [e for e in s.edges().vals() if abs(math.hypot(e.positionAt(.5).x - 3.92, e.positionAt(.5).y) - .44) < 1.5e-2]
    for c in (.07, .05, .03):
        try:
            q = s.newObject(es).fillet(c)
            if q.val().isValid(): s = q; print('crown fillet', c); break
        except Exception as ex: print('crown fillet', c, ex)
    m = tess(s, lambda f: None if f.type == 'PLANE' and abs(abs(math.atan2(f.c[1], f.c[0])) - a) < 1e-3 else 'polish', .014, .42)
    m = clean(m)
    out = Mesh()
    for k in range(n):
        out.merge(m.moved(rot('z', k * TAU / n)))
    return out.moved(trans(22.05, 0, -2.3) @ rot('y', math.pi / 2))


BACK_TEXT = ('SUBMARINE', 'WATER RESISTANT 300 M / 1000 FT', 'STAINLESS STEEL 316L', 'SAPPHIRE CRYSTAL')


def build_caseback():
    """built with its face up, then turned over"""
    m = Mesh()
    R, H = 19.7, 1.75
    outer = circle(0, 0, R, 288)
    notches = [affinity.rotate(affinity.translate(box(-1.3, -.6, 1.3, 1.6), 0, R - .5), k * 60 + 30, origin=(0, 0)) for k in range(6)]
    body = rounded(outer.difference(unary_union(notches)), .32, .32)
    ringp = body.difference(circle(0, 0, 14.62, 240))
    m.merge(bevel_extrude(ringp, 0, H, top=(.28, .28), bot=(.1, .1), mats=('x', 'polish', 'polish', 'dark'), caps=(False, True)))
    # face: the inset outline with a groove and the lettering sunk into it
    face = Polygon(simplify_ring(body.buffer(-.28, join_style=2).exterior.coords), [circle(0, 0, 14.9, 240).exterior.coords])
    gap = ' \u00b7 '
    art = []
    s = [text(t, .92, 'inter', 560, .16) for t in BACK_TEXT]
    ws = [p.bounds[2] - p.bounds[0] for p in s]
    r = 16.55; pad = (TAU * r - sum(ws)) / len(s); a = 0
    for p, w in zip(s, ws):
        a += (w / 2) / r; art.append(affinity.rotate(bend(p, r), -(a - ws[0] / 2 / r) / DEG, origin=(0, 0))); a += (w / 2 + pad / 2) / r
        art.append(affinity.rotate(circle(0, r + .46, .16, 20), -(a - ws[0] / 2 / r) / DEG, origin=(0, 0))); a += (pad / 2) / r
    m.merge(engrave(face, art, .09, ('caseback', 'engraved', 'engraved'), 2.5).moved(trans(0, 0, H)))
    m.merge(lathe([(18.4, -.9), (18.4, 0)][::-1], 'steel', 192))
    m.merge(lathe([(14.62, .2), (14.62, H - .28), (14.9, H)][::-1], 'polish', 240))
    m.merge(lathe([(0, .35), (14.56, .35), (14.56, 1.36), (14.3, 1.62), (0, 1.62)], ['glass'] * 4, 192))
    return m.moved(trans(0, 0, -5.45) @ rot('y', math.pi))


if __name__ == '__main__':
    import time
    from case_ import build_case, case_mat
    from look import save
    t = time.time()
    parts = {'case': clean(tess(build_case(), case_mat, .008, .14))}
    print('case', round(time.time() - t, 1))
    parts['bezel'] = build_bezel().merge(build_insert()).merge(build_pearl())
    parts['crystal'] = build_crystal()
    parts['dial'] = build_dial().merge(build_rehaut()).merge(build_markers())
    H, M, S = build_hands()
    parts['hour'] = H.moved(rot('z', 57 * DEG)); parts['minute'] = M.moved(rot('z', -62 * DEG)); parts['second'] = S.moved(rot('z', 177 * DEG))
    parts['crown'] = build_crown(); parts['back'] = build_caseback()
    save('out/head.npz', parts)
    print({k: (m.verts, m.tris) for k, m in parts.items()}, round(time.time() - t, 1), 's')
