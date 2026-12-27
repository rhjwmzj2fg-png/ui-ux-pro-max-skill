import numpy as np, car, lib as L
c=car.Car(); S={n:L.Skin(c.raw(n)) for n in (920,371,1067,1)}
def h(T,x,z):
    r=T.ray(np.array([x*1e-3,-1.2,z*1e-3]),np.array([0,1.,0]))[0]; return None if r is None else -r[1]*1e3
print('торцы: z | 920 зад x (h) | 371 перед x (h) | 1067 зад x (h) | 920 перед x (h)')
for z in range(1598,1646,4):
    out=[z]
    for n,xs in ((920,np.arange(2672,2630,-.5)),(371,np.arange(2645,2690,.5)),(1067,np.arange(1872,1845,-.5)),(920,np.arange(1862,1885,.5))):
        for x in xs:
            q=h(S[n],x,z)
            if q is not None and q>600: out+= [round(float(x),1),round(q,1)]; break
        else: out+=[None,None]
    print(out)
# где деталь 1 торчит над накладкой C
import post
P=np.asarray(c.raw(1)['P'],float)*1e3; print('дет.1 над накладкой:'); 
for x in range(2616,2664,4):
    print(x,[ (z,round(h(S[1],x,z)-float(post.H('C',x,z)),1)) for z in range(1590,1616,3) if h(S[1],x,z) and h(S[1],x,z)-float(post.H('C',x,z))>-1.2])
