import numpy as np, zb, car as C
from card import load, back, COL
from PIL import Image
c = C.Car(); R = lambda *ids: [(np.asarray(c.raw(i)['P'], float).reshape(-1, 3, 3), col) for i, col in ids]; im = []
A = R((118, (120, 170, 120)), (114, (200, 110, 80)), (119, (220, 130, 80)), (116, (90, 110, 150)), (122, (150, 120, 180)), (115, (90, 90, 90))); B = R(*[(i, col) for i, col in ((3, (120, 170, 120)), (10, (200, 110, 80)), (8, (90, 110, 150)), (9, (220, 130, 80)), (11, (240, 160, 60)), (5, (150, 120, 180)), (4, (90, 140, 180)), (13, (90, 90, 90)))])
for D, piv, ang, V in ((A, (.60806, -.94942, 0), 63, [((1.9, -2.6, 1.05), (1.12, -1.72, .75), 60), ((1.9, -2.35, .75), (1.05, -1.72, .62), 75)]), (B, (1.73050, -.95962, 0), 65, [((3.35, -3.0, 1.25), (2.05, -1.35, .88), 100), ((3.0, -2.2, .95), (2.42, -1.60, .78), 60)])):
    for e, t, l in V: zb.view(D, tuple(back(e, np.array(piv), ang)), tuple(back(t, np.array(piv), ang)), l, out='_v.png', w=900, h=700); im.append(Image.open('_v.png').convert('RGB'))
s = Image.new('RGB', (1800, 1400)); [s.paste(a, (900*(j % 2), 700*(j//2))) for j, a in enumerate(im)]; s.save('_c.jpg', quality=92)
