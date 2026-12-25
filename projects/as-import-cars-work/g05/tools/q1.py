import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,'.')
import car, numpy as np, lib as L
from tri3 import cam
C=cam('c10'); eye=np.array(C['eye']); c=car.Car(); D=c.smooth(536,k=4); sk=L.Skin(D)
O=np.array([2.5817,.3784,.7828]); U=np.array([0,-1,0]); V=L.unit(np.array([.369,0,.929]))
rows=[(406,(-34,11)),(367,(-17,20)),(329,(-45,-3)),(290.5,(-28,9)),(254.5,(-55,-10)),(216,(-33,7)),(179.5,(-53,-9)),(142,(-26,14)),(102.5,(-38,6)),(62,(-13,30)),(22,(-30,16))]
prev=None
for v,us in rows:
    r=[]
    for u in us:
        p=O+(u*U+v*V)*1e-3; h,n=sk.ray(eye,L.unit(p-eye)); r.append(h)
    s=' '.join('(%.4f %.4f %.4f)'%tuple(h) if h is not None else '-' for h in r); m=np.mean([h for h in r if h is not None],0)
    print('v %.1f'%v,s,'между метками по y %.1f мм'%((r[0]-r[1])[1]*1e3 if r[0] is not None and r[1] is not None else 0),'шаг от прошлой %.1f'%(np.linalg.norm((m-prev)[[0,2]])*1e3 if prev is not None else 0)); prev=m
