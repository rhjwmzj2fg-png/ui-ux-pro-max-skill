import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, car, geo, lib as L
F0=L.F((1.1082,-.3981,1.0967),(0,1,0),(-.4318,0,.902)); c=car.Car()
for i in [int(x) for x in sys.argv[1].split(',')]:
    D=c.raw(i); P=(D['P'].reshape(-1,3)-F0[0])@F0[1].T*1e3; w,W=geo.weld(P,.02); print('==',i,len(W)); W=W[np.lexsort((W[:,0].round(0),-W[:,1].round(-1)))]; print(' '.join('%.0f,%.0f,%.0f'%tuple(p) for p in W))
    for P_,N_,cl in L.borders(D)[:3]: q=(P_-F0[0])@F0[1].T*1e3; print('край',len(q),cl,' '.join('%.0f,%.0f,%.0f'%tuple(p) for p in q))
