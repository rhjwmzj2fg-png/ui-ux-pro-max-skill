import numpy as np, car
c=car.Car()
for n in (920,1067,919,1068):
    D=c.raw(n); P=np.unique(np.round(np.asarray(D['P'],float).reshape(-1,3)*1e3,1),axis=0); x=np.sort(P[:,0]); g=np.split(x,np.nonzero(np.diff(x)>2.5)[0]+1); print(n,len(D['P']),'тр',len(P),'верш. станции x (число):',' '.join(f'{q.mean():.0f}({len(q)})' for q in g)[:1500])
