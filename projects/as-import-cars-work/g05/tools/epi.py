# кривая на двух снимках -> точки в 3D (пересечение эпиполярной линии с кривой второго снимка)
import numpy as np; from tri3 import cam, ray, proj
def dens(p,n=400):
    p=np.asarray(p,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
def epi(a,A,b,B,n=12,t0=.4,t1=1.4,mir=False,lim=None):
    """a,b - камеры; A,B - ломаные; mir=True: вторая кривая принадлежит зеркальной стороне (y -> -y)"""
    Ca,Cb=cam(a),cam(b); B=dens(B,1200); r=[]
    for p in dens(A,n):
        e,d=ray(Ca,*p); T=np.linspace(t0,t1,700); Q=np.array([proj(Cb,(e+d*t)*([1,-1,1] if mir else 1)) for t in T])
        D=np.linalg.norm(Q[:,None]-B[None],axis=2); m=D.min(1); k=[i for i in range(1,len(T)-1) if m[i]<=m[i-1] and m[i]<m[i+1] and m[i]<1.2]
        for i in k:
            X=e+d*T[i]
            if lim is None or lim(X): r.append((*p,*X,m[i]))
    return np.array(r)
