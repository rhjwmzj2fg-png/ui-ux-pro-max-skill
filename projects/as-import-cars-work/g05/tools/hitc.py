# пиксель вида l.sh -> точка на собранном узле: python hitc.py <модуль> "(глаз)" "(цель)" фокус w h "x,y x,y"
import bpy, sys, glob, os, json, numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
m=sys.argv[1]; f=max(glob.glob(f'/tmp/claude-0/s/616312895387/scratchpad/x5/cache/{m}-*.npz'),key=os.path.getmtime); d=np.load(f,allow_pickle=True); meta=json.loads(str(d["meta"]))["key"]; n=len([k for k in d.keys() if k.endswith('P')])
Ps=[d[f'{i}P'] for i in range(n)]; P=np.concatenate(Ps).reshape(-1,3); own=np.repeat(np.arange(n),[len(p) for p in Ps]); T=np.arange(len(P)).reshape(-1,3)
b=BVHTree.FromPolygons(P.tolist(),T.tolist()); e,t=[np.array(eval(q),float) for q in sys.argv[2:4]]; fo=float(sys.argv[4]); w,h=int(sys.argv[5]),int(sys.argv[6])
z=t-e; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(x,z); k=fo/36*max(w,h)
for q in sys.argv[7].split():
    a,c=map(float,q.split(',')); r=z+x*(a-w/2)/k-y*(c-h/2)/k; loc,nn,i,dist=b.ray_cast(Vector(e),Vector(r/np.linalg.norm(r))); print(q,None if loc is None else (np.round(loc,4).tolist(),'n',np.round(nn,2).tolist(),'часть',str(meta['parts'][own[i]] if isinstance(meta,dict) and 'parts' in meta else (meta[own[i]] if isinstance(meta,list) else own[i]))[:80]))
