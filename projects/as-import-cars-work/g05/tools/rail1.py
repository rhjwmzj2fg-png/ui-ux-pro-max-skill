# сечения рейлинга BMW плоскостями поперёк его хода; оси в сечении: a внутрь машины, b вверх поперёк хода
import numpy as np, car, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import UnivariateSpline
c=car.Car(); P=np.asarray(c.raw(373)['P'],float)*1e3; B=np.asarray(c.raw(1032)['P'],float)*1e3; S8=np.asarray(c.raw(408)['P'],float)*1e3; S9=np.asarray(c.raw(409)['P'],float)*1e3; S17=np.asarray(c.raw(817)['P'],float)*1e3
def cut(P,o,t):
    d=(P-o)@t; k=(d.min(1)<0)&(d.max(1)>=0); S=[]
    for p,e in zip(P[k],d[k]):
        q=[p[i]+(p[j]-p[i])*(e[i]/(e[i]-e[j])) for i,j in ((0,1),(1,2),(2,0)) if (e[i]<0)!=(e[j]<0)]
        if len(q)==2: S.append(q)
    return np.array(S).reshape(-1,2,3)
# путь: верх (макс z) по сечениям x
xs=np.arange(1222,3236,6.); T=[]
for x in xs:
    s=cut(P,np.array([x,0,0]),np.array([1.,0,0])).reshape(-1,3); T.append(s[s[:,2].argmax()])
T=np.array(T); w=np.ones(len(T)); fy=UnivariateSpline(T[:,0],T[:,1],k=4,s=len(T)*.3**2); fz=UnivariateSpline(T[:,0],T[:,2],k=4,s=len(T)*.08**2)
print('отклонение пути y',np.abs(fy(xs)-T[:,1]).max().round(2),'z',np.abs(fz(xs)-T[:,2]).max().round(2))
def fr(x):
    o=np.array([x,fy(x),fz(x)]); t=np.array([1,fy.derivative()(x),fz.derivative()(x)]); t/=np.linalg.norm(t); a=np.array([0,1.,0]); a-=t*(a@t); a/=np.linalg.norm(a); b=np.cross(t,a); return o,t,a,b*np.sign(b[2])
if __name__=='__main__':
    X=[float(v) for v in sys.argv[2].split(',')]; f,ax=plt.subplots(2,(len(X)+1)//2,figsize=(6.2*((len(X)+1)//2),12.5)); 
    for A,x in zip(ax.ravel(),X):
        o,t,a,b=fr(x)
        for D,col,l in ((P,'k',1.6),(B,'tab:red',1.2),(S8,'tab:blue',1.2),(S9,'tab:green',1.2),(S17,'tab:orange',1.2)):
            s=cut(D,o,t)
            if not len(s): continue
            q=np.stack([(s-o)@a,(s-o)@b],-1); n=(np.abs(q[...,0])<45).all(1)&(np.abs(q[...,1])<60).all(1)
            for z in q[n]: A.plot(z[:,0],z[:,1],color=col,lw=l,marker='.',ms=3)
        A.set_xlim(-34,16); A.set_ylim(-44,6); A.set_aspect('equal'); A.grid(alpha=.35); A.set_title(f'x={x:.0f}'); A.xaxis.set_major_locator(plt.MultipleLocator(5)); A.yaxis.set_major_locator(plt.MultipleLocator(5)); A.tick_params(labelsize=7)
    plt.tight_layout(); plt.savefig(sys.argv[1],dpi=75)
