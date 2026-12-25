# сечения боковины 439 (правая сторона) плоскостями x=const, упорядоченные ломаные
import sys, numpy as np; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, lib as L
c=car.Car(); D=c.raw(439); print('границы', [ (len(b[0]), np.round(b[0].mean(0),3).tolist()) for b in L.borders(D)][:6])
for x in (1.42,1.38,1.30,1.22,1.14,1.10,1.06,1.00,.96,.93,.91,.90,.895):
    s=[q for q in L.cuts(D,(x,0,0),(1,0,0)) if q[:,1].mean()>0]
    for q in s[:2]:
        q=q if q[0][2]>q[-1][2] else q[::-1]; k=np.r_[True,np.linalg.norm(np.diff(q[:,1:],axis=0),axis=1)>.0012]; q=q[k]; print('%.3f'%x,len(q),' '.join('%.1f,%.1f'%(p[1]*1e3,p[2]*1e3) for p in q))
E=c.raw(446,447); print('крышки', [ (len(b[0]), np.round(b[0].mean(0),3).tolist()) for b in L.borders(E)][:6])
for x in (1.4275,1.43,1.44,1.48,1.56,1.64,1.70,1.73,1.75):
    s=[q for q in L.cuts(E,(x,0,0),(1,0,0)) if q[:,1].mean()>0]
    for q in s[:1]:
        k=np.r_[True,np.linalg.norm(np.diff(q[:,1:],axis=0),axis=1)>.0015]; q=q[k]; print('%.4f'%x,len(q),' '.join('%.1f,%.1f'%(p[1]*1e3,p[2]*1e3) for p in q))
