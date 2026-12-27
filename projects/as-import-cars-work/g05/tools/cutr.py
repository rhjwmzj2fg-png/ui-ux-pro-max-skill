import numpy as np, car, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
c=car.Car(); G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in (409,418,1214,1215,1149,1152,1160,1161)}; col={409:'g',418:'olive',1214:'b',1215:'c',1149:'k',1152:'r',1160:'m',1161:'m'}
f,ax=plt.subplots(2,3,figsize=(27,13))
for A,(ax_,v,u0,u1,z0,z1) in zip(ax.ravel(),((0,1600,425,470,1655,1685),(0,2000,420,470,1675,1702),(0,2400,420,470,1675,1702),(1,0,1340,1385,1645,1675),(1,0,1840,1885,1690,1715),(1,0,2635,2680,1685,1712))):
    o=np.zeros(3); o[ax_]=v; t=np.zeros(3); t[ax_]=1; w=1-ax_
    for n,P in G.items():
        s=cut(P,o,t)
        for e in s:
            a=np.abs(e[:,w]) if ax_==0 else e[:,w]
            if ax_==0 and e[:,1].max()>0: continue
            A.plot(a,e[:,2],'.-',color=col[n],ms=5,lw=1.2)
    A.set_xlim(u0,u1); A.set_ylim(z0,z1); A.set_aspect('equal'); A.grid(alpha=.4); A.set_title(f'{"xy"[ax_]}={v}'); A.xaxis.set_major_locator(plt.MultipleLocator(5)); A.yaxis.set_major_locator(plt.MultipleLocator(5))
plt.tight_layout(); plt.savefig('s6.png',dpi=55)
