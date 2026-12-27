import numpy as np; from scipy.optimize import least_squares; from scipy.spatial import cKDTree
import lib as L
Z=np.load('flapv.npz'); A=Z['V578'][(Z['H578']<-1.5)&(Z['H578']>-2.7)][:,[0,2]]*1e3; B=Z['V415'][(Z['H415']<-1.8)&(Z['H415']>-7)][:,[0,2]]*1e3; S=Z['V415'][(Z['H415']>-.6)][:,[0,2]]*1e3
S=S[(S[:,0]>3002)&(S[:,0]<3258)&(S[:,1]>970)&(S[:,1]<1142)]; c0=np.array((3130.,1056.))
def out(p,n=1500):
    c=p[:8].reshape(4,2); r=np.abs(p[8:12]); b=p[12:16]; q=[]
    # стороны с лёгким прогибом: разбиваем каждую на 9 точек
    for i in range(4):
        u,v=c[i],c[(i+1)%4]; t=np.linspace(0,1,10)[:-1]; d=v-u; m=np.array((d[1],-d[0]))/np.linalg.norm(d); q+= [u+d*s+m*b[i]*4*s*(1-s) for s in t]
    R=np.full(len(q),0.); R[::9]=r; w=[]
    q=np.array(q); 
    # скругление только углов
    for i in range(4):
        k=i*9; a,o,e=q[k-1],q[k],q[k+1]; 
    from shapely.geometry import Polygon
    return q,r
def poly(p):
    c=p[:8].reshape(4,2); r=np.abs(p[8:12])+1; b=p[12:16]; P=[]
    for i in range(4):
        o=c[i]; a=c[i-1]; e=c[(i+1)%4]; ua=(a-o)/np.linalg.norm(a-o); ue=(e-o)/np.linalg.norm(e-o); th=np.arccos(np.clip(ua@ue,-1,1)); t=r[i]/np.tan(th/2); w=(ua+ue); w/=np.linalg.norm(w); C=o+w*r[i]/np.sin(th/2); s0=o+ua*t; s1=o+ue*t; a0=np.arctan2(*(s0-C)[::-1]); a1=np.arctan2(*(s1-C)[::-1]); d=(a1-a0+np.pi)%(2*np.pi)-np.pi
        arc=[C+r[i]*np.array((np.cos(a0+d*k/14),np.sin(a0+d*k/14))) for k in range(15)]; P.append((s0,s1,arc))
    q=[]
    for i in range(4):
        q+=P[i][2]; u,v=P[i][1],P[(i+1)%4][0]; d=v-u; m=np.array((d[1],-d[0]))/np.linalg.norm(d); q+=[u+d*s+m*b[i]*4*s*(1-s) for s in np.linspace(0,1,20)[1:-1]]
    return np.array(q)
def sd(q,X):
    n=len(q); a=q; b=np.roll(q,-1,0); d=b-a; t=np.clip(((X[:,None]-a)*d).sum(2)/(d*d).sum(1),0,1); f=a+t[...,None]*d; D=np.linalg.norm(X[:,None]-f,axis=2); j=D.argmin(1); dd=D[np.arange(len(X)),j]
    from matplotlib.path import Path
    return dd*np.where(Path(q).contains_points(X),-1,1)
def fit(X,p0,off=0):
    w=np.ones(len(X)); r=least_squares(lambda p: np.r_[sd(poly(p),X)-off,p[12:]*.02],p0,loss='soft_l1',f_scale=.3,max_nfev=60); return r.x,sd(poly(r.x),X)-off
p0=np.r_[3011,976,3250,987,3250.5,1137,3011,1123,25,20,20,25,0,0,0,0, 3.1,5.0].astype(float)
S=S[Z['H415'][Z['H415']>-.6][:0].size:] if False else S
def res(p):
    q=poly(p); return np.r_[sd(q,A), .8*(sd(q,S)-p[17]), .35*(sd(q,B)-p[16]), p[12:16]*.03]
r=least_squares(res,p0,loss='soft_l1',f_scale=.4,max_nfev=80); p=r.x
print('контур',p.round(2).tolist()); ea,es,eb=sd(poly(p),A),sd(poly(p),S)-p[17],sd(poly(p),B)-p[16]
for n,e in (('створка',ea),('начало скругления',es),('стенка',eb)): print(n,len(e),'медиана |e| %.2f 80%% %.2f 95%% %.2f'%tuple(np.percentile(abs(e),[50,80,95])))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
q=poly(p); f,a=plt.subplots(1,3,figsize=(22,8))
for i,(x0,x1,z0,z1) in zip(a,((2995,3268,960,1155),(3003,3040,1095,1143),(3222,3262,1100,1143))):
    i.plot(*np.r_[q,q[:1]].T,'k-',lw=1); i.plot(*A.T,'b^',ms=4); i.plot(*B.T,'ro',ms=4); i.plot(*S.T,'g.',ms=5); i.set_xlim(x0,x1); i.set_ylim(z0,z1); i.set_aspect('equal'); i.grid(alpha=.3)
f.savefig('r1.png',dpi=62,bbox_inches='tight')
