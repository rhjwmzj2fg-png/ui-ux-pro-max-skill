# подгонка положения и размера задних подголовников по рамкам на снимке второго ряда
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L, tri3
from scipy.optimize import least_squares
C=tri3.cam('c10'); c=car.Car(); A=c.smooth(538,k=3)['P'].reshape(-1,3)[::5]; M=c.smooth(539,k=3)['P'].reshape(-1,3)[::5]; M=np.concatenate([M,M*[1,-1,1]]); B=A*[1,-1,1]
def box(P): q=np.array([tri3.proj(C,p) for p in P]); return np.array([q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()])
def mv(P,s,sy,dx,dz): o=np.array([(P[:,0].min()+P[:,0].max())/2,(P[:,1].min()+P[:,1].max())/2,P[:,2].min()]); return (P-o)*[s,sy,s]+o+[dx,0,dz]
R=np.array([57,377,101,385]); Lf=np.array([541,659,255,393]); Md=np.array([327,563,319,430])
f=lambda p: np.r_[box(mv(A,*p))-R, box(mv(B,*p))-Lf]
for free in ('все','без dx'):
    g=(lambda p: f(p)) if free=='все' else (lambda p: f([p[0],p[1],0,p[2]])); x0=[1.05,1.05,0,.02] if free=='все' else [1.05,1.05,.02]
    r=least_squares(g,x0,diff_step=1e-3); print('внешние',free,r.x.round(4),'остаток px',r.fun.round(1))
g=lambda p: box(mv(M,*p))-Md; r=least_squares(g,[1.0,1.0,0,-.04],diff_step=1e-3); print('средний',r.x.round(4),'остаток px',r.fun.round(1)); r=least_squares(lambda p: g([p[0],p[1],0,p[2]]),[1.,1.,-.04],diff_step=1e-3); print('средний без dx',r.x.round(4),'остаток px',r.fun.round(1))
