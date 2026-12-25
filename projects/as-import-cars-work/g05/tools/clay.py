# глина: python clay.py <объект,объект> <n> <глаз> <цель> <фокус> <выход> [ширина] [остров,..]
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import bpy, numpy as np, geo, math
from mathutils import Vector
S='/tmp/claude-0/s/616312895387/scratchpad/'
names,n,eye,tgt,foc,out=sys.argv[1].split(','),int(sys.argv[2]),eval(sys.argv[3]),eval(sys.argv[4]),float(sys.argv[5]),sys.argv[6]; W=int(sys.argv[7]) if len(sys.argv)>7 else 1000; isl=[int(x) for x in sys.argv[8].split(',')] if len(sys.argv)>8 and sys.argv[8] else None
bpy.ops.wm.open_mainfile(filepath=S+'x5/ids.blend'); O=bpy.data.objects; sc=bpy.data.scenes.new('t'); bpy.context.window.scene=sc
m=bpy.data.materials.new('clay'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.42,.40,.38,1); b.inputs['Roughness'].default_value=.38
for nm in names:
    D=geo.read(O[nm]); D=geo.pick(D,isl) if isl else D
    geo.build(nm+'_t',geo.tess(D,n) if n>0 else D,m,coll=sc.collection)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.55,.6,.7,1); bg.inputs[1].default_value=.35
e,t=Vector(eye),Vector(tgt); d=(e-t).length
def area(loc,size,en,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=size[0]; l.size_y=size[1]; l.energy=en; l.color=col; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(t-Vector(loc)).to_track_quat('-Z','Y').to_euler()
r=(t-e).cross(Vector((0,0,1))).normalized(); area(e+r*d*.9+Vector((0,0,d*1.1)),(d*.25,d*1.6),60*d*d,(1,.95,.88)); area(e-r*d*1.2+Vector((0,0,d*.6)),(d*.2,d*1.4),35*d*d,(.85,.93,1)); area(t+Vector((0,0,d*1.4)),(d*1.2,d*.15),25*d*d)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.location=e; cam.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler(); cam.data.lens=foc; cam.data.clip_start=.01
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.render.resolution_x=W; sc.render.resolution_y=int(W*.75); sc.render.resolution_percentage=100; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.view_settings.view_transform='AgX'; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=92; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
