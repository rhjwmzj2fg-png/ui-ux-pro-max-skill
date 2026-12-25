# точки выпрямленного вида -> луч камеры -> пересечение с деталями BMW. python ray2.py <камера> "(o)" "(u)" "(v)" <номера> "u,v u,v .."
import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, json, car, lib as L
from mathutils import Vector
C=json.load(open(f'cam-{sys.argv[1]}.json')); f=L.F(eval(sys.argv[2]),eval(sys.argv[3]),eval(sys.argv[4])); c=car.Car(); ids=[int(x) for x in sys.argv[5].split(',')]; Ds=[c.raw(i) for i in ids]; own=np.concatenate([np.full(len(d['P']),i) for i,d in zip(ids,Ds)]); sk=L.Skin(*Ds); E=np.array(C['eye'])
for q in sys.argv[6].split():
    a,b=[float(t) for t in q.split(',')]; X=f[0]+(a*f[1][0]+b*f[1][1])*.001; d=L.unit(X-E); h,n,i,t=sk.t.ray_cast(Vector(E),Vector(d)); p=None if h is None else np.array(h); print(q,'мимо' if p is None else '%d мир (%.4f,%.4f,%.4f) рамка (%.1f,%.1f,%.1f)'%((own[i],)+tuple(p)+tuple((p-f[0])@f[1].T*1000)))
