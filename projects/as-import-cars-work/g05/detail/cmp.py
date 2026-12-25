# «фото | рендер» из камеры снимка: python cmp.py <камера> <x0,y0,x1,y1 в px кадра 1920> <выход> <узел,узел> [сэмплы] [ширина] [объекты BMW]
import sys, os, json, math, numpy as np, bpy
from mathutils import Vector, Matrix
from scipy.spatial.transform import Rotation as Ro
import asm
cam, box, out, mods = sys.argv[1], [float(x) for x in sys.argv[2].split(',')], sys.argv[3], sys.argv[4].split(','); spp = int(sys.argv[5]) if len(sys.argv) > 5 else 16; W = int(sys.argv[6]) if len(sys.argv) > 6 else 1400; only = sys.argv[7].split(',') if len(sys.argv) > 7 else None
C = json.load(open(os.path.join(os.environ['X5DIR'], f'cam-{cam}.json'))); c, O, M = asm.cabin(mods, only=only); sc = bpy.data.scenes.new('r'); bpy.context.window.scene = sc; O.emit(M, sc.collection); st = O.stat(); print('треугольников', sum(st.values()), st)
R = Ro.from_rotvec(C['rvec']).as_matrix(); W0, H0 = C['size']; co = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(co); sc.camera = co; co.matrix_world = Matrix.Translation(Vector(C['eye']))@Matrix((R.T@np.diag([1, -1, -1.])).tolist()).to_4x4(); co.data.sensor_width = 36; co.data.lens = C['f']/W0*36; co.data.clip_start = .01
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; x0, y0, x1, y1 = box; k = W/(x1-x0); r.resolution_x = int(W0*k); r.resolution_y = int(H0*k); r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0/W0, x1/W0, 1-y1/H0, 1-y0/H0; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THR', 4))
import studio; studio.setup(sc)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXP', 0)); r.image_settings.file_format = 'PNG'; r.filepath = out+'.png'; bpy.ops.render.render(write_still=True)
from PIL import Image
p = C['photo'].replace('/hi/', '/big/'); p = p if os.path.exists(p) else C['photo']; im = Image.open(p).convert('RGB'); s = im.width/W0; a = im.crop([int(q*s) for q in box]); b = Image.open(out+'.png').convert('RGB'); a = a.resize(b.size, Image.LANCZOS); v = b.width > b.height*1.35; g = Image.new('RGB', (b.width, b.height*2+6) if v else (b.width*2+6, b.height), (255, 255, 255)); g.paste(a, (0, 0)); g.paste(b, (0, b.height+6) if v else (b.width+6, 0)); g.save(out, quality=93); print(g.size)
