"""быстрый растровый взгляд на куски сетки без Blender: каждый кусок своим цветом, рёбра видны; изнанка красная"""
import numpy as np
from PIL import Image
def view(pieces, eye, tgt, lens=60., w=900, h=700, edges=True, out='zb.png', up=(0, 0, 1)):
    eye, tgt = np.array(eye, float), np.array(tgt, float); f = tgt-eye; f /= np.linalg.norm(f); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); k = lens/36*w
    Z = np.full((h, w), 1e9); C = np.full((h, w, 3), 235, np.uint8)
    for P, col in pieces:
        P = np.asarray(P, float).reshape(-1, 3, 3); q = P-eye; z = q@f; ok = (z > .01).all(1); P, q, z = P[ok], q[ok], z[ok]; x = w/2+(q@r)/z*k; y = h/2-(q@u)/z*k; n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); nn = np.linalg.norm(n, axis=1); n /= np.maximum(nn, 1e-15)[:, None]; m = P.mean(1); d = eye-m; d /= np.linalg.norm(d, axis=1)[:, None]; c = (n*d).sum(1)
        for i in range(len(P)):
            x0, x1, y0, y1 = int(max(0, np.floor(x[i].min()))), int(min(w-1, np.ceil(x[i].max()))), int(max(0, np.floor(y[i].min()))), int(min(h-1, np.ceil(y[i].max())))
            if x1 < x0 or y1 < y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5); a, b, g = [(x[i, j], y[i, j]) for j in range(3)]; D = (b[0]-a[0])*(g[1]-a[1])-(g[0]-a[0])*(b[1]-a[1])
            if abs(D) < 1e-9: continue
            v = ((X-a[0])*(g[1]-a[1])-(g[0]-a[0])*(Y-a[1]))/D; t = ((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D; s = 1-v-t; ins = (v >= 0) & (t >= 0) & (s >= 0)
            if not ins.any(): continue
            iz = s/z[i, 0]+v/z[i, 1]+t/z[i, 2]; zz = 1/np.where(ins, iz, 1); sub = Z[y0:y1+1, x0:x1+1]; hit = ins & (zz < sub); sub[hit] = zz[hit]
            base = np.array(col if c[i] > 0 else (220, 60, 60), float)*(.35+.65*abs(c[i])); px = np.broadcast_to(base, X.shape+(3,)).copy()
            if edges:
                L_ = [np.hypot(b[0]-g[0], b[1]-g[1]), np.hypot(a[0]-g[0], a[1]-g[1]), np.hypot(a[0]-b[0], a[1]-b[1])]; e = np.minimum.reduce([s*abs(D)/max(L_[0], 1e-6), v*abs(D)/max(L_[1], 1e-6), t*abs(D)/max(L_[2], 1e-6)]); px[e < .7] = 30
            C[y0:y1+1, x0:x1+1][hit] = px[hit]
    Image.fromarray(C).save(out)
