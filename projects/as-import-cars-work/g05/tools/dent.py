# карта вмятин: отклонение нормали и высоты сглаженной панели от местной гладкой поверхности (многочлен), python dent.py <номера> <ось взгляда x|y|z> a0,a1,b0,b1 <выход> [степень] [сетка мм]
import sys, numpy as np, car, asm, lib as L
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ids=tuple(int(v) for v in sys.argv[1].split(',')); ax='xyz'.index(sys.argv[2][-1]); sg=-1 if sys.argv[2][0]=='-' else 1; a0,a1,b0,b1=map(float,sys.argv[3].split(',')); deg=int(sys.argv[5]) if len(sys.argv)>5 else 5; st=float(sys.argv[6]) if len(sys.argv)>6 else 2.
U=[i for i in range(3) if i!=ax]; c=car.Car(); D=asm.smooth(c,ids,4,True); S=L.Skin(dict(P=D['P'],N=D['N']))
a,b=np.arange(a0,a1+.1,st),np.arange(b0,b1+.1,st); H=np.full((len(b),len(a)),np.nan); N=np.full((len(b),len(a),3),np.nan); d=np.zeros(3); d[ax]=-sg
for j,v in enumerate(b):
    for i,u in enumerate(a):
        o=np.zeros(3); o[U[0]]=u*1e-3; o[U[1]]=v*1e-3; o[ax]=sg*2.5; p,n=S.ray(o,d)
        if p is not None: H[j,i]=p[ax]*1e3; n=np.array(n); N[j,i]=n*np.sign(n[ax]*sg)
A,B=np.meshgrid(a,b); x,y=(A-a.mean())/(a1-a0)*2,(B-b.mean())/(b1-b0)*2; M=np.stack([x**i*y**j for i in range(deg+1) for j in range(deg+1-i)],-1); ok=np.isfinite(H); w=ok*1.
for _ in range(12): k=np.linalg.lstsq(M.reshape(-1,M.shape[-1])*w.reshape(-1,1),np.nan_to_num(H).ravel()*w.ravel(),rcond=None)[0]; e=np.nan_to_num(H-M@k); w=ok/(1+(e/.05)**2)
E=np.where(ok,H-M@k,np.nan); G=[]
for q in range(3):
    w=ok*1.
    for _ in range(12): kk=np.linalg.lstsq(M.reshape(-1,M.shape[-1])*w.reshape(-1,1),np.nan_to_num(N[...,q]).ravel()*w.ravel(),rcond=None)[0]; ee=np.nan_to_num(N[...,q]-M@kk); w=ok/(1+(ee/.004)**2)
    G.append(np.where(ok,N[...,q]-M@kk,np.nan))
T=np.degrees(np.linalg.norm(np.stack(G,-1),axis=-1)); R=c.raw(*ids); P=np.asarray(R['P'])*1e3
f,x_=plt.subplots(1,3,figsize=(24,8*(b1-b0)/(a1-a0)+1.2))
for g,Q,t,cm,v in ((x_[0],E,'высота, мм','RdBu',(-.3,.3)),(x_[1],T,'отклонение нормали, град','magma',(0,3)),(x_[2],np.degrees(np.where(np.isfinite(G[U[1]]),G[U[1]],np.nan)),'нормаль вверх, град','RdBu',(-2,2))):
    m=g.imshow(Q*(sg if t[0]=='в' else 1),extent=(a0,a1,b0,b1),origin='lower',cmap=cm,vmin=v[0],vmax=v[1],aspect='equal'); f.colorbar(m,ax=g); g.set_title(t)
    k=((P[...,U[0]].min(1)<a1)&(P[...,U[0]].max(1)>a0)&(P[...,U[1]].min(1)<b1)&(P[...,U[1]].max(1)>b0)); Z=np.concatenate([P[k],P[k][:,:1]],1); g.plot(Z[...,U[0]].T,Z[...,U[1]].T,color='g',lw=.5); g.set_xlim(a0,a1); g.set_ylim(b0,b1)
plt.tight_layout(); plt.savefig(sys.argv[4],dpi=60); print('макс высота %.2f мм, норм 99%% %.2f, макс %.2f град'%(np.nanmax(np.abs(E)),np.nanpercentile(T,99),np.nanmax(T)))
