import numpy as np, car, lib as L, tri3
c=car.Car(); A=c.raw(737); B=c.raw(668); Z=np.arange(.35,.80,.03); G=[]
for z in Z:
    r=[]
    for D,s in ((A,1),(B,-1)):
        S=[np.asarray(q) for q in L.cuts(D,(0,0,float(z)),(0,0,1.))]
        if not S: continue
        P=np.vstack(S); P=P[(P[:,0]>1.55)&(P[:,0]<1.9)&(P[:,1]<-.88)]
        if len(P): i=(P[:,0]*s).argmax(); r.append(P[i])
    if len(r)==2: G.append((r[0]+r[1])/2); print(round(z,3),'перед',r[0].round(4),'зад',r[1].round(4))
G=np.array(G)
ph={'x27n':[(1562.3,600),(1562.5,620),(1558.5,640),(1553,660),(1545,680),(1541,690)],'x31k':[(1369.7,570),(1368,580),(1364.5,600),(1362.5,610),(1360,620)],'x28k':[(551.5,630),(549.5,640),(550.5,650),(555,660),(559.5,670),(564,680),(569,690),(574.5,700),(580,710)]}
import sys
MAP=dict(x27n=['x27n','x27S'],x31k=['x31k','x31S'],x28k=['x28k','x28S'])
for n0,q in ph.items():
  for n in MAP[n0]:
    C=tri3.cam(n); p=np.array([tri3.proj(C,g) for g in G]); o=np.argsort(p[:,1]); print(n,[(y,x,round(x-float(np.interp(y,p[o,1],p[o,0])),1)) for x,y in q])
