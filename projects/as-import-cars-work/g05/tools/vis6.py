import os,sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import numpy as np, car, roof; from tri3 import cam, ray, proj, tri
G=roof.surface(car.Car())
P=[('вырез внутр',(781,317),(711,109.5)),('вырез наруж',(728,319),(705.5,122)),('угол внутр',(848,303),(735.5,95)),('кольцо низ',(753,319.5),(704,118))]
for n,a,b in P:
    for d4 in ((0,0),(4,7),(-4,-7)):
        X_,_,r=tri([('c4',np.array(a)+d4),('c8',b)]); print(n,d4,'x %.4f y %.4f z %.4f'%tuple(X_),'невязка',np.round(r,1),'обшивка z %.4f'%(-G(-X_[1]*1e3,-X_[0]*1e3)/1e3))
# линия переднего края: из c8 точки, плоскость луча c4 -> высота
import json
def line(c1,a,b,c2,p):
    e,d1=ray(cam(c1),*a); _,d2=ray(cam(c1),*b); n=np.cross(d1,d2); e2,d=ray(cam(c2),*p); t=((e-e2)@n)/(d@n); return e2+d*t
for p in ((698,136),(680,152),(660,170),(645,184)): X_=line('c4',(720,326),(600,337),'c8',p); print('передний край',p,X_.round(4),'обшивка',round(-G(-X_[1]*1e3,-X_[0]*1e3)/1e3,4))
