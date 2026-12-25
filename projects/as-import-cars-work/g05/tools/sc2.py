# сечение z=const нескольких деталей BMW и готовой спинки: картинка x-y
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, lib as L, car, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c=car.Car(); fig,ax=plt.subplots(1,4,figsize=(20,9))
for a,z in zip(ax,(1.20,1.10,1.00,.85)):
    for n,col in ((536,'C0'),(540,'C3'),(541,'C2'),(537,'C1')):
        for l in L.cuts(c.smooth(n,k=4),(0,0,z),(0,0,1)): a.plot(l[:,1]*1e3,l[:,0]*1e3,color=col,lw=1.3)
    a.set_title(f'z={z}'); a.set_aspect('equal'); a.grid(alpha=.4); a.set_xlim(480,770); a.set_xticks(range(480,780,20)); a.tick_params(axis='x',rotation=90); a.invert_yaxis()
plt.tight_layout(); plt.savefig('r3.png',dpi=70)
