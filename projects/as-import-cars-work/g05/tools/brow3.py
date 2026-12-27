import numpy as np, car, asm, lib as L
from scipy.interpolate import CubicSpline as CS, UnivariateSpline as US
c=car.Car(); S=lambda n:np.asarray(asm.smooth(c,(n,),4,True)['P'],float)*1e3; R,G,F=S(409),S(1268),S(817); R=R[R[:,:,0].min(1)<1300]; G=G[G[:,:,2].max(1)>1540]
def cut(P,o,t):
    d=(P-o)@t; m=(d.min(1)<0)&(d.max(1)>0); out=[]
    for q,e in zip(P[m],d[m]):
        z=[]
        for i in range(3):
            j=(i+1)%3
            if e[i]*e[j]<0: z.append(q[i]+(q[j]-q[i])*e[i]/(e[i]-e[j]))
        if len(z)==2: out.append(z)
    return np.array(out)
# передняя стенка: самая передняя точка крыши по y
ys=-np.array([0,40,80,120,160,200,240,280,320,360,400,440,480,510,540,560,575,590,600,608,614,618,621,623]); W=[]
for y in ys:
    q=cut(R,np.array([0,y-.01,0]),np.array([0,1.,0])).reshape(-1,3); W.append(q[q[:,0].argmin()])
W=np.array(W); wx=CS(-ys,W[:,0]); print('  y | гребень (x,z) | стекло: край верх (a,b), край низ (a,b) | стенка a на b=-2,-4,-8,-11')
from matplotlib import pyplot as plt
fig,ax=plt.subplots(3,4,figsize=(20,12)); k=0; T=[]
for y in ys:
    s=wx(-y,1); t=np.array([-s,1,0.]); t/=np.linalg.norm(t); n=np.array([1,s,0.]); n/=np.linalg.norm(n); o=np.array([wx(-y),y,0.]); r,g,f=(cut(P,o,t) for P in (R,G,F)); pr=lambda q:np.stack([(q-o)@n,q[...,2]],-1); a=pr(r); b=pr(g) if len(g) else np.zeros((0,2,2)); a=a[(np.abs(a[...,0])<30).all(1)]; b=b[(np.abs(b[...,0])<30).all(1)]
    # гребень: точка верхней поверхности, где касательная 45 град
    m=a.reshape(-1,2); sl=np.abs(np.arctan2(a[:,1,1]-a[:,0,1],a[:,1,0]-a[:,0,0])); 
    top=[max([p[0][1]+(p[1][1]-p[0][1])*(x-p[0][0])/(p[1][0]-p[0][0]) for p in a if min(p[0][0],p[1][0])<=x<=max(p[0][0],p[1][0]) and abs(p[0][0]-p[1][0])>1e-6] or [np.nan]) for x in (2.,3,5,9)]
    e=b.reshape(-1,2); e=e[e[:,0]>e[:,0].max()-3.] if len(e) else e; hi=e[e[:,1].argmax()] if len(e) else (np.nan,np.nan); lo=e[e[:,1].argmin()] if len(e) else (np.nan,np.nan); wl=[min([p[0][0]+(p[1][0]-p[0][0])*(top[0]+d-p[0][1])/(p[1][1]-p[0][1]) for p in a if min(p[0][1],p[1][1])<=top[0]+d<=max(p[0][1],p[1][1]) and abs(p[0][1]-p[1][1])>1e-6] or [np.nan]) for d in (-1,-2,-4,-8,-11)]
    T.append((y,o[0],*top,*hi,*lo,*wl)); print('%5d x %.1f | верх при a=2,3,5,9: %.1f %.1f %.1f %.1f | стекло верх (%.1f,%.1f) низ (%.1f,%.1f) | стенка %s'%(y,o[0],*top,*hi,*lo,' '.join('%.1f'%v for v in wl)))
    if y in (0,-200,-400,-480,-540,-575,-590,-600,-608,-614,-618,-621):
        q=ax.flat[k]; k+=1; q.set_title(str(y)); [q.plot(p[:,0],p[:,1],'b-',lw=.8) for p in a]; [q.plot(p[:,0],p[:,1],'g-',lw=.8) for p in b]; h=pr(f) if len(f) else []; [q.plot(p[:,0],p[:,1],'m-',lw=.8) for p in h if (np.abs(p[:,0])<30).all()]; q.set_aspect('equal'); q.set_xlim(-14,16); q.set_ylim(top[0]-18,top[0]+8); q.grid(alpha=.4)
plt.tight_layout(); plt.savefig('r2.png',dpi=70); np.save('brow.npy',np.array(T))
