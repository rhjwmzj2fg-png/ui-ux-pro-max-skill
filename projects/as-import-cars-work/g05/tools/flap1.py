import numpy as np, car, asm, lib as L
c=car.Car(); plain=lambda q: dict(P=np.asarray(q['P'],float),N=np.asarray(q['N'],float),uv=np.zeros(np.shape(q['P'])[:-1]+(2,)))
S=L.mirror(plain(asm.smooth(c,(408,),4,True))); sk=L.Skin(dict(S)); out={}
def h(P):
    r=[]
    for p in np.asarray(P):
        q,n=sk.near(p); q=np.asarray(q).ravel(); n=np.asarray(n).ravel(); r.append(float((p-q)@n)*1e3)
    return np.array(r)
for n in (415,578,1015,1016,1064):
    D=plain(asm.smooth(c,(n,),4,True)) if n in (415,578) else plain(c.raw(n)); bs=[b for b in sorted(L.borders(D,2e-5),key=lambda q:-len(q[0])) if (np.asarray(b[0])[:,0].min()>2.95)&(np.asarray(b[0])[:,0].max()<3.30)&(np.asarray(b[0])[:,2].min()>.94)&(np.asarray(b[0])[:,2].max()<1.17)]
    for i,b in enumerate(bs[:4]):
        P=np.asarray(b[0]); H=h(P[::max(1,len(P)//40)]); print(n,i,'точек',len(P),'x %.1f..%.1f z %.1f..%.1f'%(P[:,0].min()*1e3,P[:,0].max()*1e3,P[:,2].min()*1e3,P[:,2].max()*1e3),'над поверхностью левого %.2f..%.2f'%(H.min(),H.max())); out['%d_%d'%(n,i)]=P
np.savez('flap.npz',**out)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,a=plt.subplots(1,2,figsize=(17,8))
for k,P in out.items():
    for q in a: q.plot(P[:,0]*1e3,P[:,2]*1e3,'.-',ms=3,lw=.7,label=k)
a[0].legend(fontsize=7); a[0].axis('equal'); a[1].axis('equal'); a[1].set_xlim(3005,3075); a[1].set_ylim(1080,1150); f.savefig('r1.png',dpi=75)
