# куда в фото попадает точка модели: python pj.py "x,y,z" [...]
import sys, numpy as np
from tri3 import cam, proj
for a in sys.argv[1:]:
    p=np.array([float(t) for t in a.split(',')])
    for c in ('c1','c3','c4','c5','c8','c9','c11'):
        for s in (1,-1):
            q=p*[1,s,1]
            try: r=np.array(proj(cam(c),q)); 
            except Exception as e: continue
            if 0<r[0]<1920 and 0<r[1]<1440: print(a,'своя' if s==1 else 'другая',c,np.round(r,1))
