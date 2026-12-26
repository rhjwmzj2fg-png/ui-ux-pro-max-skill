# складка и внутренний край полосы: одна кривая в трёх фото
import sys, numpy as np
sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import arm
from tri3 import cam, ray, proj
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
T=np.array(arm.TOP); k=T[np.abs(T[:,1]+.741)<.006]; k=k[np.argsort(k[:,0])]; zc=lambda x: np.interp(x,k[:,0],k[:,2])
C={c:cam(c) for c in ('c1','c3','c4')}
def fit(E,xn,y0,dz,sz=.004):
    xn=np.array(xn); n=len(xn); xs=np.linspace(xn[0],xn[-1],90); z0=zc(xn)+dz
    R=[(c,np.array([ray(C[c],*p)[1] for p in P],float),np.array(ray(C[c],*P[0])[0],float)) for c,P in E.items()]
    def cur(v): return np.c_[xs,CubicSpline(xn,v[:n])(xs),CubicSpline(xn,v[n:2*n])(xs)]
    def res(v):
        q=cur(v); r=[]
        for c,D,e in R:
            D=D/np.linalg.norm(D,axis=1)[:,None]; w=q[None]-e; d=np.linalg.norm(np.cross(D[:,None],w),axis=2); r.append(d.min(1)/.0012)     # ~1 px
        return np.r_[np.concatenate(r),(v[n:2*n]-z0)/sz,np.diff(v[:n],3)/.004,np.diff(v[n:2*n]-z0,2)/.002]
    v=np.r_[np.full(n,y0),z0]; s=least_squares(res,v,loss='soft_l1',max_nfev=60); q=cur(s.x)
    print(np.round(np.c_[xn,s.x[:n],s.x[n:2*n],zc(xn)]*1e3,1).tolist())
    for c,D,e in R:
        D=D/np.linalg.norm(D,axis=1)[:,None]; w=q[None]-e; d=np.linalg.norm(np.cross(D[:,None],w),axis=2).min(1); print(c,np.round(d*1e3,1))
    return s.x
cr={'c1':[(51,1020),(66,992),(80,966),(90,950),(100,934),(110,918),(120,902),(128,890),(136,880),(146,870),(154,864)],
 'c4':[(180,1067),(200,1056),(220,1044),(240,1031),(260,1017),(280,1000),(290,987),(304.6,972.5),(319.2,956.5),(331,941.8),(339.7,930.2),(350,917),(360,906.8),(369,895),(376.2,886.3),(383.5,880.5)],
 'c3':[(320,946.5),(330,938.5),(340,930),(350,921.5),(360,912.5),(370,902),(374.5,896.5),(389,882),(401,868),(415,845),(433,816),(444,798),(456,778.5)]}
print('складка'); fit(cr,[1.01,1.035,1.06,1.10,1.14,1.18,1.21,1.24,1.27,1.31],-.73,0.)
ed={'c4':[(255,1010),(248,1015),(230,1026),(210,1039),(190,1051),(170,1064),(150,1073)],'c3':[(354,904),(350,909),(340,918.5),(330,927),(320,935),(310,943),(300,950)]}
print('край полосы'); fit(ed,[1.205,1.23,1.26,1.29,1.32],-.75,-.005,.003)
