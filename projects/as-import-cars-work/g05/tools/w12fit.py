import json, numpy as np, car
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
c=car.Car()
def tip(n,x0,x1):
    P=np.asarray(c.raw(n)['P'],float).reshape(-1,3); q=P[(P[:,0]>x0)&(P[:,0]<x1)]; return q[:,0].mean(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()
for n in (373,391): print(n,'перед',np.round(tip(n,1.21,1.224),4),'зад',np.round(tip(n,3.225,3.24),4))
P=np.asarray(c.raw(409)['P'],float).reshape(-1,3); 
f=P[(P[:,0]<1.25)]; print('409 перед: крайние по y',f[f[:,1].argmin()].round(4),f[f[:,1].argmax()].round(4),'мин x',f[f[:,0].argmin()].round(4))
W,H=1920,1536
A=[('люкПП',787.3,353.7,1.393,.4485,1.651,1),('люкПЛ',1141.1,393.7,1.393,-.4485,1.651,1),('стыкП',893.4,282.4,1.86,.4447,1.6926,1),('стыкЛ',1245.8,322.8,1.86,-.4447,1.6926,1),
('люкЗП',1059,197.1,2.647,.449,1.690,1),('люкЗЛ',1413,233,2.647,-.449,1.690,1),('рейлЗП',1148.5,154,3.2373,.5592,1.6383,1),('рейлЗЛ',1572,199,3.2373,-.5592,1.6383,1),
('лобП',674.5,400,1.2127,.6254,1.5723,1),('лобЛ',1175.5,459,1.2127,-.6254,1.5723,1),('плавник',1335.5,147.3,3.088,0,1.7382,1),
('лампаЗ',958.3,1004.1,-.3412,-.9288,.8929,1),('капот',824.7,1017.4,-.6182,-.779,.9313,.6),('знак',430.6,993.2,-.8205,0,.968,.01),('рейлПП',669.5,392,1.2197,.6334,1.5955,1),('рейлПЛ',1185.5,450,1.2197,-.6334,1.5955,1),('ноздряЛ',617.3,1069.5,-.7923,-.4493,.8224,.6),('ноздряП',240.2,1010.3,-.7923,.4493,.8224,.6)]
X=np.array([a[3:6] for a in A],float); U=np.array([a[1:3] for a in A],float); w=np.array([a[6] for a in A])
def proj(q,B): R=Ro.from_rotvec(q[:3]).as_matrix(); C=(B-q[3:6])@R.T; return np.c_[W/2+q[6]*C[:,0]/C[:,2],H/2+q[6]*C[:,1]/C[:,2]],C[:,2]
best=[]
for D in (15,22,30,45):
    for el in (20,30,40):
        for az in (35,45):
            e=np.radians(el); a=np.radians(az); t=np.array([1.2,0,.8]); eye=t+D*np.array([-np.cos(e)*np.cos(a),-np.cos(e)*np.sin(a),np.sin(e)]); z=(t-eye)/np.linalg.norm(t-eye); x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(z,x)
            q0=np.r_[Ro.from_matrix(np.c_[x,y,z].T).as_rotvec(),eye,1400*D/4.9]
            f=lambda q:(lambda p,zz:np.where(np.repeat(zz,2)<.1,1e3,((p-U)*w[:,None]).ravel()))(*proj(q,X))
            s=least_squares(f,q0,loss='soft_l1',f_scale=2.,x_scale=[.1,.1,.1,3,3,3,1500],max_nfev=500); best.append((s.cost,s.x))
best.sort(key=lambda b:b[0]); 
for k in (0,1,5,12): print(round(best[k][0],2),'глаз',best[k][1][3:6].round(3),'f36',round(best[k][1][6]/W*36,1))
q=best[0][1]; p,_=proj(q,X)
for a,d in zip(A,p-U): print('  ',a[0],d.round(1))
M=np.eye(4); M[:3,:3]=Ro.from_rotvec(q[:3]).as_matrix().T@np.diag([1,-1,-1]); M[:3,3]=q[3:6]
json.dump(dict(name='w12',photo='/tmp/claude-0/s/616312895387/scratchpad/ref/big/BMW X5 (G05) Washington DC Metro Area, USA (12).jpg',size=[W,H],matrix=M.tolist(),lens=q[6]/W*36,k1=0,k2=0,c0=[0,0],rvec=q[:3].tolist(),eye=q[3:6].tolist(),f=q[6]),open('cam-w12.json','w'))
json.dump([[a[1],a[2],a[3],a[4],a[5],a[6],a[0]] for a in A],open('anch-w12.json','w'))
