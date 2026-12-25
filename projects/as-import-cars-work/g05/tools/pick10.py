import sys, os, json; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, car, lib as L
from mathutils import Vector
from mathutils.bvhtree import BVHTree
eye,tgt,f,W,H=np.array((2.42,1.02,1.32)),np.array((2.13,-.95,.99)),42.,1100,1100
I=list(range(1,56))+[843,839]; c=car.Car(); D=[c.raw(i) for i in I]; P=np.concatenate([d['P'] for d in D]); V=P.reshape(-1,3); t=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist())
z=L.unit(tgt-eye); x=L.unit(np.cross(z,[0,0,1.])); y=np.cross(x,z); s=36/f/W
q=V-eye; d=q@z; px=(q@x)/d/s+W/2; py=H/2-(q@y)/d/s
PT=[((894,473),(322,431),'стойка низ л'),((921,472),(351,431),'стойка низ п'),((826,197),(272,134),'стойка верх л'),((854,193),(303,134),'стойка верх п'),((900,654),(313,632),'полоса зад'),((1265,461),(702,443),'окно низ перед'),((1227,579),(672,566),'сетка верх'),((1250,618),(692,607),'сетка низ'),((1282,684),(721,673),'динамик низ'),((1046,538),(482,513),'ручка л'),((1203,546),(650,527),'ручка п'),((1298,553),(740,541),'карта верх'),((1300,612),(741,600),'кожа низ перед'),((862,665),(272,640),'кожа низ зад')]
out=[]
for (a,b),(u,v),n in PT:
    e=np.hypot(px-u,py-v); i=np.argsort(e)[:40]; i=[k for k in i if e[k]<9]; best=None
    for k in sorted(i,key=lambda k:d[k]):   # ближайшая к камере вершина рядом с выбранной точкой
        h=t.ray_cast(Vector(eye),Vector(L.unit(V[k]-eye)))
        if h[0] is not None and h[3]>np.linalg.norm(V[k]-eye)-.006: best=k; break
    if best is None:
        r=L.unit(z+x*((u-W/2)*s)+y*((H/2-v)*s)); h=t.ray_cast(Vector(eye),Vector(r)); print(n,'луч',h[0]); X_=np.array(h[0]) if h[0] is not None else None
    else: X_=V[best]; print(n,'вершина',X_.round(4),'сдвиг px %.1f'%e[best])
    if X_ is not None: out.append([a,b,*[round(float(q),5) for q in X_],n])
json.dump(dict(name='c10',size=[1920,1440],pts=out),open('p-c10.json','w'),ensure_ascii=False)
