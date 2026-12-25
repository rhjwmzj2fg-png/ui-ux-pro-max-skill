# вырожденные треугольники по деталям: python sl.py [от] [до]
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, geo, numpy as np, time
c=car.Car(); a,b=int(sys.argv[1]),int(sys.argv[2]); t=time.time(); r=[]
for n in range(a,b):
    try: D=c.raw(n,mend=False)
    except KeyError: continue
    q=[]; E=geo.slim(D,info=q); s=lambda d: np.linalg.norm(np.cross(d['P'][:,1]-d['P'][:,0],d['P'][:,2]-d['P'][:,0]),axis=1).sum()/2e-4
    if q[0] if q else 0: r.append((q[0],n,len(D['P']),len(E['P']),round(s(D),1),round(s(E),1)))
r.sort(reverse=True); print('деталей',len(r),'убрано',sum(x[0] for x in r),'время',round(time.time()-t)); print(r[:9])
