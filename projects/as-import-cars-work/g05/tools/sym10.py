# камера c10: дверь BMW + зеркальная симметрия дивана + шаг ISOFIX 280 мм; форма дивана не предполагается
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
J=json.load(open('p-c10.json')); W,H=J['size']; a0=json.load(open('cam-c10-old.json')); hinge=np.array([1.7305,-.95962])
D=[p for p in J['pts'] if not p[5].startswith('подушка')]
Q=dict(in_rear_c=((725.4,1101.3),(812.3,898.3)),in_front_c=((776,1156),(842.9,934.9)),in_rear_o=((710,1139.1),(820.3,882)),in_front_o=((761.3,1195.1),(852.3,919.6)),in_icon=((749.9,1139.9),(837.9,904.9)),out_rear_c=((628,1324),(840,829.5)),out_front_c=((693.3,1393.6),(870,862.5)),
 под_внеш=((829,1361),(930,836)),под_внутр=((874,1121),(914,911)),полоса_внутр=((821,1208),(899,889)),верх_внутр=((372.4,562),(642.7,510)),верх_внеш=((307.6,577.4),(658,506)),низ_внутр=((672.3,1083.8),(814.5,813)),низ_внеш=((649.2,1133.8),(819.75,801)),арка_внеш=((313,755),(735.6,578)))
N=list(Q); PR=np.array([Q[k][0] for k in N],float); PL=np.array([Q[k][1] for k in N],float); n=len(N); F=[int(t) for t in sys.argv[1]]   # центр, дверь
def proj(q,X):
    R=Ro.from_rotvec(q[:3]).as_matrix(); C=(X-q[3:6])@R.T; x=C[:,0]/C[:,2]; y=C[:,1]/C[:,2]; r=x*x+y*y; d=1+q[7]*r; return np.c_[W/2+q[8]*100+q[6]*x*d,H/2+q[9]*100+q[6]*y*d]
def door(X,a): Y=X.copy(); c,s=np.cos(a),np.sin(a); v=X[:,:2]-hinge; Y[:,0]=hinge[0]+c*v[:,0]-s*v[:,1]; Y[:,1]=hinge[1]+s*v[:,0]+c*v[:,1]; return Y
Dp,Dx=np.array([p[:2] for p in D],float),np.array([p[2:5] for p in D],float); s=lambda on,soft: soft if on else 1e5; iso=float(sys.argv[2]) if len(sys.argv)>2 else 1.
def res(q):
    P=q[11:].reshape(-1,3); w=1.; e=[(proj(q,door(Dx,q[10]))-Dp).ravel(),(proj(q,P)-PR).ravel()*w,(proj(q,P*[1,-1,1])-PL).ravel()*w]
    i=[(P[N.index('out_'+t),1]-P[N.index('in_'+t),1]-.280)*1e3*iso for t in ('rear_c','front_c')]; return np.r_[np.concatenate(e),i,q[7]*10,q[8]*s(F[0],1),q[9]*s(F[0],1),q[10]*s(F[1],20)]
P0=np.tile([2.55,.35,.8],(n,1)); q0=np.r_[a0['rvec'],a0['eye'],a0['f'],a0['k1'],0,0,0,P0.ravel()]
r=least_squares(res,q0,loss='soft_l1',f_scale=3,x_scale=np.r_[np.ones(6),300,.1,1,1,.1,np.ones(3*n)*.2],max_nfev=900); q=r.x; P=q[11:].reshape(-1,3)
e1=np.linalg.norm(proj(q,door(Dx,q[10]))-Dp,axis=1); e2=np.linalg.norm(proj(q,P)-PR,axis=1); e3=np.linalg.norm(proj(q,P*[1,-1,1])-PL,axis=1)
print(sys.argv[1:],'глаз',q[3:6].round(3),'f %.1f k1 %.3f центр %.0f %.0f дверь %.2f°'%(q[6]/W*36,q[7],q[8]*100,q[9]*100,np.degrees(q[10])),'| дверь px %.1f/%.1f пары %.1f/%.1f'%(np.median(e1),e1.max(),np.median(np.r_[e2,e3]),max(e2.max(),e3.max())),'ISOFIX %.1f'%(1e3*(P[5,1]-P[0,1])))
if len(sys.argv)>3:
    B=dict(под_внеш=(2.4376,.5217,.6788),под_внутр=(2.4377,.2376,.6788),верх_внутр=(2.7423,.3340,1.1902),верх_внеш=(2.7445,.4241,1.1898),низ_внутр=(2.5817,.343,.7828),низ_внеш=(2.5817,.4138,.7828),арка_внеш=(2.679,.5593,1.0792))
    for k,p in zip(N,P): print('  %-14s %s  %s'%(k,p.round(4),('минус BMW, мм '+str(((p-np.array(B[k]))*1e3).round(0))) if k in B else ''))
