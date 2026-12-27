# корень и кончик внешней губки уплотнителя рамок дверей в сечениях поперёк верхней кромки рамки
import numpy as np, car, sys
from rail1 import cut
from scipy.ndimage import gaussian_filter1d as gf
c=car.Car(); G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in (1,111,920,1067,408,371,1089)}
def top(n,xs):       # верх рамки по x: точка с наибольшим z
    r=[]
    for x in xs:
        e=[q for q in cut(G[n],np.array([x,0,0.]),np.array([1.,0,0])) if q[:,1].max()<0]; p=np.concatenate(e); r.append(p[p[:,2].argmax()])
    return np.array(r)
def scan(n,fr,xs):
    T=top(fr,xs); d=np.gradient(gf(T,1.,axis=0),axis=0); d[:,1]=0; d/=np.linalg.norm(d,axis=1)[:,None]; out=[]
    for x,o,t in zip(xs,T,d):
        up=np.array([-t[2],0,t[0]]); e=[q for q in cut(G[n],o,t) if q[:,1].max()<0]
        if not e: out.append([x]+[np.nan]*8); continue
        p=np.concatenate([a+(b-a)*np.linspace(0,1,9)[:,None] for a,b in e]); a=-(p[:,1]-o[1]); b=(p-o)@up; s=(np.abs(a)<22)&(np.abs(b)<26); p,a,b=p[s],a[s],b[s]
        if not s.any(): out.append([x]+[np.nan]*8); continue
        i=b.argmax(); tip=b[i]; k=np.abs(b-(tip-.9))<.5; ta=a[k].max(); j=(b>-4.5)&(b<1.); ra=a[j].max() if j.any() else np.nan; rb=b[j][a[j].argmax()] if j.any() else np.nan
        # середина наружной стороны
        m=(b>tip*.5-.6)&(b<tip*.5+.6); ma=a[m].max() if m.any() else np.nan
        h=[q for q in cut(G[408],o,t) if q[:,1].max()<0]; hb=np.nan; ha=np.nan
        if h: q=np.concatenate(h); A=-(q[:,1]-o[1]); B=(q-o)@up; w=(np.abs(A)<30)&(B>0)&(B<40); 
        if h and w.any(): i2=B[w].argmin(); hb=B[w][i2]; ha=A[w][i2]
        out.append([x,-o[1],o[2],ra,rb,ma,ta,tip,ha,hb])
    return out
for n,fr,xs in ((111,1067,np.r_[640,680,720:1861:60,1862]),(1,920,np.r_[1873,1880,1900:2641:60,2650,2656])):
    print(n,'x | верх рамки h z | корень a b | середина a | кончик a b | низ подгиба крыши a b')
    for r in scan(n,fr,xs.astype(float)): print('  '+' '.join(f'{v:7.1f}' for v in r))
