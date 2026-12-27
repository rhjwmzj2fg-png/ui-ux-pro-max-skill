import numpy as np, car, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
c=car.Car(); ids=(1020,927,925,926,928,929,930,1093,1094,1087,1089,1090,1097,1091,1098,1088,1092,1095,1194,1196,1269,371,1068,919,1067,920,1034,1096)
G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in ids}
def ends(P,z):
    s=[e for e in cut(P,np.array([0,0,z]),np.array([0,0,1.])) if e[:,1].max()<0]; return np.concatenate(s)[:,:2]*[1,-1] if s else None
for n,lab in ((1020,'1020 зад'),(1093,'1093 перед'),):
    print(lab,[(z,)+tuple((lambda e: (lambda f: f[f[:,0].argmax() if 'зад' in lab else f[:,0].argmin()])(e[e[:,1]>e[:,1].max()-4]))(ends(G[n],float(z))).round(1).tolist()) for z in range(1190,1611,60)])
cm=plt.get_cmap('tab20'); col={n:cm(i%20) for i,n in enumerate(G)}; st={n:('-' if i<20 else '--') for i,n in enumerate(G)}
f,ax=plt.subplots(2,4,figsize=(40,22))
def dr(A,v,w):
    o=np.array([v,0,0.]); t=np.array([1.,0,0]); hh=26
    pan={1780:1020,1840:1020,1900:1093,1700:1020,1790:1093,2500:1091,2455:1091,2650:1088,2815:1088}[v]
    s=np.concatenate([e for e in cut(G[pan],o,t) if e[:,1].max()<0]); q=s[s[:,2].argmax() if w=='верх' else s[:,2].argmin()]; y0,z0=-q[1],q[2]
    for n,P in G.items():
        lab=str(n)
        for e in cut(P,o,t):
            if e[:,1].max()>0 or (-e[:,1]).max()<y0-hh or (-e[:,1]).min()>y0+hh or e[:,2].max()<z0-hh or e[:,2].min()>z0+hh: continue
            A.plot(-e[:,1],e[:,2],st[n],marker='.',color=col[n],ms=7,lw=2,label=lab); lab=None
    A.set_xlim(y0-hh,y0+hh); A.set_ylim(z0-hh,z0+hh); A.set_aspect('equal'); A.grid(alpha=.4); A.set_title(f'x={v} {w}',fontsize=18); A.xaxis.set_major_locator(plt.MultipleLocator(5)); A.yaxis.set_major_locator(plt.MultipleLocator(5)); A.legend(fontsize=14); A.tick_params(axis='x',rotation=90)
for A,(v,w) in zip(ax.ravel(),((1840,'верх'),(1900,'верх'),(2500,'верх'),(2650,'верх'),(1700,'низ'),(1790,'низ'),(2455,'низ'),(2815,'низ'))): dr(A,v,w)
plt.tight_layout(); plt.savefig('s6.png',dpi=48)
