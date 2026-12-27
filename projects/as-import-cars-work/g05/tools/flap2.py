import numpy as np, car, asm, lib as L
c=car.Car(); plain=lambda q: dict(P=np.asarray(q['P'],float),N=np.asarray(q['N'],float),uv=np.zeros(np.shape(q['P'])[:-1]+(2,)))
S=L.mirror(plain(asm.smooth(c,(408,),4,True))); sk=L.Skin(dict(S))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,a=plt.subplots(1,3,figsize=(24,9)); res={}
for n,mk in ((415,'o'),(578,'^')):
    V=np.unique(np.asarray(c.raw(n)['P']).reshape(-1,3).round(6),axis=0); V=V[(V[:,0]>2.99)&(V[:,0]<3.27)&(V[:,2]>.955)&(V[:,2]<1.16)]
    H=[]
    for p in V:
        q,nn=sk.near(p); H.append(float((p-np.asarray(q).ravel())@np.asarray(nn).ravel())*1e3)
    H=np.array(H); res[n]=(V,H); print(n,len(V),'высоты',np.percentile(H,[0,10,50,90,100]).round(2))
    for q,(x0,x1,z0,z1) in zip(a,((2995,3268,960,1155),(3003,3040,1095,1143),(3222,3262,1100,1143))):
        s=q.scatter(V[:,0]*1e3,V[:,2]*1e3,c=H,cmap='turbo',vmin=-4,vmax=.5,marker=mk,s=22); q.set_xlim(x0,x1); q.set_ylim(z0,z1); q.grid(alpha=.3)
        if q is not a[0]:
            for v,h in zip(V*1e3,H):
                if x0<v[0]<x1 and z0<v[2]<z1: q.text(v[0],v[2],'%.1f'%h,fontsize=6)
f.savefig('r1.png',dpi=62,bbox_inches='tight'); np.savez('flapv.npz',V415=res[415][0],H415=res[415][1],V578=res[578][0],H578=res[578][1])
