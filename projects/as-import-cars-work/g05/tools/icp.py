import numpy as np, car, lib as L
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import least_squares
c=car.Car(); loc=lambda P: np.stack([P[...,0],P[...,2],-P[...,1]],-1)*1e3
def S(ids): 
    D=[c.raw(i) for i in ids]; P=np.concatenate([loc(d['P']) for d in D]); N=np.concatenate([np.stack([d['N'][...,0],d['N'][...,2],-d['N'][...,1]],-1) for d in D]); return dict(P=P,N=N)
A=S((739,740,1143,1144)); B=S((669,670,1017)); sk=L.Skin(A); V=np.unique(B['P'].reshape(-1,3).round(2),axis=0); V=V[V[:,2]>940] # видимая сторона
ca,cb=np.array([1530,1007,955.]),np.array([2641,1072,945.])
def T(p,X): return Ro.from_rotvec(p[:3]).apply((X-cb))+ca+p[3:6]
def f(p): Q=T(p,V); n=sk.near(Q)[0]; d=np.linalg.norm(Q-n,axis=1); return np.arctan(d/1.5)*1.5
r=least_squares(f,np.zeros(6),x_scale=[.01,.01,.01,1,1,1],diff_step=1e-3); p=r.x; Q=T(p,V); d=np.linalg.norm(Q-sk.near(Q)[0],axis=1); print('поворот град',np.degrees(p[:3]).round(2),'сдвиг',(ca+p[3:6]-cb).round(2),'откл мед/90%/max',np.median(d).round(2),np.percentile(d,90).round(2),d.max().round(2),len(d))
for i in np.argsort(-d)[:12]: print(V[i],Q[i].round(1),d[i].round(2))
np.save('hicp.npy',p)
