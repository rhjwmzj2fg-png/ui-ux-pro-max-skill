import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import alloy, numpy as np; from scipy.interpolate import CubicSpline
p=np.array(alloy.DF); D=CubicSpline(p[:,0],p[:,1]); print('перёд', [(r,round(float(D(r)),1)) for r in (24,28,30,40,50,58.5,70,80,90,100,110,125,150,180,220)])
from whs import *; w=Wh('x32k','r'); q=lambda k,X_,Y_:(k,(X_-825)/5.5,(825-Y_)/5.5)
# сектора: A 0, B 1 (по часовой: угол уменьшается на 72)
F=dict(hole=[q(0,600,755),q(1,868,487),q(2,1207,655),q(3,1152,1028),q(4,775,1093)], noseL=[q(0,210,800),q(1,665,237),q(2,1325,497),q(3,1285,1205),q(4,600,1385)], noseR=[q(0,231,690),q(1,765,228),q(2,1385,597),q(3,1215,1288),q(4,490,1335)])
# точки сняты в плоскости d=-10: переводим в d=0 через пиксель
G={}
for n,l in F.items():
    G[n]=[]
    for k,u,v in l:
        P=w.W(u,v,-10.); px=w.px(P); 
        from scipy.optimize import least_squares as LS
        z=LS(lambda z: w.px(w.W(z[0],z[1],0.))-px,[u,v]).x; G[n].append((k,z[0],z[1]))
z=solve5(w,165.,G,sym=[('noseL','noseR')]); 
