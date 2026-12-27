"""flip.py <узлы> <префиксы объектов через запятую | @файл> [набор: ext|int|"(глаз)|(цель)|фокус" …] [шаг px]: какие поверхности видны изнанкой (первое попадание луча) и где обход граней спорит с нормалями"""
import sys, numpy as np, asm
from mathutils.bvhtree import BVHTree; from mathutils import Vector
pre=open(sys.argv[2][1:]).read().strip().split(',') if sys.argv[2][0]=='@' else sys.argv[2].split(',')
c,O,M=asm.cabin(sys.argv[1].split(','),base=True,only=pre,body=True); S,own,k,NN=[],[],0,[]
for o,ms in O.d.items():
    if not any(o.startswith(p) for p in pre): continue
    for m,l in ms.items():
        P=np.concatenate([q[0] for q in l]); N=np.concatenate([q[1] for q in l]); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(g,axis=1); bad=((g*N.sum(1)).sum(1)<0)&(a>1e-9)
        if bad.sum()>20 and a[bad].sum()>.01*a.sum(): print('обход≠нормали %-28s %-14s %d из %d, площадь %.1f%%'%(o,m,bad.sum(),len(P),100*a[bad].sum()/a.sum()))
        S.append(P); own.append((k,o,m)); k+=len(P)
P=np.concatenate(S).reshape(-1,3); T=BVHTree.FromPolygons(P.tolist(),np.arange(len(P)).reshape(-1,3).tolist()); st=np.array([a for a,*_ in own]); print('граней',k)
SETS=dict(ext=['(-4.6,-4.4,1.7)|(.2,-.5,.75)|50','(-4.6,4.4,1.7)|(.2,.5,.75)|50','(7.4,-4.4,1.7)|(2.9,-.5,.85)|50','(7.4,4.4,1.7)|(2.9,.5,.85)|50','(1.5,-7.5,1.2)|(1.5,0,.8)|42','(1.5,7.5,1.2)|(1.5,0,.8)|42','(1.5,-.4,8.)|(1.5,0,1.)|42','(-6.2,.3,.45)|(-.8,0,.6)|75','(9.2,.3,.45)|(3.8,0,.8)|75','(-2.6,-1.6,3.4)|(.9,0,1.3)|45','(5.8,1.6,3.4)|(2.4,0,1.4)|45'],
  int=['(1.75,-.05,1.25)|(1.0,0,.95)|16','(1.75,-.05,1.25)|(1.2,-.75,.95)|16','(1.75,.05,1.25)|(1.2,.75,.95)|16','(1.55,0,1.3)|(2.5,.0,.95)|16','(1.75,0,1.0)|(1.9,.02,1.7)|14','(2.3,0,1.3)|(1.7,0,1.0)|16'])
views=[]; step=6
for a in sys.argv[3:] or ['ext']:
    if a in SETS: views+=SETS[a]
    elif '|' in a: views.append(a)
    else: step=int(a)
R={}
for v in views:
    e,t,f=v.split('|'); e,t,f=np.array(eval(e),float),np.array(eval(t),float),float(f); w=(t-e)/np.linalg.norm(t-e); r=np.cross(w,(0,0,1.) if abs(w[2])<.98 else (0,1.,0)); r/=np.linalg.norm(r); u=np.cross(r,w); W,H=1500,940; n=0
    for y in range(step//2,H,step):
        for x in range(step//2,W,step):
            d=w+r*((x-W/2)/W*36/f)-u*((y-H/2)/W*36/f); d/=np.linalg.norm(d); D=Vector(d.tolist()); p,q,i,_=T.ray_cast(Vector(e.tolist()),D)
            if p is None or q.dot(D)<=.02 or (abs(e[1])>1 and p[1]*e[1]<0): continue      # дальний борт изнутри не считаем
            j=np.searchsorted(st,i,'right')-1; z=R.setdefault(own[j][1:],[]); z.append(tuple(round(s,4) for s in p)+(v,)); n+=1
    print('вид',v,'изнанкой',n)
for (o,m),z in sorted(R.items(),key=lambda a:-len(a[1])):
    if len(z)<3: continue
    q=z[len(z)//2]; print('%5d  %-28s %-14s у %s из %s'%(len(z),o,m,q[:3],q[3].split('|')[0]))
