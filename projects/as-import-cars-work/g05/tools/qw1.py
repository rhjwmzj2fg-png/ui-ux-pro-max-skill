import numpy as np, car, lib as L, sys
c=car.Car()
for n in (371,1034,508,519,408):
    D=c.raw(n); B=sorted(L.borders(D,2e-5),key=lambda b:-len(b[0])); print(n,'контуров',len(B),[(len(b[0]),b[2],np.round(np.asarray(b[0]).min(0),3).tolist(),np.round(np.asarray(b[0]).max(0),3).tolist()) for b in B[:5]])
