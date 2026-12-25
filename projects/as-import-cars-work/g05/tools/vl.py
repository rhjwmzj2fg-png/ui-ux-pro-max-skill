# вершины деталей в рамке, мм: vl.py "(o)" "(u)" "(v)" "<номера>" [центр u,v для сортировки по углу]
import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import numpy as np, car, lib as L, geo
a=sys.argv; f=L.F(eval(a[1]),eval(a[2]),eval(a[3])); c=car.Car(); ct=np.array(eval(a[5])) if len(a)>5 else None
for i in eval('['+a[4]+']'):
    D=c.raw(i); w,V=geo.weld(D['P'],2e-4); P=(V-f[0])@f[1].T*1e3; k=np.lexsort((P[:,1].round(0),P[:,0].round(0))) if ct is None else np.argsort(np.arctan2(P[:,1]-ct[1],P[:,0]-ct[0])); print(i,len(P)); print(' '.join('%.1f,%.1f,%.1f'%tuple(q) for q in P[k]))
