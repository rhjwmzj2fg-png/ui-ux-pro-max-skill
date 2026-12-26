# как ph.py, но сразу в координатах (o,u) линии канта: python ph2.py "<номера>" "x,y …" [ou|xyz]
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L, tri3, arm, doorb as B
C=tri3.cam('c10'); c=car.Car(); sk={int(i):L.Skin(c.smooth(int(i),k=4)) for i in sys.argv[1].split(',')}; W=arm.Line(2000,B.PATH); T_=L.unit(np.gradient(W.P,axis=0)); r=[]
for q in sys.argv[2].split():
    o,d=tri3.ray(C,*[float(v) for v in q.split(',')]); h=[(np.linalg.norm(p[0]-o),i,p[0]) for i in sk if (p:=sk[i].ray(o,d)) and p[0] is not None]
    if not h: r.append(q+' -'); continue
    t,i,P=min(h,key=lambda v:v[0]); e=((P-W.P)*T_).sum(1); k=np.argmin(np.abs(e)+.2*np.linalg.norm(P-W.P,axis=1)); v=P-W.P[k]
    r.append('%s #%d (%.4f, %.4f, %.4f)  %.4f: (%.1f, %.1f)'%(q,i,*P,W.x[k],v@W.o[k]*1e3,v@W.u[k]*1e3))
print('\n'.join(r))
