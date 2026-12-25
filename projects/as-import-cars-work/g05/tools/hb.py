# края (дыры) сетки детали возле точки: python hb.py <деталь> x,y,z радиус_мм
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L, geo
c=car.Car(); D=c.raw(*[int(v) for v in sys.argv[1].split(',')]); p=np.array(eval('('+sys.argv[2]+')')); r=float(sys.argv[3])*1e-3
w,V=geo.weld(D['P'],1e-5); e=np.sort(np.concatenate([w[:,[0,1]],w[:,[1,2]],w[:,[2,0]]]),1); u,k=np.unique(e,axis=0,return_counts=True)
for a,b in u[k==1]:
    if min(np.linalg.norm(V[a]-p),np.linalg.norm(V[b]-p))<r: print('край',a,b,V[a].round(4),V[b].round(4),'длина мм',round(1e3*np.linalg.norm(V[a]-V[b]),1))
j=np.nonzero(np.linalg.norm(V-p,axis=1)<r)[0]
for a in j: print('вершина',a,V[a].round(4))
