"""look.py scene.npz out_prefix 'az,el,dist,lx,ly,lz,fov' ... : several views at once, one process each"""
import sys, numpy as np
from multiprocessing import Pool
from cadkit import Mesh
from preview import render, orbit


def save(path, parts):
    d = {}
    for p, m in parts.items():
        for k, (v, n, t) in m.prims.items():
            d[f'{p}|{k}|v'] = v.astype(np.float32); d[f'{p}|{k}|n'] = n.astype(np.float32); d[f'{p}|{k}|t'] = t.astype(np.int32)
    np.savez(path, **d)


def load(path, only=None):
    z = np.load(path); parts = {}
    for key in z.files:
        p, k, c = key.split('|')
        if c == 'v' and (only is None or p in only):
            parts.setdefault(p, Mesh()).prims[k] = (z[key].astype(float), z[f'{p}|{k}|n'].astype(float), z[f'{p}|{k}|t'])
    return parts


def one(a):
    path, out, spec, size, spp, only = a
    az, el, dist, lx, ly, lz, fov = map(float, spec.split(','))
    render(load(path, only), size=size, eye=orbit(az, el, dist, (lx, ly, lz)), look=(lx, ly, lz), fov=fov, spp=spp, out=out)
    return out


if __name__ == '__main__':
    path, pre, *views = sys.argv[1:]
    only = None
    if views and views[0].startswith('only='):
        only = views.pop(0)[5:].split(',')
    with Pool(4) as p:
        for o in p.imap(one, [(path, f'{pre}{i}.png', v, (760, 760), 8, only) for i, v in enumerate(views)]):
            print(o)
