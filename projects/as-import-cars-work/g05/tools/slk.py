# где sleek закрепляет вершины и как меняются нормали в пятне
import numpy as np, car, asm, inspect, re
geo=car.geo; src=inspect.getsource(geo.sleek).replace('R = dict(D); R[\'N\'] = X[F].astype(np.float32); return R',"R = dict(D); R['N'] = X[F].astype(np.float32); R['dbg'] = (F, fix, hv, hs, l4, n0, X, sh, h, kv); return R")
ns=dict(vars(geo)); exec(src.replace('def sleek','def sleekd'),ns)
c=car.Car(); D=c.smooth(408,k=4,strips=True); c1,cr,lm,nd=geo.SLEEK
R=ns['sleekd'](D,4,c1,cr,lm,nd); F,fix,hv,hs,l4,n0,X,sh,h,kv=R['dbg']; V=np.zeros((len(hv),3)); V[F.ravel()]=np.asarray(D['P']).reshape(-1,3)*1e3
q=(V[:,0]>3240)&(V[:,0]<3330)&(V[:,1]<-700)&(V[:,2]>1240)&(V[:,2]<1290); print('вершин',q.sum(),'закреплено',(fix&q).sum())
a=np.degrees(np.arccos(np.clip((n0*X).sum(1),-1,1))); i=np.nonzero(q)[0]; i=i[np.argsort(-a[i])][:12]
for j in i: print(V[j].round(1),'поворот %.2f°'%a[j],'h %.2f→%.2f мм'%(hv[j]*1e3,hs[j]*1e3),'закр' if fix[j] else '')
for j in np.nonzero(fix&q)[0][:20]: print('закреплена',V[j].round(1),n0[j].round(3))
t=(V[F][:,:,0].max(1)>3240)&(V[F][:,:,0].min(1)<3330)&(V[F][:,:,2].max(1)>1240)&(V[F][:,:,2].min(1)<1290)&(V[F][:,0,1]<-700); print('треуг.',t.sum(),'kv макс',kv[t].max().round(1),'h мин',h[t].min()*1e3)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection as PC
fig,ax=plt.subplots(1,3,figsize=(27,7)); k=(V[F][:,:,0].max(1)>3200)&(V[F][:,:,0].min(1)<3400)&(V[F][:,:,2].max(1)>1190)&(V[F][:,:,2].min(1)<1330)&(V[F][:,0,1]<-600)
for g,val,t in ((ax[0],(l4[F]**.25*1e3).mean(1),'длина сглаживания, мм'),(ax[1],a[F].mean(1),'поворот нормали сглаживанием, град'),(ax[2],kv,'кривизна, рад/м')):
    m=PC(V[F[k]][:,:,[0,2]],array=val[k],cmap='viridis',edgecolors='w',linewidths=.15); g.add_collection(m); g.set_xlim(3200,3400); g.set_ylim(1190,1330); g.set_aspect('equal'); fig.colorbar(m,ax=g); g.set_title(t)
plt.tight_layout(); plt.savefig('s1.png',dpi=55)
