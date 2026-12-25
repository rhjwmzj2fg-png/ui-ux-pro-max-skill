# сравнение: BMW, PN и перетяжка на одном кадре
import sys, os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, bpy, car, fair, geo, lib as L, time, studio
from mathutils import Vector
ids=[int(i) for i in sys.argv[1].split(',')]; eye,tgt,lens=eval(sys.argv[2]),eval(sys.argv[3]),float(sys.argv[4]); out=sys.argv[5]; h=float(sys.argv[6]) if len(sys.argv)>6 else .006; w=float(sys.argv[7]) if len(sys.argv)>7 else 30
c=car.Car(); t=time.time(); R=[]
for i in ids: R.append(c.smooth(i,k=int(h)) if h>=1 else fair.soup(*fair.fair(c.raw(i),h=h,w=w)[:2]))
def scene(Ds):
    sc=bpy.data.scenes.new('r'); bpy.context.window.scene=sc; m=bpy.data.materials.new('c'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.35,.2,.13,1); b.inputs['Roughness'].default_value=.32
    for D in Ds: geo.build('x',dict(P=D['P'],N=D['N']),m,None,sc.collection)
    studio.setup(sc); co=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(co); sc.camera=co; co.location=eye; co.rotation_euler=(Vector(tgt)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); co.data.lens=lens; co.data.clip_start=.01
    r=sc.render; r.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; r.resolution_x,r.resolution_y=800,900; sc.view_settings.view_transform='AgX'; r.image_settings.file_format='PNG'; return sc
from PIL import Image
g=[]
for k,Ds in enumerate(([L.soup(**{'P':c.raw(i)['P'],'N':c.raw(i)['N'],'uv':c.raw(i)['P'][...,:2]}) if 0 else c.raw(i) for i in ids],R)):
    sc=scene(Ds); sc.render.filepath=f'{out}.{k}.png'; bpy.ops.render.render(write_still=True); g.append(Image.open(f'{out}.{k}.png').convert('RGB'))
G=Image.new('RGB',(1606,900)); G.paste(g[0],(0,0)); G.paste(g[1],(806,0)); G.save(out,quality=92); print(round(time.time()-t,1))
