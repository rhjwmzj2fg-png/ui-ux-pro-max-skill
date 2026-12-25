# линия на двух снимках -> 3D: для точки первой линии ищется точка второй, где лучи сходятся ближе всего
import sys, numpy as np, tri3
def dens(P,n=200):
    P=np.array(P,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,l[-1],n); return np.c_[np.interp(t,l,P[:,0]),np.interp(t,l,P[:,1])]
def line(c1,P1,c2,P2):
    C1,C2=tri3.cam(c1),tri3.cam(c2); R=[tri3.ray(C2,*q) for q in dens(P2)]; out=[]
    for p in P1:
        o,d=tri3.ray(C1,*p); best=None
        for e,f in R:
            n=np.cross(d,f); n/=np.linalg.norm(n); g=abs((e-o)@n); A=np.stack([d,-f],1); t=np.linalg.lstsq(A,e-o,rcond=None)[0]; X=(o+d*t[0]+e+f*t[1])/2
            if best is None or g<best[0]: best=(g,X)
        out.append((p,best[1].round(4).tolist(),round(best[0]*1e3,2)))
    return out
if __name__=='__main__':
    pr=lambda s:[tuple(float(v) for v in q.split(',')) for q in s.split()]
    for r in line(sys.argv[1],pr(sys.argv[2]),sys.argv[3],pr(sys.argv[4])): print(r)
