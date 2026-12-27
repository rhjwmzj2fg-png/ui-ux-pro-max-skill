import numpy as np, car, lib as L, front
c=car.Car()
for n in (407,431):
    D=c.raw(n); bs=sorted(L.borders(D,2e-5),key=lambda q:-len(q[0]))
    for i,b in enumerate(bs[:6]): P=np.asarray(b[0])*1e3; print(n,i,len(P),'замкнут' if b[2] else 'открыт',P.min(0).round(0),P.max(0).round(0),'длина %.0f'%np.linalg.norm(np.diff(P,axis=0),axis=1).sum())
