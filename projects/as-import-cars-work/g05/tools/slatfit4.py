import numpy as np, car, front
c=car.Car()
for n in (379,377,374):
    P=np.array(front.SLAT[n]); z=np.arange(P[:,1].min()+3,P[:,1].max()+3,4.); lo=P[0,0]+(P[-1,0]-P[0,0])*(z-P[0,1])/(P[-1,1]-P[0,1])
    for k in (5.,8.,12.):
        g=front.along(c,n,P,k); h=g(lo+2.5,z); V=front.loc(c.raw(n)['P']).reshape(-1,3); print(n,k,'СКО',np.sqrt(((g(V[:,0],V[:,1])-V[:,2])**2).mean()).round(3),'d2',(np.diff(h,2)/16*1e3).round(1).tolist())
