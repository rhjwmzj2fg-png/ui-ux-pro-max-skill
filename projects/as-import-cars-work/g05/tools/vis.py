# пиксели фото -> точки на гладкой поверхности потолка: vis.py  (функция S(cam, px, dh, d) -> (u,v,h) мм)
import os,sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,'/tmp/claude-0/s/616312895387/scratchpad/x5'); import numpy as np, car, roof; from tri3 import cam, ray
G=roof.surface(car.Car())
def S(c, px, dh=0., d=(0,0)):
    C=cam(c); o=[]
    for p in np.atleast_2d(np.array(px,float)):
        e,r=ray(C,*(p+d)); e=np.array([-e[1],-e[0],-e[2]])*1e3; r=np.array([-r[1],-r[0],-r[2]]); t=np.linspace(150,2600,2000); Q=e+r*t[:,None]; f=Q[:,2]-(G(Q[:,0],Q[:,1])+dh); k=np.where((f[:-1]>0)&(f[1:]<=0))[0]
        if not len(k): o.append([np.nan]*3); continue
        k=k[0]; a=f[k]/(f[k]-f[k+1]); o.append(Q[k]*(1-a)+Q[k+1]*a)
    return np.array(o)
