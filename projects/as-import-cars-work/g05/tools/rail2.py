# один профиль рейлинга на все сечения: ход и крен из BMW, сглаженные сплайнами
import numpy as np, car, sys, json, lib as L
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import UnivariateSpline; from scipy.spatial import cKDTree; from scipy.optimize import least_squares
from rail1 import cut
c=car.Car()
RAIL=np.array([(-28.8,-41),(-23.4,-17.4),(-17.7,-11.9),(-17.7,-10.3),(-21.0,-9.2),(-22.4,-10.8),(-23.4,-7.0),(-22.6,-2.6),(-11,-1.0),(-.2,.0),(1.6,-3.2),(-3.3,-14.5),(-1.4,-41)],float); RR=[0,.9,.8,.8,.5,.4,3.,1.5,20,1.6,2.4,4.,0]
BASE=np.array([(-29.3,-46),(-28.7,-33.6),(-.4,-29.1),(3.2,-46)],float); RB=[0,.8,.8,0]
def dense(p,r,st=.25):
    q=[p[0]]
    for i in range(1,len(p)-1):
        A,B,C=p[i-1],p[i],p[i+1]; u=(A-B)/np.linalg.norm(A-B); v=(C-B)/np.linalg.norm(C-B); an=np.arccos(np.clip(u@v,-1,1)); d=min(r[i]/np.tan(an/2),.48*np.linalg.norm(A-B),.48*np.linalg.norm(C-B)); t=np.linspace(0,1,9)[:,None]; q+=list((1-t)**2*(B+u*d)+2*t*(1-t)*B+t*t*(B+v*d))
    q.append(p[-1]); q=np.array(q); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=np.arange(0,s[-1],st); return np.c_[np.interp(n,s,q[:,0]),np.interp(n,s,q[:,1])]
def frames(o,ph):
    """ход o (n,3) + крен ph -> оси сечения"""
    t=np.gradient(o,o[:,0],axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; a=np.array([0,1.,0])-t*t[:,1:2]; a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(t,a); b*=np.sign(b[:,2:3]); cs,sn=np.cos(ph)[:,None],np.sin(ph)[:,None]; return t,a*cs+b*sn,b*cs-a*sn
def fit(P,prof,r,xs,o,it=5,s=(.12,.12,.004),win=None,use=None):
    D=dense(prof,r); T=cKDTree(D); ph=np.zeros(len(xs)); 
    for k in range(it):
        t,a,b=frames(o,ph); R=np.zeros((len(xs),3)); er=np.full(len(xs),np.nan); w=np.ones(len(xs)); keep=[]
        for i,x in enumerate(xs):
            S=cut(P,o[i],t[i])
            if not len(S): w[i]=0; continue
            n=np.maximum(1,np.ceil(np.linalg.norm(S[:,1]-S[:,0],axis=1)/.4)).astype(int); q=np.concatenate([S[j,0]+(S[j,1]-S[j,0])*((np.arange(n[j])+.5)/n[j])[:,None] for j in range(len(S))]); q=np.c_[(q-o[i])@a[i],(q-o[i])@b[i]]
            q=q[(np.abs(q[:,0]+13)<30)&(np.abs(q[:,1]+17)<32)]
            if use: q=q[use(q)]
            if len(q)<12: w[i]=0; continue
            def g(z): cs,sn=np.cos(z[2]),np.sin(z[2]); y=(q-z[:2])@np.array([[cs,-sn],[sn,cs]]); d,j=T.query(y); return (y-D[j]).ravel()
            z=np.zeros(3)
            for _ in range(3): z=least_squares(g,z,loss='soft_l1',f_scale=.5,x_scale=[1,1,.05]).x
            R[i]=z; er[i]=np.sqrt((g(z)**2).reshape(-1,2).sum(1).mean()); keep.append((x,q,z)); w[i]=min(1.,len(q)/60.)
        O=o+a*R[:,:1]+b*R[:,1:2]; q=ph+R[:,2]; g=w>0; W=w[g]; sm=lambda v,s: UnivariateSpline(xs[g],v[g],w=W,k=4,s=g.sum()*s*s)(xs)
        # смещение вдоль плоскости меняет x: пересчитываем в функцию от x
        ox=O[:,0]; j=np.argsort(ox); f=lambda v: np.interp(xs,ox[j],v[j]); on=np.c_[xs,f(O[:,1]),f(O[:,2])]; o2=np.c_[xs,sm(on[:,1],s[0]),sm(on[:,2],s[1])]; ph2=sm(q,s[2]); print(k,'сдвиг',np.abs(R).max(0).round(2),'невязка сечений мм',np.nanmedian(er).round(3),np.nanmax(er).round(2),'сглаживание',np.abs(on-o2)[g].max(0).round(2),flush=True); o,ph=o2,ph2
    return o,ph,keep,er
if __name__=='__main__':
    P=np.asarray(c.raw(373)['P'],float)*1e3; xs=np.arange(1226,3231,8.); from rail1 import fy,fz
    o=np.c_[xs,fy(xs),fz(xs)]; o,ph,keep,er=fit(P,RAIL,RR,xs,o); np.save('rail-fit.npy',np.c_[o,ph])
    for i in range(0,len(xs),25): print(int(xs[i]),o[i].round(2).tolist(),round(np.degrees(ph[i]),2),'невязка',round(er[i],2))
    f,ax=plt.subplots(1,3,figsize=(27,14)); D=dense(RAIL,RR)
    for A,(u,v) in zip(ax,((1226,1480),(1480,2950),(2950,3232))):
        for x,q,z in keep:
            if u<=x<v: cs,sn=np.cos(z[2]),np.sin(z[2]); y=(q-z[:2])@np.array([[cs,-sn],[sn,cs]]); A.plot(y[:,0],y[:,1],'.',ms=1.5,alpha=.5)
        A.plot(D[:,0],D[:,1],'k-',lw=1.2); A.set_aspect('equal'); A.set_xlim(-32,5); A.set_ylim(-42,3); A.grid(alpha=.4); A.set_title(f'{u}..{v}'); A.xaxis.set_major_locator(plt.MultipleLocator(2)); A.yaxis.set_major_locator(plt.MultipleLocator(2))
    plt.tight_layout(); plt.savefig('s2.png',dpi=65)
