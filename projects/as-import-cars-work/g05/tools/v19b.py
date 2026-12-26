import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car,numpy as np
c=car.Car(); D=c.raw(915); P=D['P']; P=np.stack([P[...,0]+.0635,P[...,2]-.3765,-P[...,1]-.931],-1)*[990.5,990.5,1000.]
C=P.mean(1); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]
for nm,R,a0,rr in (('болт',56.,90,21),('отверстие',59.6,-90,11)):
    for k in range(2):
        a=np.radians(a0+72*k); q=np.array([R*np.cos(a),R*np.sin(a)]); d=np.hypot(C[:,0]-q[0],C[:,1]-q[1]); s=np.where(d<rr)[0]; print(nm,k,len(s))
        V=P[s].reshape(-1,3); u=np.unique(np.round(np.c_[np.hypot(V[:,0]-q[0],V[:,1]-q[1]),V[:,2],np.degrees(np.arctan2(V[:,1]-q[1],V[:,0]-q[0]))],1),axis=0); print([tuple(float(x) for x in v) for v in u[np.argsort(u[:,1])][:46]])
