"""Quick look renderer: embree rays, polished/satin metal under a studio of softboxes. Offline only."""
import math, sys
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from PIL import Image

MATS = {
    # colour, roughness, metal, coat
    'polish': ((.83, .84, .85), .05, 1, 0), 'satin': ((.78, .79, .80), .30, 1, 0), 'ceramic': ((.012, .012, .013), .06, 0, 0),
    'dial': ((.010, .010, .011), .05, 0, 0), 'lume': ((.90, .90, .86), .6, 0, 0), 'hand': ((.87, .88, .89), .04, 1, 0),
    'mark': ((.80, .80, .81), .25, 1, 0), 'dark': ((.05, .05, .05), .5, 0, 0), 'rehaut': ((.62, .63, .64), .22, 1, 0),
    'plate': ((.80, .80, .79), .25, 1, 0), 'bridge': ((.84, .85, .86), .18, 1, 0), 'bevel': ((.90, .91, .92), .04, 1, 0),
    'brass': ((.86, .68, .38), .20, 1, 0), 'gold': ((.88, .66, .36), .12, 1, 0), 'steel': ((.80, .81, .83), .08, 1, 0),
    'snail': ((.78, .79, .81), .2, 1, 0), 'blue': ((.07, .12, .42), .1, 1, 0), 'ruby': ((.55, .02, .09), .05, 0, 0),
    'slot': ((.02, .02, .03), .5, 0, 0), 'bside': ((.70, .71, .72), .3, 1, 0), 'bunder': ((.60, .61, .62), .4, 1, 0), 'sink': ((.88, .89, .9), .06, 1, 0), 'gilt': ((.90, .68, .36), .2, 1, 0), 'balance': ((.86, .70, .44), .12, 1, 0), 'spring': ((.10, .15, .42), .2, 1, 0), 'platinum': ((.86, .86, .85), .35, 1, 0), 'print': ((.86, .86, .83), .6, 0, 0), 'caseback': ((.78, .79, .80), .28, 1, 0), 'engraved': ((.30, .31, .32), .4, 1, 0),
}


def softbox(d, c, u, v, hw, hh, soft):
    """soft-edged rectangle on the sphere of directions, centre c, half sizes as tangents"""
    z = d @ c
    x = (d @ u) / np.maximum(z, 1e-3); y = (d @ v) / np.maximum(z, 1e-3)
    qx = np.clip((hw + soft - np.abs(x)) / (2 * soft), 0, 1); qy = np.clip((hh + soft - np.abs(y)) / (2 * soft), 0, 1)
    s = lambda t: t * t * (3 - 2 * t)
    return np.where(z > 0, s(qx) * s(qy), 0)


def frame(c, up=(0, 1, 0)):
    c = np.array(c, float); c /= np.linalg.norm(c)
    u = np.cross(up, c); u /= np.linalg.norm(u)
    return c, u, np.cross(c, u)


BOXES = [((-.45, .75, .55), .9, .55, .25, 3.2), ((.95, .15, .45), .22, 1.1, .12, 2.8), ((0, 1, -.15), 1.2, .5, .3, 2.2), ((-1, -.1, .1), .35, .8, .2, 1.2), ((.2, .3, -1), 1.0, .6, .3, 1.2)]


def env(d):
    y = d[:, 1]
    base = np.where(y > 0, .28 + .42 * np.clip(y, 0, 1) ** .7, .28 - .20 * np.clip(-y, 0, 1) ** .5)
    for c, hw, hh, soft, k in BOXES:
        base = base + k * softbox(d, *frame(c), hw, hh, soft)
    return base[:, None] * np.array([1.0, 1.0, .985])


