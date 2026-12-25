import sys,glob,json; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, lib as L, car, bench, geo
c=car.Car(); W=bench.bplan(); d=c.raw(536); sk=L.Skin(dict(d,P=W(d['P'])))
O=car.Out(); bench.middle(c,O,None); M=[]
for o,m in O.d.items():
    for k,v in m.items():
        for (P,N,U,A) in v: M.append(dict(P=np.asarray(P).reshape(-1,3,3),N=np.asarray(N).reshape(-1,3,3),uv=np.zeros((len(np.asarray(P).reshape(-1,3,3)),3,2))))
mk=L.Skin(geo.join(M))
def x(s,y,z):
    p,n=s.ray((2.2,y,z),(1,0,0)); return np.nan if p is None else p[0]*1e3
print('z    середина(y=.10 .115 .119) | спинка y=.126 .130 .135 .140 .150 .160 .170 .180 .200')
for z in np.arange(.80,1.30,.04): print('%.2f'%z,' '.join('%7.1f'%x(mk,y,z) for y in (.10,.115,.119)),'|',' '.join('%7.1f'%x(sk,y,z) for y in (.124,.126,.130,.135,.140,.150,.160,.170,.180,.200)))
