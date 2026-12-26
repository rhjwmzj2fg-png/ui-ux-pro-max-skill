import os,sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,'.')
import numpy as np, car, lib as L; from oh import loc, wor, F
c=car.Car(); sk=L.Skin(c.raw(433)); 
def h(u,v,w0=60):
    o=wor((u,v,w0)); p,n=sk.ray(o,-F[2]); return np.nan if p is None else loc(p)[2]
if __name__=='__main__':
    us=list(range(0,100,20))+list(range(96,150,4))+[160,180]
    print('   v\\u '+' '.join('%6d'%u for u in us))
    for v in list(range(-170,160,15)): print('%6d '%v+' '.join('%6.1f'%h(u,v) for u in us))
