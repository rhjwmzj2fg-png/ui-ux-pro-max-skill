# Оценочные рендеры после build.py: python shot.py <папка> <вид> [сэмплы] [ширина] [mat]  ->  <папка>/r-<вид>.jpg
# mat: пробная кожа и пластик поверх нетронутой геометрии салона
import bpy, os, sys, math
from mathutils import Vector
S=os.path.abspath(sys.argv.pop(1))+'/'
view=sys.argv[1]; spp=int(sys.argv[2]) if len(sys.argv)>2 else 40; W=int(sys.argv[3]) if len(sys.argv)>3 else 960
bpy.ops.wm.open_mainfile(filepath=S+'g05.blend'); sc=bpy.context.scene
def mat(n,c=(.5,.5,.5),m=0,r=.5,coat=0,vc=False,glass=None):
    M=bpy.data.materials.new('Z_'+n); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=m; b.inputs['Roughness'].default_value=r; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.02
    if vc:
        a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Color'; nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
    if glass:
        t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs['Color'].default_value=(*glass,1); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; x=nt.nodes.new('ShaderNodeMixShader'); f=nt.nodes.new('ShaderNodeFresnel'); f.inputs['IOR'].default_value=1.5
        nt.links.new(f.outputs[0],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(g.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],nt.nodes['Material Output'].inputs[0])
    return M
K=[('Rim_Paint_silver',mat('rs',(.85,.85,.84),1,.2)),('Rim_Paint_gray',mat('rg',(.15,.155,.16),.3,.4)),('Paint',mat('paint',(.026,.095,.173),.9,.35,1)),('Chrome_matte',mat('chm',(.8,.82,.84),1,.3)),('Chrome',mat('ch',(.9,.92,.94),1,.05)),('Plastic_glossy',mat('pg',(.016,.015,.015),0,.12,1)),('Plastic_grained',mat('pgr',(.016,.015,.015),0,.55)),('Plastic_matte',mat('pm',(.016,.015,.015),0,.8)),
 ('Aluminum_glossy',mat('alg',(.9,.91,.91),1,.1)),('Aluminum_matte_black',mat('alb',(.05,.05,.05),1,.6)),('Aluminum',mat('al',(.8,.81,.82),1,.45)),('Tire',mat('ti',(.015,.015,.015),0,.6)),('Brake',mat('bd',(.6,.59,.57),1,.35)),
 ('Glass_1sided',mat('g1',glass=(.72,.78,.76))),('Glass_2sided',mat('g2',glass=(.12,.13,.13))),('Glass_glossy_clear',mat('gc',glass=(.95,.95,.95))),('Glass_glossy_smoked',mat('gs',glass=(.5,.5,.5))),('Glass_Print',mat('gp',(.003,.003,.003),0,.2)),('Lens_clear',mat('lc',glass=(.9,.9,.9))),('Lens_red',mat('lr',glass=(.75,.02,.02))),('opaque_red',mat('or',(.3,.01,.02),.3,.1,1)),('opaque_lightgray',mat('ol',(.8,.8,.8),.3,.1,1)),('Emission',mat('em',(.2,.2,.2),0,.3)),('M_I_',mat('in',vc=True,r=.6)),('M_none',mat('no',(.004,.004,.004),0,.8))]
def emblem():
    M=bpy.data.materials.new('Z_emblem'); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.25; b.inputs['Coat Weight'].default_value=1
    I=S+'x/_shared/MatLib/images/'; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(I+'T_common_Logo_BMW.png'); nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    a=nt.nodes.new('ShaderNodeTexImage'); a.image=bpy.data.images.load(I+'T_common_Logo_BMW_Alpha.png'); a.image.colorspace_settings.name='Non-Color'; nt.links.new(a.outputs['Color'],b.inputs['Alpha']); return M
K.insert(0,('Emblem',emblem()))
def pick(n):
    for k,m in K:
        if k in n: return m
    print('нет материала',n)
for o in sc.objects:
    if o.type=='MESH':
        for i,m in enumerate(o.data.materials):
            q=pick(m.name); 
            if q: o.data.materials[i]=q
