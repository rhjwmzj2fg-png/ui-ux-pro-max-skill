import numpy as np, car, lib as L
c=car.Car(); S=L.Skin(c.raw(371)); 
# нижняя кромка рамки над полоской: первый z, где луч сбоку попадает в 371
for x in (2664,2668,2672,2676,2680,2684,2690,2700):
    h=[z for z in np.arange(1596,1626,.5) if (lambda r: r is not None and r[1]<-.5)(S.ray(np.array([x*1e-3,-1.2,z*1e-3]),np.array([0,1.,0]))[0])]
    print('верх',x,h[:1],h[-1:])
for x in (2826,2832,2836,2840,2844,2850):
    for n in (371,919):
        T=S if n==371 else L.Skin(c.raw(919)); h=[z for z in np.arange(1190,1232,.5) if (lambda r: r is not None and r[1]<-.5)(T.ray(np.array([x*1e-3,-1.2,z*1e-3]),np.array([0,1.,0]))[0])]; print('низ',x,n,h[:1],h[-1:])
