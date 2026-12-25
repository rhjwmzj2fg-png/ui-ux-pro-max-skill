import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,'.')
import car, numpy as np, lib as L
from tri3 import cam
C=cam('c10'); eye=np.array(C['eye']); c=car.Car(); D=c.smooth(536,k=4); sk=L.Skin(D)
O=np.array([2.5817,.3784,.7828]); U=np.array([0,-1,0]); V=L.unit(np.array([.369,0,.929]))
rows=[(522.5,(-95,-56,-18,16,58,101,148,193)),(483,(-105,-73,-42,-9,32,72,117,169,221)),(443,(-119,-91,122,183,245)),(403,(-126,203,263)),(360.5,(230,))]
for v,us in rows:
    r=[]
    for u in us:
        p=O+(u*U+v*V)*1e-3; h,n=sk.ray(eye,L.unit(p-eye)); r.append(None if h is None else h)
    print('v %.1f'%v); print('   y  ',' '.join('%.4f'%h[1] if h is not None else '-' for h in r)); print('   x  ',' '.join('%.4f'%h[0] if h is not None else '-' for h in r)); print('   z  ',' '.join('%.4f'%h[2] if h is not None else '-' for h in r)); y=np.array([h[1] for h in r if h is not None]); print('   шаг',np.round(-np.diff(y)*1e3,1),'фаза к .379/39:',np.round((y-.379)/.039,2))
