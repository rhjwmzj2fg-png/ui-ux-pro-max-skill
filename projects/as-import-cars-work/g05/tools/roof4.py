import numpy as np, car, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
c=car.Car(); G=[(n,np.asarray(c.raw(n)['P'],float)*1e3) for n in (409,418,1214,1215)]
f,ax=plt.subplots(3,4,figsize=(30,17)); X=[1140,1180,1250,1320,1450,1600,2000,2400,2700,2850,3000,3150]
for A,x in zip(ax.ravel(),X):
    al=[]
    for n,P in G:
        s=cut(P,np.array([x,0.,0]),np.array([1.,0,0]))
        if not len(s): continue
        q=np.stack([-s[...,1],s[...,2]],-1); k=(q[...,0].min(1)>-5)&(q[...,0].max(1)<640); q=q[k]; al.append((n,q))
    Y=np.concatenate([q.reshape(-1,2) for n,q in al if n in(409,418)]); u=Y[(Y[:,0]>330)&(Y[:,0]<560)]; 
    z0=np.interp
    # вычесть параболу по точкам 0..440 и 520
    al2=np.concatenate([q.reshape(-1,2) for n,q in al]); m=(al2[:,0]<430)|((al2[:,0]>505)&(al2[:,0]<540)); p=np.polyfit(al2[m][:,0]**2/1e5,al2[m][:,1],2); g=lambda y: np.polyval(p,y**2/1e5)
    for n,q in al:
        for a in q: A.plot(a[:,0],a[:,1]-g(a[:,0]),'.-',ms=4,lw=1,color={409:'g',418:'olive',1214:'b',1215:'c'}[n])
    A.set_title(f'x={x}'); A.set_xlim(300,620); A.set_ylim(-12,8); A.grid()
plt.tight_layout(); plt.savefig('s5.png',dpi=55)
