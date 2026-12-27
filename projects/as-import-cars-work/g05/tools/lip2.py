import numpy as np, car, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
c=car.Car(); ids=(1020,927,925,926,928,1093,1094,1087,1089,1090,1097,1091,1098,1088,1092,1095,1194,1196,1269,371,919,1067,920,668,1096)
G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in ids}
cm=plt.get_cmap('tab20'); col={n:cm(i%20) for i,n in enumerate(G)}; st={n:('-' if i<20 else '--') for i,n in enumerate(G)}
W=[(927,1400,30),(1094,1400,26),(1091,1500,42),(1091,1300,42),(1088,1500,60),(1095,1300,60)]
f,ax=plt.subplots(3,2,figsize=(36,38))
for A,(k,z,h) in zip(ax.ravel(),W):
    o=np.array([0,0,float(z)]); t=np.array([0,0,1.]); s=np.concatenate([e for e in cut(G[k],o,t) if e[:,1].max()<0]); m=(s.min(0)+s.max(0))/2; x0,x1,y0,y1=m[0]-h,m[0]+h,-m[1]-h*.75,-m[1]+h*.75
    for n,P in G.items():
        lab=str(n)
        for e in cut(P,o,t):
            if e[:,1].max()>0 or e[:,0].max()<x0 or e[:,0].min()>x1 or -e[:,1].min()<y0 or -e[:,1].max()>y1: continue
            A.plot(e[:,0],-e[:,1],st[n],marker='.',color=col[n],ms=7,lw=2,label=lab); lab=None
    A.set_xlim(x0,x1); A.set_ylim(y0,y1); A.set_aspect('equal'); A.grid(alpha=.4); A.set_title(f'{k} z={z}',fontsize=18); q=5 if h>35 else 2; A.xaxis.set_major_locator(plt.MultipleLocator(q)); A.yaxis.set_major_locator(plt.MultipleLocator(q)); A.legend(fontsize=16); A.tick_params(axis='x',rotation=90)
plt.tight_layout(); plt.savefig('s6.png',dpi=50)
