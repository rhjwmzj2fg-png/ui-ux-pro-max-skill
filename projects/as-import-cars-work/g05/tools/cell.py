# усреднённая ячейка узора: cell.py <raw.png> <px/мм> u0 u1 v0 v1 "(ax,ay)" "(bx,by)" выход.jpg [повторов]
import sys, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.optimize import minimize
a=sys.argv; k=float(a[2]); u0,u1,v0,v1=[float(x) for x in a[3:7]]; va,vb=np.array(eval(a[7])),np.array(eval(a[8])); A=np.asarray(Image.open(a[1]).convert('L'),float); H,W=A.shape; A=A-gaussian_filter(A,k*4); A=A/(gaussian_filter(np.abs(A),k*5)+1e-6)
rng=np.random.default_rng(0); U=np.c_[rng.uniform(u0,u1,60000),rng.uniform(v0,v1,60000)]; val=map_coordinates(A,[H/2-U[:,1]*k,U[:,0]*k+W/2],order=1)
def score(p,n=14):
    # локальные искажения: линейный + квадратичный сдвиг фазы
    M=np.linalg.inv(np.array([[p[0],p[2]],[p[1],p[3]]])); q=U-[(u0+u1)/2,(v0+v1)/2]; s=q@M.T; e=q/50; Q=np.stack([e[:,0]**2,e[:,0]*e[:,1],e[:,1]**2],1); s=s+Q@np.array(p[4:10]).reshape(3,2); f=s-np.floor(s); i=(f*n).astype(int)%n; c=i[:,0]*n+i[:,1]; m=np.bincount(c,val,n*n)/np.maximum(np.bincount(c,minlength=n*n),1); return -m.std(),f
best=None
for t in range(6):
    p0=np.r_[va,vb,rng.normal(0,.15*(t>0),6)]; st=np.vstack([p0]+[p0+np.eye(10)[i]*([.03]*4+[.25]*6)[i] for i in range(10)]); r=minimize(lambda p:score(p)[0],p0,method='Nelder-Mead',options=dict(maxiter=1500,initial_simplex=st,xatol=1e-4,fatol=1e-5)); best=r if best is None or r.fun<best.fun else best
p=best.x; print('контраст %.3f a=(%.3f, %.3f) b=(%.3f, %.3f) кривизна %s'%(-best.fun,*p[:4],p[4:].round(2)))
n=90; _,f=score(p); i=(f*n).astype(int)%n; c=i[:,0]*n+i[:,1]; m=(np.bincount(c,val,n*n)/np.maximum(np.bincount(c,minlength=n*n),1)).reshape(n,n); m=gaussian_filter(m,2.2,mode='wrap')
rep=int(a[10]) if len(a)>10 else 3; S=900/(max(abs(p[0]),abs(p[2]))*rep+1e-9); w=900; hh=int(max(abs(p[1]),abs(p[3]))*rep*S); yy,xx=np.mgrid[0:hh,0:w]; X=np.stack([xx/S,-(yy/S)],-1); s=X@np.linalg.inv(np.array([[p[0],p[2]],[p[1],p[3]]])).T; f=(s-np.floor(s))*n; I=map_coordinates(m,[f[...,0],f[...,1]],order=1,mode='wrap'); I=(I-m.min())/(m.max()-m.min())*255; Image.fromarray(I.astype(np.uint8)).save(a[9],quality=95); print('картинка',(w,hh),'масштаб %.1f px/мм'%S)
