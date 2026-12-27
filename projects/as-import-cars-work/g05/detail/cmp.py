# «фото | рендер» из камеры снимка: python cmp.py <камера> <x0,y0,x1,y1 в px кадра 1920> <выход> <узел,узел> [сэмплы] [ширина] [объекты BMW]
# Искажения объектива убираются с фото, поэтому кадры совпадают и по краям сверхширокого снимка.
import sys, os, json, numpy as np, bpy
from mathutils import Vector, Matrix
from scipy.spatial.transform import Rotation as Ro
from scipy import ndimage
from PIL import Image
import asm, studio
cam, box, out, mods = sys.argv[1], [float(x) for x in sys.argv[2].split(',')], sys.argv[3], [q for q in sys.argv[4].split(',') if q]; spp = int(sys.argv[5]) if len(sys.argv) > 5 else 16; W = int(sys.argv[6]) if len(sys.argv) > 6 else 1400; only = sys.argv[7].split(',') if len(sys.argv) > 7 else None
C = json.load(open(os.path.join(os.environ['X5DIR'], f'cam-{cam}.json'))); EX = os.environ.get('EXT'); pc = os.environ.get('PAINT', '#e4e5e4,0,.30').split(','); c, O, M = asm.cabin(mods, only=only, **(dict(body=True, paint=dict(paint=pc[0], metal=float(pc[1]), rough=float(pc[2]))) if EX else {})); [O.d.pop(q) for q in list(O.d) if EX and only and not any(q.startswith(z) for z in only)]
if os.environ.get('WPOSE'): q = os.environ['WPOSE'].split(','); __import__('alloy').pose(O, json.load(open(os.path.join(os.environ['X5DIR'], f'pose-{q[0]}.json'))), q[1], float(q[2]), q[3], float(q[4]))   # колесо в позе колеса на снимке
sc = bpy.data.scenes.new('r'); bpy.context.window.scene = sc; O.emit(M, sc.collection); st = O.stat(); print('треугольников', sum(st.values()), st)
R = Ro.from_rotvec(C['rvec']).as_matrix(); W0, H0 = C['size']; f, k1, k2 = C['f'], C.get('k1', 0), C.get('k2', 0); cx, cy = np.array([W0, H0])/2+C.get('c0', [0, 0])
def undo(x, y):
    X, Y = (x-cx)/f, (y-cy)/f; a, b = X, Y
    for _ in range(30): r2 = a*a+b*b; d = 1+k1*r2+k2*r2*r2; a, b = X/d, Y/d
    return a*f+cx, b*f+cy
q = np.array([undo(x, y) for x in np.linspace(box[0], box[2], 5) for y in np.linspace(box[1], box[3], 5)]); x0, y0, x1, y1 = q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max(); H = int(W*(y1-y0)/(x1-x0))
co = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(co); sc.camera = co; co.matrix_world = Matrix.Translation(Vector(C['eye']))@Matrix((R.T@np.diag([1, -1, -1.])).tolist()).to_4x4(); w = x1-x0; co.data.sensor_fit = 'HORIZONTAL'; co.data.sensor_width = 36; co.data.lens = f/w*36; co.data.shift_x = ((x0+x1)/2-cx)/w; co.data.shift_y = -((y0+y1)/2-cy)/w; dd = float(np.linalg.norm(np.array(C['eye'])-[1.4, 0, .8])); co.data.clip_start = .01 if dd < 14 else dd-5.; co.data.clip_end = dd+300.
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.cycles.glossy_bounces = 10; r.resolution_x, r.resolution_y = W, H; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THR', 4)); (__import__('ext').stage(sc, EX) if EX else studio.setup(sc)); sc.cycles.transparent_max_bounces = 20
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXP', 0)); r.image_settings.file_format = 'PNG'; r.filepath = out+'.png'; bpy.ops.render.render(write_still=True)
p = C['photo'].replace('/hi/', '/big/'); p2 = p.replace('_', ' '); p = p if os.path.exists(p) else p2 if os.path.exists(p2) else C['photo']
if not os.path.exists(p): d = os.path.dirname(p2); p = C['photo']
if '/hi/' in p:
    n = os.path.basename(p).replace('_', ' '); g = os.path.join(os.path.dirname(p).replace('/hi', '/big'), n); p = g if os.path.exists(g) else p
im = np.asarray(Image.open(p).convert('RGB'), np.float32); s = im.shape[1]/W0; xx, yy = np.meshgrid(x0+(np.arange(W)+.5)*w/W, y0+(np.arange(H)+.5)*w/W); a, b = (xx-cx)/f, (yy-cy)/f; r2 = a*a+b*b; d = 1+k1*r2+k2*r2*r2; u, v = (a*d*f+cx)*s-.5, (b*d*f+cy)*s-.5; A = Image.fromarray(np.stack([ndimage.map_coordinates(im[..., i], [v, u], order=1, mode='constant') for i in range(3)], -1).clip(0, 255).astype(np.uint8))
b = Image.open(out+'.png').convert('RGB'); v = W > H*1.35; g = Image.new('RGB', (W, H*2+6) if v else (W*2+6, H), (255, 255, 255)); g.paste(A, (0, 0)); g.paste(b, (0, H+6) if v else (W+6, 0)); g.save(out, quality=93); print(g.size)
