# вершины мелких деталей: python pt.py <номера> [макс]
import sys, os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import numpy as np, car, geo
c=car.Car(); mx=int(sys.argv[2]) if len(sys.argv)>2 else 40
for i in [int(x) for x in sys.argv[1].split(',')]:
    D=c.raw(i); w,W=geo.weld(D['P'].reshape(-1,3),1e-5); q=W-W.mean(0); s,v=np.linalg.svd(q,full_matrices=False)[1:]; print(i,len(W),'центр',W.mean(0).round(4),'оси',v.round(3).tolist(),'размах мм',(np.ptp(q@v.T,axis=0)*1e3).round(1)); print('   ',' '.join('%.4f,%.4f,%.4f'%tuple(p) for p in W[:mx]))
