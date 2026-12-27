import numpy as np, rail4 as R; from rail2 import frames, c; from scipy.interpolate import UnivariateSpline as US, CubicSpline
z=np.load('rail-z.npy'); n=len(R.K); print('K =',R.K.tolist()); print('RY =',z[:n].round(2).tolist()); print('RZ =',z[n:2*n].round(2).tolist()); print('RO =',np.degrees(z[2*n:]/30).round(2).tolist())
o0,_=R.path(z); T=np.load('base-c.npy'); xs=T[:,0]; f=lambda v: np.interp(xs,R.X,v); o=np.c_[xs,f(o0[:,1]),f(o0[:,2])]; t,a,b=frames(o,0*xs)
KB=np.array([1208,1230,1260,1295,1340,1390,1450,1540,1700,1900,2150,2400,2650,2850,2990,3070,3130,3180,3220,3246.]); print('KB =',KB.tolist())
for k,nm in enumerate(('OUTB','INB','E8','E9')):
    P=o+a*T[:,1+2*k][:,None]+b*T[:,2+2*k][:,None]; ok=(xs>1213)&(xs<3242)&np.isfinite(P).all(1); P=P[ok]; P=P[np.argsort(P[:,0])]
    w=np.where((P[:,0]<1300)|(P[:,0]>3100),.7,1.); r=[]
    for j,s in ((1,.22),(2,.10)): g=US(P[:,0],P[:,j],w=w,k=4,s=(w>0).sum()*s*s); v=g(KB); h=CubicSpline(KB,v)(P[:,0]); r.append((v,np.abs(h-P[:,j]).max(),np.median(np.abs(h-P[:,j]))))
    print(nm,'=',[tuple(x) for x in np.c_[r[0][0],r[1][0]].round(2).tolist()],'# откл y',round(r[0][1],2),round(r[0][2],3),'z',round(r[1][1],2),round(r[1][2],3))
V=lambda n: np.unique(np.round(np.asarray(c.raw(n)['P'],float).reshape(-1,3)*1e3,1),axis=0)
v=V(1032); print('подложка перёд',v[v[:,0]<1226].tolist()); print('зад',v[v[:,0]>3226].tolist()); v=V(817); print('817 верх',v[v[:,0]>1185].tolist()); v=V(373); print('рейлинг перёд',v[v[:,0]<1224].tolist(),'зад',v[v[:,0]>3230].tolist())
