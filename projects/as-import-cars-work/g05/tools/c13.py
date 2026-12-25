# камера снимка 13 по надписям консоли и аудиоблока, затем триангуляция лотка с c12
import sys, json, numpy as np; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
import car, asm, lib as L, console as K, importlib
R={}
class Rec(car.Icons):
    def __call__(s,name,f,c=(0,0),k=1.,lift=.00006,rot=0.,**q):
        D=super().__call__(name,f,c,k,lift,rot,**q); R.setdefault(name,[]).append(D['P'].reshape(-1,3).mean(0)); return D
c=car.Car(); O=car.Out(); ic=Rec(asm.TEX); au=importlib.import_module('audio'); (getattr(au,'main'))(c,O,ic); print({k:np.round(v[0],4).tolist() for k,v in R.items()}); print({k:np.round(v,4).tolist() for k,v in O.piv.items()})

for o,ms in O.d.items():
    for k,l in ms.items():
        if k.startswith('icons'): print(o,k,len(l),[np.round(q[0].reshape(-1,3).mean(0),4).tolist() for q in l][:14])
W=lambda u,v,w=None:(np.array(K.C[0])+np.array([u,v,(K.P0(u,v) if w is None else w)])*1e-3@K.C[1])
ax=[q for o,ms in O.d.items() for k,l in ms.items() if k.startswith('icons') for q in l]; A=[q[0].reshape(-1,3).mean(0) for q in ax]
by={}
for p in A: by[round(p[1],3)]=p
names=list(R); print(len(A),len(names))
wp=dict(zip([n for n in names],A)) if len(A)==len(names) else {}
s_=1.6
px={'vol':(735,50),'n1':(865,40),'n2':(927,44),'n3':(990,47),'n4':(1057,51),'n5':(1124,54)}
P=[];Q=[];N=[]
for k,q in px.items():
    if k in wp: P.append(wp[k]); Q.append(q); N.append(k)
for k,(u,v,w),q in (('start',(-64.5,8.6,-1.7),(389,726)),('sport',(-57.2,-19.4,None),(345,775)),('comfort',(-59.3,-35.4,None),(290,800)),('eco',(-58,-50.6,None),(249,827)),('back',(27,-21,None),(739,850)),('option',(62.4,-22.4,None),(927,888)),('map',(63.8,65.6,None),(1079,739)),('knob',(43,17,17.2),(900,704))): P.append(W(u,v,w)); Q.append(q); N.append(k)
P=np.array(P); Q=np.array(Q)*s_; 
def pr(z): R_=Ro.from_rotvec(z[:3]).as_matrix(); X=(P-z[3:6])@R_.T; return X[:,:2]/X[:,2:]*z[6]+[960,720]
best=None
C12=json.load(open('cam-c12.json'))
for f0 in (3500,4500,6000):
    for e0 in ((1.75,.12,1.15),(1.70,.20,1.10),(1.8,.05,1.12)):
        e=np.array(e0); d=np.array([1.15,-.01,.87])-e; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1.]); r/=np.linalg.norm(r); dn=np.cross(d,r); z0=np.r_[Ro.from_matrix(np.stack([r,dn,d])).as_rotvec(),e,f0]
        o=least_squares(lambda z:(pr(z)-Q).ravel(),z0,loss='soft_l1',f_scale=6,x_scale=np.r_[[.05]*3,[.05]*3,[500]],max_nfev=400)
        if best is None or o.cost<best.cost: best=o
z=best.x; print('глаз',z[3:6].round(3),'f',z[6].round(0),'мм',(z[6]/1920*36).round(1)); e=np.linalg.norm(pr(z)-Q,axis=1); print(dict(zip(N,e.round(1))))
json.dump(dict(rvec=z[:3].tolist(),eye=z[3:6].tolist(),f=float(z[6]),k1=0.,size=[1920,1440],photo=C12['photo'].replace('(12)','(13)')),open('cam-c13.json','w')); print(C12['photo'])
