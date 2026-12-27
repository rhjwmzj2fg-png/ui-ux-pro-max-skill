# две верхние кромки чёрной подложки 1032 и края краски 408/409 рядом с ней, в плоскостях поперёк хода рейлинга
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import rail4 as R; from rail2 import frames, c; from rail1 import cut
from scipy.interpolate import UnivariateSpline
z=np.load('rail-z.npy'); xs=np.r_[np.arange(1210,1300,5.),np.arange(1300,3100,20.),np.arange(3100,3244,5.)]
o0,ph0=R.path(z); f=lambda v: np.interp(xs,R.X,v); o=np.c_[xs,f(o0[:,1]),f(o0[:,2])]; t,a,b=frames(o,0*xs)
G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in (1032,408,409,418,817,563)}
def near(n,i,box=(-60,45,-75,30)):
    s=cut(G[n],o[i],t[i])
    if not len(s): return np.zeros((0,2,2))
    q=np.stack([(s-o[i])@a[i],(s-o[i])@b[i]],-1); k=((q[...,0]>box[0])&(q[...,0]<box[1])&(q[...,1]>box[2])&(q[...,1]<box[3])).all(1); return q[k]
T=[]
for i,x in enumerate(xs):
    q=near(1032,i).reshape(-1,2); r=[np.nan]*8
    if len(q): u=q[(-q[:,0]*.6+q[:,1]).argmax()]; v=q[(q[:,0]*.6+q[:,1]).argmax()]; r[:4]=[*u,*v]
    q=near(408,i).reshape(-1,2)
    if len(q): u=q[(q[:,0]*.8+q[:,1]).argmax()]; r[4:6]=u
    q=near(409,i).reshape(-1,2)
    if len(q): u=q[(-q[:,0]*.8+q[:,1]).argmax()]; r[6:8]=u
    T.append(r)
T=np.array(T); np.save('base-c.npy',np.c_[xs,T]); 
for i in range(0,len(xs),6): print(int(xs[i]),np.round(T[i],1).tolist())
f,ax=plt.subplots(2,1,figsize=(26,13)); n=['основание нар.','основание внутр.','408 край','409 край']
for k in range(4): ax[0].plot(xs,T[:,2*k],'.-',label=n[k]); ax[1].plot(xs,T[:,2*k+1],'.-',label=n[k])
for A in ax: A.grid(); A.legend()
plt.tight_layout(); plt.savefig('s3.png',dpi=60)
