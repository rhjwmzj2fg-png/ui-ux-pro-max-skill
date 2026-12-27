# Кузов снаружи: python ext.py <вид | "((глаз),(цель),фокус)"> <выход> <узлы> [сэмплы] [ширина] [высота] [объекты BMW]
# LIGHT=studio (полосы света, тёмный потолок), zebra (проверка плавности бликов), day; PAINT='#rrggbb,металл,шероховатость'; CLAY=1; BACK=1
import sys, os, math, bpy, asm
from mathutils import Vector
V = {'front': ((-4.6, -4.3, 1.35), (1.05, .05, .72), 50), 'side': ((1.52, -9.5, 1.05), (1.52, 0, .82), 60), 'back': ((7.9, -3.9, 1.5), (1.9, 0, .8), 50), 'nose': ((-5.6, 0, 1.15), (0, 0, .78), 55), 'tail': ((9.0, 0, 1.25), (3.4, 0, .85), 55), 'lamp': ((-1.75, -1.55, .98), (-.56, -.72, .84), 62), 'lampr': ((-1.75, 1.55, .98), (-.56, .72, .84), 62), 'rlamp': ((5.0, -1.75, 1.25), (3.75, -.62, 1.02), 55), 'wheel': ((-.4, -3.2, .62), (0, -.95, .40), 60), 'grille': ((-2.6, -.75, 1.0), (-.80, -.05, .72), 60), 'top': ((-2.2, -2.6, 4.2), (1.6, 0, 1.0), 45), 'quarter': ((-2.2, -5.4, 1.5), (1.5, 0, .8), 50)}
def rgb(h): h = h.lstrip('#'); f = lambda v: v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4; return tuple(f(int(h[i:i+2], 16)/255) for i in (0, 2, 4))
def simple(n, c, r=.5, m=0., emit=0.):
    M = bpy.data.materials.new(n); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    if emit: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    return M
def plate(sc, loc, tgt, sx, sy, e, col=(1, 1, 1), seen=False):
    """светящаяся панель: свет и отражение, камере не видна"""
    me = bpy.data.meshes.new('p'); me.from_pydata([(-sx/2, -sy/2, 0), (sx/2, -sy/2, 0), (sx/2, sy/2, 0), (-sx/2, sy/2, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('p', me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'X' if abs(tgt[2]-loc[2]) > 2 and abs(tgt[1]-loc[1]) < .2 else 'Y').to_euler(); me.materials.append(simple('pl', col, 1., 0., e)); o.visible_camera = seen; return o
def stage(sc, kind='studio'):
    prof = [(0, 0), (4, 0), (8, 0), (9.6, .12), (11, .6), (12.2, 1.6), (13, 3), (13.4, 5), (13.5, 9)]; N = 96; vs = [(1.5+r*math.cos(2*math.pi*i/N), r*math.sin(2*math.pi*i/N), z) for r, z in prof for i in range(N)]; fs = [(k*N+i, k*N+(i+1) % N, (k+1)*N+(i+1) % N, (k+1)*N+i) for k in range(len(prof)-1) for i in range(N)]
    me = bpy.data.meshes.new('cyc'); me.from_pydata(vs, [], fs); [setattr(q, 'use_smooth', True) for q in me.polygons]; o = bpy.data.objects.new('cyc', me); sc.collection.objects.link(o); o.location.z = -.0095; me.materials.append(simple('floor', (.36, .365, .375) if kind != 'studio' else (.30, .305, .315), .34)); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
    if kind == 'zebra':
        bg.inputs[0].default_value = (.02, .02, .02, 1)
        for i in range(-9, 10): plate(sc, (1.5+i*.9, 0, 5.2), (1.5+i*.9, 0, 0), 14, .42, 5.)
        for s in (-1, 1):
            for i in range(-9, 10): p = plate(sc, (1.5+i*.9, s*6.5, 2.4), (1.5+i*.9, 0, 2.4), .42, 5., 4.)
    elif kind == 'day':
        bg.inputs[0].default_value = (.62, .70, .82, 1); bg.inputs[1].default_value = .9; plate(sc, (-3, -7, 7), (1.5, 0, .5), 5, 5, 16., (1, .95, .88))
    else:
        bg.inputs[0].default_value = (.20, .21, .225, 1); bg.inputs[1].default_value = .55
        for y, e in ((-1.7, 9.), (0., 11.), (1.7, 9.)): plate(sc, (1.4, y, 4.3), (1.4, y, 0), .55, 8.4, e) if False else plate(sc, (1.4, y, 4.3), (1.4, y+.0001, 0), 8.4, .55, e)
        plate(sc, (1.4, -7.2, 2.3), (1.4, 0, 1.0), 9.5, 1.15, 5.2, (1, .985, .96)); plate(sc, (1.4, 7.2, 2.3), (1.4, 0, 1.0), 9.5, 1.15, 4.2, (.96, .98, 1)); plate(sc, (-6.6, 0, 2.2), (0, 0, .9), 6.5, 1.0, 4.6); plate(sc, (9.6, 0, 2.2), (3, 0, .9), 6.5, 1.0, 4.)
def frame(sc, eye, tgt, lens, out, spp, W, H):
    co = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(co); sc.camera = co; co.location = eye; co.rotation_euler = (Vector(tgt)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); co.data.lens = lens; co.data.clip_start = .02
    r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 12; c.glossy_bounces = 10; c.transparent_max_bounces = 20; c.sample_clamp_indirect = 6; r.resolution_x, r.resolution_y = W, H; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THR', 4)); vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = os.environ.get('LOOK', 'AgX - Medium High Contrast'); vs.exposure = float(os.environ.get('EXP', 0)); r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.filepath = out
if __name__ == '__main__':
    v = V.get(sys.argv[1]) or eval(sys.argv[1]); out = sys.argv[2]; mods = [q for q in sys.argv[3].split(',') if q]; spp, W, H = (int(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((4, 24), (5, 1200), (6, 0))); H = H or int(W*.6); only = sys.argv[7].split(',') if len(sys.argv) > 7 and sys.argv[7] else None
    pc = os.environ.get('PAINT', '#e4e5e4,0,.30').split(','); c, O, M = asm.cabin(mods, body=True, only=only, paint=dict(paint=pc[0], metal=float(pc[1]), rough=float(pc[2])))
    if only: [O.d.pop(q) for q in list(O.d) if not any(q.startswith(p) for p in only)]
    sc = bpy.data.scenes.new('r'); bpy.context.window.scene = sc; O.emit(M, sc.collection); st = O.stat(); print('треугольников', sum(st.values())); stage(sc, os.environ.get('LIGHT', 'studio')); frame(sc, *v, out, spp, W, H)
    if os.environ.get('BACK'):   # красным видны поверхности, повёрнутые изнанкой
        m = bpy.data.materials.new('back'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; g = t.nodes.new('ShaderNodeNewGeometry'); q = t.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.inputs[6].default_value = (.5, .5, .5, 1); q.inputs[7].default_value = (1, 0, 0, 1); t.links.new(g.outputs['Backfacing'], q.inputs[0]); t.links.new(q.outputs[2], b.inputs['Base Color']); t.links.new(q.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .3; sc.view_layers[0].material_override = m
    if os.environ.get('CLAY'): sc.view_layers[0].material_override = simple('clay', (.55, .55, .55), .5)
    bpy.ops.render.render(write_still=True)
