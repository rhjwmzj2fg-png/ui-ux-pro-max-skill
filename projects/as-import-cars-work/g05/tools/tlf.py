# рамка заднего фонаря: s = мм вдоль наружного гребня от щели (к борту +, к номеру -), z = высота в мм, h = наружу от базовой кривой
import numpy as np, os, car
from scipy.interpolate import splprep, splev, CubicSpline
import lib as L
c=car.Car(); S='/tmp/claude-0/s/616312895387/scratchpad/x5/'
def section(n,z):
    o=[]
    for t in c.raw(n)['P']*1e3:
        d=t[:,2]-z
        if d.min()>=0 or d.max()<=0: continue
        o+= [t[i]+(t[(i+1)%3]-t[i])*(d[i]/(d[i]-d[(i+1)%3])) for i in range(3) if d[i]*d[(i+1)%3]<0]
    return np.array(o)
def base():
    f=S+'tlbase.npz'
    if os.path.exists(f): q=np.load(f); return q['X'],q['Y']
    P=np.concatenate([section(n,1046.) for n in (572,1315)]); q=np.c_[P[:,0],-P[:,1]]; q=q[(q[:,1]>322)]
    a=np.arctan2(q[:,0]-3500,q[:,1]-300); r=np.hypot(q[:,0]-3500,q[:,1]-300); t=np.linspace(a.min(),a.max(),60); e=[]
    for x in t:
        k=np.abs(a-x)<.03
        if k.any(): e.append((x,r[k].max()))
    e=np.array(e); from scipy.interpolate import UnivariateSpline; g=UnivariateSpline(e[:,0],e[:,1],k=4,s=len(e)*.4**2); x=np.linspace(a.min(),a.max(),800); X=np.c_[3500+g(x)*np.sin(x),300+g(x)*np.cos(x)]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; i=np.argmin(np.abs(X[:,1]-684.5)); sg=1 if X[-1,1]>X[0,1] else -1; s=(d-d[i])*sg; o=np.argsort(s); np.savez(f,X=s[o],Y=X[o]); return s[o],X[o]
SS,XY=base(); CX=CubicSpline(SS,XY[:,0]); CY=CubicSpline(SS,XY[:,1])
def frame(s): tx,ty=CX(s,1),CY(s,1); m=np.hypot(tx,ty); tx,ty=tx/m,ty/m; return np.stack([CX(s),CY(s)],-1),np.stack([ty,-tx],-1)*np.sign(ty)[...,None]   # точка и наружная нормаль (x,|y|)
def P3(s,z,h):
    """-> точки левого фонаря, мм (x, y, z)"""
    s,z,h=np.broadcast_arrays(*[np.asarray(v,float) for v in (s,z,h)]); q,n=frame(s); X=q+n*h[...,None]; return np.stack([X[...,0],-X[...,1],z],-1)
def inv(P):
    """точки (x, y, z) мм -> (s, z, h)"""
    P=np.asarray(P,float); q=np.stack([P[...,0],-P[...,1]],-1); sh=q.shape[:-1]; q=q.reshape(-1,2); t=np.linspace(SS[0]-60,SS[-1]+60,1200); C_=frame(t)[0]; s=t[((q[:,None]-C_[None])**2).sum(-1).argmin(1)]
    for _ in range(6): c0,n=frame(s); tx=np.stack([-n[:,1],n[:,0]],-1); d=((q-c0)*tx).sum(1); e=.5; c1=frame(s+e)[0]; g=((c1-c0)*tx).sum(1)/e; s=s+np.clip(d/g,-20,20)
    c0,n=frame(s); return np.stack([s.reshape(sh),P[...,2],((q-c0)*n).sum(1).reshape(sh)],-1)
_sk={}
def sk(*ids):
    if ids not in _sk: P=np.concatenate([c.smooth(n,k=4)['P'] for n in ids]); N=np.concatenate([c.smooth(n,k=4)['N'] for n in ids]); _sk[ids]=L.Skin(dict(P=P,N=N))
    return _sk[ids]
def hit(s,z,ids=(572,1315,909,1317),h0=70.):
    """высота h первой встреченной снаружи поверхности"""
    S_=sk(*ids); q,n=frame(np.asarray(s,float).ravel()); zz=np.asarray(z,float).ravel(); o=np.c_[q[:,0]+n[:,0]*h0,-(q[:,1]+n[:,1]*h0),zz]*1e-3; d=np.c_[-n[:,0],n[:,1],0*zz]; r=np.full(len(zz),np.nan)
    for i in range(len(zz)):
        p=S_.ray(o[i],d[i])[0]
        if p is not None: r[i]=h0-np.linalg.norm(np.array(p)-o[i])*1e3
    return r.reshape(np.shape(s))
if __name__=='__main__':
    print('s от %.0f до %.0f'%(SS[0],SS[-1]),'точек',len(SS)); 
    for s in (-380,-300,-200,-100,-10,10,60,120,180,240,300,360,400): 
        z=np.arange(985,1172,12.); print(s,np.round(P3(s,1046,0),1),hit(np.full(len(z),s),z).round(1))
