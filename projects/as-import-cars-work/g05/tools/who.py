"""who.py <камера фото | "(глаз)|(цель)|фокус|W|H"> <узлы> <префиксы объектов> x,y x,y … : какая деталь собранной модели видна в точке снимка (кадр 1920), до 5 поверхностей по лучу"""
import sys, os, numpy as np, asm
from mathutils.bvhtree import BVHTree; from mathutils import Vector
c,O,M=asm.cabin(sys.argv[2].split(','),base=True,only=sys.argv[3].split(','),body=True); pre=sys.argv[3].split(',')
S,own,k=[],[],0
for o,ms in O.d.items():
    if not any(o.startswith(p) for p in pre): continue
    for m,l in ms.items():
        P=np.concatenate([q[0] for q in l]); S.append(P); own.append((k,k+len(P),o,m)); k+=len(P)
P=np.concatenate(S).reshape(-1,3); T=BVHTree.FromPolygons(P.tolist(),np.arange(len(P)).reshape(-1,3).tolist()); st=np.array([a for a,*_ in own])
if '|' in sys.argv[1]:
    e,t,f,W,H=sys.argv[1].split('|'); e,t=np.array(eval(e),float),np.array(eval(t),float); f,W,H=float(f),float(W),float(H); w=(t-e)/np.linalg.norm(t-e); r=np.cross(w,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,w); ray=lambda x,y:(e,w+r*((x-W/2)/W*36/f)-u*((y-H/2)/W*36/f))
else:
    import tri3; C=tri3.cam(sys.argv[1]); ray=lambda x,y: tri3.ray(C,x,y)
for a in sys.argv[4:]:
    x,y=map(float,a.split(',')); o,d=[np.asarray(v,float).ravel() for v in ray(x,y)]; d/=np.linalg.norm(d); R=[]; s=0.
    for _ in range(5):
        p,n,i,t=T.ray_cast(Vector((o+d*s).tolist()),Vector(d.tolist()))
        if p is None: break
        s+=t+2e-5; j=np.searchsorted(st,i,'right')-1; R.append('%s/%s (%.4f,%.4f,%.4f)%s'%(own[j][2],own[j][3],*p,' изнанка' if n.dot(Vector(d.tolist()))>0 else ''))
    print(a,' -> '.join(R))
