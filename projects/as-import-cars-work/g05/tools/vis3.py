import os,sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import numpy as np, car, roof, ohc
G=roof.surface(car.Car()); E=ohc.sym(ohc.OUT); 
for d in (3,10,18,30):
    o=[]
    for p in ohc.OUT[::2]:
        q=p*1.0; c=np.array([0,-10.]); n=(q-c)/np.linalg.norm(q-c); a=q+n*d
        # точка рамки консоли на уровне w -> мир
        w=np.linspace(-60,20,400); P=np.c_[np.full(400,a[0]),np.full(400,a[1]),w]*1e-3@ohc.OC[1]+ohc.OC[0]; h=-P[:,2]*1e3-G(-P[:,1]*1e3,-P[:,0]*1e3); i=np.argmin(abs(h)); o.append('%d/%d:%.0f'%(a[0],a[1],w[i]))
    print(d,' '.join(o))
