# Сборка официальной модели BMW X5 G05 в Blender: python build.py <папка>  ->  <папка>/g05.blend
# В <папка>/x лежит распакованный G05.zip из github.com/bmwcarit/digital-car-3d (BMW Car IT, CC BY 4.0)
import bpy, glob, os, math, sys
from mathutils import Matrix, Vector
S=os.path.abspath(sys.argv[1])+'/'; B=S+'x/meshes/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
root=bpy.data.objects.new('G05',None); sc.collection.objects.link(root)
def load(f):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); return [o for o in bpy.data.objects if o not in a]
def T(x,y,z): return Matrix.Translation((x,-z,y))          # координаты glTF -> Blender
MIR=Matrix.Diagonal((1,-1,1,1))
def meshes(obs): return [o for o in obs if o.type=='MESH']
def move(me,m):                                              # перенос меша вместе с нормалями из файла: зеркало сбивает их, поэтому считаем заново
    if m.determinant()>0: me.transform(m); return
    old=[{l.vertex_index:Vector(me.corner_normals[l.index].vector) for l in (me.loops[i] for i in p.loop_indices)} for p in me.polygons]
    me.transform(m); me.flip_normals(); N=m.to_3x3().inverted().transposed(); new=[None]*len(me.loops)
    for p,d in zip(me.polygons,old):
        for i in p.loop_indices: new[i]=(N@d[me.loops[i].vertex_index]).normalized()
    me.normals_split_custom_set(new)
def bake(obs):                                               # мировая матрица в меш, чтобы потом свободно копировать
    bpy.context.view_layer.update(); r=[]
    for o in meshes(obs):
        m=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); move(o.data,m); o.matrix_world=Matrix.Identity(4); r.append(o)
    for o in obs:
        if o.type!='MESH': bpy.data.objects.remove(o)
    return r
def copy(obs,m,suf):
    for o in obs:
        n=o.copy(); n.data=o.data.copy(); move(n.data,m); n.name=o.name+suf; sc.collection.objects.link(n)
P={os.path.basename(f)[6:-5]:f for f in glob.glob(B+'**/*.gltf',recursive=True)}
print(sorted(P))
TWICE=('001_Hood_paint','001_Exterior_Chrome_Matte')          # в сцене BMW у этих мешей instanceCount=2: вторая половина зеркальная
for k in ('Exterior_Paint','Exterior_non-Paint','Headlights','Taillights','Hood','Tailgate','Interior_Color','Interior_non-Color','SteeringWheel'):
    o=bake(load(P[k])); copy([q for q in o if q.name.startswith(TWICE)],MIR,'_M')
for k in ('Doors_F','Doors_B'):
    o=bake(load(P[k])); copy(o,MIR,'_R')
s=bake(load(P['Seats'])); copy([o for o in s if 'Seats_F' in o.name],MIR,'_R'); b=[o for o in s if 'Seats_B' in o.name]; copy(b,MIR,'_M')
w=bake(load(P['Wheels']))
for n,(x,z,m) in {'FL':(-6.309,84.638,0),'FR':(-6.309,-84.638,1),'BL':(293.304,84.702,0),'BR':(293.304,-84.702,1)}.items():
    copy(w,T(x,.069,z)@(MIR if m else Matrix.Identity(4)),'_'+n)
for o in w: bpy.data.objects.remove(o)
# шильдики: места и повороты из G05_main.rca
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))          # glTF (Y вверх) -> Blender (Z вверх)
def R(x,y,z): return Matrix.Rotation(math.radians(x),4,'X')@Matrix.Rotation(math.radians(y),4,'Y')@Matrix.Rotation(math.radians(z),4,'Z')
def G(m): return C@m@C.inverted()
e=[q for q in bake(load(P['Emblem'])) if 'Base' in q.name]
def tr(x,y,z): return Matrix.Translation((x,y,z))
copy(e,G(tr(32.648-114.993,80.007-20.661,0)@R(0,0,27)),'_hood'); copy(e,G(tr(324.635+65.8,128.238-53.8,0)@R(0,180,97)),'_tail')
for n,(x,z,m) in {'FL':(-6.309,84.638,0),'FR':(-6.309,-84.638,1),'BL':(293.304,84.702,0),'BR':(293.304,-84.702,1)}.items():
    q=G(tr(x,.069,z)@(Matrix.Rotation(math.pi,4,'Y') if m else Matrix.Identity(4))@tr(0,0,6.4)@R(90,90,0)); copy(e,q,'_w'+n)
for q in [o for o in bpy.data.objects if o.name in ('001_Emblem_Shadow','002_Emblem_Base')]: bpy.data.objects.remove(q)
for o in list(sc.objects):
    if o.type=='MESH':
        if 'lighteffect' in o.name.lower() or 'void' in o.name: bpy.data.objects.remove(o); continue
        o.data.transform(Matrix.Scale(.01,4)@Matrix.Translation((0,0,37.6))); o.parent=root
        for p in o.data.polygons: p.use_smooth=True
bpy.context.view_layer.update()
lo=Vector((9,9,9)); hi=-lo
for o in sc.objects:
    if o.type=='MESH' and 'Mirror' not in o.name:
        for c in o.bound_box:
            v=o.matrix_world@Vector(c); lo=Vector(map(min,lo,v)); hi=Vector(map(max,hi,v))
print('габариты без зеркал, м:',[round(a,3) for a in hi-lo],'низ',round(lo.z,3),'x',round(lo.x,3),round(hi.x,3))
print('материалы',sorted({m.name for m in bpy.data.materials}))
for o in sc.objects:
    if o.type=='MESH' and ('Interior' in o.name or 'Seat' in o.name or 'Steering' in o.name): print(o.name,len(o.data.polygons),[a.name for a in o.data.color_attributes],[m.name for m in o.data.materials])
bpy.ops.wm.save_as_mainfile(filepath=S+'g05.blend')
