import numpy as np, shapely; from tri3 import cam; from scipy.optimize import least_squares; from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(precision=1,suppress=True,linewidth=200)
z=np.load('mirror2d.npz'); E,o0,U0,V0,n0=(z[k] for k in ('E','o','U','V','n'))
def res_(P,s):
    P=np.vstack([P,P[:1]]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=np.arange(0,l[-1],s); return np.c_[np.interp(q,l,P[:,0]),np.interp(q,l,P[:,1])]
D=res_(E,1.)
def pv(C,P):
    q=(np.asarray(P)-np.array(C['eye']))@Ro.from_rotvec(C['rvec']).as_matrix().T; a=q[:,:2]/q[:,2:]; r2=(a*a).sum(1); d=1+C.get('k1',0)*r2+C.get('k2',0)*r2*r2; return a*d[:,None]*C['f']+np.array(C['size'])/2+np.array(C.get('c0',[0,0]))
A=dict(c4=[(907,427),(920,422),(960,416),(1000,413.5),(1040,412),(1080,411.5),(1100,412.5),(1115,415),(1122,420),(1126,430),(1131,455),(1132,465),(1128,470),(1115,473),(1080,476),(1040,478),(1000,479.5),(960,480),(920,479),(905,476.5),(899,470),(898.5,460),(901,445),(905,432)],
 c3oh=[(930,368),(960,364),(1000,363),(1050,366),(1100,369),(1135,373),(1145,378),(1152,395),(1155,415),(1155,428),(1148,434),(1130,437),(1100,436),(1050,434),(1000,430),(950,425),(928,422),(920,415),(922,395),(925,380)],
 c5=[(657,258),(680,243),(700,236.5),(720,229),(740,222),(760,217),(780,213),(800,210.5),(815,209.5),(826,211),(833,220),(840,240),(845,265),(847.5,285),(845,295),(838,300),(820,305),(800,309.5),(780,314),(740,322),(700,329),(680,332),(665,332.5),(656,327),(652.5,315),(653,290),(655,268)])
A['c8']=[(952,100.5),(944,109.5),(938,120.5),(932.8,133),(928.6,148),(926.2,158),(926.1,168),(926.5,185),(927.2,200),(928.4,212),(930,214.5),(955,102),(957,120),(958.5,135),(960,150),(960.2,160),(959.5,165),(953.5,179),(946.5,193),(939,205),(934,210.5)]
A={k:np.array(v,float) for k,v in A.items()}; K=list(A)
def pose(p,Q): return p[:3]*1e-3+((Q[:,:1]*U1+Q[:,1:]*V1)*1e-3)@Ro.from_rotvec(p[3:6]).as_matrix().T
def res(p,w=False):
    out=[]; Q=D*p[6]; X=pose(p,Q)
    for i,k in enumerate(K):
        q=pv(cam(k),X)+p[7+2*i:9+2*i]; d,j=cKDTree(q).query(A[k]); t=np.roll(q,-1,0)-np.roll(q,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; e=A[k]-q[j]; out.append(e[:,0]*t[j][:,1]-e[:,1]*t[j][:,0])
    r=np.concatenate(out); return out if w else np.r_[r,p[7:]/4,(p[6]-1)*50]

B0=np.array([1.003,0,1.477]); a0=np.array([(o0-B0)@U0,(o0-B0)@V0,(o0-B0)@n0])*1e3; print('рычаг в осях зеркала',a0)
U1,V1,N1=U0,V0,n0
def pose(p,Q):
    R=Ro.from_rotvec(p[3:6]).as_matrix(); b=B0+p[:3]*1e-3; return b+(np.array([a0[0],a0[1],a0[2]+p[-1]])*1e-3@np.array([U1,V1,N1])+(Q[:,:1]*U1+Q[:,1:]*V1)*1e-3)@R.T
def res(p,w=False):
    out=[]; Q=D*p[6]; X=pose(p,Q)
    for i,k in enumerate(K):
        q=pv(cam(k),X)+p[7+2*i:9+2*i]; d,j=cKDTree(q).query(A[k]); t=np.roll(q,-1,0)-np.roll(q,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; e=A[k]-q[j]; out.append(e[:,0]*t[j][:,1]-e[:,1]*t[j][:,0])
    r=np.concatenate(out); return out if w else np.r_[r,p[7:7+2*len(K)]/2.5*2,p[:3]/3*2,p[-1]/8*2,(p[6]-1)*20]
best=None
for ry in (-.6,-.3,0,.3):
    for rz in (-.3,.3):
        q=least_squares(res,np.r_[0,0,0,0,ry,rz,1,np.zeros(2*len(K)),0],loss='soft_l1',x_scale=np.r_[3,3,3,.1,.1,.1,.05,np.full(2*len(K),3),5],max_nfev=40)
        if best is None or q.cost<best.cost: best=q
p=best.x; r=res(p,True); R=Ro.from_rotvec(p[3:6]).as_matrix(); U,V=R@U1,R@V1; N=np.cross(U,V); N=N*np.sign(N[0]); c=pose(p,np.zeros((1,2)))[0]
np.set_printoptions(precision=2,suppress=True,linewidth=200); print('цена',best.cost,'шар',p[:3],'рычаг+',p[-1],'масштаб %.3f'%p[6]); print('центр мм',c*1e3,'U',U.round(4),'V',V.round(4),'N',N.round(4)); [print(k,'сдвиг',p[7+2*i:9+2*i],'остаток',r[i].round(1)) for i,k in enumerate(K)]; np.savez('mirrorpose.npz',c=c,U=U,V=V,N=N,s=p[6],B=B0+p[:3]*1e-3)
