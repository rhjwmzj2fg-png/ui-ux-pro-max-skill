"""Case middle with lugs and crown guards, crown, case back. Head axes: +Z dial normal, +Y 12, +X 3; mm."""
import math
import cadquery as cq
import numpy as np
from cadkit import *

R_CASE = 21.4          # case middle in plan
TIP_Y, TIP_XO, TIP_XI = 25.0, 14.3, 11.0   # lug tips: 50 mm over the lugs, 22 mm between them
Z_TOP, Z_BOT = 1.0, -5.4


def lug_top(y):
    """height of the lug's top line at distance y from the centre"""
    y = abs(y); y0, R = 14.2, 17.0
    return Z_TOP if y < y0 else Z_TOP - (R - math.sqrt(max(0, R * R - (y - y0) ** 2)))


def tangent(px, py, r):
    d = math.hypot(px, py); a = math.atan2(py, px) - math.acos(r / d)
    return r * math.cos(a), r * math.sin(a)


def case_middle():
    tx, ty = tangent(TIP_XO, TIP_Y, R_CASE)
    ex = TIP_XO + 2 * (TIP_XO - tx) / (TIP_Y - ty)
    # plan outline with solid ends; the lug slots are cut later
    w = (cq.Workplane('XY', origin=(0, 0, -7.0))
         .moveTo(ex, TIP_Y + 2).lineTo(tx, ty).threePointArc((R_CASE, 0), (tx, -ty)).lineTo(ex, -TIP_Y - 2)
         .lineTo(-ex, -TIP_Y - 2).lineTo(-tx, -ty).threePointArc((-R_CASE, 0), (-tx, ty)).lineTo(-ex, TIP_Y + 2).close())
    body = w.extrude(9.0)
    # side profile (y, z)
    y0, R = 14.2, 17.0
    mid = lambda a, b: (a + b) / 2
    yt = TIP_Y + 1.6  # the tips run long here and are cut to length after the bevels
    ym = mid(y0, yt)
    zb = -6.15
    prof = (cq.Workplane('YZ', origin=(-40, 0, 0))
            .moveTo(-y0, Z_TOP).lineTo(y0, Z_TOP).threePointArc((ym, lug_top(ym)), (yt, lug_top(yt)))
            .lineTo(yt, zb).threePointArc((22.4, -5.84), (17.6, Z_BOT)).lineTo(-17.6, Z_BOT)
            .threePointArc((-22.4, -5.84), (-yt, zb)).lineTo(-yt, lug_top(yt)).threePointArc((-ym, lug_top(ym)), (-y0, Z_TOP)).close()
            .extrude(80))
    body = body.intersect(prof)
    # slots between the lugs, down to a seat concentric with the case
    for s in (1, -1):
        slot = cq.Workplane('XY', origin=(0, 0, -9)).rect(2 * TIP_XI, 24).extrude(14).translate((0, s * (14 + 12), 0)).cut(disc(19.6, -10, 6))
        body = body.cut(slot)   # its edge stays under the bezel all the way
    return body


def sel_edges(body, fn):
    es = [e for e in body.edges().vals() if fn(e)]
    return body.newObject(es)


