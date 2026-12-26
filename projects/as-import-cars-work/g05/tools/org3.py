# org3.py: ширина и положение ламелей и планок решётки по развёрткам (линейная яркость, порог 50 %)
import numpy as np, car, front, lib as L
from scipy.ndimage import gaussian_filter1d as gf
c=car.Car(); lin=lambda I:((I.astype(float)/255)**2.2)@np.array([.25,.6,.15])
def edges(p,a,x0,w):
    i=np.abs(a-x0)<w; q,b=p[i],a[i]; j=np.argmax(gf(q,4)-.004*np.abs(b-x0)*q.max()); hi=np.median(np.sort(q[max(j-8,0):j+9])[-9:]); r=[]
    for s in (-1,1):
        k=j
        while 0<k<len(q)-1 and q[k]>.5*hi: k+=s
        n=slice(max(k-25,0),k) if s<0 else slice(k,min(k+25,len(q))); lo=np.percentile(q[n],10) if q[n].size else 0; t=(hi+lo)/2; k=j
        while 0<k<len(q)-1 and q[k]>t: k+=s
        r.append(b[k])
    return r
D={(w,s):np.load('org-%s-%s.npz'%(w,s)) for w in ('slat','rib') for s in 'RL'}
def line(what,s,z,x0,w):
    d=D[what,s]; G=lin(d['I']); a=np.abs(d['a']); i=np.abs(d['z']-z)<1.2; p=G[i].mean(0); o=np.argsort(a); return edges(p[o],a[o],x0,w)
print('ЛАМЕЛИ (на поверхности ламелей): z: R внутр-наруж | L внутр-наруж | ширина R L | центр ср. | dh | мой контур')
for n in sorted(front.SLAT, key=lambda n: np.array(front.SLAT[n])[:,0].mean()):
    P=np.array(front.SLAT[n]); from shapely.geometry import Polygon, LineString; G=Polygon(P)
    for z in (640,655,700,740,780,800,835,850,862):
        g=G.intersection(LineString([(0,z),(500,z)]))
        if g.is_empty: continue
        lo,hi=g.bounds[0],g.bounds[2]
        R=line('slat','R',z,(lo+hi)/2,13); Q=line('slat','L',z,(lo+hi)/2,13); m=[(R[0]+Q[0])/2,(R[1]+Q[1])/2]
        print(n,z,'%.1f-%.1f | %.1f-%.1f | %.1f %.1f | %.1f | dh %.1f | %.1f-%.1f (%.1f)'%(*R,*Q,R[1]-R[0],Q[1]-Q[0],sum(m)/2,-((R[0]+R[1])-(Q[0]+Q[1]))/4/.2175,lo,hi,hi-lo))
print('ПЛАНКИ (на поверхности планок)')
for n in front.RIB:
    o=front.loop(c,n)[:, :2]; G=Polygon(o).buffer(0)
    for z in (665,700,740,780,820,843):
        g=G.intersection(LineString([(0,z),(500,z)]))
        if g.is_empty: continue
        lo,hi=g.bounds[0],g.bounds[2]; R=line('rib','R',z,(lo+hi)/2+2.4,7); Q=line('rib','L',z,(lo+hi)/2-2.4,7)
        print(n,z,'%.1f-%.1f | %.1f-%.1f | %.1f %.1f | %.1f | dh %.1f | %.1f-%.1f (%.1f)'%(*R,*Q,R[1]-R[0],Q[1]-Q[0],(sum(R)+sum(Q))/4,-((R[0]+R[1])-(Q[0]+Q[1]))/4/.2175,lo,hi,hi-lo))
