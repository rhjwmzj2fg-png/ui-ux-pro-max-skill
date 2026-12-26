import sys, numpy as np, car, geo
c=car.Car(); o=np.array(eval(sys.argv[1]),float); r=float(sys.argv[2])
for n in eval(sys.argv[3]):
    for name,D in (('сырая',c.raw(n)),):
        P=np.asarray(D['P'],float); N=np.asarray(D['N'],float); d=np.linalg.norm(P.reshape(-1,3)-o,axis=1).reshape(-1,3).min(1); k=np.where(d<r)[0]
        print(n,name,'треугольников рядом',len(k)); w,W=geo.weld(P[k],2e-5)
        for i,p in enumerate(W): 
            q=np.where((w==i))[0]; fn=np.cross(P[k][q][:,1]-P[k][q][:,0],P[k][q][:,2]-P[k][q][:,0]); a=np.linalg.norm(fn,axis=1); print(np.round(p*1e3,2).tolist(),'граней',len(q),'норм верш',np.round(N[k][w==i].mean(0),3).tolist(),'разброс %.3f'%np.linalg.norm(N[k][w==i]-N[k][w==i].mean(0),axis=1).max())
