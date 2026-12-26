import numpy as np, car, asm, lib as L
c=car.Car(); loc=lambda P: np.stack([P[...,0],P[...,2],-P[...,1]],-1)*1e3; k=lambda D: dict(P=loc(D['P']),N=np.stack([D['N'][...,0],D['N'][...,2],-D['N'][...,1]],-1))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,4,figsize=(26,13))
for r,(ids,al,xs,zs) in enumerate((([737,739,740,923,924,1143,1144],range(736,771),(1460,1530,1610),(1008,)),([668,669,670,1096,1099,1017],range(668,702),(2580,2640,2715),(1072,)))):
    raw=[(i,k(c.raw(i))) for i in ids]; sm=k(asm.smooth(c,list(al),4,True))
    for j,(ax_,v) in enumerate([((0,1,0),(0,zs[0],0)),*[((1,0,0),(x,0,0)) for x in xs]]):
        a=ax[r,j]; col=dict(zip(ids,('k','r','m','g','c','orange','brown')))
        for q in L.cuts(sm,v,ax_): q=np.asarray(q); a.plot(q[:,0 if j==0 else 1],q[:,2],'-',color='.75',lw=3)
        for i,D in raw:
            for q in L.cuts(D,v,ax_): q=np.asarray(q); a.plot(q[:,0 if j==0 else 1],q[:,2],'-',color=col[i],lw=1.2)
        if j==0: a.set_xlim((1380,1680) if r==0 else (2490,2790))
        else: a.set_xlim((930,1080) if r==0 else (995,1145))
        a.set_ylim(870,990) ; a.set_aspect('equal'); a.grid(alpha=.4); a.set_title(str(v))
plt.tight_layout(); plt.savefig('hs.png',dpi=60)
