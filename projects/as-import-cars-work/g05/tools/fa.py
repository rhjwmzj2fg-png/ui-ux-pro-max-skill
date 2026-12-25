import sys,time; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, lib as L, car, bench, geo
c=car.Car(); W=bench.bplan(); d=c.raw(536); t=time.time(); A=geo.tess(geo.mend(dict(d,P=W(d['P'])),soft=19.),4); print(len(A['P']),time.time()-t); t=time.time()
B=geo.fair(A,[W(bench.SIDE_O),W(bench.X_O),W(bench.SIDE_I),W(bench.X_I)],r=[.017,.012,.013,.010]); print('fair',time.time()-t, np.abs(B['P']-A['P']).max()*1e3,'мм')
s0,s1=L.Skin(A),L.Skin(B)
def x(s,y,z):
    p,n=s.ray((2.2,y,z),(1,0,0)); return np.nan if p is None else p[0]*1e3
for z in (.85,.92,1.0,1.03,1.06,1.08,1.10):
    print('z',z); ys=np.arange(.500,.616,.006); print('  y ',' '.join('%6.0f'%(y*1e3) for y in ys)); print(' до ',' '.join('%6.1f'%x(s0,y,z) for y in ys)); print(' пос',' '.join('%6.1f'%x(s1,y,z) for y in ys)); ys=np.arange(.120,.236,.006); print('  y ',' '.join('%6.0f'%(y*1e3) for y in ys)); print(' до ',' '.join('%6.1f'%x(s0,y,z) for y in ys)); print(' пос',' '.join('%6.1f'%x(s1,y,z) for y in ys))
