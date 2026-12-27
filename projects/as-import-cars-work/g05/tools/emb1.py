import numpy as np, tri3, lib as L, car
from scipy.optimize import least_squares
px={'w12k':(428.7,991.5),'c06k':(1210.8,534.9),'x27s':(225.3,542.6),'x31s':(142.1,398.8),'mw3k':(1005.2,778.6),'p44k':(258.0,523.9)}
C={k:tri3.cam(k) for k in px}
def pr(k,P): return np.asarray(tri3.proj(C[k],np.asarray(P,float))).ravel()[:2]
c=car.Car(); D=c.smooth(431,432,k=4); sk=L.Skin(dict(P=D['P'],N=D['N']))
def H(x):
    r=sk.ray((x,0.,2.),(0,0,-1.)); return None if r[0] is None else np.array(r[0],float)
print('капот по оси: ',[(x,None if H(x) is None else round(float(H(x)[2])*1e3,1)) for x in np.round(np.arange(-.90,-.70,.01),3)])
for use in (['w12k','c06k','x27s','x31s','mw3k'],['w12k','c06k'],['w12k','x27s'],['x27s','mw3k'],['x27s','x31s'],['c06k','x27s'],['w12k','mw3k']):
    r=least_squares(lambda P: np.concatenate([pr(k,P)-px[k] for k in use]),(-.83,0,.95)); print(use,(r.x*1e3).round(1),'невязки',{k:(pr(k,r.x)-px[k]).round(1).tolist() for k in px})
xs=np.arange(-.90,-.79,.001); 
for k in px:
    b=[(np.linalg.norm(pr(k,H(x))-px[k]),x) for x in xs if H(x) is not None]; m=min(b); print(k,'ближайшее место на капоте по оси x=%.1f z=%.1f, промах %.1f px'%(m[1]*1e3,H(m[1])[2]*1e3,m[0]))
