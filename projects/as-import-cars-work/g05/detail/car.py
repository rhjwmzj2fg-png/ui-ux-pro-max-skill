# Доступ к деталям BMW и сборка результата.
import bpy, json, os, numpy as np, geo, lib as L
X = os.environ.get('X5DIR', '.')   # папка с ids.blend и parts.json
class Car:
    def __init__(s): bpy.ops.wm.open_mainfile(filepath=os.path.join(X, 'ids.blend')); s.I = {int(k): v for k, v in json.load(open(os.path.join(X, 'parts.json'))).items()}; s.C = {}; s.src = bpy.context.scene; s.O = {o.name: o for o in bpy.data.objects}
    def raw(s, *n, mend=True):
        """детали по номерам, треугольники как у BMW; mend: исправить нормали, которые в файле смотрят мимо граней"""
        out = []
        for i in n:
            p = s.I[i]
            if p['o'] not in s.C: s.C[p['o']] = geo.read(s.O[p['o']])
            D = geo.pick(s.C[p['o']], [p['r']]); q = geo.twins(geo.slim(geo.twins(D))) if mend else D; big = np.linalg.norm(np.cross(q['P'][:, 1]-q['P'][:, 0], q['P'][:, 2]-q['P'][:, 0]), axis=1) > 1e-9; out.append(geo.holes(geo.byhand(geo.mend(q), i)) if mend and big.sum() > 1 else D)
        return geo.join(out)
    def smooth(s, *n, k=4, **q): return geo.tess(s.raw(*n), k, **q)
def world(D, scale=1.): D = dict(D); D['uv'] = geo.boxuv(D, scale); return D
def planar(D, f): D = dict(D); q = (D['P']-f[0])@f[1].T; D['uv'] = q[..., :2]; return D
class Out:
    """объект -> материал -> треугольники"""
    def __init__(s): s.d = {}; s.piv = {}
    def add(s, obj, mat, *D):
        for d in D:
            if isinstance(d, (list, tuple)): s.add(obj, mat, *d); continue
            if d is None or not len(d['P']): continue
            if d.get('uv') is None: d = world(d)
            A = d.get('A'); A = np.ones(d['P'].shape[:2]) if A is None else A; s.d.setdefault(obj, {}).setdefault(mat, []).append((d['P'], d['N'], d['uv'], A))
    def emit(s, M, coll):
        R = {}
        for o, ms in s.d.items():
            P, N, U, A, K, keys = [], [], [], [], [], list(ms)
            for i, k in enumerate(keys):
                l = ms[k]
                if k in geo.FINE and os.environ.get('FINE', '0') != '0': x = geo.fine([np.concatenate([np.asarray(q[j], float) for q in l]) for j in range(4)][:3]+[np.concatenate([np.asarray(q[3], float) for q in l])[..., None]]); l = [(x[0], x[1], x[2], x[3][..., 0])]
                for p, n, u, a in l: P.append(p); N.append(n); U.append(u); A.append(a); K.append(np.full(len(p), i, np.int32))
            P = np.concatenate(P); K = np.concatenate(K); w, _ = geo.weld(P, 1e-7); ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2]); pv = np.array(s.piv.get(o, (0, 0, 0)), float)
            ob = geo.build(o, dict(P=P[ok]-pv, N=np.concatenate(N)[ok], A=np.concatenate(A)[ok]), None, np.concatenate(U)[ok], coll, 1e-7); ob.location = pv
            for k in keys: ob.data.materials.append(M[k])
            ob.data.polygons.foreach_set('material_index', K[ok]); R[o] = ob
        return R
    def stat(s): return {o: sum(len(q[0]) for l in ms.values() for q in l) for o, ms in s.d.items()}
class Icons:
    def __init__(s, tex): s.J = json.load(open(os.path.join(tex, 'icons.json')))
    def __call__(s, name, f, c=(0, 0), k=1., lift=.00006, rot=0., fit=None, warp=None, n=1):
        """наклейка name в рамке f, центр c (м); warp переносит точки на кривую поверхность"""
        j = s.J[name]; w, h = j['mm'][0]*.001*k, j['mm'][1]*.001*k; u0, v0, u1, v1 = j['uv']; a, b = np.meshgrid(np.linspace(0, 1, n+1), np.linspace(0, 1, n+1), indexing='ij'); x, y = (a-.5)*w, (b-.5)*h; r = np.radians(rot); X = np.stack([c[0]+x*np.cos(r)-y*np.sin(r), c[1]+x*np.sin(r)+y*np.cos(r), np.full_like(x, lift)], -1); D = L.surf(X, uv=np.stack([u0+(u1-u0)*a, v0+(v1-v0)*b], -1))
        if warp: D = L.warp(D, warp)
        return L.put(D, f)
