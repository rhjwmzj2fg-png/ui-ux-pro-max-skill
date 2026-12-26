# поправка снимков по нижней кромке дверей BMW и точная форма линий порога
import json, numpy as np, slz, car, lib as L
c=car.Car(); us={k:slz.U(k) for k in slz.CAM}; T=json.load(open('slz.json')); D=[c.raw(737),c.raw(668)]
def door(x):
    P=[np.asarray(q)*1e3 for d in D for q in L.cuts(d,(x/1e3,0,0),(1.,0,0))]; P=np.vstack(P); return P[(P[:,1]<-890)&(P[:,2]<420)]
C={}
for r in T['L1']:
    x=r[0]
    if x<640 or abs(x-1720)<25: continue
    P=door(x); h=-P[:,1]; Y=np.interp(x,slz.Y[:,0],slz.Y[:,1]); o=[]
    for i,u in enumerate(us.values()):
        k=u.k(x,340.)[1]; zz=(P[:,2]+(h-Y)*k).min(); o.append(r[3+i]-zz)
    C[x]=o
X=np.array(sorted(C)); O=np.array([C[x] for x in X]); print('поправка снимков по кромке двери, мм:'); [print(int(x),o.round(1)) for x,o in list(zip(X,O))[::4]]
fit=[np.polyfit(X-1500,O[:,i],3) for i in range(4)]; json.dump([f.tolist() for f in fit],open('slcal.json','w'))
S={}
for n in ('L1','L3','L4','L5'):
    print(n)
    for r in T[n]:
        x=r[0]; Y=np.interp(x,slz.Y[:,0],slz.Y[:,1]); b=np.array(r[3:7])-[np.polyval(f,x-1500) for f in fit]; A=np.array([[1,u.k(x,r[1])[1]] for u in us.values()]); W=np.ones(4)
        for _ in range(8): s=np.linalg.lstsq(A*W[:,None],b*W,rcond=None)[0]; e=A@s-b; W=1/np.sqrt(1+(e/.6)**2)
        S.setdefault(n,[]).append([x,s[0],Y+s[1]]);
        if x%80==0 or n=='L5': print(f'  x {x:6.0f}: z {s[0]:6.1f}  |y| {Y+s[1]:6.1f}  остаток',e.round(1))
json.dump(S,open('slc.json','w'))
