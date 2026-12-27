import numpy as np, car as C, seat, zb, time
from PIL import Image
c = C.Car(); O = C.Out(); t = time.time(); seat.back(c, O, C.Icons(__import__('os').environ['X5TEX'])); print('спинка', round(time.time()-t, 1))
import card; S = []
for o, ms in O.d.items():
    for m, l in ms.items():
        for q in l: P = np.asarray(q[0], float).reshape(-1, 3, 3); k = P.mean(1); k = (k[:, 0] > 1.80) & (k[:, 2] > 1.0); S.append((P[k], {'stitch': (240, 230, 200), 'leather_perf': (160, 100, 80)}.get(m, (190, 120, 90))))
S += [(P[(P.mean(1)[:, 2] > 1.0)], (100, 104, 112)) for o, m, P in card.load('seat', ('Seat_FR_Shell',)) if m != 'icons_white']; np.savez('_bk.npz', **{f'a{i}': s[0] for i, s in enumerate(S)}, c=np.array([s[1] for s in S]))
im = []
for e, t_, l in [((2.35, -.12+.0, 1.32), (1.915, .178, 1.14), 130), ((2.35, 1.05, 1.32), (1.915, .62, 1.14), 110), ((2.30, 1.0, 1.20), (1.85, .63, 1.045), 160)]: zb.view(S, e, t_, l, out='_v.png', w=1000, h=700, edges=False); im.append(Image.open('_v.png').convert('RGB'))
s = Image.new('RGB', (3000, 700)); [s.paste(a, (1000*j, 0)) for j, a in enumerate(im)]; s.save('_c.jpg', quality=92)
