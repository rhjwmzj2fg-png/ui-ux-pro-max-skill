import sys,os; X=os.environ['X5DIR']; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path[:0]=[D0,X]; os.chdir(X)
import numpy as np; from tri3 import cam, ray; import car as K, lib as L
c=K.Car(); C=cam('x31L'); f=lambda p:'(%.1f, %.1f, %.1f)'%(p[0]*1e3,-p[1]*1e3,p[2]*1e3)
def plane(*i):
    D=c.raw(*i); P=D['P']; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(n,axis=1); m=n.sum(0); m/=np.linalg.norm(m); q=(P.mean(1)*A[:,None]).sum(0)/A.sum(); return q,m
def on(ids,pts,skin=True):
    q,m=plane(*ids); sk=L.Skin(c.raw(*ids)); out=[]
    for u,v in pts:
        e,d=ray(C,u,v); e=np.array(e).ravel(); d=np.array(d).ravel(); h=sk.ray(tuple(e),tuple(d))[0] if skin else None; p=e+d*(((q-e)@m)/(d@m)); out.append(f(h) if h is not None else '~'+f(p))
    return ' '.join(out)
k=lambda x,y:(400+x/7.805,405+(y-930)/7.8)
print('внешн. пластина верх/скос', on((1176,1216),[k(400,1512),k(530,1498),k(620,1488),k(715,1476),k(690,1510),k(640,1570),k(565,1655)]))
print('внутр. пластина верх/скос', on((1182,1218),[(364,484.2),(380,482.5),(403,480),(398,486),(391,494),(384,503)])); print('внутр. вторая линия', on((1174,),[(404,486),(398,494),(391,504)]))
for nm,p in {'1 верх':[(499,467),(505,465.2),(520,462.6),(545,458.6)],'1 низ':[(505,467.6),(515,465.6),(524,464),(528,465)],'2 верх':[(499,470),(505,469.4),(520,466.6),(545,461.6)],'2 низ':[(504,471.8),(520,469),(524,470)],'3 верх':[(498,473),(505,473.4),(520,470.8),(543,466.3)],'3 низ':[(504,476.2),(520,474.2),(533,472.5)],'левые торцы':[(499,466.5),(497.5,470.5),(496,476.5)],'рейка к полу':[(503,476),(508,480)]}.items(): print('стик',nm,on((1271,),p,False))
for i in (1176,1182,1271,1295):
    B=sorted(L.borders(c.raw(i)),key=lambda b:-len(b[0]))[:3]; print(i,'границ',len(L.borders(c.raw(i))),*[' '.join(f(p) for p in b[0][:40]) for b in B[:2 if i==1271 else 1]],sep='\n   ')
