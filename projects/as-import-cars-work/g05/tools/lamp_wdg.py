import sys,os; X=os.environ['X5DIR']; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path[:0]=[D0,X]; os.chdir(X)
import numpy as np; from tri3 import cam; import car as K, lib as L
c=K.Car(); D=c.raw(1199); sk=L.Skin(D); eye=np.array(cam('x27k')['eye']); hood=L.Skin(c.raw(431,432,833,410)); lens=L.Skin(c.raw(1309))
P=D['P']; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(n,axis=1); print('согласие обхода и нормалей', (np.sign((n*D['N'].mean(1)).sum(1))>0).mean())
for a,z in ((560,872),(620,880),(700,893),(760,905),(820,915),(860,912),(840,925),(800,895)):
    d=np.array([-.55,-a*1e-3,z*1e-3])-eye
    p,n=sk.ray(tuple(eye),tuple(d))
    if p is None: print(a,z,None); continue
    d=d/np.linalg.norm(d); n=np.array(n); n=n if n@d<0 else -n; r=d-2*(d@n)*n; h=hood.ray(tuple(np.array(p)+r*.002),tuple(r))[0]; print((np.array(p)*[1e3,-1e3,1e3]).round(),'n',n.round(2),'отражение',r.round(2),'упирается в капот' if h is not None else 'небо', None if h is None else round(float(np.linalg.norm(np.array(h)-p))*1e3))
