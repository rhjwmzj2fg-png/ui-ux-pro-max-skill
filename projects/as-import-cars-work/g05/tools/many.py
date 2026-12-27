# много ракурсов за одну загрузку: python many.py <узлы> <сэмплы> <ширина> <высота> "имя|(глаз)|(цель)|фокус[|скрыть,объекты[|экспозиция]]" ...   (LIGHT=cabin | studio | day, BODY=1)
import sys, os, time, bpy, asm, studio
from mathutils import Vector
mods = [q for q in sys.argv[1].split(',') if q]; spp, W, H = map(int, sys.argv[2:5]); views = [v.split('|') for v in sys.argv[5:]]; t0 = time.time()
only = os.environ.get('ONLY'); c, O, M = asm.cabin(mods, only=only.split(',') if only else None); sc = bpy.data.scenes.new('r'); bpy.context.window.scene = sc; O.emit(M, sc.collection); print('треугольников', sum(O.stat().values()), '%.0f c' % (time.time()-t0), flush=True)
studio.setup(sc); co = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(co); sc.camera = co; co.data.clip_start = .005
r = sc.render; r.engine = 'CYCLES'; r.use_persistent_data = True; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.cycles.glossy_bounces = 10; r.resolution_x, r.resolution_y = W, H; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THR', 4)); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; X = os.environ['X5DIR']; E0 = float(os.environ.get('EXP', 0))
for v in views:
    t = time.time(); eye, tgt = eval(v[1]), eval(v[2]); co.location = eye; co.rotation_euler = (Vector(tgt)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); co.data.lens = float(v[3]); hide = [q for q in (v[4].split(',') if len(v) > 4 else []) if q]; sc.view_settings.exposure = float(v[5]) if len(v) > 5 and v[5] else E0
    for o in sc.collection.objects: o.hide_render = any(o.name.startswith(q) for q in hide)
    r.filepath = os.path.join(X, v[0]); bpy.ops.render.render(write_still=True); print('ГОТОВ', v[0], '%.0f c' % (time.time()-t), flush=True)
print('КОНЕЦ', flush=True)
