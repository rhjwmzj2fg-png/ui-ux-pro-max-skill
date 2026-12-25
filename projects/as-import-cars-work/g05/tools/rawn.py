import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L, geo
c=car.Car(); D=c.raw(970,mend=False); w,V=geo.weld(D['P'],2e-5)
n=L.unit(np.cross(D['P'][:,1]-D['P'][:,0],D['P'][:,2]-D['P'][:,0])); s=np.sign((n*D['N'].sum(1)).sum(1)); n*=s[:,None]; ar=np.linalg.norm(np.cross(D['P'][:,1]-D['P'][:,0],D['P'][:,2]-D['P'][:,0]),axis=1)/2*1e4
for v in [int(q) for q in sys.argv[1].split(",")]:
    print('--',v,V[v].round(4))
    for t in np.nonzero((w==v).any(1))[0]:
        k=np.nonzero(w[t]==v)[0][0]; print('   грань',w[t],'%.2f см2'%ar[t],'n',n[t].round(2),'N',D['N'][t,k].round(2),'угол %.0f'%np.degrees(np.arccos(np.clip(n[t]@D['N'][t,k],-1,1))))
