import os,sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import numpy as np, car, lib as L
c=car.Car(); D=c.raw(433); print(len(D['P']), D['P'].reshape(-1,3).min(0), D['P'].reshape(-1,3).max(0)); s=.004; xs=np.arange(1.080,3.360,s); ys=np.arange(-.680,.6801,s); out={}
for nm,D in (('liner',D),):
    sk=L.Skin(D); Z=np.full((len(xs),len(ys)),np.nan); N=np.zeros((len(xs),len(ys),3))
    for i,x in enumerate(xs):
        for j,y in enumerate(ys):
            p,n=sk.ray(np.array([x,y,1.25]),np.array([0,0,1.]))
            if p is not None: Z[i,j]=p[2]; N[i,j]=n
np.savez('hm.npz',xs=xs,ys=ys,Z=Z,N=N); B=L.borders(D); print([(len(b[0]),b[0].min(0).round(3).tolist(),b[0].max(0).round(3).tolist()) for b in B[:14]])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
gx,gy=np.gradient(Z,s); sh=np.clip(.5+gx*.9+gy*.9,0,1); f,a=plt.subplots(figsize=(19,11.6)); a.imshow(sh.T,origin='lower',extent=(xs[0],xs[-1],ys[0],ys[-1]),cmap='gray',interpolation='nearest'); a.set_xticks(np.arange(1.1,3.4,.1)); a.set_yticks(np.arange(-.7,.71,.1)); a.grid(alpha=.25)
cs=a.contour(xs,ys,Z.T,levels=np.arange(1.46,1.66,.01),colors='c',linewidths=.4); a.clabel(cs,fontsize=6); plt.tight_layout(); plt.savefig('h1.jpg',dpi=100)
