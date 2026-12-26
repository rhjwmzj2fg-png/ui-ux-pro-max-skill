"""rayk.py "<модуль.функция>" "(глаз)" "(цель)" фокус W H "номера BMW через запятую" x,y …  -> что лежит под пикселем: свои детали узла + сырые детали BMW"""
import sys, ast, importlib, numpy as np, car
from mathutils.bvhtree import BVHTree; from mathutils import Vector
c=car.Car(); eye,tg=[np.array(ast.literal_eval(a),float) for a in sys.argv[2:4]]; f,W,H=map(float,sys.argv[4:7]); k=(tg-eye)/np.linalg.norm(tg-eye); r=np.cross(k,(0,0,1.)); r/=np.linalg.norm(r); up=np.cross(r,k); B={}
if sys.argv[1]:
    q=(sys.argv[1]+'.main').split('.'); O=car.Out(); getattr(importlib.import_module(q[0]),q[1])(c,O,None)
    for o,m in O.d.items():
        for a,D in m.items(): B[o+':'+a]=np.concatenate([np.asarray(d['P'] if isinstance(d,dict) else d[0]).reshape(-1,3,3) for d in (D if isinstance(D,list) else [D])])
for a in sys.argv[7].split(','):
    if a: i,j=(a.split('-')*2)[:2]; B.update({str(n):np.asarray(c.raw(n)['P']) for n in range(int(i),int(j)+1)})
T={n:BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(P.size//3).reshape(-1,3).tolist()) for n,P in B.items()}
for a in sys.argv[8:]:
    x,y=map(float,a.split(',')); d=k*f/36*max(W,H)+r*(x-W/2)-up*(y-H/2); d/=np.linalg.norm(d); h=[]
    for n,t in T.items():
        q=t.ray_cast(Vector(eye),Vector(d))
        if q[0] is not None: h.append((round(q[3],4),n,np.round(np.array(q[0])*1e3,1).tolist()))
    print(a,sorted(h)[:4])
