# фонарь: горизонтальные и вертикальные сечения деталей BMW
import numpy as np, car, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c=car.Car(); G={572:'r',1315:'r',909:'b',1317:'b',987:'m',991:'g',993:'c',1307:'k',1330:'k',1052:'orange',1054:'orange',1321:'g',1319:'m',1324:'m',1326:'orange',1328:'orange',413:'.6',563:'.6',565:'.6',564:'.6'}
T={n:c.raw(n)['P']*np.array([1,-1,1]) for n in G}
def sec(P,ax,v):
    o=[]; 
    for t in P:
        d=t[:,ax]-v
        if d.min()>=0 or d.max()<=0: continue
        q=[t[i]+(t[(i+1)%3]-t[i])*(d[i]/(d[i]-d[(i+1)%3])) for i in range(3) if d[i]*d[(i+1)%3]<0]
        if len(q)==2: o.append(q)
    return np.array(o)
F,A=plt.subplots(2,4,figsize=(22,13)); A=A.ravel()
for a,z in zip(A[:4],(1.0,1.045,1.09,1.14)):
    for n,cl in G.items():
        q=sec(T[n],2,z)
        for s in q: a.plot(s[:,1],s[:,0],color=cl,lw=1)
    a.set_title('z=%.3f'%z); a.set_aspect('equal'); a.set_xlim(.28,.90); a.set_ylim(3.38,3.90); a.grid(alpha=.3)
for a,y in zip(A[4:],(.42,.56,.66,.74)):
    for n,cl in G.items():
        q=sec(T[n],1,y)
        for s in q: a.plot(s[:,0],s[:,2],color=cl,lw=1)
    a.set_title('|y|=%.2f'%y); a.set_aspect('equal'); a.set_xlim(3.66,3.90); a.set_ylim(.97,1.19); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('tls.png',dpi=70)
