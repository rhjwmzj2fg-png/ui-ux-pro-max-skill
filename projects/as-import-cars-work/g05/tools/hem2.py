import numpy as np, car, lib as L, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
c=car.Car(); D=c.raw(408); B=sorted(L.borders(D,2e-5),key=lambda b:-len(b[0])); p=np.asarray(B[0][0])*1e3
k=(p[:,0]>2800)&(p[:,0]<3290)&(p[:,2]>1150)&(p[:,2]<1640)&(p[:,1]>-880)
i=np.where(k)[0]; print(len(p),i.min(),i.max()); q=p[k]; w=[(int(a),*b) for a,b in zip(i,q.round(1).tolist())]; print(w)
G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in (408,371,1034,508,519)}; col={408:'g',371:'b',1034:'m',508:'k',519:'r'}
f,ax=plt.subplots(2,4,figsize=(28,15))
S=[((3170,0,1450),(.68,0,-.73),(-725,1450)),((3215,0,1392),(.63,0,-.77),(-735,1392)),((3258,0,1335),(.1,0,-1),(-745,1335)),((3225,0,1285),(-.6,0,-.8),(-775,1285)),((3170,0,1240),(-.98,0,-.15),(-800,1240)),((3100,0,1232),(-1,0,-.13),(-800,1232)),((2960,0,1213),(-1,0,-.13),(-815,1213)),((2830,0,1195),(-1,0,-.12),(-830,1195))]
for A,(o,t,ce) in zip(ax.ravel(),S):
    o=np.array(o,float); t=np.array(t,float); t/=np.linalg.norm(t); b=np.cross(t,[0,1.,0]); b=b*np.sign(b[0] if abs(b[0])>.3 and abs(b[2])<.95 else -b[2])
    for n,cl in col.items():
        for e in cut(G[n],o,t):
            u=(e-o)@b
            if np.abs(u).max()<70 and e[:,1].max()<-500: A.plot(-e[:,1],u,'.-',color=cl,ms=4,lw=1)
    A.set_aspect('equal'); A.grid(alpha=.4); A.set_title(str(o.tolist())); A.set_xlim(-ce[0]-40,-ce[0]+40); A.set_ylim(-45,45)
plt.tight_layout(); plt.savefig('s5.png',dpi=50)
