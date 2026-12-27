# поперечный разрез сырых деталей BMW плоскостью x=const: python cutx.py <выход> "y0,y1,z0,z1" x1,x2,... <номера|all> [k сглаживания]
import sys, numpy as np, car, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c=car.Car(); y0,y1,z0,z1=map(float,sys.argv[2].split(',')); xs=sys.argv[3].split(',')
J=json.load(open('parts.json')); ids=[]
if sys.argv[4]=='all': ids=[int(k) for k,v in J.items() if all(v['lo'][i]<b and v['hi'][i]>a_ for i,a_,b in zip([q for q in range(3) if q!=('xyz'.index(xs[0][0]) if xs[0][0] in 'xyz' else 0)],(y0,z0),(y1,z1)))]
else:
    for a in sys.argv[4].split(','): 
        if '-' in a[1:]: p,q=a.split('-'); ids+=range(int(p),int(q)+1)
        else: ids.append(int(a))
k=int(sys.argv[5]) if len(sys.argv)>5 else 0
f,ax=plt.subplots(1,len(xs),figsize=(8*len(xs),8*(z1-z0)/(y1-y0)+.6)); ax=np.atleast_1d(ax); cm=plt.get_cmap('tab20')
G={}
for n in ids:
    v=J[str(n)]
    try: G[n]=np.asarray((c.smooth(n,k=k) if k else c.raw(n))['P'],float)
    except Exception as e: print(n,e)
for a,xx in zip(ax,xs):
    m=0; A='xyz'.index(xx[0]) if xx[0] in 'xyz' else 0; x=float(xx[1:] if xx[0] in 'xyz' else xx); U=[i for i in range(3) if i!=A]
    for n,P in G.items():
        d=P[:,:,A]-x; t=(d.min(1)<0)&(d.max(1)>=0)
        if not t.any(): continue
        Q,D=P[t],d[t]; S=[]
        for p,e in zip(Q,D):
            pts=[p[i]+(p[j]-p[i])*(e[i]/(e[i]-e[j])) for i,j in ((0,1),(1,2),(2,0)) if (e[i]<0)!=(e[j]<0)]
            if len(pts)==2: S.append(pts)
        if not S: continue
        S=np.array(S)[:,:,U]; ok=((S[:,:,0]>y0)&(S[:,:,0]<y1)&(S[:,:,1]>z0)&(S[:,:,1]<z1)).any(1); S=S[ok]
        if not len(S): continue
        col=cm(m%20); m+=1
        for s in S: a.plot(s[:,0]*1e3,s[:,1]*1e3,color=col,lw=1.6)
        q=S.reshape(-1,2); i=np.argmin(np.abs(q-q.mean(0)).sum(1)); a.text(q[i,0]*1e3,q[i,1]*1e3,str(n),color=col,fontsize=11,weight='bold')
    a.set_xlim(y0*1e3,y1*1e3); a.set_ylim(z0*1e3,z1*1e3); a.set_aspect('equal'); a.set_title(xx); a.grid(alpha=.3); a.xaxis.set_major_locator(plt.MultipleLocator(10)); a.yaxis.set_major_locator(plt.MultipleLocator(10)); a.tick_params(labelsize=7)
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=80)
