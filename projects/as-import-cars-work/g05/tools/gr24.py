import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, car, lib as L, front
c=car.Car(); D=c.raw(813); P=front.loc(D['P'])
def seg(P,a):
    out=[]
    for p in P:
        q=p[:,0]-a; s=q>0
        if s.all() or not s.any(): continue
        out.append([p[i]+(p[(i+1)%3]-p[i])*q[i]/(q[i]-q[(i+1)%3]) for i in range(3) if s[i]!=s[(i+1)%3]])
    return np.array(out)
for a in (30,150,255,340,400,440,475,500):
    e=seg(P,a); m=(e[...,1]<353).all(1)&(e[...,2]>700).all(1); e=e[m]
    # цепочка от верхнего переднего края
    pts=[]; 
    for s in e: pts+= [tuple(s[0][1:].round(1)),tuple(s[1][1:].round(1))]
    u=sorted(set(pts),key=lambda q:np.arctan2(q[0]-315,q[1]-860)); print(a,' '.join(f'({h:.1f},{z:.1f})' for z,h in u if h>725))
