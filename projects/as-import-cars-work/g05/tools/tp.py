import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, lib as L, car, bench, geo
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c=car.Car(); d=c.raw(536); P=d['P']; N=d['N']; m=P[...,2].max(1)>1.24
fig,ax=plt.subplots(1,2,figsize=(20,11))
for t,n in zip(P[m],N[m]):
    q=np.r_[t,t[:1]]; g=np.cross(t[1]-t[0],t[2]-t[0]); g/=np.linalg.norm(g)+1e-12; nz=n.mean(0)[2]; col='#2a6' if nz>.5 else '#c33' if nz<-.2 else '#36c'; ax[0].plot(q[:,1],q[:,0],color=col,lw=.7)
ax[0].set_aspect('equal'); ax[0].grid(alpha=.4); ax[0].set_xticks(np.arange(.10,.64,.02)); ax[0].set_yticks(np.arange(2.70,2.92,.01)); ax[0].tick_params(axis='x',rotation=90); ax[0].set_ylim(2.92,2.72)
w,V=geo.weld(P); e=np.concatenate([w[:,[0,1]],w[:,[1,2]],w[:,[2,0]]]); k=np.sort(e,1); u,cn=np.unique(k,axis=0,return_counts=True); b=u[cn==1]; b=b[(V[b][:,:,2]>1.2).all(1)]
for i,j in b: ax[1].plot(V[[i,j],1],V[[i,j],0],'k-',lw=1.2)
vb=np.unique(b)
for i in vb: ax[1].text(V[i,1],V[i,0],'%.0f'%(V[i,2]*1e3),fontsize=6)
ax[1].set_aspect('equal'); ax[1].grid(alpha=.4); ax[1].set_ylim(2.92,2.72); plt.tight_layout(); plt.savefig('r5.jpg',dpi=80)
