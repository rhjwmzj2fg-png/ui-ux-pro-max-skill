# итоговая камера c10: дверь + диван BMW (обе стороны), центр кадра фиксирован
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
J=json.load(open('p-c10.json')); W,H=J['size']; P=J['pts']; a0=json.load(open('cam-c10-old.json'))
P=P+[[545.3,681.2,2.6788,.1925,1.0793,'арка П внутр'],[313,755,2.679,.5593,1.0792,'арка П внеш'],[735.6,578,2.679,-.5593,1.0792,'арка Л внеш'],[307.6,577.4,2.7445,.4241,1.1898,'полоса верх П внеш'],[372.4,562,2.7423,.334,1.1902,'полоса верх П внутр'],[658,506,2.7445,-.4241,1.1898,'полоса верх Л внеш'],[642.7,510,2.7423,-.334,1.1902,'полоса верх Л внутр'],[649.2,1133.8,2.5817,.4138,.7828,'полоса низ П внеш'],[672.3,1083.8,2.5817,.343,.7828,'полоса низ П внутр'],[819.75,801,2.5817,-.4138,.7828,'полоса низ Л внеш'],[814.5,813,2.5817,-.343,.7828,'полоса низ Л внутр']]
A=np.array([p[:2] for p in P],float); X=np.array([p[2:5] for p in P],float); nd=14; w=np.r_[np.ones(nd),np.full(len(P)-nd,float(sys.argv[1]))]
def proj(q,X):
    R=Ro.from_rotvec(q[:3]).as_matrix(); C=(X-q[3:6])@R.T; x=C[:,0]/C[:,2]; y=C[:,1]/C[:,2]; r=x*x+y*y; d=1+q[7]*r; return np.c_[W/2+q[6]*x*d,H/2+q[6]*y*d]
def res(q): return np.r_[((proj(q,X)-A)*w[:,None]).ravel(),q[7]*20]
r=least_squares(res,np.r_[a0['rvec'],a0['eye'],a0['f'],a0['k1']],loss='soft_l1',f_scale=4,x_scale=np.r_[np.ones(6),300,.1],max_nfev=900); q=r.x; E=proj(q,X)-A
print('глаз',q[3:6].round(3),'f %.1f k1 %.3f'%(q[6]/W*36,q[7]))
for p,e in zip(P,E): print('  %-20s %s'%(p[5],e.round(1)))
R=Ro.from_rotvec(q[:3]).as_matrix(); M=np.eye(4); M[:3,:3]=R.T@np.diag([1,-1,-1]); M[:3,3]=q[3:6]
json.dump(dict(name='c10',photo=J['photo'],size=[W,H],matrix=M.tolist(),lens=q[6]/W*36,k1=q[7],rvec=q[:3].tolist(),eye=q[3:6].tolist(),f=q[6]),open('cam-c10.json','w'))
