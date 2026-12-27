import sys, json, numpy as np, zb
from PIL import Image
COL = {'dash_top': (90, 110, 150), 'leather': (200, 110, 80), 'leather_smooth': (230, 160, 60), 'dash_low': (120, 170, 120), 'black': (60, 60, 60), 'plastic': (150, 120, 180), 'rubber': (90, 90, 90), 'satin_dark': (200, 200, 90), 'stitch': (240, 230, 200), 'stitch_dash': (240, 230, 200), 'speaker': (60, 90, 90), 'satin_graphite': (190, 200, 210), 'plastic_smooth': (170, 90, 170)}
def load(f, pre, skip=()):
    z = np.load(f'keep/{f}.npz', allow_pickle=True); meta = z['meta']; meta = json.loads(str(meta)) if meta.dtype.kind in 'US' else meta.item(); out = []
    for i, k in enumerate(meta['key']):
        if any(k[0].startswith(p) for p in pre) and k[1] not in skip: out.append((k[0], k[1], z[f'{i}P'].astype(float).reshape(-1, 3, 3)))
    return out
def back(p, piv, a):
    a = np.radians(a); c, s = np.cos(a), np.sin(a); d = np.asarray(p, float)-piv; return np.array([c*d[0]-s*d[1], s*d[0]+c*d[1], d[2]])+piv
if __name__ == '__main__':
    k = sys.argv[1]; L = load('doorb' if k == 'r' else 'door', ('DoorB_L',) if k == 'r' else ('DoorF_L',), ('speaker', 'rubber')); L += load('grip', (('DoorB_L' if k == 'r' else 'DoorF_L')+'_Seal_In',), ('rubber',)); piv = np.array((1.73050, -.95962, 0) if k == 'r' else (.60806, -.94942, 0)); ang = 65 if k == 'r' else 63
    E = [((3.35, -3.0, 1.25), (2.05, -1.35, .88), 100), ((3.0, -2.2, .95), (2.42, -1.60, .78), 60), ((2.9, -2.2, .7), (2.42, -1.60, .95), 60)] if k == 'r' else [((1.9, -2.6, 1.05), (1.12, -1.72, .75), 60), ((1.9, -2.35, .75), (1.05, -1.72, .62), 75), ((1.2, -2.7, .8), (1.05, -1.72, .8), 60)]
    im = []
    for e, t, l in E:
        # дверь открыта поворотом на −ang для левой стороны: камеру поворачиваем обратно
        s = 1; ee, tt = back(e, piv, s*ang), back(t, piv, s*ang); print('камера в осях закрытой двери', ee.round(3), tt.round(3)); zb.view([(p, COL.get(m, (200, 60, 200))) for _, m, p in L], tuple(ee), tuple(tt), l, out='_v.png', w=900, h=700); im.append(Image.open('_v.png').convert('RGB'))
    s = Image.new('RGB', (900*len(im), 700)); [s.paste(a, (900*j, 0)) for j, a in enumerate(im)]; s.save(sys.argv[2], quality=92)
