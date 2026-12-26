# характерные линии деталей BMW -> ovl.json: feat.py <номера,...> [угол]
import sys, json, numpy as np
sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import car as C, geo, lib as L
car=C.Car(); out={}; ang=float(sys.argv[2]) if len(sys.argv)>2 else 35
for i in map(int,sys.argv[1].split(',')):
    D=car.raw(i); w,V=geo.weld(np.asarray(D['P']),2e-5) if hasattr(geo,'weld') else None; T=np.asarray(w).reshape(-1,3); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; E={}
    for t,tr in enumerate(T):
        for a,b in ((0,1),(1,2),(2,0)): E.setdefault((min(tr[a],tr[b]),max(tr[a],tr[b])),[]).append(t)
    k=0
    for (a,b),t in E.items():
        if len(t)==1 or (len(t)==2 and n[t[0]]@n[t[1]]<np.cos(np.radians(ang))): out[f'{i}_{k}']=[V[a].tolist(),V[b].tolist()]; k+=1
    print(i,k)
json.dump(out,open('ovl.json','w'))
