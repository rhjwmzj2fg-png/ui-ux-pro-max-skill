import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5TEX']='/tmp/claude-0/s/616312895387/scratchpad/x5/tex'
import bpy, mats, math
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; M=mats.cabin(); K=['leather','leather_perf','dash_top','dash_low','decor','roof','carpet','belt','alu','piano','steel','plastic']
M['fine']=mats.make('f',"#ffffff",tex='fineline',tile=.24,ctex=True,nor=.8,coat=.25,coat_rough=.25); K[-1]='fine'
for i,k in enumerate(K):
    x,y=(i%4)*.075,-(i//4)*.075; bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=.9,depth=.07,location=(x,y,0),rotation=(math.pi/2,0,0)); o=bpy.context.object; bpy.data.objects.remove(o)
    n=64; import numpy as np; import geo
    u=np.linspace(-.035,.035,n+1); X,Y=np.meshgrid(u,u); Z=.010*(1-(X/.035)**4)*(1-(Y/.035)**4); V=np.stack([X+x,Y+y,Z],-1); q=[]
    for a in range(n):
        for b in range(n): q+=[(V[a,b],V[a,b+1],V[a+1,b+1]),(V[a,b],V[a+1,b+1],V[a+1,b])]
    P=np.array(q); w,W=geo.weld(P,1e-6); fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); vn=np.zeros((len(W),3)); [np.add.at(vn,w[:,j],fn) for j in range(3)]; N=geo.unit(vn)[w]; geo.build('p%d'%i,dict(P=P,N=N,A=None),M[k],uv=P[:,:,:2]-np.array([x,y]))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.location=(.1125,-.33,.42); from mathutils import Vector; cam.rotation_euler=(Vector((.1125,-.078,0))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=50; cam.data.clip_start=.01
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.4
for loc,s,e in (((.35,.25,.35),(.1,.6),5),((-.25,-.1,.4),(.08,.5),3),((.11,.4,.25),(.6,.06),3)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=s; l.energy=e; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((.1125,-.075,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; r.resolution_x=1400; r.resolution_y=1050; r.threads_mode='FIXED'; r.threads=4; sc.view_settings.view_transform='AgX'; r.image_settings.file_format='JPEG'; r.image_settings.quality=93; r.filepath='/tmp/claude-0/s/616312895387/scratchpad/x5/tmat.jpg'; bpy.ops.render.render(write_still=True)
