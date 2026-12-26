import sys, numpy as np
sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import arm
from tri3 import cam, ray
cr=np.array(arm.CR); zc=lambda x: np.interp(x,cr[:,0],cr[:,2])
def it(c,p,dz=0):
    e,r=ray(cam(c),*p); e=np.array(e)*[1,-1,1]; r=np.array(r)*[1,-1,1]; lo,hi=.3,2.2
    for _ in range(50):
        t=(lo+hi)/2; q=e+r/np.linalg.norm(r)*t
        if q[2]>zc(q[0])+dz: lo=t
        else: hi=t
    return q
for nm,dz,P in (('стык',0,[(1702,890),(1730,888.7),(1745,888),(1760,887)]),('складка',0,[(1680,853),(1690,869),(1700,885),(1710,902),(1720,920),(1730,938),(1740,952),(1750,966),(1760,977),(1770,985),(1780,993),(1795,1000)]),
 ('край',-.003,[(1725,900),(1735,918),(1745,935),(1755,950),(1765,965),(1775,978),(1790,990),(1810,999),(1830,1003)]),('носик',-.003,[(1719,895),(1735,894.5),(1750,894),(1760,891),(1762,897)]),('клавиша зад',.003,[(1708,873),(1728,872)])):
    for p in P: print(nm,p,np.round(it('c3',p,dz)*1e3,1), 'складка сейчас', np.round(np.interp(it('c3',p,dz)[0],cr[:,0],cr[:,1])*1e3,1))
