"""items.pkl -> raw arrays for the packer, plus the crease lines used by the technical drawing"""
import json, pickle, sys
import numpy as np
from cadkit import *
from head import ins_z

CREASE = dict(case=24, crown=32, flute=40, insert=60, pearl=30, crystal=30, dial=60, rehaut=30, mark12=40, bar=40, dot=40, hour=40, minute=40, second=40, linkR=30, linkC=30, end=30)

# engraved and printed shapes have two outlines a hair apart: draw the upper one
UPPER = dict(insert=lambda p: p[:, 2] > ins_z(np.hypot(p[:, 0], p[:, 1])) - .03, dial=lambda p: p[:, 2] > .008)


def creases(prims, deg, skip=('slot',), keep=None):
    V, T, o = [], [], 0
    for k, p in prims.items():
        if k in skip: continue
        V.append(p['v']); T.append(p['t'] + o); o += len(p['v'])
    V, T = np.vstack(V), np.vstack(T)
    key, inv = np.unique(np.round(V / 2e-4).astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1)
    pos = np.zeros((len(key), 3)); pos[inv] = V; T = inv[T]
    f = np.cross(pos[T[:, 1]] - pos[T[:, 0]], pos[T[:, 2]] - pos[T[:, 0]]); L = np.linalg.norm(f, axis=1); ok = L > 1e-9; T, f = T[ok], f[ok] / L[ok, None]
    E = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1); F = np.tile(np.arange(len(T)), 3)
    u, i, c = np.unique(E, axis=0, return_inverse=True, return_counts=True); i = i.reshape(-1)
    s = np.zeros((len(u), 3)); np.add.at(s, i, f[F])
    # for a pair of faces |n1 + n2| = 2 cos(half the angle between them)
    crease = (c == 1) | ((c == 2) & (np.linalg.norm(s, axis=1) < 2 * np.cos(deg * DEG / 2)))
    e = u[crease]
    # straight runs collapse into one segment
    deg_ = np.bincount(e.ravel(), minlength=len(pos)); nb = {}
    for a, b in e: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    alive = {tuple(x) for x in e}
    for v in np.nonzero(deg_ == 2)[0]:
        a, b = nb[v]
        if a == b: continue
        d1 = pos[v] - pos[a]; d2 = pos[b] - pos[v]; l1, l2 = np.linalg.norm(d1), np.linalg.norm(d2)
        if l1 < 1e-9 or l2 < 1e-9 or d1 @ d2 / l1 / l2 < .99995: continue
        alive.discard((min(a, v), max(a, v))); alive.discard((min(b, v), max(b, v))); alive.add((min(a, b), max(a, b)))
        nb[a][nb[a].index(v)] = b; nb[b][nb[b].index(v)] = a; nb[v] = [a, a]
    e = np.array(sorted(alive), int).reshape(-1, 2)
    e = e[np.linalg.norm(pos[e[:, 0]] - pos[e[:, 1]], axis=1) > 1e-3]
    if keep is not None: e = e[keep(pos[e[:, 0]]) | keep(pos[e[:, 1]])]
    return pos[e].reshape(-1, 3)


def link_outline(prims):
    """the centre link has only rounded edges: draw the borders of its top face"""
    V = np.vstack([p['v'] for p in prims.values()]); x, y, z = np.abs(V[:, 0]).max() - .06, np.abs(V[:, 1]).max(), V[:, 2].max(); out = []
    for sx in (-1, 1):
        t = np.linspace(-y + .4, y - .4, 7); out += [p for a, b in zip(t[:-1], t[1:]) for p in ((sx * x, a, z - .05), (sx * x, b, z - .05))]
    for sy in (-1, 1): out += [(-x, sy * (y - .42), z), (x, sy * (y - .42), z), (-x, sy * (y - .02), z - .5), (x, sy * (y - .02), z - .5)]
    return np.array(out)


def main(src='out/items.pkl', dst='out/raw'):
    it = pickle.load(open(src, 'rb')); blob = bytearray(); meta = []
    def put(a):
        o = len(blob); blob.extend(a.tobytes()); return [o, a.size]
    total = 0
    for n, d in it.items():
        m = dict(name=n, group=d['group'], prims=[])
        for k, p in d['prims'].items():
            q = dict(mat=k, v=put(p['v'].astype('<f4')), n=put(p['n'].astype('<f4')), t=put(p['t'].astype('<u4')))
            if 'c0' in p:
                for c in ('c0', 'c1'):
                    a = p[c]; e = np.c_[a[:, 1:4] / 3.2 + .5, (a[:, :1] + .5) / 2]
                    q[c] = put((np.clip(e, 0, 1) * 255 + .5).astype('u1'))
                    while len(blob) % 4: blob.append(0)
            m['prims'].append(q)
        if n in CREASE:
            s = creases(d['prims'], CREASE[n], keep=UPPER.get(n)) if n != 'linkC' else link_outline(d['prims']); m['lines'] = put(s.astype('<f4')); total += len(s) // 2
        meta.append(m)
    open(dst + '.bin', 'wb').write(blob); json.dump(meta, open(dst + '.json', 'w'))
    print('raw', len(blob) // 1024, 'KB, crease segments', total, {m['name']: m['lines'][1] // 6 for m in meta if 'lines' in m})


if __name__ == '__main__': main(*sys.argv[1:])
