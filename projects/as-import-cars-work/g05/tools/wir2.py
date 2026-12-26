import numpy as np
P=np.load('wir.npy'); G={-500:[179,157,134,110,86,61,38,14,-11,-35,-60,-83,-107,-132,-155]}
cur=dict(enumerate(G[-500])); T={i:[(-500,v)] for i,v in cur.items()}
for sgn,us in ((1,range(-490,430,10)),(-1,range(-510,-570,-10))):
    last=dict(cur); prev={i:-.05 for i in cur}
    for u in us:
        q=P[P[:,0]==u][:,1]
        for i in last:
            if len(q)==0: continue
            g=last[i]; j=np.argmin(abs(q-g)); 
            if abs(q[j]-g)<4.5: T[i].append((u,q[j])); last[i]=.5*(g)+.5*q[j]
for i,L in T.items():
    a=np.array(L); x=a[:,0]/500; A=np.stack([np.ones_like(x),x,x**2,x**4],-1); w=np.ones(len(a))
    for _ in range(12): s=np.linalg.lstsq(A*w[:,None],a[:,1]*w,rcond=None)[0]; e=A@s-a[:,1]; w=1/np.sqrt(1+(e/1.)**2)
    print(i+1,len(a),'u %d..%d'%(a[:,0].min(),a[:,0].max()),np.round(s,2),'ско %.2f'%np.sqrt(np.mean((w*e)**2)))