class Scene:
    def __init__(self, parts):
        """parts: {name: Mesh}"""
        V, N, T, M = [], [], [], []
        self.names = []
        o = 0
        for part in parts.values():
            for m, (v, n, t) in part.prims.items():
                if m == 'glass':
                    continue
                if m not in self.names:
                    self.names.append(m)
                V.append(v); N.append(n); T.append(t + o); M.append(np.full(len(t), self.names.index(m))); o += len(v)
        self.V = np.vstack(V).astype(np.float32); self.N = np.vstack(N); self.T = np.vstack(T); self.M = np.concatenate(M)
        self.scene = EmbreeScene()
        TriangleMesh(self.scene, self.V, self.T.astype(np.int32))

    def hit(self, o, d):
        r = self.scene.run(o.astype(np.float32), d.astype(np.float32), output=True)
        return r['primID'], r['tfar'], r['u'], r['v']

    def occluded(self, o, d):
        return self.scene.run(o.astype(np.float32), d.astype(np.float32), query='OCCLUDED') != -1

    def shade(self, o, d, depth, rng):
        pid, t, u, v = self.hit(o, d)
        out = env(d) if depth else np.full((len(o), 3), .84)
        h = pid >= 0
        if not h.any():
            return out, h
        i = np.nonzero(h)[0]
        T = self.T[pid[i]]
        a = (1 - u[i] - v[i])[:, None]
        n = self.N[T[:, 0]] * a + self.N[T[:, 1]] * u[i][:, None] + self.N[T[:, 2]] * v[i][:, None]
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        dd = d[i]
        p = o[i] + dd * t[i][:, None]
        n = np.where((n * dd).sum(1, keepdims=True) > 0, -n, n)
        col = np.zeros((len(i), 3))
        tab = [MATS.get(k, ((1, 0, 1), .5, 0, 0)) for k in self.names]
        C = np.array([m[0] for m in tab])[self.M[pid[i]]]; R = np.array([m[1] for m in tab])[self.M[pid[i]]][:, None]; Me = np.array([m[2] for m in tab])[self.M[pid[i]]][:, None]
        # jittered normal ~ GGX
        j = rng.normal(size=n.shape) * R * .7
        nn = n + j - n * (j * n).sum(1, keepdims=True)
        nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        r = dd - 2 * nn * (dd * nn).sum(1, keepdims=True)
        bad = (r * n).sum(1) < 0.02
        r[bad] = r[bad] + n[bad] * (.04 - (r[bad] * n[bad]).sum(1, keepdims=True)); r /= np.linalg.norm(r, axis=1, keepdims=True)
        F0 = np.where(Me > .5, C, .045)
        ct = np.clip(-(dd * n).sum(1, keepdims=True), 0, 1)
        F = F0 + (1 - F0) * (1 - ct) ** 5
        q = p + n * 2e-3
        if depth < 3:
            spec, _ = self.shade(q, r, depth + 1, rng)
        else:
            spec = np.full((len(i), 3), .1)
        col += F * spec
        # diffuse
        dm = Me[:, 0] < .5
        if dm.any():
            k = np.nonzero(dm)[0]
            s = rng.normal(size=(len(k), 3)); s /= np.linalg.norm(s, axis=1, keepdims=True)
            w = n[k] + s; w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-6)
            occ = self.occluded(q[k], w)
            col[k] += (1 - F[k]) * C[k] * np.where(occ[:, None], .15, env(w))
        out[i] = col
        return out, h


def render(parts, size=(900, 900), eye=(0, 0, 160), look=(0, 0, 0), up=(0, 1, 0), fov=20, spp=16, out='p.png', seed=1, bg=(.914, .929, .902)):
    sc = parts if isinstance(parts, Scene) else Scene(parts)
    W, H = size
    eye = np.array(eye, float); look = np.array(look, float)
    f = look - eye; f /= np.linalg.norm(f)
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
    k = math.tan(math.radians(fov) / 2)
    rng = np.random.default_rng(seed)
    acc = np.zeros((H * W, 3)); al = np.zeros(H * W)
    yy, xx = np.mgrid[0:H, 0:W]
    for s in range(spp):
        jx, jy = rng.random(2)
        x = ((xx.ravel() + jx) / W * 2 - 1) * k * W / H; y = (1 - (yy.ravel() + jy) / H * 2) * k
        d = f + x[:, None] * r + y[:, None] * u
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        c, h = sc.shade(np.broadcast_to(eye, d.shape).copy(), d, 0, rng)
        acc += np.where(h[:, None], c, 0); al += h
    c = acc / np.maximum(al, 1)[:, None]
    # filmic-ish curve
    c = np.clip(c * .92, 0, None); c = (c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14)
    a = (al / spp)[:, None]
    lin_bg = np.array(bg) ** 2.2
    img = np.clip(c * a + lin_bg * (1 - a), 0, 1) ** (1 / 2.2)
    Image.fromarray((img.reshape(H, W, 3) * 255).astype(np.uint8)).save(out)
    return sc


def orbit(az, el, dist, look=(0, 0, 0)):
    a, e = math.radians(az), math.radians(el)
    return (look[0] + dist * math.cos(e) * math.sin(a), look[1] + dist * math.sin(e), look[2] + dist * math.cos(e) * math.cos(a))
