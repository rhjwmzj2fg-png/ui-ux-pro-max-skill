"""нормали файла, выпадающие из ряда: у двух соседей по обе стороны вдоль почти прямой линии нормали почти одинаковы, а у вершины между ними другая"""
import numpy as np, sys, car; from base import BODY
c=car.Car(); geo=car.geo; unit=geo.unit; TH=float(sys.argv[2]) if len(sys.argv)>2 else 35.; pre=sys.argv[1].split(',') if len(sys.argv)>1 else None
for ids,o,m,k in BODY:
    if pre and not any(o.startswith(q) for q in pre): continue
    for i in ids:
        D=c.raw(i); P=np.asarray(D['P']); N=unit(np.asarray(D['N'])); w,V=geo.weld(P,2e-5); ok=(w[:,0]!=w[:,1])&(w[:,1]!=w[:,2])&(w[:,0]!=w[:,2]); R={}
        for t in np.nonzero(ok)[0]:
            for j in range(3):
                v=w[t,j]; key=(v,)+tuple(np.round(N[t,j],1)); 
                for q in ((j+1)%3,(j+2)%3): R.setdefault(key,[N[t,j],[]])[1].append((w[t,q],N[t,q]))
        out=[]
        for key,(n,L) in R.items():
            v=key[0]; best=None
            for x in range(len(L)):
                for y in range(x):
                    a,na=L[x]; b,nb=L[y]
                    if a==b: continue
                    da,db=V[a]-V[v],V[b]-V[v]; la,lb=np.linalg.norm(da),np.linalg.norm(db)
                    if da@db>-.94*la*lb or min(la,lb)<.15*max(la,lb) or max(la,lb)>.12: continue
                    if na@nb<np.cos(np.radians(25)): continue
                    mn=unit((na*lb+nb*la)/(la+lb)); an=np.degrees(np.arccos(np.clip(mn@n,-1,1)))
                    if an>TH and (best is None or an>best[0]): best=(an,mn,min(la,lb))
            if best: out.append((best[0],V[v],n,best[1],best[2]))
        for a,p,n,mn,l in sorted(out,key=lambda q:-q[0])[:12]: print(o,i,'у (%.1f %.1f %.1f) угол %.0f°: [%.2f %.2f %.2f] вместо [%.2f %.2f %.2f], соседи от %.1f мм'%(*(p*1e3),a,*n,*mn,l*1e3))
