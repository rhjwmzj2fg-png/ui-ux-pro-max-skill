# карта высот изнанки дверей: первое попадание луча из салона наружу по собранной крашеной оболочке двери
import numpy as np, glob, os, sys, asm, car as C, jamb
from mathutils import Vector
from PIL import Image
c = C.Car(); ic = C.Icons(os.environ['X5TEX']); md, O = asm.node('grip', c, ic); H = 2.5
for nm, box in (('DoorF_L_Paint', (574, 1766, 318, 1170)), ('DoorB_L_Paint', (1690, 2880, 336, 1250))):
    P = np.concatenate([t[0] for l in O.d[nm].values() for t in l]).astype(float); T = jamb.tree(dict(P=P)); x, z = np.arange(box[0], box[1], H), np.arange(box[2], box[3], H); X, Z = np.meshgrid(x, z, indexing='ij')
    E = jamb.rays(T, X, Z, -560, -1); S = jamb.rays(T, X, Z, -1300, 1); np.savez('df-%s.npz' % nm, x=x, z=z, E=E, S=S); q = np.nan_to_num(E, nan=1000.); gx, gz = np.gradient(q, H); n = np.stack([-gx, -np.ones_like(gx)*1., -gz], -1); n /= np.linalg.norm(n, axis=-1)[..., None]; l = np.array([.5, -.6, .62]); s = np.clip((n*l).sum(-1), 0, 1); s[np.isnan(E)] = .35; w = (S-E) < 9; im = np.stack([s, s, s], -1); im[w & np.isfinite(E)] *= (1., .75, .75); Image.fromarray((im*255).astype('uint8').transpose(1, 0, 2)[::-1]).resize((len(x)*2, len(z)*2)).save('df-%s.png' % nm); print(nm, len(P), np.nanmin(E), np.nanmax(E))
