# сетка BMW вокруг точки: python rawq.py <деталь> "(глаз)" "(цель)" фокус w h x0,y0,x1,y1 <выход>
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L, geo
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
A=sys.argv; c=car.Car(); D=c.raw(*[int(v) for v in A[1].split(',')],mend=False); E=geo.mend(D); w,V=geo.weld(D['P'],2e-5); ch=(np.abs(L.unit(D['N'])-E['N']).max((1,2))>1e-3)
eye,tgt=[np.array(eval(q),float) for q in A[2:4]]; fo=float(A[4]); W,H=int(A[5]),int(A[6]); x0,y0,x1,y1=[float(v) for v in A[7].split(',')]
f=L.unit(tgt-eye); r=L.unit(np.cross(f,[0,0,1])); u=np.cross(r,f); v=V-eye; d=v@f; q=np.c_[v@r/d,v@u/d]*fo/36*max(W,H); q[:,0]+=W/2; q[:,1]=H/2-q[:,1]; t=q[w]
m=(t[...,0].min(1)<x1)&(t[...,0].max(1)>x0)&(t[...,1].min(1)<y1)&(t[...,1].max(1)>y0)&(d[w].min(1)>.1); n=L.unit(np.cross(V[w][:,1]-V[w][:,0],V[w][:,2]-V[w][:,0])); s=np.sign((n*D['N'].sum(1)).sum(1)); n*=s[:,None]; face=((eye-V[w].mean(1))*n).sum(1)>0
k=np.nonzero(m)[0]; k=k[np.argsort(-d[w[k]].mean(1))]; sc=1600/(x1-x0); fig=plt.figure(figsize=(16,16*(y1-y0)/(x1-x0)),dpi=100); ax=fig.add_axes([0,0,1,1]); sh=np.clip(.35+.65*(n[k]@L.unit(np.array([-.5,-.5,.6]))),0,1); col=np.stack([sh,sh*.85,sh*.8,np.ones(len(k))],1); col[~face[k]]=[.6,.6,1,1]; col[ch[k]&face[k]]=[1,.7,.2,1]
ax.add_collection(PolyCollection(t[k],facecolors=col,edgecolors='k',linewidths=.6)); vis=[i for i in np.unique(w[k[face[k]]]) if x0<q[i,0]<x1 and y0<q[i,1]<y1]
for i in vis: ax.text(q[i,0],q[i,1],str(i),fontsize=10,color='b')
ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); fig.savefig(A[8])
for i in vis[:60]: print(i,V[i].round(4),q[i].round(0))
