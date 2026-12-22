"""aoview.py out.png 'az,el,dist,lx,ly,lz,fov' names|all set(0/1): baked occlusion as grey"""
import sys, pickle, numpy as np
from PIL import Image
from cadkit import *
from preview import orbit
from bake import scene_of, fit
import bracelet, math
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
it = pickle.load(open('out/items.pkl', 'rb'))
def view(out, spec, names, which, W=760):
    V, N, T, A = [], [], [], []; o = 0
    for n, d in it.items():
        if names != ['all'] and n not in names: continue
        for k, p in d['prims'].items():
            if 'c0' not in p: continue
            c = p['c%d' % which]; a = np.clip(c[:, 0] + 2 / 3 * (c[:, 1:4] * p['n']).sum(1), 0, 1)
            m = Mesh(); m.prims[k] = (p['v'], p['n'], p['t'])
            ws = [m.map(bracelet.place(ph, s, True)) for ph, s in d['bend']] if d.get('bend') else [m.moved(M) for M in d['poses']]
            for w in ws:
                v, nn, t = w.prims[k]; V.append(v); N.append(nn); T.append(t + o); A.append(a); o += len(v)
    V = np.vstack(V); T = np.vstack(T); A = np.concatenate(A)
    sc = EmbreeScene(); TriangleMesh(sc, V.astype(np.float32), T.astype(np.int32))
    az, el, dist, lx, ly, lz, fov = map(float, spec.split(','))
    eye = np.array(orbit(az, el, dist, (lx, ly, lz))); f = np.array([lx, ly, lz]) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); k = math.tan(math.radians(fov) / 2)
    yy, xx = np.mgrid[0:W, 0:W]; x = ((xx.ravel() + .5) / W * 2 - 1) * k; y = (1 - (yy.ravel() + .5) / W * 2) * k
    d = f + x[:, None] * r + y[:, None] * u; d /= np.linalg.norm(d, axis=1, keepdims=True)
    q = sc.run(np.tile(eye, (W * W, 1)).astype(np.float32), d.astype(np.float32), output=True); h = q['primID'] >= 0
    img = np.full(W * W, .92); t = T[q['primID'][h]]; uu, vv = q['u'][h], q['v'][h]
    img[h] = A[t[:, 0]] * (1 - uu - vv) + A[t[:, 1]] * uu + A[t[:, 2]] * vv
    Image.fromarray((np.clip(img, 0, 1).reshape(W, W) * 255).astype(np.uint8)).save(out)
if __name__ == '__main__':
    view(sys.argv[1], sys.argv[2], sys.argv[3].split(','), int(sys.argv[4]))
