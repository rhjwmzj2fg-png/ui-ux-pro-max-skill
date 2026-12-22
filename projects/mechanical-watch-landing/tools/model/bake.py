"""Collect the watch, refine triangles where the shading changes, bake directional visibility, write items.npz.
Visibility is a first-order fit V(d) = a + b.d over the hemisphere of each vertex: the shader reads it for
diffuse occlusion (d = n) and for what a reflection sees (d = r). Two sets: assembled and taken apart."""
import math, sys, time, pickle
import numpy as np
from multiprocessing import Pool
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from cadkit import *
from plate import *
import head, bracelet, calibre
from case_ import build_case, case_mat

FALL = 16.0
MOUNT = trans(0, 0, -1.85) @ rot('y', math.pi)
GLASS = {'glass'}
NOCAST = {'glass', 'print'}     # the dial print lies on the face: it must not shade it


class Item:
    """one mesh of the asset. poses: matrices of its instances; spin: also average over rotations about local z;
    bend: list of loop angles for bracelet links"""

    def __init__(self, name, mesh, group, poses=None, spin=0, bend=None, lmin=.35, lmax=3.0, thr=.16, occ=True, off=.004, skip=()):
        self.name, self.mesh, self.group = name, mesh, group
        self.poses = poses or [np.eye(4)]
        self.spin, self.bend, self.lmin, self.lmax, self.thr, self.occ, self.off, self.skip = spin, bend, lmin, lmax, thr, occ, off, skip

    def world(self):
        out = Mesh()
        if self.bend:
            for ph, s in self.bend: out.merge(self.mesh.map(bracelet.place(ph, s, True)))
            return out
        for M in self.poses: out.merge(self.mesh.moved(M))
        return out


def flat_arrays(mesh):
    V, N, T, M, o = [], [], [], [], 0
    mats = list(mesh.prims)
    for i, k in enumerate(mats):
        v, n, t = mesh.prims[k]; V.append(v); N.append(n); T.append(t + o); M.append(np.full(len(t), i)); o += len(v)
    return np.vstack(V), np.vstack(N), np.vstack(T), np.concatenate(M), mats


def scene_of(meshes):
    V, T, o = [], [], 0
    for m in meshes:
        for k, (v, n, t) in m.prims.items():
            if k in NOCAST: continue
            V.append(v); T.append(t + o); o += len(v)
    s = EmbreeScene(); TriangleMesh(s, np.vstack(V).astype(np.float32), np.vstack(T).astype(np.int32)); return s


def sphere(n):
    i = np.arange(n) + .5; z = 1 - 2 * i / n; p = i * math.pi * (3 - math.sqrt(5)); r = np.sqrt(1 - z * z)
    return np.c_[r * np.cos(p), r * np.sin(p), z]


_G = {}


def pull_in(V, T, k=.18, cap_=.1):
    """sample points moved a little into their own faces, so corners do not read the wall they touch"""
    C = V[T].mean(1); acc = np.zeros((len(V), 3)); cnt = np.zeros(len(V))
    for j in range(3): np.add.at(acc, T[:, j], C); np.add.at(cnt, T[:, j], 1)
    d = (acc / np.maximum(cnt, 1)[:, None] - V) * k; L = np.linalg.norm(d, axis=1, keepdims=True)
    return V + d * np.minimum(1, cap_ / np.maximum(L, 1e-9))


