# две камеры: точка по паре снимков; python tri3.py
import sys, json, numpy as np; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
from scipy.spatial.transform import Rotation as Ro
C0=np.array([1.278,0,.8329]); u=np.array([0,1.,0]); v=np.array([-.99,0,-.14]); v/=np.linalg.norm(v); F=np.stack([u,v,np.cross(u,v)])
def cam(n): return json.load(open(f'cam-{n}.json'))
def ray(C,x,y):
    R=Ro.from_rotvec(C['rvec']).as_matrix(); W,H=C['size']; f,k,k2=C['f'],C.get('k1',0),C.get('k2',0); c0=C.get('c0',[0,0]); X,Y=(x-W/2-c0[0])/f,(y-H/2-c0[1])/f; a,b=X,Y
    for _ in range(40): r2=a*a+b*b; d=1+k*r2+k2*r2*r2; a,b=X/d,Y/d
    q=R.T@np.array([a,b,1.]); return np.array(C['eye']),q/np.linalg.norm(q)
def proj(C,P):
    R=Ro.from_rotvec(C['rvec']).as_matrix(); q=R@(np.asarray(P)-C['eye']); a=q[:2]/q[2]; r2=a@a; d=1+C.get('k1',0)*r2+C.get('k2',0)*r2*r2; return a*d*C['f']+np.array(C['size'])/2+np.array(C.get('c0',[0,0]))
def tri(L):
    A=np.zeros((3,3)); b=np.zeros(3); rs=[ray(cam(n),*p) for n,p in L]
    for e,d in rs: M=np.eye(3)-np.outer(d,d); A+=M; b+=M@e
    X=np.linalg.solve(A,b); r=[np.linalg.norm(np.cross(X-e,d))*1e3 for e,d in rs]; return X,(X-C0)@F.T*1e3,r
if __name__=='__main__':
    s=1.6; T=dict(knob=[('c12',(1445*0+0,0)),('c13',(900*s,704*s))])
    import itertools
    pts=dict(розетка=[('c12',(1445,755)),('c13',(1008*s,617*s))], волна_л=[('c12',(1335,797)),('c13',(945*s,640*s))])
    for k,l in pts.items(): X,q,r=tri(l); print(k,'мир',X.round(4),'консоль u,v,w',q.round(1),'расхождение мм',np.round(r,1))
    # где по высоте лежат шайба и пуск, если верить c13
    for n,(a,b),p in (('шайба верх',(43,17),(900,704)),('пуск',(-64.5,8.6),(389,726))):
        E,d=ray(cam('c13'),p[0]*s,p[1]*s); best=min(((np.linalg.norm(proj(cam('c13'),C0+np.array([a,b,w])*1e-3@F)-np.array(p)*s),w) for w in np.arange(-5,30,.5))); print(n,'лучшая высота',best[1],'остаток px',round(best[0],1)); 
        for w in (0,20): print('   на высоте',w,((lambda t:(E+d*t-C0)@F.T*1e3)( ((w*1e-3)-(E-C0)@F[2])/(d@F[2]) )).round(1))
