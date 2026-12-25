# точки фото -> точки плоскости: p2z.py <камера> "(точка)" "(нормаль)" "[(px,py),...]"  (px кадра 1920)
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as Ro
a=sys.argv; C=json.load(open(f'cam-{a[1]}.json')); o=np.array(eval(a[2]),float); n=np.array(eval(a[3]),float); R=Ro.from_rotvec(C['rvec']).as_matrix(); E=np.array(C['eye']); W,H=C['size']
for px,py in eval(a[4]):
    X,Y=(px-W/2)/C['f'],(py-H/2)/C['f']; x,y=X,Y
    for _ in range(30): d=1+C['k1']*(x*x+y*y); x,y=X/d,Y/d
    r=np.array([x,y,1.])@R; t=((o-E)@n)/(r@n); print('%g,%g ->'%(px,py),'(%.4f, %.4f, %.4f)'%tuple(E+t*r))
