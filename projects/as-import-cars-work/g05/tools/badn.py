import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L, geo
c=car.Car(); ids=sorted(c.I) if isinstance(c.I,dict) else range(1,1332); tot=0; rows=[]
for i in ids:
    try: D=c.raw(i)
    except Exception as e: continue
    P,N=D['P'],L.unit(D['N']); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(g,axis=1)/2*1e4; g=L.unit(g); s=np.sign((g*N.sum(1)).sum(1)); s[s==0]=1
    md=np.sign((s*a).sum()) or 1; c_=np.einsum('ij,ikj->ik',g*md,N); bad=(c_<np.cos(np.radians(75)))&(a[:,None]>.03); fl=(a*(s!=md)).sum()
    if bad.any(): rows.append((a[bad.any(1)].sum(),i,bad.sum(),len(P),a.sum(),fl))
rows.sort(reverse=True); print('деталей с кривыми нормалями',len(rows)); 
for r in rows[:45]: print('деталь %d: плохих углов %d из %d, площадь граней %.1f из %.0f см2, вывернуто %.1f'%(r[1],r[2],r[3]*3,r[0],r[4],r[5]))
