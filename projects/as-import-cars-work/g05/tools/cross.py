# где внутренний слой загиба вылез сквозь наружный: python cross.py [префиксы объектов] ; печатает пятна (место, площадь)
import sys, numpy as np, car, asm; from base import BODY; from mathutils.bvhtree import BVHTree as T; from mathutils import Vector as V; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
c=car.Car(); pre=sys.argv[1].split(',') if len(sys.argv)>1 else ['']; C,E=np.array([1.4,0,.75]),np.array([2.5,1.,.9])
def inner(P,N): o=(P-C)/E**2; return (N*o).sum(-1)<0
def find(P,N,far=.0015):
    w,W=car.geo.weld(P,2e-6); b=T.FromPolygons(W.tolist(),w.tolist(),epsilon=0.); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(g,axis=1)/2; n=N.mean(1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); m=P.mean(1); k=np.nonzero(inner(m,n)&(A>1e-9))[0]; R=[]
    for i in k:
        d=V(n[i]); hit=False
        for q in (m[i],*(m[i]+(P[i]-m[i])*.9)):
            p,nn,j,t=b.ray_cast(V(q)+d*1e-5,d,far)
            if p is not None and j!=i and nn.dot(d)<-.5 and n[j]@n[i]<-.5: hit=True; break
        if hit: R.append(i)
    return np.array(R,int),A,m
if __name__=='__main__':
    for ids,o,mt,k in BODY:
        if mt not in asm.SHINE or not any(o.startswith(q) for q in pre): continue
        D=asm.smooth(c,ids,k,True); P=np.asarray(D['P'],float); R,A,m=find(P,np.asarray(D['N'],float))
        if not len(R): print(o,'чисто'); continue
        from scipy.spatial import cKDTree as K
        q=K(m[R]).query_pairs(.012,output_type='ndarray'); n,l=cc(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(R),)*2),directed=False); g=np.asarray(D['G'])
        S=sorted([(A[R[l==i]].sum()*1e6,i) for i in range(n)],reverse=True); print(o,mt,'треуг.',len(R),'пятен',n)
        for a,i in S[:14]: t=R[l==i]; print('    %.0f мм² у (%.3f,%.3f,%.3f) деталь %s, размер %s мм'%(a,*m[t].mean(0),np.unique(np.asarray(ids)[g[t]] if g.max()<len(ids) else g[t]),np.round(np.ptp(m[t],0)*1e3).astype(int)))
