# Сверка браузера с Blender по линейной яркости: python cmp.py <кадр.f32> <ширина> <высота> <кадр.exr> <куда.jpg> [множитель показа]
# слева Blender, в середине браузер (один и тот же показ), справа отношение яркости: серый = равно, синее = в браузере темнее, красное = светлее
import sys, numpy as np, bpy
from PIL import Image
f, W, H, e, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]; K = float(sys.argv[6]) if len(sys.argv) > 6 else 1.
A = np.fromfile(f, np.float32).reshape(H, W, 3); im = bpy.data.images.load(e); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; B = np.empty(w*h*4, np.float32); im.pixels.foreach_get(B); B = B.reshape(h, w, 4)[::-1, :, :3]
if (w, h) != (W, H): B = np.stack([np.asarray(Image.fromarray(B[..., c]).resize((W, H), Image.BOX)) for c in range(3)], -1)
def aces(x):   # тот же ACES, что в three.js
    M1 = np.array([[.59719, .35458, .04823], [.07600, .90834, .01566], [.02840, .13383, .83777]]); M2 = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]]); v = (np.maximum(x, 0)*K/.6)@M1.T; v = (v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081); v = np.clip(v@M2.T, 0, 1); return np.where(v <= .0031308, v*12.92, 1.055*v**(1/2.4)-.055)
from scipy import ndimage as nd
lum = lambda x: nd.gaussian_filter(np.maximum(x, 0)@np.array([.2126, .7152, .0722]), W/400); a, b = lum(A), lum(B); r = np.log2((a+2e-3)/(b+2e-3)); g = np.clip(r/2, -1, 1); base = np.clip(aces(np.repeat(b[..., None], 3, 2)), 0, 1)*.35+.3; D = np.stack([base[..., 0]+np.maximum(g, 0)*.6-np.maximum(-g, 0)*.2, base[..., 1]-np.abs(g)*.25, base[..., 2]+np.maximum(-g, 0)*.6-np.maximum(g, 0)*.2], -1)
Image.fromarray((np.concatenate([aces(B), aces(A), np.clip(D, 0, 1)], 1)*255+.5).astype(np.uint8)).save(out, quality=91)
n = 8; q = r[:H//n*n, :W//n*n].reshape(n, H//n, n, W//n); print('отношение браузер/Blender, 2^x, по клеткам 8x8:'); [print(' '.join('%5.1f' % v for v in row)) for row in np.median(q, (1, 3))]; print('медиана %.2f, разброс %.2f' % (np.median(r), np.percentile(r, 84)-np.percentile(r, 16)))