if len(sys.argv)>4 and sys.argv[4]=='mat':                     # проверка потенциала салона: кожа и пластик поверх нетронутой геометрии
    def skin(n,c,r,sc_,bump):
        M=bpy.data.materials.new('Y_'+n); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=r; b.inputs['Specular IOR Level'].default_value=.45
        a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Color'; g=nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=2.4; nt.links.new(a.outputs['Color'],g.inputs[0])
        x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs['Factor'].default_value=1; x.inputs['A'].default_value=(*c,1); nt.links.new(g.outputs[0],x.inputs['B']); nt.links.new(x.outputs['Result'],b.inputs['Base Color'])
        if bump:
            t=nt.nodes.new('ShaderNodeTexCoord'); v=nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc_; v.feature='DISTANCE_TO_EDGE'; q=nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=.0006
            nt.links.new(t.outputs['Object'],v.inputs['Vector']); nt.links.new(v.outputs['Distance'],q.inputs['Height']); nt.links.new(q.outputs[0],b.inputs['Normal'])
        return M
    cog=skin('cognac',(.27,.105,.04),.42,420,.35); blk=skin('black',(.018,.017,.017),.45,420,.3); pla=skin('plast',(.022,.022,.023),.6,900,.12); roof=skin('roof',(.055,.053,.05),.95,0,0)
    for o in sc.objects:
        if o.type!='MESH' or not any(m and m.name=='Z_in' for m in o.data.materials): continue
        n=o.name; q=cog if 'Seats' in n else blk if ('Dashboard' in n or 'Steering' in n or 'Door' in n) else roof if '001_Interior_Color' in n else pla
        for i,m in enumerate(o.data.materials):
            if m.name=='Z_in': o.data.materials[i]=q
# студия без линии горизонта: чаша вращения вокруг машины
prof=[(0,0),(4,0),(8,0),(9.6,.12),(11,.6),(12.2,1.6),(13,3),(13.4,5),(13.5,9)]; N=96; vs=[]; fs=[]
for r,z in prof:
    for i in range(N): vs.append((1.5+r*math.cos(2*math.pi*i/N),r*math.sin(2*math.pi*i/N),z))
for k in range(len(prof)-1):
    for i in range(N): j=(i+1)%N; fs.append((k*N+i,k*N+j,(k+1)*N+j,(k+1)*N+i))
me=bpy.data.meshes.new('cyc'); me.from_pydata(vs,[],fs); fl=bpy.data.objects.new('cyc',me); sc.collection.objects.link(fl)
for q in me.polygons: q.use_smooth=True
me.materials.append(mat('floor',(.42,.43,.45),0,.32))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.58,.62,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
def area(p,t,sx,sy,e):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; o=bpy.data.objects.new('a',l); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
C=(1.5,0,.8)
area((1.5,0,4.6),(1.5,0,0),6.5,2.2,420); area((-1,-6,2.6),C,5,1.2,260); area((-5,2.5,2.4),C,3,1.6,220); area((7.5,-3,2.6),C,3,1.6,180)
inside=view in('dash','rear','side_in','console','seat2')
if inside: area((1.2,0,1.62),(1.2,0,0),1.6,1.0,14)
V={'front':((-4.6,-4.3,1.35),(1.05,.05,.72),50),'side':((1.52,-9.5,1.05),(1.52,0,.82),60),'back':((7.9,-3.9,1.5),(1.9,0,.8),50),'nose':((-2.9,-1.75,.95),(-.55,-.32,.72),50),'wheel':((-1.2,-3.0,.62),(-.06,-.9,.42),50),
   'dash':((1.62,-.38,1.16),(.55,.08,.9),20),'rear':((.86,0,1.24),(2.6,0,.75),18),'side_in':((1.45,1.35,1.2),(1.05,-.4,.8),20),'console':((1.35,-.05,1.18),(.85,0,.72),24),'open':((-1.75,-4.7,1.75),(1.35,-.35,.82),40),'card':((1.62,-1.02,1.18),(.93,-1.72,.80),24),'handle':((1.15,-1.9,1.12),(1.42,-.93,.98),50),'lamp':((-1.55,-1.75,.98),(-.52,-.72,.84),62),'tail':((5.0,-1.75,1.25),(3.72,-.62,1.02),55),'front0':((-5.6,0,1.0),(0,0,.82),70),'seat2':((1.72,0,1.2),(2.75,0,.72),20)}
p,t,f=V[view]
if view in('open','card'):                                   # левые двери на петлях, углы из скрипта BMW: 63 и 65 градусов
    from mathutils import Matrix
    for o in sc.objects:
        if o.type!='MESH' or o.name.endswith('_R'): continue
        q=None
        if 'Door_F' in o.name or 'SideMirrors' in o.name: q=(Vector((.60806,-.94942,.72858)),-63)
        elif 'Door_B' in o.name: q=(Vector((1.7305,-.95962,.86189)),-65)
        if q: o.data.transform(Matrix.Translation(q[0])@Matrix.Rotation(math.radians(q[1]),4,'Z')@Matrix.Translation(-q[0]))
cd=bpy.data.cameras.new('c'); cd.lens=f; cd.clip_start=.02; co=bpy.data.objects.new('c',cd); co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.transparent_max_bounces=16; c.sample_clamp_indirect=6
sc.render.resolution_x=W; sc.render.resolution_y=int(W*.625); sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.35 if not inside else .9
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=90; sc.render.filepath=S+'r-'+view+('-mat' if len(sys.argv)>4 else '')+'.jpg'; bpy.ops.render.render(write_still=True)
