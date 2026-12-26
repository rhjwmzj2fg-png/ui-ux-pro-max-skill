# точка на снимке спереди (на плоскости x=x0) при разной глубине -> где она на парижском снимке (координаты вырезок a1, a2)
import numpy as np; from tri3 import cam, proj
A,R,B=cam('mw4L'),cam('mw4R'),cam('p44B')
def go(n,a,z,x0=-675,view='mw4L',X=range(-800,-560,20)):
    e=np.array(cam(view)['eye'],float); m=np.array([1,-1,1]) if view=='mw4R' else 1; e=e*m; q=np.array([x0,-a,z])*1e-3; d=q-e; out=[]
    for x in X:
        P=e+d*((x*1e-3-e[0])/d[0]); r=proj(B,P); u=np.array(r[0] if isinstance(r,tuple) else r).ravel()[:2]; out.append('%d:(%d,%d|%d,%d)'%(x,(u[0]-430)/.12105,(u[1]-600)/.12105,(u[0]-620)/.14737,(u[1]-570)/.14745))
    print(n,view,(a,z)); print('   ',' '.join(out))
go('граница левого отсека верх',567,842); go('граница середина',566,825); go('граница низ',569,812); go('граница верх R',573,848,view='mw4R'); go('граница середина R',571,825,view='mw4R')
go('маркер',593,818); go('плоский щиток под отсеком, лев. верх',561,809); go('его прав. верх',575,809)
