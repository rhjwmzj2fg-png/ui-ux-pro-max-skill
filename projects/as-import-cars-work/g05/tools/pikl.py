# что под точкой свободного рендера: pikl.py "(глаз)" "(цель)" фокус ширина высота x,y детали BMW
import sys,os; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import bpy, numpy as np, lib as L, car as K
e,t=np.array(eval(sys.argv[1])),np.array(eval(sys.argv[2])); f=float(sys.argv[3]); W,H=int(sys.argv[4]),int(sys.argv[5]); x,y=map(float,sys.argv[6].split(',')); ids=[int(v) for v in sys.argv[7].split(',')]
z=L.unit(t-e); r=L.unit(np.cross(z,[0,0,1.])); u=np.cross(r,z); s=36/f/W; d=L.unit(z+r*(x-W/2)*s-u*(y-H/2)*s); c=K.Car()
for i in ids:
    D=c.raw(i); p,n=L.Skin(D).ray(e,d); print(i,None if p is None else (np.round(p,4),np.round(n,2)))
    if p is None: continue
    P=D['P']; C=P.mean(1); k=np.linalg.norm(C-p,axis=1)<.012; g=np.cross(P[k][:,1]-P[k][:,0],P[k][:,2]-P[k][:,0]); a=np.linalg.norm(g,axis=1)/2*1e6; g=L.unit(g)
    for q,b,h in sorted(zip(C[k],a,g),key=lambda v:v[1])[:24]: print('   ',q.round(4),'%.2f мм2'%b,h.round(2))
    w,V=__import__('geo').weld(P,2e-5); m=np.linalg.norm(V-p,axis=1)<.012; print('вершины рядом',V[m].round(4).tolist())
