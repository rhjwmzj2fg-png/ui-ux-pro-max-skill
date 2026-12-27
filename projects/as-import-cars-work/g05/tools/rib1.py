import numpy as np, car, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
import post
c=car.Car(); ids=(1,2,1088,1092,1095,1269,371,920,508,408,668,1089,1097)
G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in ids}
for n in (1,2): P=G[n].reshape(-1,3); print(n,len(G[n]),P.min(0).round().tolist(),P.max(0).round().tolist())
cm=plt.get_cmap('tab20'); col={n:cm(i%20) for i,n in enumerate(G)}
f,ax=plt.subplots(2,3,figsize=(39,26))
for A,z in zip(ax.ravel(),(1620,1600,1565,1450,1330,1240)):
    o=np.array([0,0,float(z)]); t=np.array([0,0,1.]); xr=float(post.line(post.C[1],min(z,1612)))
    if z>1612: xr=2658.
    hr=float(post.H('C',xr,z)); 
    for n,P in G.items():
        lab=str(n)
        for e in cut(P,o,t):
            if e[:,1].max()>0 or e[:,0].max()<xr-25 or e[:,0].min()>xr+32 or (-e[:,1]).max()<hr-25: continue
            A.plot(e[:,0]-xr,-e[:,1]-hr,marker='.',color=col[n],ms=7,lw=2,label=lab); lab=None
    for K,s in ((post.RIB,'k:'),(post.BAND,'r:')): q=np.array(K); A.plot(q[:,0],q[:,1],s)
    A.set_xlim(-25,32); A.set_ylim(-25,8); A.set_aspect('equal'); A.grid(alpha=.4); A.set_title(f'z={z} xr={xr:.0f}',fontsize=18); A.xaxis.set_major_locator(plt.MultipleLocator(2)); A.yaxis.set_major_locator(plt.MultipleLocator(2)); A.legend(fontsize=14); A.tick_params(axis='x',rotation=90)
plt.tight_layout(); plt.savefig('s6.png',dpi=48)
