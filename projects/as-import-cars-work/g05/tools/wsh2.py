# варианты сглаживания: полосы отражения рядом
import numpy as np, car, exmir as E, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c=car.Car(); L=[eval(a) for a in sys.argv[2:]]; fig,ax=plt.subplots(2,len(L),figsize=(10*len(L),13)); U,V=np.meshgrid(np.linspace(-88,222,1100),np.linspace(-12,165,700)); v=np.array([-.25,.12,1.]); v/=np.linalg.norm(v)
for i,(hi,lo,u0,u1) in enumerate(L):
    E.Shell.hi,E.Shell.lo,E.Shell.u0,E.Shell.u1=hi,lo,u0,u1; lam,rob=(hi,lo),(u0,u1); s=E.Shell(c); q=np.abs(s.res); k=np.argsort(-q)[:5]; print([(round(float(s.res[m]),2),s.A[m,:3].tolist()) for m in k]); N=s.N(U,V); rf=2*(N@v)[...,None]*N-v; el=np.degrees(np.arcsin(np.clip(rf[...,1],-1,1))); az=np.degrees(np.arctan2(rf[...,0],rf[...,2]))
    for j,q in enumerate((el,az)): ax[j,i].pcolormesh(U,V,(np.sin(np.radians(q*18))>0).astype(float),cmap='gray',shading='auto',rasterized=True); ax[j,i].set_aspect('equal'); ax[j,i].set_title(f'lam {lam} rob {rob} сред {np.abs(s.res).mean():.2f} макс {np.abs(s.res).max():.2f}')
    P=s.P(np.linspace(-80,170,26),s.cr(np.linspace(-80,170,26))); print(lam,rob,'грань z-прямая макс',np.abs(P[:,1]-(1244.4+.0165*(P[:,0]-925)))[2:20].max().round(2),'w по u',np.c_[P[:,0],P[:,2]].round(1).tolist()[::3])
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=52)
