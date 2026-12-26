# рамка заднего бампера: u = мм вдоль базовой кривой (знак как у y: влево -, вправо +), z = высота мм, h = наружу
import numpy as np, os, car, lib as L
from scipy.interpolate import CubicSpline, UnivariateSpline
c=car.Car(); S='/tmp/claude-0/s/616312895387/scratchpad/x5/'; IDS=(412,812,819,1154,1155,413,414,563,564,1267,989,990,1077,1078,1079)
_sk={}
def sk(*ids):
    if ids not in _sk: D=[c.smooth(n,k=2) for n in ids]; _sk[ids]=L.Skin(dict(P=np.concatenate([d['P'] for d in D]),N=np.concatenate([d['N'] for d in D])))
    return _sk[ids]
def base():
    f=S+'rbbase.npz'
    if os.path.exists(f): q=np.load(f); return q['U'],q['X']
    K=sk(412,812,413,414); a=np.radians(np.linspace(-100,100,161)); X=[]
    for t in a:
        d=np.array([np.cos(t),np.sin(t),0]); r=[]
        for z in (.47,.50,.53):
            o=np.array([3.25,0,z])+d*1.6; p=K.ray(o,-d)[0]
            if p is not None: r.append(1.6-np.linalg.norm(np.array(p)-o))
        X.append(max(r)*1e3 if r else np.nan)
    X=np.array(X); k=np.isfinite(X); g=UnivariateSpline(a[k],X[k],k=4,s=k.sum()*3.**2); t=np.linspace(a[0],a[-1],2000); r=g(t); r=(r+r[::-1])/2; q=np.c_[3250+r*np.cos(t),r*np.sin(t)]; u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u-=np.interp(0,t,u); np.savez(f,U=u[::20],X=q[::20]); return u[::20],q[::20]
U_,X_=base(); CX=CubicSpline(U_,X_[:,0]); CY=CubicSpline(U_,X_[:,1])
def frame(u): tx,ty=CX(u,1),CY(u,1); m=np.hypot(tx,ty); return np.stack([CX(u),CY(u)],-1),np.stack([ty/m,-tx/m],-1)
def P3(u,z,h): u,z,h=np.broadcast_arrays(*[np.asarray(v,float) for v in (u,z,h)]); q,n=frame(u); X=q+n*h[...,None]; return np.stack([X[...,0],X[...,1],z],-1)
def inv(P):
    P=np.asarray(P,float); q=P[...,:2]; sh=q.shape[:-1]; q=q.reshape(-1,2); t=np.linspace(U_[0]-80,U_[-1]+80,1600); C_=frame(t)[0]; s=t[((q[:,None]-C_[None])**2).sum(-1).argmin(1)]
    for _ in range(6): c0,n=frame(s); tx=np.stack([-n[:,1],n[:,0]],-1); d=((q-c0)*tx).sum(1); c1=frame(s+.5)[0]; s=s+np.clip(d/(((c1-c0)*tx).sum(1)/.5),-20,20)
    c0,n=frame(s); return np.stack([s.reshape(sh),P[...,2],((q-c0)*n).sum(1).reshape(sh)],-1)
def hit(u,z,ids=IDS,h0=90.):
    K=sk(*ids); q,n=frame(np.asarray(u,float).ravel()); zz=np.asarray(z,float).ravel(); o=np.c_[q+n*h0,zz]*1e-3; d=np.c_[-n,0*zz]; r=np.full(len(zz),np.nan)
    for i in range(len(zz)):
        p=K.ray(o[i],d[i])[0]
        if p is not None: r[i]=h0-np.linalg.norm(np.array(p)-o[i])*1e3
    return r.reshape(np.shape(u))
if __name__=='__main__':
    print('u от %.0f до %.0f'%(U_[0],U_[-1]))
    for u in (-1000,-900,-800,-700,-600,-450,-300,-150,0): z=np.arange(330,660,25.); print(u,P3(u,500,0).round(1),'h:',hit(np.full(len(z),float(u)),z).round(0).tolist())
