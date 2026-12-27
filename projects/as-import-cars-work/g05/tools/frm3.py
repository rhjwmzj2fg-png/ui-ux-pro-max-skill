import numpy as np, car
from scipy.interpolate import UnivariateSpline as US, LSQUnivariateSpline as LS
c=car.Car(); np.set_printoptions(suppress=True,linewidth=220)
for n in (920,1067):
    D=c.raw(n); P=np.asarray(D['P'],float)*1e3; N=np.asarray(D['N'],float); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(g,axis=1)/2; g/=np.maximum(2*A,1e-9)[:,None]
    f=(np.abs(g[:,1])>.72)&(A>4)&(P[...,1].max(1)<0); W=P[f].reshape(-1,3); M=N[f].reshape(-1,3); M*=np.where(M[:,1:2]>0,-1,1); q,i=np.unique(np.round(W,1),axis=0,return_index=True); M=M[i]
    # верх/низ лица: сортировка по отклонению от средней линии
    x=q[:,0]; mz=US(np.sort(x)+np.arange(len(x))*1e-6,q[np.argsort(x),2],s=len(x)*30,k=4); r=q[:,2]-mz(x)
    print(n,'вершин лица',len(q)); 
    for nm,k in (('верх',r>0),('низ',r<=0)):
        o=np.argsort(x[k]); Q=q[k][o]; m=M[k][o]; print(nm,'x:h:z:наклон нормали вверх, град'); print('  '+' '.join(f'{a[0]:.0f}:{-a[1]:.1f}:{a[2]:.1f}:{np.degrees(np.arctan2(v[2],-v[1])):.0f}' for a,v in zip(Q,m)))
