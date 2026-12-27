import numpy as np, car, geo, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
c=car.Car(); ids=(1020,927,925,926,928,929,930,1093,1094,1087,1089,1090,1097,1091,1098,1088,1092,1095,1194,1196,1269,371,1068,919,1067,920,668,736,738,740,1096)
G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in ids}
for n in (927,925,926,928,1020,1093,1094,1091,1098,1088,1092,1095,1089,1090,1087,1097):
    P=G[n].reshape(-1,3); print(n,P.min(0).round().tolist(),P.max(0).round().tolist())
cm=plt.get_cmap('tab20'); col={n:cm(i%20) for i,n in enumerate(G)}; st={n:('-' if i<20 else '--') for i,n in enumerate(G)}
f,ax=plt.subplots(2,2,figsize=(34,26))
def dr(A,ax_,v,u0,u1,w0,w1):
    o=np.zeros(3); o[ax_]=v; t=np.zeros(3); t[ax_]=1
    for n,P in G.items():
        lab=str(n)
        for e in cut(P,o,t):
            if e[:,1].max()>0: continue
            a,b=(e[:,0],-e[:,1]) if ax_==2 else (-e[:,1],e[:,2])
            if a.max()<u0 or a.min()>u1 or b.max()<w0 or b.min()>w1: continue
            A.plot(a,b,st[n],marker='.',color=col[n],ms=7,lw=2,label=lab); lab=None
    A.set_xlim(u0,u1); A.set_ylim(w0,w1); A.set_aspect('equal'); A.grid(alpha=.4); A.set_title(f'{"xyz"[ax_]}={v}',fontsize=18); A.xaxis.set_major_locator(plt.MultipleLocator(5)); A.yaxis.set_major_locator(plt.MultipleLocator(5)); A.legend(fontsize=16); A.tick_params(axis='x',rotation=90)
dr(ax[0,0],2,1400,1720,1790,745,790); dr(ax[0,1],2,1250,1690,1760,785,830); dr(ax[1,0],0,2482,650,710,1560,1610); dr(ax[1,1],0,2440,770,830,1175,1225)
plt.tight_layout(); plt.savefig('s6.png',dpi=50)
