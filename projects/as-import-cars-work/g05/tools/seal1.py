import numpy as np, car, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
c=car.Car(); ids=(1,2,111,112,113,1067,1020,1093,920,408,668,737,736,1089,1097,1087,1090,925,926,928,929,930,931,932,933,934,371,498,508,500,1196,1194)
G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in ids}
cm=plt.get_cmap('tab20'); col={n:cm(i%20) for i,n in enumerate(G)}
XS=(1300,1600,1840,1900,2100,2400,2600,2645)
f,ax=plt.subplots(2,4,figsize=(48,26))
for A,x in zip(ax.ravel(),XS):
    o=np.array([float(x),0,0]); t=np.array([1.,0,0]); S={n:cut(P,o,t) for n,P in G.items()}
    fr=np.concatenate([e for n in (920,1067) for e in S[n]] or [np.zeros((1,3))]); fr=fr[fr[:,1]<0]; cy,cz=-fr[:,1].mean(),fr[:,2].mean()
    for n in G:
        lab=str(n)
        for e in S[n]:
            if e[:,1].max()>0 or np.abs(-e[:,1]-cy).min()>34 or np.abs(e[:,2]-cz).min()>34: continue
            A.plot(-e[:,1]-cy,e[:,2]-cz,marker='.',color=col[n],ms=7,lw=2,label=lab); lab=None
    A.set_xlim(-34,26); A.set_ylim(-34,32); A.set_aspect('equal'); A.grid(alpha=.4); A.set_title(f'x={x}  h0={cy:.1f} z0={cz:.1f}',fontsize=18); A.xaxis.set_major_locator(plt.MultipleLocator(4)); A.yaxis.set_major_locator(plt.MultipleLocator(4)); A.legend(fontsize=14,loc='lower left')
plt.tight_layout(); plt.savefig('s7.png',dpi=42)
