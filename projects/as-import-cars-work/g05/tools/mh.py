import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR',os.getcwd())
import bpy, numpy as np, car, lib as L
c=car.Car(); np.set_printoptions(precision=0,suppress=True,linewidth=220)
D=c.smooth(836,848,k=4); P=D['P'].reshape(-1,3); print('габарит',P.min(0),P.max(0))
# сечение по y=0,40,80,110: x-z нижней поверхности
sk=L.Skin(D)
for y in (0,20,35,45,60,80,100,115):
    r=[]
    for x in np.arange(.92,1.12,.01):
        p,n=sk.ray(np.array([x,-y*1e-3,1.2]),np.array([0,0,1.])); r.append('%5.0f'%(p[2]*1e3-1400) if p is not None else '    .')
    print('y%4d'%y,' '.join(r))
print('x    ',' '.join('%5.0f'%(x*1e3) for x in np.arange(.92,1.12,.01)))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(21,8)); T=D['P'].reshape(-1,3,3)
from matplotlib.collections import PolyCollection
N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
for a,(i,j,k,sg) in zip(ax,((1,0,2,-1),(1,2,0,1),(0,2,1,-1))):
    o=np.argsort(sg*T[:,:,k].mean(1)); q=T[o][:,:,[i,j]]; sh=np.clip(.25+.6*np.abs(N[o][:,k])+.3*N[o][:,j],0,1); a.add_collection(PolyCollection(q,facecolors=np.c_[sh,sh,sh],edgecolors='none')); a.set_xlim(q[...,0].min(),q[...,0].max()); a.set_ylim(q[...,1].min(),q[...,1].max()); a.set_aspect('equal'); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('h1.jpg',dpi=70)
