import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline; from scipy.optimize import least_squares; from scipy.spatial import cKDTree
from rail2 import frames, dense, c
PR=np.array([(-28.8,-41),(-23.15,-17.0),(-19.3,-13.9),(-17.55,-11.2),(-17.45,-10.0),(-19.2,-9.4),(-21.3,-8.9),(-22.7,-7.4),(-23.35,-5.0),(-22.9,-3.0),(-21.4,-2.0),(-19.1,-1.6),(-11,-.5),(-3.6,.35),(-.6,.4),(.9,-.6),(1.75,-2.6),(.9,-4.7),(-.6,-6.9),(-2.6,-10.8),(-3.15,-14.3),(-1.4,-41)],float)
RR=[0,.7,3.,.8,.6,1.,1.2,1.2,1.2,1.,1.,2.,20,3,1.5,1.2,1.2,3,4,4,3,0]
V=np.unique(np.round(np.asarray(c.raw(373)['P'],float).reshape(-1,3)*1e3,2),axis=0)
K=np.array([1218,1240,1265,1300,1350,1420,1520,1680,1860,2040,2220,2400,2580,2760,2920,3030,3100,3150,3195,3245.]); X=np.arange(1214,3250,1.5)
F=np.load('rail-fit.npy'); f0=CubicSpline(F[:,0],F[:,1:4]); z0=np.r_[f0(K)[:,0],f0(K)[:,1],f0(K)[:,2]*30]
def path(z): n=len(K); o=np.c_[X,CubicSpline(K,z[:n],bc_type='natural')(X),CubicSpline(K,z[n:2*n],bc_type='natural')(X)]; ph=CubicSpline(K,z[2*n:]/30,bc_type='natural')(X); return o,ph
def loc(z,P=V):
    o,ph=path(z); t,a,b=frames(o,ph); d=((P[:,None]-o[None])*t[None]).sum(-1); s=np.sign(d); i=np.clip((s>0).sum(1),1,len(X)-1); r=np.arange(len(P)); u=d[r,i-1]/(d[r,i-1]-d[r,i]+1e-12); u=np.clip(u,0,1)[:,None]; O=o[i-1]*(1-u)+o[i]*u; A=a[i-1]*(1-u)+a[i]*u; B=b[i-1]*(1-u)+b[i]*u; return np.c_[((P-O)*A).sum(1),((P-O)*B).sum(1)],O[:,0]
WZ,WR=.09,.25
def run(z,prof,it=3):
    D=dense(prof,RR,.15); T=cKDTree(D); L3=np.diff(np.eye(len(K)),3,axis=0)
    def g(z): q,x=loc(z); d,j=T.query(q); n=len(K); cz=CubicSpline(K,z[:n],bc_type='natural')(K,2)*1e3; cy=CubicSpline(K,z[n:2*n],bc_type='natural')(K,2)*1e3; reg=np.r_[(z[2*n:]-z0[2*n:].mean())*.02,np.diff(cz)[1:-1]*WZ,np.diff(cy)[1:-1]*WZ,np.diff(z[2*n:])*WR]; return np.r_[np.minimum(d,4),reg]
    for _ in range(it): s=least_squares(g,z,loss='soft_l1',f_scale=.15,diff_step=1e-6,x_scale=1.,max_nfev=12); z=s.x
    q,x=loc(z); d,_=T.query(q); return z,q,x,d
if __name__=='__main__':
    z,q,x,d=run(z0,PR,2); print('невязка вершин: медиана',np.median(d).round(3),'95%',np.percentile(d,95).round(2),'макс',d.max().round(2)); np.save('rail-z.npy',z)
    o,ph=path(z); print('крен град',np.degrees(ph[::150]).round(2)); D=dense(PR,RR)
    f,ax=plt.subplots(1,2,figsize=(27,14)); s=ax[0].scatter(q[:,0],q[:,1],c=x,s=10,cmap='turbo'); ax[0].plot(D[:,0],D[:,1],'k-',lw=.8); ax[0].set_xlim(-25,3); ax[0].set_ylim(-19,2); ax[0].set_aspect('equal'); ax[0].grid(alpha=.4); ax[0].xaxis.set_major_locator(plt.MultipleLocator(1)); ax[0].yaxis.set_major_locator(plt.MultipleLocator(1))
    ax[1].plot(X,np.gradient(np.gradient(o[:,2],X),X)*1e3,label='кривизна z, 1/м'); ax[1].plot(X,np.gradient(np.gradient(o[:,1],X),X)*1e3,label='кривизна y'); ax[1].plot(X,np.degrees(ph),label='крен, град'); ax[1].legend(); ax[1].grid(); ax[1].set_ylim(-6,8)
    plt.tight_layout(); plt.savefig('s2.png',dpi=60)
