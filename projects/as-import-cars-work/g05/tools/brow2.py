import numpy as np, car, asm, lib as L
from front import loop
c=car.Car(); Rw=np.asarray(c.raw(409)['P'],float)*1e3
B=sorted(L.borders(c.raw(409)),key=lambda q:-len(q[0])); 
for b in B[:4]: p=np.asarray(b[0])*1e3; print('409 граница',len(p),p.min(0).round(1),p.max(0).round(1),b[2])
p=np.asarray(B[0][0])*1e3; s=(p[:,0]<1240)&(p[:,1]<=1); q=p[s]; q=q[np.argsort(-q[:,1])]; print('нижний край стенки'); print(' '.join('(%.1f,%.1f,%.1f)'%tuple(v) for v in q))
G=sorted(L.borders(c.raw(1268)),key=lambda q:-len(q[0]))
for b in G[:4]: p=np.asarray(b[0])*1e3; print('1268 граница',len(p),p.min(0).round(1),p.max(0).round(1),b[2])
V=np.unique(np.asarray(c.raw(1268)['P'],float).reshape(-1,3).round(4)*1e3,axis=0); s=(V[:,1]<=1)&(V[:,2]>1540)&(V[:,0]>1100); q=V[s]; q=q[np.argsort(-q[:,1])]; print('стекло, вершины у верха',len(q)); print(' '.join('(%.1f,%.1f,%.1f)'%tuple(v) for v in q[:200]))
for n in (408,817,1031,820,433): 
    P=np.asarray(c.raw(n)['P'],float).reshape(-1,3)*1e3; s=(P[:,0]>1100)&(P[:,0]<1230)&(P[:,1]<-560)&(P[:,2]>1540); q=np.unique(P[s].round(1),axis=0); print(n,len(q),' '.join('(%.1f,%.1f,%.1f)'%tuple(v) for v in q[:40]))
q=np.unique(Rw.reshape(-1,3).round(1),axis=0); s=(q[:,1]<-540)&(q[:,0]<1240); print('409 у угла',' '.join('(%.1f,%.1f,%.1f)'%tuple(v) for v in q[s]))
