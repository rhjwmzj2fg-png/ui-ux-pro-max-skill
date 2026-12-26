import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR',os.getcwd())
import bpy, numpy as np, car, lib as L, json
from tri3 import cam, ray, proj
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
c=car.Car(); np.set_printoptions(precision=1,suppress=True,linewidth=200)
P=c.raw(869)['P'].reshape(-1,3); o=P.mean(0); u,s,vt=np.linalg.svd(P-o,full_matrices=False); n=vt[2]; n=n*np.sign(n[0]); print('центр стекла',(o*1e3),'нормаль',n.round(3),'толщина',(P-o)@n.min(0)*1e3 if 0 else np.ptp((P-o)@n)*1e3)
U=np.array([0,-1.,0]); V=np.cross(n,U); V=V/np.linalg.norm(V); V=V*np.sign(V[2]); Q=np.c_[(P-o)@U,(P-o)@V]*1e3
import shapely
T=Q.reshape(-1,3,2); G=shapely.unary_union([shapely.Polygon(t).buffer(.02) for t in T]); E=np.array(G.exterior.coords); E=E[np.abs(np.diff(E,axis=0,prepend=E[-2:-1])).sum(1)>.5]; print('контур стекла мм (u к водителю, v вверх)\n',' '.join('(%.1f,%.1f)'%tuple(q) for q in E))
B=c.raw(847)['P'].reshape(-1,3); b=np.c_[(B-o)@U,(B-o)@V,(B-o)@n]*1e3; print('корпус',b.min(0),b.max(0))
A3=np.array([(930,368),(960,364),(1000,363),(1050,366),(1100,369),(1135,373),(1145,378),(1152,395),(1155,415),(1155,428),(1148,434),(1130,437),(1100,436),(1050,434),(1000,430),(950,425),(928,422),(920,415),(922,395),(925,380)],float)
A5=np.array([(656,262),(700,240),(760,219),(820,211),(833,214),(840,230),(852,280),(845,293),(800,305),(700,325),(660,330),(650,315),(651,290)],float)
np.savez('mirror2d.npz',E=E,o=o,U=U,V=V,n=n)
from scipy.spatial.transform import Rotation as R
D=L.resample(np.vstack([E,E[:1]]),1.5)[:-1]
from scipy.spatial.transform import Rotation as Ro
def pv(C,P):
    q=(np.asarray(P)-np.array(C['eye']))@Ro.from_rotvec(C['rvec']).as_matrix().T; a=q[:,:2]/q[:,2:]; r2=(a*a).sum(1); d=1+C.get('k1',0)*r2+C.get('k2',0)*r2*r2; return a*d[:,None]*C['f']+np.array(C['size'])/2+np.array(C.get('c0',[0,0]))
def pose(p):
    r=R.from_euler('zyx',p[3:6]).as_matrix(); X=o+p[:3]*1e-3+((D[:,:1]*p[6]*U+D[:,1:]*p[7]*V)*1e-3)@r.T; return X
def res(p,w=False):
    X=pose(p); out=[]
    for cn,A in (('c3',A3),('c5',A5)):
        q=pv(cam(cn),X); d,i=cKDTree(q).query(A); t=np.roll(q,-1,0)-np.roll(q,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; e=A-q[i]; out.append(e[:,0]*t[i][:,1]-e[:,1]*t[i][:,0])
    r=np.concatenate(out); return r if w else np.r_[r,(p[6]-1)*60,(p[7]-1)*30]
best=None
for dz in (0,15,30):
    for ry in (0,-.15,.15,.3):
        q=least_squares(res,[0,0,dz,0,ry,0,1,1],loss='soft_l1',max_nfev=60)
        if best is None or q.cost<best.cost: best=q
print('сдвиг мм',best.x[:3],'углы',np.degrees(best.x[3:6]),'масштаб',best.x[6:].round(3)); r=res(best.x,True); print('остатки px c3',r[:len(A3)],'\nc5',r[len(A3):]); np.savez('mirrorpose.npz',x=best.x)
