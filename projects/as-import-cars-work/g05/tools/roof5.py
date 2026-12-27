import numpy as np, car
from numpy.polynomial import chebyshev as Ch
from scipy.optimize import least_squares
c=car.Car()
def top(n):
    D=c.raw(n); P=np.asarray(D['P'],float).reshape(-1,3)*1e3; N=np.asarray(D['N'],float).reshape(-1,3); F=np.cross(np.asarray(D['P'])[:,1]-np.asarray(D['P'])[:,0],np.asarray(D['P'])[:,2]-np.asarray(D['P'])[:,0]); F/=np.linalg.norm(F,axis=1)[:,None]+1e-15; k=np.repeat(np.abs(F[:,2])>.9,3); return np.unique(np.round(P[k],2),axis=0)
A,B=top(1215),top(1214); print(len(A),len(B),A[:,2].min(),B[:,2].min())
bas=lambda x,y,dx,dy: np.stack([a*b for i,a in enumerate(Ch.chebvander((x-2005)/645.,dx).T) for j,b in enumerate(Ch.chebvander(y/450.,2*dy).T[::2])],-1)
for nm,q in (('перед',A),('зад',B),('оба',np.r_[A,B])):
    for dx,dy in ((3,2),(4,2),(5,3),(6,3)):
        M=bas(q[:,0],q[:,1],dx,dy); 
        if M.shape[1]>len(q)*.7: continue
        w=np.ones(len(q))
        for _ in range(20): k,*_r=np.linalg.lstsq(np.r_[M*w[:,None],1e-5*np.eye(M.shape[1])],np.r_[q[:,2]*w,np.zeros(M.shape[1])],rcond=None); e=q[:,2]-M@k; w=1/np.sqrt(1+(e/.1)**2)
        print(nm,dx,dy,'|e| мед/95/макс',np.median(abs(e)).round(3),np.percentile(abs(e),95).round(2),abs(e).max().round(2),end=' | ')
    print()
    if nm=='оба': j=np.argsort(-abs(e))[:10]; print(np.c_[q[j],e[j]].round(2).tolist())
# задний угол стекла: кубика Безье
T=np.array([(2596.5,429.7),(2621.3,423),(2628.4,418.1),(2634.5,412),(2639.5,404.9),(2646.1,380.1)])
def bz(p): xb,yb,h1,h2=p; t=np.linspace(0,1,200)[:,None]; P0,P1,P2,P3=(np.array(v) for v in ((xb,429.7),(xb+h1,429.7),(2646.1,yb+h2),(2646.1,yb))); return (1-t)**3*P0+3*t*(1-t)**2*P1+3*t*t*(1-t)*P2+t**3*P3
f=lambda p: [np.linalg.norm(np.r_[bz(p),[(2580,429.7)],[(2646.1,370)]]-q,axis=1).min() for q in T]+[(p[2]-p[3])*.004]
s=least_squares(f,[2592,378,28,28]); print('угол',s.x.round(2),'откл',np.round(s.fun,2))
