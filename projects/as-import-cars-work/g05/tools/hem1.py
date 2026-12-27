import numpy as np, car, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
c=car.Car(); G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in (408,371,1034,508,920,415,1035)}
from scipy.spatial import cKDTree
for u,v in ((408,415),(1034,1035)): print(u,v,'зеркально до',cKDTree(G[u].reshape(-1,3)).query(G[v].reshape(-1,3)*[1,-1,1])[0].max().round(2))
P=G[408].reshape(-1,3); q=np.unique(np.round(P[(P[:,0]>2820)&(P[:,0]<2960)&(P[:,2]>1590)&(P[:,2]<1650)&(P[:,1]<-600)],1),axis=0); print(q[np.lexsort((q[:,2],q[:,0]))].tolist())
f,ax=plt.subplots(2,4,figsize=(28,15)); col={408:'g',371:'b',1034:'m',508:'k',920:'c'}
for A,x in zip(ax.ravel(),(2760,2850,2880,2890,2930,3000,3060,3120)):
    o=np.array([x,0,0.]); t=np.array([1.,0,0])
    if x>=3000: t=np.array([.75,0,-.66]); o=np.array([x,0,{3000:1590,3060:1560,3120:1510}[x]])
    b=np.cross(t,[0,1.,0]); b*=np.sign(b[2])
    for n,cl in col.items():
        s=cut(G[n],o,t)
        for e in s: A.plot(-e[:,1],(e-o)@b+(o@b if x<3000 else 0),'.-',color=cl,ms=4,lw=1)
    if x<3000: z0={2760:1622,2850:1612,2880:1609,2890:1608,2930:1600}[x]; A.set_xlim(620,680); A.set_ylim(z0-20,z0+35)
    else: y0={3000:660,3060:675,3120:690}[x]; A.set_xlim(y0-35,y0+25); A.set_ylim(-25,30)
    A.set_aspect('equal'); A.grid(alpha=.4); A.set_title(str(x))
plt.tight_layout(); plt.savefig('s5.png',dpi=50)
