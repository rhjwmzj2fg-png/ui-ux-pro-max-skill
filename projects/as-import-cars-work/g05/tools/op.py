import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import bpy, numpy as np, car, lib as L
c=car.Car(); B=L.borders(c.raw(433))
for P,N,cl in B:
    if len(P)<20: continue
    print(len(P),cl,P.min(0).round(3),P.max(0).round(3))
    if P[:,0].min()>1.3 and P[:,0].max()<2.8:
        Q=np.c_[-P[:,1],-P[:,0],-P[:,2]]*1e3; k=(Q[:,0]>0)&((Q[:,1]>-1530)|(Q[:,1]<-2560)); o=Q[k]; o=o[np.argsort(o[:,1])]; print(' '.join('(%.1f,%.1f,%.1f)'%tuple(q) for q in o))
for n in (1149,1152,1160,1161,1214,1215):
    D=c.raw(n); P=D['P'].reshape(-1,3); print(n,P.min(0).round(3),P.max(0).round(3))
