import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car,numpy as np,geo
c=car.Car(); h=np.array([-.0635,0,.3765])
for n in (916,915,1058):
    D=c.raw(n); P=D['P'].reshape(-1,3); r=np.hypot(P[:,0]-h[0],P[:,2]-h[2])*1e3; z=(-P[:,1]-.931)*1e3; a=np.degrees(np.arctan2(P[:,2]-h[2],P[:,0]-h[0]))
    q=np.unique(np.round(np.c_[r,z],0),axis=0); print(n,len(D['P']),'r',r.min(),r.max(),'z',z.min(),z.max())
    if n!=915:
        for v in q[np.argsort(q[:,1])][::max(1,len(q)//40)]: print(tuple(v),end=' ')
        print()
    else:
        k=(z<-20)&(r>200); u=np.unique(np.round(np.c_[r[k],z[k]],0),axis=0); print('низ окон у обода',u[np.argsort(u[:,0])][-30:].tolist())
        k=(r>244); u=np.unique(np.round(np.c_[r[k],z[k]],1),axis=0); print('обод',u[np.argsort(u[:,0])][-30:].tolist())
        k=(r<48); u=np.unique(np.round(np.c_[r[k],z[k]],1),axis=0); print('ступица',u[np.argsort(u[:,0])][:30].tolist())
