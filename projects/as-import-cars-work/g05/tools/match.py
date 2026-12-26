# камера снимка по известным точкам: python match.py точки.json -> cam-<имя>.json + наложение контуров деталей на фото
import sys, json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
S='/tmp/claude-0/s/616312895387/scratchpad/x5/'
J=json.load(open(sys.argv[1])); W,H=J['size']; A=[]; B=[]; N=[]; KP=json.load(open(S+'kp.json'))
for p in J['pts']:
    if len(p)==3 and isinstance(p[2],str):
        k=KP[p[2]]; p=[p[0],p[1],*(k if isinstance(k[0],str) else k),p[2]]
    if len(p)==6 and isinstance(p[2],str): pos=np.load(S+f'pos-{p[2]}.npy'); X=pos[int(round(p[4])),int(round(p[3]))]; N.append(p[5])
    else: X=np.array(p[2:5],float); N.append(p[5] if len(p)>5 else '')
    A.append(p[:2]); B.append(X)
A=np.array(A,float); B=np.array(B,float); cx,cy=W/2,H/2; f0=J.get('f',.6)*W; k_on=J.get('k1',1)
def proj(q,B):
    R=Ro.from_rotvec(q[:3]).as_matrix(); C=(B-q[3:6])@R.T; z=C[:,2]; x=C[:,0]/z; y=C[:,1]/z; r2=x*x+y*y; d=1+q[7]*r2; return np.c_[cx+q[8]+q[6]*x*d,cy+q[9]+q[6]*y*d],z
eye=np.array(J['eye'],float); tgt=np.array(J['tgt'],float); z=tgt-eye; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(z,x); q0=np.r_[Ro.from_matrix(np.c_[x,y,z].T).as_rotvec(),eye,f0,0,0,0]   # c0free
def res(q):
    P,z=proj(q,B); e=(P-A).ravel(); e=np.where(np.repeat(z,2)<.02,1e3,e); return np.r_[e,(q[7]*(200 if k_on else 1e5))*.05,(q[6]/f0-1)*J.get('wf',5),q[8:10]/J.get('sc',1e-3)]
best=None
for s in range(8):
    q=q0.copy(); rng=np.random.default_rng(s); 
    if s: q[:3]+=rng.normal(0,.08,3); q[3:6]+=rng.normal(0,.08,3); q[6]*=np.exp(rng.normal(0,.2))
    r=least_squares(res,q,loss='soft_l1',f_scale=4,x_scale=np.r_[np.ones(6),300,.1,30,30],max_nfev=400)
    if best is None or r.cost<best.cost: best=r
q=best.x; P,_=proj(q,B); E=np.linalg.norm(P-A,axis=1); R=Ro.from_rotvec(q[:3]).as_matrix()
print(J['name'],'глаз',q[3:6].round(3),'фокус(36мм)',round(q[6]/W*36,1),'k1',round(q[7],3),'центр',q[8:10].round(0),'| ошибка px: медиана',round(float(np.median(E)),1),'макс',round(float(E.max()),1))
for n,e,p,a in zip(N,E,P,A): print('  ',n,round(float(e),1),(p-a).round(1))
M=np.eye(4); M[:3,:3]=R.T@np.diag([1,-1,-1]); M[:3,3]=q[3:6]
json.dump(dict(name=J['name'],photo=J['photo'],size=[W,H],matrix=M.tolist(),lens=q[6]/W*36,k1=q[7],c0=q[8:10].tolist(),rvec=q[:3].tolist(),eye=q[3:6].tolist(),f=q[6]),open(S+f"cam-{J['name']}.json",'w'))
