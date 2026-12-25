# один раз: номера всем островам всех мешей (одинаковые во всех видах) -> ids.blend, parts.json
import bpy, numpy as np, json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
S='/tmp/claude-0/s/616312895387/scratchpad/'
bpy.ops.wm.open_mainfile(filepath=S+'g05t/g05.blend'); sc=bpy.context.scene; info={}; nid=1; done={}
mat=bpy.data.materials.new('ID'); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear(); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='idc'; e=nt.nodes.new('ShaderNodeEmission'); o_=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs['Color'],e.inputs['Color']); nt.links.new(e.outputs[0],o_.inputs[0])
for o in sorted((o for o in sc.objects if o.type=='MESH'),key=lambda o:o.name):
    me=o.data
    if me.name in done: continue
    n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    P=len(me.polygons); L=np.empty(P*3,np.int32); me.loops.foreach_get('vertex_index',L); T=L.reshape(-1,3)
    q=np.round(co*20000).astype(np.int64); _,w=np.unique(q,axis=0,return_inverse=True); w=w.ravel(); t=w[T]; m=w.max()+1
    g=coo_matrix((np.ones(P*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(m,m)); k,lab=connected_components(g,directed=False); f=lab[t[:,0]]
    u,f2=np.unique(f,return_inverse=True); f2=f2.ravel(); cnt=np.bincount(f2); order=np.argsort(-cnt,kind='stable'); rank=np.empty(len(u),int); rank[order]=np.arange(len(u)); f3=rank[f2]
    ids=nid+f3; col=np.zeros((P,4),np.float32); col[:,0]=(ids%256)/255; col[:,1]=(ids//256)/255; col[:,3]=1
    at=me.attributes.new('idc','FLOAT_COLOR','CORNER'); at.data.foreach_set('color',np.repeat(col,3,0).ravel())
    pi=me.attributes.new('isl','INT','FACE'); pi.data.foreach_set('value',f3.astype(np.int32))
    C=co[T]
    for r in range(len(u)):
        b=C[f3==r].reshape(-1,3); info[int(nid+r)]=dict(o=o.name,r=int(r),n=int(cnt[order[r]]),lo=[round(float(x),3) for x in b.min(0)],hi=[round(float(x),3) for x in b.max(0)])
    done[me.name]=nid; nid+=len(u); me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set('material_index',np.zeros(P,np.int32))
json.dump(info,open(S+'x5/parts.json','w')); bpy.ops.wm.save_as_mainfile(filepath=S+'x5/ids.blend',compress=False); print('деталей',nid-1)
