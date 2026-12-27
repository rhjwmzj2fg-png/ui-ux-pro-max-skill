import numpy as np, car, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
c=car.Car(); f,ax=plt.subplots(1,2,figsize=(34,20))
for A,(n,xs) in zip(ax,((920,(1880,1889,2003,2265,2394,2522,2591,2650)),(1067,(640,656,712,944,1261,1535,1778,1866)))):
    P=np.asarray(c.raw(n)['P'],float)*1e3; cm=plt.get_cmap('turbo')
    # верх рамки как гладкая линия по всем вершинам
    V=np.unique(np.round(P.reshape(-1,3),1),axis=0)
    for i,x in enumerate(xs):
        o0=np.array([x,0,0.]); e=[q for q in cut(P,o0,np.array([1.,0,0])) if q[:,1].max()<0]; p=np.concatenate(e); T=p[p[:,2].argmax()]
        q=[]
        for s in (-14,14):
            ee=[w for w in cut(P,np.array([min(max(x+s,P[...,0].min()+1),P[...,0].max()-1),0,0.]),np.array([1.,0,0])) if w[:,1].max()<0]; pp=np.concatenate(ee); q.append(pp[pp[:,2].argmax()])
        t=q[1]-q[0]; t[1]=0; t/=np.linalg.norm(t); up=np.array([-t[2],0,t[0]]); e=[w for w in cut(P,T,t) if w[:,1].max()<0 and np.linalg.norm(w.mean(0)-T)<45]
        for k,w in enumerate(e): A.plot(-(w[:,1]-T[1]),(w-T)@up,'.-',color=cm(i/len(xs)),ms=5,label=f'{x}' if k==0 else None)
        pp=np.concatenate(e); a=-(pp[:,1]-T[1]); b=(pp-T)@up; j=a.argmax(); print(n,x,'верх',T.round(1).tolist(),'самая наружная a b',a[j].round(1),b[j].round(1),'низ',a[b.argmin()].round(1),b.min().round(1))
    A.set_aspect('equal'); A.grid(alpha=.4); A.legend(fontsize=16); A.set_title(str(n)); A.xaxis.set_major_locator(plt.MultipleLocator(1)); A.yaxis.set_major_locator(plt.MultipleLocator(1)); A.set_xlim(-8,14); A.set_ylim(-24,3)
plt.tight_layout(); plt.savefig('s9.png',dpi=58)
