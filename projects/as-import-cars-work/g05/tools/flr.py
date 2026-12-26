import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, car, pillar, lib as L
from scipy.spatial import ConvexHull
c=car.Car(); R={}
for i,y0,f in ((839,-.6524,pillar.FC),(843,-.6802,pillar.FB)):
    P=c.raw(i)['P']; k=(np.abs(P[...,1]-y0)<3e-4).all(1); Q=P[k]; Q=Q[np.abs(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]))[:,1]>1e-9]; X=Q[...,[0,2]]*1e3; A=np.abs((X[:,1,0]-X[:,0,0])*(X[:,2,1]-X[:,0,1])-(X[:,1,1]-X[:,0,1])*(X[:,2,0]-X[:,0,0]))/2; m=X.mean(1); g=(m*A[:,None]).sum(0)/A.sum(); d=X.reshape(-1,2)-g; C=np.zeros((2,2))
    for t,a in zip(X,A): e=t-g; s=e.sum(0); C+=a/12*(e.T@e+np.outer(s,s))
    w,v=np.linalg.eigh(C); ax=v[:,1]; ax=ax*(-np.sign(ax[0])); an=np.degrees(np.arctan2(ax[1],-ax[0])); print(i,'центр x,z',g.round(1),'площадь',A.sum().round(0),'полуоси',(2*np.sqrt(w/A.sum())).round(1),'наклон длинной оси (вперёд-вверх +)',an.round(1)); H=X.reshape(-1,2); print('  x',H[:,0].min().round(1),H[:,0].max().round(1),'z',H[:,1].min().round(1),H[:,1].max().round(1))
