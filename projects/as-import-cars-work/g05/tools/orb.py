# разворот фото на поверхность передней детали BMW (местные оси a=|y|, z, h=-x): ./p.sh orb.py <выход> <мм/px> a0,a1,z0,z1 <номер детали> <+1 правая | -1 левая> "камера[:гамма],…" [сетка мм] [контур: имя из front.py]
import sys, os, numpy as np; import car as C, front, slz; from PIL import Image, ImageDraw; from scipy.interpolate import RectBivariateSpline as RB; from scipy.ndimage import map_coordinates as mc
o, k, b, n, sd, cams = sys.argv[1], float(sys.argv[2]), [float(v) for v in sys.argv[3].split(',')], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6].split(','); st = float(sys.argv[7]) if len(sys.argv) > 7 else 10; a0, a1, z0, z1 = b
c = C.Car(); s, h = front.skinned(c, n); A, Z = np.linspace(a0-2, a1+2, int((a1-a0)/4)+3), np.linspace(z0-2, z1+2, int((z1-z0)/4)+3); G, F = np.meshgrid(A, Z, indexing='ij')
def H(a, z):
    out = np.full(a.shape, np.nan)
    for i in np.ndindex(a.shape):
        r = s.ray((float(a[i]), float(z[i]), 1100.), (0, 0, -1.))[0]
        if r is not None: out[i] = r[2]
    return out
V = H(G, F); m = np.isfinite(V)
if not m.all(): from scipy.interpolate import NearestNDInterpolator as NN; V[~m] = NN(np.c_[G[m], F[m]], V[m])(G[~m], F[~m]); print('дыр', (~m).sum())
f = RB(A, Z, V, kx=3, ky=3, s=len(A)*len(Z)*.02**2); a, z = np.meshgrid(np.arange(a0, a1, k), np.arange(z1, z0, -k)); hh = f.ev(a, z); P = np.stack([-hh, sd*a, z], -1); T = []
for q in cams:
    cam, _, g = q.partition(':'); g = float(g or 1); U = slz.U(cam); im = Image.open(U.J['photo']).convert('RGB'); sc = im.size[0]/U.J['size'][0]; uv = U.px(P.reshape(-1, 3)); I = np.asarray(im, float); X = np.stack([mc(I[..., j], [(uv[:, 1]+.5)*sc-.5, (uv[:, 0]+.5)*sc-.5], order=1) for j in range(3)], -1).reshape(a.shape+(3,)); J = Image.fromarray((255*np.clip(X/255, 0, 1)**g).astype(np.uint8)); d = ImageDraw.Draw(J)
    for v in np.arange(np.ceil(a0/st)*st, a1, st): x = (v-a0)/k; d.line((x, 0, x, 9), fill=(255, 40, 40)); d.text((x+2, 0), f'{v:g}', fill=(255, 40, 40))
    for v in np.arange(np.ceil(z0/st)*st, z1, st): y = (z1-v)/k; d.line((0, y, 9, y), fill=(255, 40, 40)); d.text((11, y-5), f'{v:g}', fill=(255, 40, 40))
    if len(sys.argv) > 8:
        t = getattr(front, sys.argv[8]); t = np.array([q_[:2] for q_ in t]); d.line([((p[0]-a0)/k, (z1-p[1])/k) for p in np.vstack([t, t[:1]])], fill=(255, 60, 60))
    T.append(J)
W = max(t.size[0] for t in T); O = Image.new('RGB', (W, sum(t.size[1]+6 for t in T)), (255, 255, 255)); y = 0
for t in T: O.paste(t, (0, y)); y += t.size[1]+6
O.save(o, quality=92); print(O.size)
