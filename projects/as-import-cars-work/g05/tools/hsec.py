import numpy as np, car, lib as L, sys
from scipy.spatial.transform import Rotation as Ro
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c=car.Car(); loc=lambda P: np.stack([P[...,0],P[...,2],-P[...,1]],-1)*1e3; p=np.load('hicp.npy'); ca,cb=np.array([1530,1007,955.]),np.array([2641,1072,945.])
def S(i,rear=False):
    d=c.raw(i); P,N=loc(d['P']),np.stack([d['N'][...,0],d['N'][...,2],-d['N'][...,1]],-1); R=Ro.from_rotvec(p[:3])
    if rear: P=R.apply((P.reshape(-1,3)-cb)).reshape(P.shape)+ca+p[3:6]; N=R.apply(N.reshape(-1,3)).reshape(N.shape)
    return dict(P=P,N=N)
A=[(S(i),'r') for i in (739,1143,1144)]+[(S(740),'m'),(S(923),'g'),(S(924),'g'),(S(737),'k')]+[(S(i,True),'b') for i in (669,1017)]+[(S(670,True),'c')]
xs=[1426,1432,1440,1448,1456,1464,1480,1500,1530,1560,1580,1590,1600,1610,1620,1632]
fig,ax=plt.subplots(4,4,figsize=(26,26))
for a,x in zip(ax.flat,xs):
    for D,col in A:
        for q in L.cuts(D,(x,0,0),(1,0,0)): q=np.asarray(q); a.plot(q[:,1],q[:,2],'-',color=col,lw=1.4)
    a.set_xlim(975,1045); a.set_ylim(912,972); a.set_aspect('equal'); a.grid(alpha=.5); a.set_xticks(range(975,1046,5)); a.set_yticks(range(915,973,5)); a.set_title(f'x={x}')
plt.tight_layout(); plt.savefig('hsec.png',dpi=58)
