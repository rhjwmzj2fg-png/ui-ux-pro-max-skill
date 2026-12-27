import numpy as np, car, geo
from rail1 import cut
c=car.Car(); G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in (1020,1093,1094,1091,1098,1088,1092,1095,1194,1196,1269)}
D=c.raw(1091); P=np.asarray(D['P'],float).reshape(-1,3); w,V=geo.weld(P,2e-5); T=w.reshape(-1,3)
# острова 1091
par=np.arange(len(V))
def f(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
for t in T:
    a,b,d=map(f,t); par[b]=a; par[f(d)]=a
r=np.array([f(t[0]) for t in T]); q=np.asarray(D['P'],float).reshape(-1,3,3)*1e3
for k in np.unique(r):
    m=q[r==k].reshape(-1,3); print('остров',k,(r==k).sum(),m.min(0).round(1),m.max(0).round(1))
K=[k for k in np.unique(r)]; isl={k:q[r==k] for k in K}
def ends(P,z):
    s=cut(P,np.array([0,0,z]),np.array([0,0,1.])); s=[e for e in s if e[:,1].max()<0]
    return np.concatenate(s)[:,:2]*[1,-1] if s else None
def gl(P,z,x):
    s=ends(P,z)
    if s is None: return np.nan
    i=np.argsort(s[:,0]); return np.interp(x,s[i,0],s[i,1])
print('z | 1020 перед: край низ, верх | стекло | 1093 зад | 1094 верх, низ | стекло')
for z in np.arange(1160,1625,30.):
    a=ends(G[1020],z); b=ends(G[1093],z); d=ends(G[1094],z); o=[int(z)]
    if a is not None: i=a[:,0].argmin(); u=a[a[:,0]<a[:,0].min()+8]; j=u[:,1].argmax(); o+=['1020',*a[i].round(1),*u[j].round(1),'ст',round(float(gl(G[1196],z,a[i,0]-4)),1)]
    if b is not None: i=b[:,0].argmax(); u=b[b[:,0]>b[:,0].max()-6]; j=u[:,1].argmax(); o+=['1093',*b[i].round(1),*u[j].round(1)]
    if d is not None: o+=['1094',*d[d[:,1].argmax()].round(1),*d[d[:,1].argmin()].round(1),'ст',round(float(gl(G[1194],z,d[:,0].max())),1)]
    print(*o)
print('перемычка: остров спереди (низ, верх) | панель перед, зад | 1098 верх, низ | стекло')
for z in np.arange(1190,1625,30.):
    o=[int(z)]
    for k in K:
        e=ends(isl[k],z)
        if e is None or len(isl[k])<20: continue
        o+=['|',k,*e[e[:,0].argmin()].round(1),*e[e[:,1].argmax()].round(1),*e[e[:,0].argmax()].round(1)]
    e=ends(G[1098],z)
    if e is not None: o+=['1098',*e[e[:,1].argmax()].round(1),*e[e[:,1].argmin()].round(1),'ст',round(float(gl(G[1194],z,e[:,0].max())),1)]
    print(*o)
print('C: 1095 перед низ, верх(макс h) | 1088 перед, зад | 1092 | стекла')
for z in np.arange(1205,1615,30.):
    o=[int(z)]
    e=ends(G[1095],z); p=ends(G[1088],z); u=ends(G[1092],z)
    if e is not None: o+=['1095',*e[e[:,1].argmax()].round(1)]
    if p is not None: o+=['1088',*p[p[:,0].argmin()].round(1),*p[p[:,0].argmax()].round(1)]
    if u is not None: o+=['1092',*u[u[:,0].argmin()].round(1),*u[u[:,0].argmax()].round(1)]
    o+=['ст',round(float(gl(G[1194],z,(e[:,0].min() if e is not None else 0))),1)]; print(*o)
