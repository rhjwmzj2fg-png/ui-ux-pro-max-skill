# какая деталь BMW видна в пикселе фото: python hit.py <камера> "x,y x,y .."  [объекты]
import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,'.'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, json, car, lib as L
from trace import ray
C=json.load(open(f'cam-{sys.argv[1]}.json')); c=car.Car(); ob=(sys.argv[3] if len(sys.argv)>3 else '002_Dashboard_common_general').split(','); ids=[i for i,p in c.I.items() if p['o'] in ob]; Ds=[c.raw(i) for i in ids]; owner=np.concatenate([np.full(len(d['P']),i) for i,d in zip(ids,Ds)]); sk=L.Skin(*Ds); from mathutils import Vector
for q in sys.argv[2].split():
    x,y=[float(t) for t in q.split(',')]; o=np.array(C['eye']); d=L.unit(ray(C,x,y)); r=[]
    for _ in range(4):
        h,n,i,t=sk.t.ray_cast(Vector(o),Vector(d))
        if h is None: break
        r.append('%d (%.3f,%.3f,%.3f)'%(owner[i],*h)); o=np.array(h)+d*1e-4
    print(q,'->',' | '.join(r))
