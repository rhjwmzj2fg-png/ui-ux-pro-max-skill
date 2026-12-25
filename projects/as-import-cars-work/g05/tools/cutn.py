# сечения вдоль линии числами: cutn.py "[(x,y,z),...]" номер "(вверх)" мм_вправо мм_вверх [порог слияния мм]
import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import numpy as np, car, lib as L
a=sys.argv; G=np.array(eval(a[1]),float); D=car.Car().raw(int(a[2])); up=np.array(eval(a[3]),float); W,H=float(a[4]),float(a[5]); e=float(a[6]) if len(a)>6 else .8; T=L.unit(np.gradient(G,axis=0))
for j,(o,t) in enumerate(zip(G,T)):
    z=L.unit(up-t*(up@t)); y=np.cross(z,t); y=y if y[1]>0 else -y; s=''
    for q in L.cuts(D,o,t)[:3]:
        p=np.c_[(q-o)@y,(q-o)@z]*1e3; p=p[(abs(p[:,0])<W)&(abs(p[:,1])<H)]
        if len(p)<2: continue
        if p[0,1]<p[-1,1]: p=p[::-1]
        k=[p[0]]; [k.append(x) for x in p[1:] if np.hypot(*(x-k[-1]))>e]; s+=' | '+' '.join('%.1f,%.1f'%tuple(x) for x in k)
    print(j,'%.3f'%o[0],s)