def build_case():
    body = case_middle()
    # the lower bevel goes first: the solver takes these edges only while the body is plain
    def bottom_outer(e):
        bb = e.BoundingBox(); c = e.Center()
        return bb.zmax < Z_BOT + 1e-2 and math.hypot(c.x, c.y) > 17 and abs(c.x) > 12.5 and bb.ymax - bb.ymin > .5
    e4 = sel_edges(body, bottom_outer)
    print('bottom edges', len(e4.vals()))
    try:
        body = e4.chamfer(0.3)
    except Exception as ex:
        print('bottom chamfer failed', ex)
    end = TIP_Y + 1.6
    def outer_top(e):
        c = e.Center(); bb = e.BoundingBox()
        if bb.zmin < lug_top(end) - 1e-2 or abs(bb.ymax - bb.ymin) < 1e-2:
            return False
        return abs(c.x) > TIP_XI + .5 and math.hypot(c.x, c.y) > 20
    e1 = sel_edges(body, outer_top)
    print('outer top edges', len(e1.vals()))
    body = e1.chamfer(0.5)
    def inner_top(e):
        bb = e.BoundingBox()
        return abs(abs(bb.xmin) - TIP_XI) < 1e-3 and abs(bb.xmax - bb.xmin) < 1e-3 and bb.zmin > lug_top(end) - 1e-2 and (bb.ymax - bb.ymin) > 1
    e3 = sel_edges(body, inner_top)
    print('inner edges', len(e3.vals()))
    try:
        body = e3.chamfer(0.16)
    except Exception as ex:
        print('inner chamfer failed', ex)
    # lug tips: cut to length, with a polished bevel above and a small one below
    zt = lug_top(TIP_Y - .3)
    for s_ in (1, -1):
        P = [(s_ * (TIP_Y - 1.2), 3), (s_ * (TIP_Y - .75), lug_top(TIP_Y - .75) + .1), (s_ * (TIP_Y - .42), lug_top(TIP_Y - .42)), (s_ * TIP_Y, zt - .5), (s_ * (TIP_Y - .25), -5.75), (s_ * (TIP_Y - .7), -6.4), (s_ * (TIP_Y + 4), -6.4), (s_ * (TIP_Y + 4), 3)]
        body = body.cut(cq.Workplane('YZ', origin=(-40, 0, 0)).polyline(P).close().extrude(80))
    # bores: movement below, dial seat above
    body = body.cut(disc(18.6, -9, -0.55)).cut(disc(17.25, -1, 3))
    # crown guards
    pts = [(17.0, 10.6), (19.75, 8.95), (23.75, 6.75), (23.75, 3.98), (17.0, 3.98)]
    for s in (1, -1):
        P = [(x, s * y) for x, y in pts]
        g = cq.Workplane('XY', origin=(0, 0, -4.75)).polyline(P).close().extrude(5.0)
        # the guard's roof falls away from the bezel, its outer corner is rounded
        def ge(e, s=s):
            bb = e.BoundingBox(); return bb.xmin > 23.6 and bb.zmax - bb.zmin > 3 and abs(bb.ymin) > 6
        try:
            g = g.newObject([e for e in g.edges().vals() if ge(e)]).fillet(0.9)
        except Exception as ex:
            print('guard fillet', ex)
        def gt(e):
            bb = e.BoundingBox(); return bb.zmin > 0.24 and bb.xmax > 19.8 and not (abs(abs(bb.ymin) - 3.98) < 1e-3 and abs(abs(bb.ymax) - 3.98) < 1e-3)
        def gb(e):
            bb = e.BoundingBox(); return bb.zmax < -4.74 and bb.xmax > 19.8 and not (abs(abs(bb.ymin) - 3.98) < 1e-3 and abs(abs(bb.ymax) - 3.98) < 1e-3)
        try:
            g = g.newObject([e for e in g.edges().vals() if gt(e)]).chamfer(.8)
            g = g.newObject([e for e in g.edges().vals() if gb(e)]).chamfer(0.5)
        except Exception as ex:
            print('guard chamfer', ex)
        g = g.cut(disc(18.6, -9, 3))
        body = body.union(g)
    # crown recess and tube
    body = body.cut(cq.Workplane('YZ', origin=(20.6, 0, -2.3)).circle(3.9).extrude(6))
    tube = cq.Workplane('YZ', origin=(18.7, 0, -2.3)).circle(2.3).circle(1.5).extrude(3.1)
    body = body.union(tube)
    return body


def case_mat(f):
    # satin: the roof (flat under the bezel and the falling lug tops) and the underside; the rest polished
    if f.r1 < 18.7:
        return 'satin'
    if f.n[2] > .62 and f.lo[2] > -3.3 and f.area > 6 and abs(f.n[0]) < .25:
        return 'satin'
    if f.n[2] < -.8 and f.area > 6:
        return 'satin'
    return 'polish'


if __name__ == '__main__':
    import time
    t = time.time()
    b = build_case()
    print('valid', b.val().isValid(), 'solids', b.solids().size(), 'faces', b.faces().size(), round(time.time() - t, 1), 's')
    m = clean(tess(b, case_mat, .008, .14))
    print({k: (len(v[0]), len(v[2])) for k, v in m.prims.items()})
    from preview import *
    sc = render({'case': m}, eye=orbit(28, 18, 170), look=(0, 0, -2), fov=20, spp=12, out='out/case_a.png')
    render(sc, eye=orbit(0, 0, 170), look=(0, 0, -2), fov=20, spp=12, out='out/case_b.png')
    render(sc, eye=orbit(62, 10, 120), look=(16, 0, -2), fov=16, spp=12, out='out/case_c.png')
