# местная поправка камеры по точкам на краю детали: brd.py <камера> <выход> <номер детали> 'x,y x,y ...' [σ глаза, м]
import sys, os, json, numpy as np; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0)
from tri3 import cam; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
nm,out,part,pts=sys.argv[1:5]; sg=float(sys.argv[5]) if len(sys.argv)>5 else 1e-6; f=f'bord-{part}.npy'
if not os.path.exists(f):
    c0=os.getcwd(); os.chdir(D0); import bpy, car as K, lib as L; c=K.Car(); B=[np.asarray(b[0]) for b in L.borders(c.raw(int(part)))]; b=max(B,key=lambda P:np.linalg.norm(np.diff(P,axis=0),axis=1).sum()); os.chdir(c0); b=np.vstack([b,b[:1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(b,axis=0),axis=1))]; np.save(f,np.stack([np.interp(np.arange(0,s[-1],.0015),s,b[:,i]) for i in range(3)],1))
B=np.load(f); C=cam(nm); A=np.array([[float(v) for v in q.split(',')] for q in pts.split()]); W,H=C['size']; q0=np.r_[C['rvec'],C['eye'],C['f']]; c0=np.array(C.get('c0',[0,0])); k1,k2=C.get('k1',0),C.get('k2',0)
def pr(q): R=Ro.from_rotvec(q[:3]).as_matrix(); c=(B-q[3:6])@R.T; a=c[:,:2]/c[:,2:]; r2=(a**2).sum(1); return a*(1+k1*r2+k2*r2*r2)[:,None]*q[6]+[W/2+c0[0],H/2+c0[1]]
def dist(q):
    P=pr(q); d=np.linalg.norm(P[None]-A[:,None],axis=2); j=d.argmin(1); t=P[np.minimum(j+1,len(P)-1)]-P[np.maximum(j-1,0)]; t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; e=A-P[j]; return e[:,0]*t[:,1]-e[:,1]*t[:,0]
q=q0.copy()
for _ in range(6): r=least_squares(lambda z:np.r_[dist(z),(z[3:6]-q0[3:6])/sg*.7,(z[6]/q0[6]-1)*20],q,x_scale=np.r_[.01,.01,.01,.1,.1,.1,300],loss='soft_l1',f_scale=1.5); q=r.x
e=dist(q); print('было',np.abs(dist(q0)).round(1)); print('стало',e.round(1),'медиана',np.median(np.abs(e)).round(2)); print('глаз',q0[3:6].round(3),'->',q[3:6].round(3),'f36 %.1f -> %.1f'%(q0[6]/W*36,q[6]/W*36))
C.update(name=out,rvec=q[:3].tolist(),eye=q[3:6].tolist(),f=q[6]); json.dump(C,open(f'cam-{out}.json','w'))
