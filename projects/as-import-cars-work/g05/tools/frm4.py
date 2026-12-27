import numpy as np, car
from scipy.interpolate import UnivariateSpline as US
c=car.Car()
for n in (1067,1068):
    D=c.raw(n); P=np.asarray(D['P'],float).reshape(-1,3)*1e3; N=np.asarray(D['N'],float).reshape(-1,3); s=P[:,1]<0; P,N=P[s],N[s]; q,i=np.unique(np.round(np.c_[P,N],2),axis=0,return_index=True); P,N=P[i],N[i]
    o=np.argsort(P[:,0]); P,N=P[o],N[o]; mz=US(P[:,0]+np.arange(len(P))*1e-6,P[:,2],s=len(P)*60,k=4); my=US(P[:,0]+np.arange(len(P))*1e-6,-P[:,1],s=len(P)*60,k=4); dz=mz.derivative()(P[:,0]); t=np.stack([np.ones(len(P)),0*dz,dz],1); t/=np.linalg.norm(t,axis=1)[:,None]; up=np.stack([-t[:,2],0*dz,t[:,0]],1)
    b=((P-np.stack([P[:,0],-my(P[:,0]),mz(P[:,0])],1))*up).sum(1); a=-P[:,1]-my(P[:,0]); an=np.degrees(np.arctan2((N*up).sum(1),-N[:,1])); tn=np.degrees(np.arcsin(np.clip((N*t).sum(1),-1,1)))
    k=(np.abs(tn)<12)&(an>-20)&(an<85)&(N[:,1]<0); print(n,'x:h:z|угол|b')
    for x in np.nonzero(k)[0]: print(f'{P[x,0]:.0f}:{-P[x,1]:.1f}:{P[x,2]:.1f}|{an[x]:.0f}|{b[x]:.0f}',end='  ')
    print()
