"""spike.py <узлы> [порог мм] : вершины своих деталей, которые дальше порога от любой поверхности BMW (ищет шипы и улетевшие куски)"""
import sys, numpy as np, car, asm, geo
from mathutils.bvhtree import BVHTree; from mathutils import Vector
lim=float(sys.argv[2])*1e-3 if len(sys.argv)>2 else .02; c=car.Car(); ic=None
D=[]
for o in {p['o'] for p in c.I.values()}:
    c.C.setdefault(o,geo.read(c.O[o])); D.append(np.asarray(c.C[o]['P']).reshape(-1,3,3))
P=np.concatenate(D); T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(P.size//3).reshape(-1,3).tolist()); print('BMW',len(P))
for m in sys.argv[1].split(','):
    try: md,O=asm.node(m,c,ic)
    except Exception as e: print(m,'не собран из кэша:',type(e).__name__); continue
    for o,ms in O.d.items():
        for k,l in ms.items():
            Q=np.unique(np.round(np.concatenate([q[0] for q in l]).reshape(-1,3),4),axis=0); Q=Q[::max(1,len(Q)//4000)]; d=np.array([T.find_nearest(Vector(p.tolist()))[3] for p in Q]); b=d>lim
            if b.any(): q=Q[b]; j=np.argmax(d); print('%-9s %-24s %-12s точек %5d из %5d, до %.0f мм у (%.3f,%.3f,%.3f)'%(m,o,k,b.sum(),len(Q),d.max()*1e3,*Q[j]))
