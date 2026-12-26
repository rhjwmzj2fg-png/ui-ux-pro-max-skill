import os,sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import numpy as np, json, ohc; from tri3 import cam, ray, proj, tri
# смещение камер у консоли: где по модели должны быть точки рамки консоли
W=lambda q: np.array(q)*1e-3@ohc.OC[1]+ohc.OC[0]
E=ohc.arc(ohc.OUT,200)
for c in ('c4','c8','c5','c3oh','c9'):
    C=cam(c); r=[]
    for v in (112,60,0,-60,-96,-125):
        i=np.argmin(abs(E[:,1]-v)); 
        for g in (1,-1): q=proj(C,W([E[i,0]*g,E[i,1],-3])); r.append('%s%d:(%.0f,%.0f)'%('Л' if g>0 else 'П',v,*q))
    print(c,' '.join(r))
for n,a,b in (('вырез внутр',(1270,297),(711,109.5)),('вырез наруж',(1336,300),(705.5,122)),('угол внутр',(1196,292),(735,94)),('перед далеко',(1400,303),(690,143)),('перед дальше',(1500,302),(655,172))):
    for d4 in ((0,0),(4,7)):
        X,_,r=tri([('c4',np.array(a)+d4),('c8',b)]); print(n,d4,'x %.4f y %.4f z %.4f'%tuple(X),'невязка',np.round(r,1))