def orient(items):
    """turn shells whose inner side sees more sky than the outer one"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    D = sphere(96)
    for it in items:
        if set(it.mesh.prims) <= GLASS: continue
        sc = scene_of([it.mesh])
        for k, (V, N, T) in list(it.mesh.prims.items()):
            if k == 'platinum': continue      # the insert has no underside, its open back sees more sky
            if (it.name, k) == ('pin', 'dark'): continue      # the seat of the link screw lies right under its head
            _, pid = np.unique(np.round(V / 1e-4).astype(np.int64), axis=0, return_inverse=True); pid = pid.reshape(-1); q = pid[T]
            n = pid.max() + 1; g = coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), (n, n))
            _, lab = connected_components(g, False); tl = lab[q[:, 0]]
            C = V[T].mean(1); F = N[T].mean(1); F /= np.maximum(np.linalg.norm(F, axis=1, keepdims=True), 1e-9)
            pick = np.concatenate([np.nonzero(tl == c)[0][::max(1, (tl == c).sum() // 24)] for c in np.unique(tl)])
            sums = np.zeros((2, len(pick)))
            for s_, sg in enumerate((1, -1)):
                P_ = (C[pick] + sg * F[pick] * .006).astype(np.float32)
                for d in D:
                    m = sg * (F[pick] @ d) > .05
                    h = np.zeros(len(pick)); h[m] = sc.run(P_[m], np.tile(d.astype(np.float32), (m.sum(), 1))) < 0; sums[s_] += h
            bad = [c for c in np.unique(tl[pick]) if sums[1][tl[pick] == c].mean() > sums[0][tl[pick] == c].mean() + 3]
            if bad:
                m = np.isin(tl, bad); vm = np.zeros(len(V), bool); vm[T[m].ravel()] = True
                T = T.copy(); T[m] = T[m][:, ::-1]; N = N.copy(); N[vm] *= -1; it.mesh.prims[k] = (V, N, T)
                print('  turned', it.name, k, len(bad), 'shells', m.sum(), 'tris')


def _trace(args):
    """sums of V and V*d over a share of the directions; every view is (points, normals, rotation to local)"""
    k, n, w = args
    D = sphere(n)[k::w]
    S = [np.zeros((len(vw[0]), 5)) for vw in _G['views']]
    for vi, (P_, N_, R) in enumerate(_G['views']):
        O = (P_ + N_ * _G['off']).astype(np.float32)
        for d in D:
            m = N_ @ d > .015
            idx = np.nonzero(m)[0]
            if len(idx) == 0: continue
            dd = np.tile(d.astype(np.float32), (len(idx), 1))
            t = np.full(len(idx), 1e9)
            for sc in _G['scenes'][vi]:
                r = sc.run(O[idx], dd, output=True); h = r['primID'] >= 0
                t[h] = np.minimum(t[h], r['tfar'][h])
            vis = 1 - np.exp(-(t / FALL) ** 2)
            l = R[idx].transpose(0, 2, 1) @ d if R.ndim == 3 else np.tile(R.T @ d, (len(idx), 1))
            S[vi][idx, 0] += vis; S[vi][idx, 1:4] += vis[:, None] * l; S[vi][idx, 4] += 1
    return S


def fit(S, N):
    c = np.maximum(S[:, 4:5], 1); y0 = S[:, :1] / c; y = S[:, 1:4] / c
    yn = (y * N).sum(1, keepdims=True); bt = 3 * (y - yn * N)
    bn = (12 * yn - 6 * y0) * .85; a = y0 - bn / 2
    return np.hstack([a, bt + bn * N])


def views_of(item, V, N):
    out = []
    if item.bend:
        for ph, s in item.bend[:item_bend_samples]:
            f = bracelet.place(ph, s, True); P_ = f(V); h = 1e-4
            a = ph * DEG + V[:, 1] / bracelet.R_LOOP
            c, sn = np.cos(a), np.sin(a); R = np.zeros((len(V), 3, 3))
            R[:, 0, 0] = s; R[:, 1, 1] = c; R[:, 2, 1] = -sn; R[:, 1, 2] = sn; R[:, 2, 2] = c
            out.append((P_, np.einsum('nij,nj->ni', R, N), R))
        return out
    ps = item.poses if len(item.poses) <= 8 else [item.poses[i] for i in np.linspace(0, len(item.poses) - 1, 7).astype(int)]
    for M in ps:
        for j in range(max(1, item.spin)):
            Q = M @ rot('z', TAU * j / max(1, item.spin)) if item.spin else M
            out.append((V @ Q[:3, :3].T + Q[:3, 3], N @ Q[:3, :3].T, Q[:3, :3]))
    return out


item_bend_samples = 1


def vis_sets(item, V, N, T, ndir, scenes):
    """-> (assembled, alone) coefficient arrays"""
    res = []
    for which in (0, 1):
        views = views_of(item, pull_in(V, T), N)
        if item.spin:
            # the part turns: its own shape is traced in its own frame, the rest stays put
            own = item.mesh
            sc = []
            for vi in range(len(views)):
                M = item.poses[0] @ rot('z', TAU * vi / item.spin)
                sc.append([scene_of([own.moved(M)])] + ([scenes['minus:' + item.name]] if which == 0 else []))
        else:
            sc = [[scenes[('skip%d:' % which) + item.name] if item.skip else scenes['cal' if item.name[:2] == 'c:' else 'all'] if which == 0 else scenes['g:' + item.group]]] * len(views)
        _G['views'], _G['scenes'], _G['off'] = views, sc, item.off
        W = 4
        with Pool(W) as p: parts = p.map(_trace, [(k, ndir, W) for k in range(W)])
        S = sum(sum(pt[v] for v in range(len(views))) for pt in parts)
        res.append(fit(S, N))
    return res


def ao(c, N): return np.clip(c[:, 0] + 2 / 3 * (c[:, 1:4] * N).sum(1), 0, 1)


def split_edges(V, N, T, M, want):
    """conforming split; want(pairs, lengths) -> bool per edge"""
    _, pid = np.unique(np.round(V / 1e-5).astype(np.int64), axis=0, return_inverse=True); pid = pid.reshape(-1)
    E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); Es = np.sort(E, axis=1)
    L = np.linalg.norm(V[Es[:, 0]] - V[Es[:, 1]], axis=1)
    w = want(Es, L)
    pk = np.sort(pid[Es], axis=1); _, pinv = np.unique(pk, axis=0, return_inverse=True); pinv = pinv.reshape(-1)
    mark = np.zeros(pinv.max() + 1, bool); np.logical_or.at(mark, pinv, w); w = mark[pinv]
    if not w.any(): return V, N, T, M, 0
    uq, inv = np.unique(Es[w], axis=0, return_inverse=True); inv = inv.reshape(-1)
    mid = np.full(len(E), -1); mid[w] = inv + len(V)
    q = N[uq[:, 0]] + N[uq[:, 1]]; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    V2 = np.vstack([V, (V[uq[:, 0]] + V[uq[:, 1]]) / 2]); N2 = np.vstack([N, q])
    n = len(T); m = np.c_[mid[:n], mid[n:2 * n], mid[2 * n:]]; code = (m >= 0) @ np.array([1, 2, 4])
    out, om = [T[code == 0]], [M[code == 0]]
    def put(rows, tris): 
        for t in tris: out.append(np.stack(t, 1)); om.append(M[rows])
    for r in range(3):
        a, b, c = r, (r + 1) % 3, (r + 2) % 3
        s = np.nonzero(code == 1 << a)[0]
        if len(s): A, B, C, x = T[s, a], T[s, b], T[s, c], m[s, a]; put(s, [(A, x, C), (x, B, C)])
        s = np.nonzero(code == (1 << a | 1 << b))[0]
        if len(s): A, B, C, x, y = T[s, a], T[s, b], T[s, c], m[s, a], m[s, b]; put(s, [(x, B, y), (A, x, y), (A, y, C)])
    s = np.nonzero(code == 7)[0]
    if len(s): A, B, C, x, y, z = T[s, 0], T[s, 1], T[s, 2], m[s, 0], m[s, 1], m[s, 2]; put(s, [(A, x, z), (x, B, y), (z, y, C), (x, y, z)])
    return V2, N2, np.vstack(out), np.concatenate(om), int(w.sum())


def refine(item, scenes, ndir, rounds):
    V, N, T, M, mats = flat_arrays(item.mesh)
    for _ in range(3):
        V, N, T, M, k = split_edges(V, N, T, M, lambda E, L: L > item.lmax)
        if k == 0: break
    for r in range(rounds):
        c0, c1 = vis_sets(item, V, N, T, ndir, scenes)
        a0, a1 = ao(c0, N), ao(c1, N)
        def want(E, L):
            i, j = E[:, 0], E[:, 1]
            d = np.maximum(np.abs(a0[i] - a0[j]) + .3 * np.linalg.norm(c0[i, 1:] - c0[j, 1:], axis=1), np.abs(a1[i] - a1[j]) + .3 * np.linalg.norm(c1[i, 1:] - c1[j, 1:], axis=1))
            return (L > item.lmin * 1.35) & (d * np.minimum(L / .8, 1.6) > item.thr)
        V, N, T, M, k = split_edges(V, N, T, M, want)
        if k == 0: break
    out = Mesh()
    for i, name in enumerate(mats):
        t = T[M == i]; u, inv = np.unique(t, return_inverse=True); out.add(name, V[u], N[u], inv.reshape(-1, 3))
    item.mesh = out


def collect():
    it = []
    A = lambda *a, **k: it.append(Item(*a, **k))
    A('case', clean(tess(build_case(), case_mat, .008, .14)), 'case', lmin=.5, lmax=2.6, thr=.24)
    A('crown', head.build_crown(), 'case', lmin=.4, thr=.24)
    A('flute', head.build_flute(), 'bezel', poses=[rot('z', k * TAU / head.FLUTES) for k in range(head.FLUTES)], lmin=.25)
    A('insert', clean(head.build_insert()), 'bezel', lmin=.8, lmax=9, thr=.4, skip=('pearl',))
    A('pearl', head.build_pearl(), 'bezel')
    A('crystal', head.build_crystal(), 'crystal', occ=False)
    A('dial', clean(head.build_dial()), 'dial', lmin=.6, lmax=9, thr=.5, skip=('mark12', 'bar', 'dot', 'hour', 'minute', 'second'))
    A('rehaut', head.build_rehaut(), 'dial', lmin=.5)
    tri, bat, dot = head.marker_units()
    at = lambda h: rot('z', -h * 30 * DEG)
    A('mark12', tri, 'dial', lmin=.3); A('bar', bat, 'dial', poses=[at(h) for h in (3, 6, 9)], lmin=.3); A('dot', dot, 'dial', poses=[at(h) for h in range(12) if h % 3], lmin=.3)
    H, Mi, S = head.build_hands()
    for n, m in (('hour', H), ('minute', Mi), ('second', S)): A(n, clean(m), 'dial', spin=5, lmin=.6, occ=False)
    back = head.build_caseback(); g = Mesh(); g.prims['glass'] = back.prims.pop('glass')
    A('back', clean(back), 'back', lmin=.8, thr=.3); A('backglass', g, 'crystal', occ=False)
    u, half, e, cl = bracelet.build_bracelet()
    fs = lambda base, s: [(sg * (base + bracelet.PITCH_DEG * (k + .5)), s) for sg in (1, -1) for k in range(bracelet.ROWS)]
    side = u['side']; pins = u['pin']
    order = lambda l: [l[2]] + l[:2] + l[3:]        # the third link stands for all when baking
    A('linkR', side, 'band', bend=order(fs(bracelet.PHI_S, 1)), lmin=.6, thr=.24, off=.025); A('linkL', side.moved(mirror('x')), 'band', bend=order(fs(bracelet.PHI_S, 1)), lmin=.6, thr=.24, off=.025)
    A('linkC', u['centre'], 'band', bend=order(fs(bracelet.PHI_C, 1)), lmin=.6, thr=.24, off=.025)
    # the links next to the clasp can be taken out: their screws show in the flank on the crown's side
    A('pin', pins, 'band', bend=[(sg * (bracelet.PHI_S + bracelet.PITCH_DEG * (k + .5) + 2.4), 1) for sg in (1, -1) for k in (3, 4, 5)], lmin=.4, off=.012, occ=False)
    A('end', e, 'band', poses=[np.eye(4), rot('z', math.pi)], lmin=.4)
    A('clasp', cl.map(bracelet.place(180, 1, False)), 'band', lmin=.8, off=.025)
    c = calibre.build_calibre()
    lev = dict(plate='plate', barrel='barrel', centre='wheels', third='wheels', fourth='wheels', escape='wheels', pallet='pallet', palletBridge='pallet', barrelBridge='bridges', trainBridge='bridges', balance='balance', cock='balance')
    for k, m in c.items():
        ax = calibre.AXES.get(k); M = MOUNT @ (trans(*calibre.P[ax], 0) if ax else np.eye(4))
        A('c:' + k, m, 'c:' + lev[k], poses=[M], spin=6 if ax and k not in ('pallet',) else 0, lmax=1.5 if k in ('plate', 'barrelBridge', 'trainBridge', 'cock') else 3.0, lmin=.4 if k in ('plate', 'barrelBridge', 'trainBridge', 'cock') else .6, thr=.24)
    return it


def main(ndir_ref=96, ndir=768, rounds=3):
    t0 = time.time()
    it = collect(); orient(it)
    print('collected', len(it), 'items', sum(i.mesh.tris for i in it), 'unique tris', round(time.time() - t0, 1), 's', flush=True)
    W = {i.name: i.world() for i in it}
    drawn = {i.name: W[i.name].tris for i in it}
    print('drawn', sum(drawn.values()))
    scenes = {'all': scene_of([W[i.name] for i in it if i.occ])}
    scenes['cal'] = scene_of([W[i.name] for i in it if i.name[:2] == 'c:'])
    for g in {i.group for i in it}:
        ms = [W[i.name] for i in it if i.group == g and (i.occ or g == 'crystal')]
        if g != 'crystal': scenes['g:' + g] = scene_of(ms)
    for i in it:
        if i.spin: scenes['minus:' + i.name] = scene_of([W[j.name] for j in it if j.occ and j is not i and (j.name[:2] == 'c:') == (i.name[:2] == 'c:')])
    for i in it:
        if i.skip:
            scenes['skip0:' + i.name] = scene_of([W[j.name] for j in it if j.occ and j.name not in i.skip])
            scenes['skip1:' + i.name] = scene_of([W[j.name] for j in it if j.occ and j.group == i.group and j.name not in i.skip])
    print('scenes', round(time.time() - t0, 1), flush=True)
    out = {}
    for i in it:
        if set(i.mesh.prims) <= GLASS:
            out[i.name] = dict(prims={k: dict(v=v, n=n, t=t) for k, (v, n, t) in i.mesh.prims.items()}, poses=i.poses, group=i.group); continue
        b4 = i.mesh.tris
        t1 = time.time()
        refine(i, scenes, ndir_ref, rounds)
        V, N, T, M, mats = flat_arrays(i.mesh)
        c0, c1 = vis_sets(i, V, N, T, ndir, scenes)
        o = 0; pr = {}
        for k in mats:
            v, n, t = i.mesh.prims[k]; m = len(v); pr[k] = dict(v=v, n=n, t=t, c0=c0[o:o + m], c1=c1[o:o + m]); o += m
        out[i.name] = dict(prims=pr, poses=i.poses, group=i.group, bend=i.bend)
        print(f'{i.name:14s} {b4:6d} -> {i.mesh.tris:6d} tris {len(V):6d} verts  {time.time() - t1:5.1f}s', flush=True)
    pickle.dump(out, open('out/items.pkl', 'wb'))
    n = sum(sum(len(p['t']) for p in o['prims'].values()) for o in out.values()); v = sum(sum(len(p['v']) for p in o['prims'].values()) for o in out.values())
    print('unique tris', n, 'verts', v, 'total', round(time.time() - t0, 1), 's')


if __name__ == '__main__':
    q = len(sys.argv) > 1 and sys.argv[1] == 'quick'
    main(*((48, 160, 2) if q else (96, 768, 3)))
