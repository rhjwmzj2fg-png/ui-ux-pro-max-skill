import sys, os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, car, lib as L, geo
c=car.Car()
for i in list(range(954,986))+list(range(523,549))+list(range(879,891)):
    D=c.raw(i); P=D['P'].reshape(-1,3); e=np.linalg.norm(D['P']-np.roll(D['P'],1,1),axis=2); print(i,len(D['P']),'тр.','x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f'%tuple(np.stack([P.min(0),P.max(0)],1).ravel()),'ребро мм медиана %.0f макс %.0f'%(np.median(e)*1e3,e.max()*1e3))
for a,b in ((954,970),(956,972),(962,978),(963,979),(955,971),(523,536),(524,537)):
    A,B=c.raw(a)['P'].reshape(-1,3),c.raw(b)['P'].reshape(-1,3); from scipy.spatial import cKDTree; d=cKDTree(A*[1,-1,1]).query(B)[0]; print(a,b,'зеркальны, макс. отклонение мм %.3f'%(d.max()*1e3))
