# карта деталей: каждому острову сетки свой цвет и номер. python ids.py <вид> -> id-<вид>.png + id-<вид>.json
import bpy, sys, numpy as np, json, math
from mathutils import Vector
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
S='/tmp/claude-0/s/616312895387/scratchpad/'
bpy.ops.wm.open_mainfile(filepath=S+'x5/ids.blend')
V={ # глаз, цель, фокус(мм при 36), скрыть
 'dash':((1.95,0.0,1.24),(0.75,0.0,1.02),19,('Door','Seats','glass','Wheel_')),
 'dashL':((1.75,-0.40,1.22),(0.75,-0.40,1.0),24,('Door','Seats','Wheel_','SteeringWheel')),
 'dashC':((1.50,0.0,1.20),(0.80,0.0,0.92),30,('Door','Seats','Wheel_')),
 'console':((1.75,0.0,1.45),(1.15,0.0,0.70),30,('Door','Seats','Wheel_','oof','SteeringWheel')),
 'wheel':((1.62,-0.40,1.22),(1.10,-0.40,1.10),35,('Seats','Door')),
 'cardF':((0.95,0.35,1.10),(1.25,-0.80,0.92),24,('Seats','Dash','Wheel_','Interior','SteeringWheel')),
 'cardB':((2.05,0.40,1.15),(2.30,-0.80,0.95),24,('Seats','Dash','Wheel_','Interior','SteeringWheel')),
 'roof':((1.9,0.0,0.75),(1.55,0.0,1.7),17,('Seats','Dash','Wheel_','Door','SteeringWheel')),
 'roofF':((1.75,0.0,1.05),(1.0,0.0,1.52),24,('Seats','Wheel_','Door','SteeringWheel')),
 'rearc':((2.55,0.0,1.05),(1.85,0.0,0.75),28,('Seats','Wheel_','Door')),
 'seatF':((0.75,-1.05,1.35),(1.60,-0.42,0.92),30,('Dash','Wheel_','Door','Interior','SteeringWheel','Exterior')),
 'seatFb':((2.75,-1.05,1.35),(1.65,-0.42,0.95),30,('Dash','Wheel_','Door','Interior','SteeringWheel','Seats_B','Exterior')),
 'seatB':((1.25,-0.9,1.60),(2.45,-0.05,0.95),30,('Dash','Wheel_','Door','Interior','SteeringWheel','Seats_F','Exterior')),
}
v=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 1500
if len(sys.argv)>4: eye,tgt,foc,hide=eval(sys.argv[3]),eval(sys.argv[4]),float(sys.argv[5]),tuple(h for h in sys.argv[6].split(',') if h)
else: eye,tgt,foc,hide=V[v]
sc=bpy.context.scene; rng=np.random.default_rng(3); info={int(k):(v['o'],v['r'],v['n']) for k,v in json.load(open(S+'x5/parts.json')).items()}; nid=max(info)
for o in list(sc.objects):
    if o.type=='MESH' and (any(h in o.name for h in hide) or 'glass' in o.name.lower() or 'Gass' in o.name): o.hide_render=True
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.location=eye; cam.rotation_euler=(Vector(tgt)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=foc; cam.data.clip_start=.01
sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=.01; sc.render.resolution_x=W; sc.render.resolution_y=int(W*.72); sc.render.resolution_percentage=100; sc.world=None
sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.filepath=S+f'x5/id-{v}.exr'; bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(sc.render.filepath); im.colorspace_settings.name='Non-Color'; px=np.array(im.pixels[:],np.float32).reshape(im.size[1],im.size[0],4)[::-1]
I=(np.round(px[...,0]*255)+256*np.round(px[...,1]*255)).astype(int); np.save(S+f'x5/id-{v}.npy',I)
nt=bpy.data.materials['ID'].node_tree; gn=nt.nodes.new('ShaderNodeNewGeometry'); em=[n for n in nt.nodes if n.type=='EMISSION'][0]; nt.links.new(gn.outputs['Position'],em.inputs['Color']); sc.render.filepath=S+f'x5/pos-{v}.exr'; bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(sc.render.filepath); im.colorspace_settings.name='Non-Color'; np.save(S+f'x5/pos-{v}.npy',np.array(im.pixels[:],np.float32).reshape(im.size[1],im.size[0],4)[::-1,:,:3])
from PIL import Image, ImageDraw, ImageFont
pal=rng.integers(70,245,(nid+1,3)); pal[0]=(20,20,20)
# лёгкая светотень по глубине нормалей не нужна: контур по смене номера
R=pal[np.clip(I,0,nid)].astype(np.uint8); edge=np.zeros(I.shape,bool); edge[:,1:]|=I[:,1:]!=I[:,:-1]; edge[1:]|=I[1:]!=I[:-1]; R[edge]=(0,0,0)
g=Image.fromarray(R); d=ImageDraw.Draw(g); ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
from scipy import ndimage
for i in np.unique(I):
    if i==0: continue
    m=I==i; c=m.sum()
    if c<120: continue
    dt=ndimage.distance_transform_edt(m[::2,::2]); y,x=np.unravel_index(dt.argmax(),dt.shape); y*=2; x*=2
    s=str(i); d.text((x-4*len(s),y-7),s,font=ft,fill=(0,0,0),stroke_width=2,stroke_fill=(255,255,255))
g.save(S+f'x5/id-{v}.png'); print(v,nid)
for i,c in sorted(((int(i),int((I==i).sum())) for i in np.unique(I) if i),key=lambda z:-z[1])[:70]: print(i,info[i],c,end=' | ')
