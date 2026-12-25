# пиксели фото -> точки на деталях BMW: python ph.py <камера> "<номера>" "x,y x,y …"
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L, tri3
C=tri3.cam(sys.argv[1]); c=car.Car(); ids=[]
for q in sys.argv[2].split(','): a=[int(t) for t in q.split('-')]; ids+=list(range(a[0],a[-1]+1))
sk={i:L.Skin(c.smooth(i,k=4)) for i in ids}
for q in sys.argv[3].split():
    x,y=[float(v) for v in q.split(',')]; o,d=tri3.ray(C,x,y); h=[(np.linalg.norm(p-o),i,p,n) for i in ids if (r:=sk[i].ray(o,d)) and (p:=r[0]) is not None and (n:=r[1]) is not None]
    if not h: print(q,None); continue
    t,i,p,n=min(h,key=lambda v:v[0]); print(q,i,'(%.4f, %.4f, %.4f)'%tuple(p),np.round(n,2))
