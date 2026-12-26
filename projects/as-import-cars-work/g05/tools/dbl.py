# двойные треугольники (одни и те же три вершины) в деталях BMW до и после починки
import sys,os; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import bpy, numpy as np, car as K, geo, json
c=K.Car(); J=json.load(open(K.X+'/parts.json')); tot=[0,0]; L_=[]
for i in sorted(map(int,J)):
    r=[]
    for md in (False,True):
        try: P=c.raw(i,mend=md)['P']
        except Exception as e: r.append(-1); continue
        w,V=geo.weld(P,2e-5); w=np.sort(np.asarray(w).reshape(-1,3),1); u,n=np.unique(w,axis=0,return_counts=True); a=(w[:,0]!=w[:,1])&(w[:,1]!=w[:,2]); r.append(int((n[(u[:,0]!=u[:,1])&(u[:,1]!=u[:,2])]>1).sum()))
    tot[0]+=max(r[0],0); tot[1]+=max(r[1],0); (r[0]>0 or r[1]>0) and L_.append((i,*r))
print('всего до/после',tot,'деталей',len(L_)); print(L_[:200])
