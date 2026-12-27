import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import car, lib as L, geo
c=car.Car(); G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in (409,418,1214,1215,1149,1152,1160,1161,373,391,1032,1033)}
for u,v in ((373,391),(1032,1033)):
    A,B=G[u].reshape(-1,3),G[v].reshape(-1,3)*[1,-1,1]; from scipy.spatial import cKDTree; print(u,v,'зеркально до',cKDTree(A).query(B)[0].max().round(2),'мм')
for n in (1214,1215,1149,1152,409,418):
    D=c.raw(n); B=sorted(L.borders(D,1e-5) if n not in (409,418) else L.borders(D),key=lambda b:-len(b[0])); print(n,'контуры:',[(len(b[0]),np.round(np.asarray(b[0]).min(0)*1e3,1).tolist(),np.round(np.asarray(b[0]).max(0)*1e3,1).tolist()) for b in B[:4]])
f,ax=plt.subplots(2,2,figsize=(26,22)); W=[(1335,1480,-470,-330),(1835,1900,-470,-405),(2590,2680,-470,-380),(1335,1420,-330,10)]
col={409:'tab:green',418:'tab:olive',1214:'tab:blue',1215:'tab:cyan',1149:'k',1152:'tab:red',1160:'tab:purple',1161:'tab:purple'}
for A,(x0,x1,y0,y1) in zip(ax.ravel(),W):
    for n,cl in col.items():
        D=c.raw(n); P=G[n]; 
        # рёбра с изломом и края
        w,V=geo.weld(P.reshape(-1,3)*1e-3,2e-5); w=w.reshape(-1,3); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
        E={}
        for i,t in enumerate(w):
            for k in range(3): E.setdefault((min(t[k],t[(k+1)%3]),max(t[k],t[(k+1)%3])),[]).append(i)
        for (u,v),F in E.items():
            if len(F)==1 or (len(F)==2 and abs(N[F[0]]@N[F[1]])<.94):
                q=V[[u,v]]*1e3
                if q[:,0].max()>x0 and q[:,0].min()<x1 and q[:,1].max()>y0 and q[:,1].min()<y1: A.plot(q[:,0],q[:,1],color=cl,lw=1.6 if len(F)==1 else .8,marker='.',ms=4)
    A.set_xlim(x0,x1); A.set_ylim(y0,y1); A.set_aspect('equal'); A.grid(alpha=.4)
plt.tight_layout(); plt.savefig('s4.png',dpi=55)
