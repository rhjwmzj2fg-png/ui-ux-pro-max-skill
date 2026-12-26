# какие детали BMW лежат под точками снимка: pkc.py <камера> "x0,y0,w,масштаб" x,y x,y ...   (точки в пикселях кропа: кадр = x0+x/масштаб)
import sys,os,json; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,os.environ['X5DIR'])
import numpy as np, tri3, car
from mathutils.bvhtree import BVHTree
from mathutils import Vector
c=car.Car(); J=json.load(open(os.path.join(os.environ['X5DIR'],'parts.json')))
C=tri3.cam(sys.argv[1]); x0,y0,s=[float(v) for v in sys.argv[2].split(',')]; ids=[]
for n in c.I:
    d=J.get(str(n));
    if d and (n>=371 and not 433<=n<=667 and not 834<=n<=890 and not 954<=n<=985): ids.append(n)
V,T,W=[],[],[]; k=0
for n in ids:
    try: P=c.raw(n,mend=False)['P']
    except Exception: continue
    V.append(P.reshape(-1,3)); T.append(np.arange(len(P)*3).reshape(-1,3)+k); W+= [n]*len(P); k+=len(P)*3
b=BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(T).tolist(),all_triangles=True)
for q in sys.argv[3:]:
    x,y=[float(v) for v in q.split(',')]; e,d=tri3.ray(C,x0+x/s,y0+y/s); o=Vector(e); d=Vector(d).normalized(); r=[]
    for _ in range(4):
        h,n,i,_l=b.ray_cast(o,d)
        if h is None: break
        r.append(f'{W[i]} {J[str(W[i])]["o"]} ({h[0]:.4f},{h[1]:.4f},{h[2]:.4f}) n({n[0]:.2f},{n[1]:.2f},{n[2]:.2f})'); o=h+d*.0005
    print(q,'|',' > '.join(r))
