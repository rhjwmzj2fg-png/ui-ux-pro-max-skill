# щели в исходной сетке по деталям: python hl.py [от] [до]
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, geo, numpy as np, time
c=car.Car(); a,b=int(sys.argv[1]),int(sys.argv[2]); t=time.time(); tot=0; r=[]
for n in range(a,b):
    if n not in c.I and not (isinstance(c.I,(list,tuple)) and n<len(c.I)): continue
    try: D=geo.mend(c.raw(n,mend=False))
    except Exception as e: print(n,'!',e); continue
    q=[]; geo.holes(D,info=q); tot+=len(q)
    if q: r.append((max(x[1]*x[2] for x in q),n,len(D['P']),q))
r.sort(key=lambda x:-x[0]); print('деталей с щелями',len(r),'щелей',tot,'время',round(time.time()-t))
for m,n,k,q in r[:14]: print(n,k,'щелей',len(q),[x[:3] for x in sorted(q,key=lambda x:-x[1]*x[2])[:4]])
