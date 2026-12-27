# опорные точки крыши из CAD: углы стёкол люка (пересечение прямых сторон), концы рейлингов, верх плавника
import numpy as np, car, lib as L, geo
c=car.Car()
def bor(n):
    D=c.raw(n); w,W=geo.weld(np.asarray(D['P'],float),3e-5); from collections import Counter
    e=Counter(); 
    for t in w:
        if len(set(t))<3: continue
        for a,b in ((0,1),(1,2),(2,0)): e[tuple(sorted((t[a],t[b])))]+=1
    return W, [k for k,v in e.items() if v==1]
def ln(P,Q):   # пересечение двух прямых в 3D (середина ближайших точек)
    def fit(A): m=A.mean(0); d=np.linalg.svd(A-m)[2][0]; return m,d
    (a,u),(b,v)=fit(P),fit(Q); M=np.c_[u,-v]; s=np.linalg.lstsq(M,b-a,rcond=None)[0]; return (a+s[0]*u+b+s[1]*v)/2
for n in (1215,1214):
    W,E=bor(n); P=W[np.unique(np.array(E).ravel())]; lo,hi=P.min(0),P.max(0); print(n,'габарит',lo.round(4),hi.round(4))
    xm=(lo[0]+hi[0])/2; 
    for sy in (-1,1):
        side=P[(P[:,1]*sy>0)&(np.abs(P[:,0]-xm)<(hi[0]-lo[0])*.33)]; side=side[np.abs(side[:,1])>np.abs(side[:,1]).max()-.03]
        for nm,xe in (('перед',lo[0]),('зад',hi[0])):
            T=P[(np.abs(P[:,1])<.42)&(P[:,1]*sy>.2)&(np.abs(P[:,0]-xe)<.05)]
            S=side[np.argsort(np.abs(side[:,0]-xe))[:max(6,len(side)//2)]]
            print('  ',nm,'лев' if sy<0 else 'прав',ln(S,T).round(4).tolist(),len(S),len(T))
for n in (373,391,416,417,418):
    P=np.asarray(c.raw(n)['P'],float).reshape(-1,3); print(n,'мин x',P[P[:,0].argmin()].round(4).tolist(),'макс x',P[P[:,0].argmax()].round(4).tolist(),'макс z',P[P[:,2].argmax()].round(4).tolist())
P=np.asarray(c.raw(563)['P'],float).reshape(-1,3); Q=P[P[:,2]>1.5]; i=np.argmax(Q[:,0]*1.0-Q[:,1]*2.0); print('спойлер угол',Q[i].round(4).tolist())
