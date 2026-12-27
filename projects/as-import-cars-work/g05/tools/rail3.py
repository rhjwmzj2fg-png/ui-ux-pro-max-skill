import numpy as np, car, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline
from rail2 import frames, dense, RAIL, RR, c
F=np.load('rail-fit.npy'); xs=np.arange(1218,3245,2.); o=CubicSpline(F[:,0],F[:,:3])(xs); ph=CubicSpline(F[:,0],F[:,3])(xs); o[:,0]=xs; t,a,b=frames(o,ph)
P=np.unique(np.round(np.asarray(c.raw(373)['P'],float).reshape(-1,3)*1e3,2),axis=0); print(len(P))
d=((P[:,None]-o[None])*t[None]).sum(-1); i=np.abs(d).argmin(1)
# точная станция: плоскость сечения через точку
q=np.c_[((P-o[i])*a[i]).sum(1),((P-o[i])*b[i]).sum(1)]; D=dense(RAIL,RR); np.save('rail-v.npy',np.c_[xs[i],q])
f,ax=plt.subplots(1,2,figsize=(26,15)); 
s=ax[0].scatter(q[:,0],q[:,1],c=xs[i],s=9,cmap='turbo'); ax[0].plot(D[:,0],D[:,1],'k-',lw=.8); ax[0].set_xlim(-26,4); ax[0].set_ylim(-20,3); plt.colorbar(s,ax=ax[0],shrink=.5)
ax[1].plot(xs[i],q[:,1],'.',ms=3); ax[1].set_ylim(-20,3); ax[1].set_xlabel('x'); 
for A in ax: A.grid(alpha=.4)
ax[0].set_aspect('equal'); ax[0].xaxis.set_major_locator(plt.MultipleLocator(1)); ax[0].yaxis.set_major_locator(plt.MultipleLocator(1)); ax[1].yaxis.set_major_locator(plt.MultipleLocator(1)); ax[1].xaxis.set_major_locator(plt.MultipleLocator(100))
plt.tight_layout(); plt.savefig('s2.png',dpi=60)
