import sys, numpy as np, zb, flank, car as C, time
from card import load, back, COL
from PIL import Image
k = sys.argv[1]; f, o = ('doorb', 'DoorB_L') if k == 'r' else ('door', 'DoorF_L'); O = C.Out(); t = time.time()
for a, b, p in load(f, (o,), ()): O.d.setdefault(a, {}).setdefault(b, []).append((p, p*0, None, None))
NAMES = [(o, ('dash_top', 'leather', 'leather_smooth', 'dash_low'))]+([('DoorB_L_Speaker_HiFi', ('plastic_smooth',))] if k == 'r' else [])
Q = C.Out(); 
class Y:
    d = O.d
    def add(s, a, b, D): new.append((b, D))
new = []; flank.add(Y(), o, k, NAMES, C.Car()); print(round(time.time()-t, 1), 'с')
L_ = [q for q in load(f, (o,), ('speaker', 'rubber', 'black'))]+load('grip', (o+'_Seal_In',), ('rubber',)); piv = np.array((1.73050, -.95962, 0) if k == 'r' else (.60806, -.94942, 0)); ang = 65 if k == 'r' else 63
E = [((3.35, -3.0, 1.25), (2.05, -1.35, .88), 100), ((3.0, -2.2, .95), (2.42, -1.60, .78), 60), ((2.9, -2.2, .7), (2.42, -1.60, .95), 60)] if k == 'r' else [((1.9, -2.6, 1.05), (1.12, -1.72, .75), 60), ((1.9, -2.35, .75), (1.05, -1.72, .62), 75), ((1.2, -2.7, .8), (1.05, -1.72, .8), 60)]
im = []; N = {'dash_top': (60, 90, 220), 'leather': (240, 130, 40), 'dash_low': (60, 210, 60)}
for e, t_, l in E:
    zb.view([(p, COL.get(m, (200, 60, 200))) for _, m, p in L_]+[(D['P'], N[b]) for b, D in new], tuple(back(e, piv, ang)), tuple(back(t_, piv, ang)), l, out='_v.png', w=900, h=700, edges=False); im.append(Image.open('_v.png').convert('RGB'))
s = Image.new('RGB', (2700, 700)); [s.paste(a, (900*j, 0)) for j, a in enumerate(im)]; s.save('_c.jpg', quality=92)
