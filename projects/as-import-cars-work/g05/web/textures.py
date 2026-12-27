# Шаг 4. Текстуры для браузера. Набор = одна серая картинка 2x2: нормаль x, нормаль y / шероховатость, яркость. Так WebP не портит нормали (яркость хранится в полном разрешении).
#   python textures.py <папка X5TEX> <куда> [сторона плитки]
import sys, os, json, numpy as np
from PIL import Image
S, D, N = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 512; os.makedirs(D, exist_ok=True); Image.MAX_IMAGE_PIXELS = None
SETS = 'merino leather perf nappa grain knit carpet mat tetragon brushed belt rib hole dimple sheet prism ticks lathe pillow reflex'.split()
def rd(f): p = os.path.join(S, f+'.png'); return np.asarray(Image.open(p).convert('RGB')).astype(np.float32) if os.path.exists(p) else None
def fit(a, n):
    k = a.shape[0]//n
    return a.reshape(n, k, n, k).mean((1, 3)) if k > 1 else np.kron(a, np.ones((n//a.shape[0],)*2, np.float32)) if a.shape[0] < n else a
tot = 0
def save(im, f, **k):
    global tot; p = os.path.join(D, f+'.webp'); im.save(p, method=6, **k); tot += os.path.getsize(p); print(f, im.size, im.mode, '%.0f КБ' % (os.path.getsize(p)/1e3))
for s in SETS:
    n, o, c = rd(s+'_n'), rd(s+'_orm'), rd(s+'_c'); m = min(N, max(n.shape[0], 256)); m = 256 if s in ('ticks', 'prism', 'pillow', 'reflex', 'belt', 'lathe') else m
    q = [fit(v, m) for v in (n[..., 0], n[..., 1], o[..., 1], c[..., :3]@np.array([.2126, .7152, .0722], np.float32) if c is not None else np.full(n.shape[:2], 255, np.float32))]
    save(Image.fromarray(np.block([[q[0], q[1]], [q[2], q[3]]]).round().clip(0, 255).astype(np.uint8), 'L'), 's_'+s, quality=84)
for f, w, q in (('scr_center', 1920, 88), ('scr_cluster', 1920, 88), ('scr_climate', 1024, 86), ('scr_rear', 1024, 86), ('label_c', 512, 80), ('lamp_c', 256, 80), ('lamp_e', 256, 86), ('glow_c', 8, 95)):
    im = Image.open(os.path.join(S, f+'.png')).convert('RGB'); save(im.resize((w, round(im.height*w/im.width)), Image.LANCZOS) if im.width != w else im, f, quality=q)
im = Image.open(os.path.join(S, 'scr_hud.png')).convert('RGBA'); save(im.resize((1024, 512), Image.LANCZOS), 'scr_hud', quality=88)
a = Image.open(os.path.join(S, 'icons.png')).getchannel('A'); save(a.resize((2048, 2048), Image.LANCZOS), 'icons', quality=80); save(a, 'icons4', quality=72); print('ВСЕГО %.2f МБ' % (tot/1e6))
