# стрелка прогиба рёбер по двум независимым нормалям: где они согласны, видна точность триангуляции BMW
import numpy as np, car, geo, lib as L, sys
c=car.Car(); A=[]
for n in sorted(c.I):
    try: D=c.raw(n)
    except Exception: continue
    P,N=D['P'],L.unit(D['N']); w,W=geo.weld(P,2e-5)
    for k in range(3):
        a,b=P[:,k],P[:,(k+1)%3]; na,nb=N[:,k],N[:,(k+1)%3]; e=b-a; l=np.linalg.norm(e,axis=1); ok=l>4e-3; u=e[ok]/l[ok][:,None]
        s1=-(na[ok]*u).sum(1)*l[ok]/4; s2=(nb[ok]*u).sum(1)*l[ok]/4; A.append(np.c_[np.full(ok.sum(),n),l[ok]*1e3,s1*1e3,s2*1e3])
A=np.concatenate(A); np.save('sag.npy',A)
n,l,s1,s2=A.T; m=np.maximum(abs(s1),abs(s2)); good=(s1*s2>0)&(np.minimum(abs(s1),abs(s2))>.6*m); 
for lo,hi in ((4,8),(8,15),(15,30),(30,50),(50,80),(80,120),(120,200),(200,350),(350,3000)):
    q=(l>=lo)&(l<hi); g=q&good; x=m[g]; y=m[q&~good]
    print(f'{lo}-{hi} мм: согласных {g.sum()} из {q.sum()}; стрелка 50/90/99/99.9/макс', np.percentile(x,[50,90,99,99.9,100]).round(2),' несогласных 50/90/99', np.percentile(y,[50,90,99]).round(2))
