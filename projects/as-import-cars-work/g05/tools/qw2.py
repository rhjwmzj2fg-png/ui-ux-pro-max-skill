# канал между рамкой заднего бокового стекла 371 и краской 408: ширина и высоты вдоль рамки
import numpy as np, car, lib as L, asm
c=car.Car(); D=c.raw(371); B=sorted(L.borders(D,2e-5),key=lambda b:-len(b[0])); p=np.asarray(B[0][0]); p=p[:-1] if np.linalg.norm(p[0]-p[-1])<1e-5 else p
g=L.resample(np.r_[p,p[:1]],.012,closed=False); u=lambda v: v/np.linalg.norm(v,axis=-1,keepdims=True)
SK={n:L.Skin(c.smooth(n,k=3)) for n in (371,1034,508)}; SK[408]=L.Skin(asm.smooth(c,(408,),4,True))
T=u(np.gradient(g,axis=0)); cen=g.mean(0); x=np.arange(-9,20.01,.5); out=[]
for q,t in zip(g,T):
    n=u(np.array([0,-1.,.42])); n=u(n-t*(n@t)); s=np.cross(n,t); s*=np.sign(s@(q-cen)); H={}
    for k,S in SK.items(): H[k]=np.array([(lambda r: np.nan if r is None else ((np.asarray(r)-q)@n)*1e3)(S.ray(q+(n*30+s*a)*1e-3,-n)[0]) for a in x])
    out.append([H[k] for k in (371,1034,508,408)])
O=np.array(out); np.savez('qw.npz',g=g,x=x,H=O)
for i in range(0,len(g),6):
    h=O[i]; f=np.isfinite(h[0])&(h[0]>-6); fr=x[f].max() if f.any() else np.nan; k=np.isfinite(h[3])&(h[3]>-6)&(x>0); pa=x[k].min() if k.any() else np.nan
    r=lambda a,b: '%.1f'%np.interp(a,x[np.isfinite(b)],b[np.isfinite(b)]) if np.isfinite(b).sum()>2 else '-'
    print(i,(g[i]*1e3).round(0).tolist(),'рамка до',fr,'h',r(fr-1,h[0]),'| краска от',pa,'h',r(pa+1,h[3]) if np.isfinite(pa) else '-','| резина: ',' '.join(r(a,h[1]) for a in (1,3,5,7,9)),'| 508:',' '.join(r(a,h[2]) for a in (3,7,11)))
