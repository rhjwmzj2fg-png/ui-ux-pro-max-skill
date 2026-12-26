import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,'.')
import numpy as np, car, lib as L, front, geo
c=car.Car(); D=c.smooth(1071,k=4); D=dict(P=front.loc(D['P']),N=np.stack([-D['N'][...,1],D['N'][...,2],-D['N'][...,0]],-1)); R,pg=front.frame(c,D)
P=R['P']; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); m=P.mean(1); ar=np.linalg.norm(g,axis=1)/2
bad=(g[:,2]*np.sign(np.median(g[:,2]))<0)&(ar>.005)&(R['N'][...,2].mean(1)>.35); print('перевёрнутых',bad.sum(),'из',len(P))
for q in m[bad][:20]: print(q.round(1))
r=c.raw(1071); V=front.loc(r['P']); ap=np.array([637,546,815.5]); d=np.linalg.norm(V-ap,axis=2); i=np.unravel_index(d.argmin(),d.shape); print('вершина веера',V[i],d.min(),'ключи',{k:v.shape for k,v in r.items() if hasattr(v,'shape')}); f=(np.linalg.norm(V-V[i],axis=2)<.05).any(1); print('треугольников при ней',f.sum())
for t in V[f]: print(t.round(1).tolist())
