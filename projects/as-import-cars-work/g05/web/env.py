# Шаг 7. Студия для браузера: панорама для отражений и цвет пола и стен (циклорамы) по вершинам.   python env.py <куда> [сэмплы]
# studio.webp: яркость сжата логарифмом: L = (2^(v*8) - 1) / 255 * MAX; cyc.json: профиль стены и яркости
import sys, os, json, math, numpy as np, bpy
import ext
from mathutils import Vector
from PIL import Image
D, SPP = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 96; os.makedirs(D, exist_ok=True); MAX = 24.; W = 2048
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ext.stage(sc, 'studio')
for o in sc.objects:
    if o.type == 'MESH' and o.name.startswith('p'): o.visible_camera = True
co = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(co); sc.camera = co; co.location = (1.45, 0, .85); co.rotation_euler = Vector((1, 0, 0)).to_track_quat('-Z', 'Y').to_euler(); co.data.type = 'PANO'; co.data.panorama_type = 'EQUIRECTANGULAR'; co.data.clip_start = .02
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.max_bounces = 8; r.resolution_x, r.resolution_y = W, W//2; r.threads_mode = 'FIXED'; r.threads = 4; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = os.path.join(D, 'studio.exr'); bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(r.filepath); im.colorspace_settings.name = 'Non-Color'; X = np.empty(W*(W//2)*4, np.float32); im.pixels.foreach_get(X); X = X.reshape(W//2, W, 4)[::-1, :, :3]; os.remove(r.filepath)
enc = np.log2(1+255*np.clip(X/MAX, 0, 1))/8; Image.fromarray((enc*255+.5).astype(np.uint8)).save(os.path.join(D, 'studio.webp'), quality=92, method=6); print('ПАНОРАМА', X.shape, 'макс', X.max().round(2), 'средняя', X.mean((0, 1)).round(3).tolist(), os.path.getsize(os.path.join(D, 'studio.webp'))//1000, 'КБ')
np.save(os.path.join(D, 'studio.npy'), X[::4, ::4])
