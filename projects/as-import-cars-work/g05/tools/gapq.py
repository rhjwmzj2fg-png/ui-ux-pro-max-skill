import sys,numpy as np, car, asm, lib as L
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from side import loc
import grip as G
c=car.Car(); 
B=[('кузов',(410,408,413,1080,*range(419,431)),'r'),('кузов2',(1034,371),'m'),('дв.пер',tuple(range(736,771)),'b'),('дв.зад',tuple(range(668,702)),'g'),('накл',(1068,919,1067,920,1019),'k')]
S=[]
for n,ids,col in B:
    D=[c.raw(i) for i in ids]; P=np.concatenate([loc(np.asarray(d['P'])) for d in D]); S.append((n,P,col))
def cut(P,z):
    s=P[...,1]-z; k=(s.min(1)<0)&(s.max(1)>=0); T=P[k]; s=s[k]; out=[]
    for t,v in zip(T,s):
        q=[]
        for i in range(3):
            j=(i+1)%3
            if (v[i]<0)!=(v[j]<0): a=v[i]/(v[i]-v[j]); q.append(t[i]+(t[j]-t[i])*a)
        if len(q)==2: out.append((q[0][[0,2]],q[1][[0,2]]))
    return out
Z={'A':[(400,None),(600,None),(800,None),(900,None),(1000,None),(1060,None)],'B':[(400,None),(600,None),(800,None),(900,None),(1000,None),(1100,None)],'C':[(880,None),(920,None),(960,None),(1010,None),(1060,None),(1120,None)]}
X0={'A':lambda z:np.interp(z,[330,685,800,900,1000,1060],[605,594,588,589,592,594]),'B':lambda z:np.interp(z,[350,600,800,950,1100],[1721,1735,1745,1750,1750]),'C':lambda z:np.interp(z,[880,960,1010,1060,1120],[2755,2815,2835,2850,2860])}
fig,ax=plt.subplots(3,6,figsize=(24,12.5))
for r,k in enumerate('ABC'):
    for i,(z,_) in enumerate(Z[k]):
        a=ax[r,i]; x0=X0[k](z); hh=[]
        for n,P,col in S:
            for p,q in cut(P,z):
                if min(p[0],q[0])<x0+45 and max(p[0],q[0])>x0-45: a.plot([p[0],q[0]],[p[1],q[1]],col,lw=1.2); hh+= [v[1] for v in (p,q) if abs(v[0]-x0)<30]
        t=max(hh) if hh else 960; a.set_xlim(x0-22,x0+22); a.set_ylim(t-30,t+4); a.set_aspect('equal'); a.set_title(f'{k} z={z}'); a.grid(alpha=.4); a.set_xticks(np.arange(int(x0)-20,int(x0)+21,4)); a.tick_params(labelsize=7)
plt.tight_layout(); plt.savefig('gapq.png',dpi=75)
