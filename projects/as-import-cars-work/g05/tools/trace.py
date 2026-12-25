# точки фото -> точки на поверхности: python trace.py <камера> <номера деталей> <масштаб кадра: 1 или 2> "имя:x,y x,y ..." ... [-s шагов сплайна]
import sys, os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import numpy as np, json, car, lib as L
from scipy.spatial.transform import Rotation as Ro
def ray(C, x, y):
    x0=(x-C['size'][0]/2)/C['f']; y0=(y-C['size'][1]/2)/C['f']; a,b=x0,y0
    for _ in range(8): d=1+C['k1']*(a*a+b*b); a,b=x0/d,y0/d
    return Ro.from_rotvec(C['rvec']).as_matrix().T@np.array([a,b,1.])
if __name__=='__main__':
    C=json.load(open(f'/tmp/claude-0/s/616312895387/scratchpad/x5/cam-{sys.argv[1]}.json')); c=car.Car(); sk=L.Skin(dict(c.smooth(*[int(i) for i in sys.argv[2].split(',')],k=3))); s=float(sys.argv[3]); e=np.array(C['eye'])
    for a in sys.argv[4:]:
        n,p=a.split(':'); out=[]
        for q in p.split():
            x,y=[float(t)/s for t in q.split(',')]; h,m=sk.ray(e,ray(C,x,y)); out.append('—' if h is None else '(%.4f, %.4f, %.4f)'%tuple(h))
        print(n,'=',', '.join(out))
