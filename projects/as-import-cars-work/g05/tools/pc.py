# точки фото -> координаты (u, v) панели консоли в мм на высоте w над плоскостью C: python pc.py <камера> <w мм> "[(px,py),...]"
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as Ro
C=json.load(open(f'/tmp/claude-0/s/616312895387/scratchpad/x5/cam-{sys.argv[1]}.json')); R=Ro.from_rotvec(C['rvec']).as_matrix(); W,H=C['size']; f,k=C['f'],C['k1']; E=np.array(C['eye']); n=lambda a:np.array(a,float)/np.linalg.norm(a)
u=np.array([0,1.,0]); v=n([-.99,0,-.14]); w=np.cross(u,v); o=np.array([1.278,0,.8329])+w*float(sys.argv[2])/1e3
def ray(x,y):
    X,Y=(x-W/2)/f,(y-H/2)/f; a,b=X,Y
    for _ in range(30): d=1+k*(a*a+b*b); a,b=X/d,Y/d
    return n(R.T@np.array([a,b,1.]))
if __name__=='__main__':
    for p in eval(sys.argv[3]): d=ray(*p); P=E+d*((o-E)@w)/(d@w); print(tuple(np.round(p,1)),'-> u %.1f v %.1f'%((P-o)@u*1e3,(P-o)@v*1e3),'| мир',P.round(4))
