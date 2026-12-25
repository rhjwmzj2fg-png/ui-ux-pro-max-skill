# пиксель вида l.sh -> точка на деталях BMW: python px.py "<детали>" "(глаз)" "(цель)" фокус w h "x,y x,y" [зеркало y0]
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L
A=sys.argv; c=car.Car(); D=c.smooth(*[int(v) for v in A[1].split(',')],k=4); sk=L.Skin(D); e,t=[np.array(eval(q),float) for q in A[2:4]]; fo=float(A[4]); w,h=int(A[5]),int(A[6]); y0=float(A[8]) if len(A)>8 else None
z=L.unit(t-e); x=L.unit(np.cross(z,[0,0,1])); y=np.cross(x,z); k=fo/36*max(w,h)
for q in A[7].split():
    a,b=map(float,q.split(',')); r=L.unit(z+x*(a-w/2)/k-y*(b-h/2)/k); p,n=sk.ray(e,r); p=None if p is None else (p if y0 is None else np.array([p[0],2*y0-p[1],p[2]])); print(q,None if p is None else '(%.4f, %.4f, %.4f)'%tuple(p),'' if p is None else n.round(2))
