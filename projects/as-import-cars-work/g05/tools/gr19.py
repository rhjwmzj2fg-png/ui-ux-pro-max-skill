import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,'.')
import numpy as np, car, lib as L, front
c=car.Car(); f=front.skin()
def R(n): D=c.raw(n); return dict(P=front.loc(D['P']),N=np.stack([-D['N'][...,1],D['N'][...,2],-D['N'][...,0]],-1))
I,B=R(1071),R(407)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(3,4,figsize=(22,15)); ax=ax.ravel()
pl=front.PL
def seg(D,o,n):
    # отрезки сечения плоскостью
    d=((D['P']-o)*n).sum(-1); out=[]
    for p,q in zip(D['P'],d):
        s=q>0
        if s.all() or not s.any(): continue
        e=[p[i]+(p[(i+1)%3]-p[i])*q[i]/(q[i]-q[(i+1)%3]) for i in range(3) if s[i]!=s[(i+1)%3]]; out.append(e)
    return np.array(out) if out else np.zeros((0,2,3))
T=front.trim()
k=0
for a in (650,662,675,690,720,760,800,845):
    x=ax[k]; k+=1
    for D,cl in ((I,'k'),(B,'b'),(T,'0.6')):
        e=seg(D,np.array([a,0,0.]),np.array([1.,0,0])); m=(e[...,1]>560).all(1)&(e[...,1]<655).all(1)&(e[...,2]>690).all(1)
        for q in e[m]: x.plot(q[:,1],q[:,2],cl,lw=1.3)
    z=np.array([585,640]); x.plot(z,pl[0]+pl[1]*a+pl[2]*z,'r--',lw=.8); x.set_title(f'a={a} (z→, h↑)'); x.set_aspect('equal'); x.grid(alpha=.4); x.set_xlim(560,655)
for z in (600,610,622,632):
    x=ax[k]; k+=1
    for D,cl in ((I,'k'),(B,'b')):
        e=seg(D,np.array([0,z,0.]),np.array([0,1.,0])); m=(e[...,0]>835).all(1)&(e[...,0]<905).all(1)
        for q in e[m]: x.plot(q[:,0],q[:,2],cl,lw=1.3)
    a=np.array([835,880]); x.plot(a,pl[0]+pl[1]*a+pl[2]*z,'r--',lw=.8); x.set_title(f'z={z} (a→, h↑)'); x.set_aspect('equal'); x.grid(alpha=.4)
plt.tight_layout(); plt.savefig('b1.png',dpi=70)
b=sorted(L.borders(I),key=lambda q:-len(q[0]))
for q in b[:6]: print(len(q[0]),q[0].min(0).round(1),q[0].max(0).round(1),q[2])
p=b[0][0]; print(np.array2string(p[::2].round(1),threshold=9999,max_line_width=250))
