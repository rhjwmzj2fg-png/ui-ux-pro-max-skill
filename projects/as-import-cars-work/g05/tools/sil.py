# край детали BMW на снимке против линии фото: python sil.py <камера> "<номера>" "x,y x,y"  -> смещение линии фото от края детали, мм (по нормали к краю, + = деталь на фото шире)
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, car, tri3
from scipy.spatial import cKDTree
c=car.Car(); C=tri3.cam(sys.argv[1]); P=np.concatenate([c.smooth(int(n),k=4)['P'] for n in sys.argv[2].split(',')]).reshape(-1,3); q=np.array([tri3.proj(C,p)[:3] if len(tri3.proj(C,p))>2 else (*tri3.proj(C,p)[:2],0) for p in P[::3]]); P=P[::3]
L=np.array([[float(v) for v in s.split(',')] for s in sys.argv[3].split()])
for i,p in enumerate(L):
    a=L[max(i-1,0)]; b=L[min(i+1,len(L)-1)]; t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]]); n=n if (np.median(q[:,:2],0)-p)@n<0 else -n   # наружу
    s=(q[:,:2]-p)@t; k=np.abs(s)<4; h=(q[k,:2]-p)@n; j=np.argmax(h); X=P[k][j]; o,d=tri3.ray(C,*p); D=np.linalg.norm(X-o); f=C['f'] if isinstance(C,dict) else 1328; print(p, 'край детали на',round(float(h[j]),1),'px, т.е. фото шире на',round(float(-h[j]/f*D*1e3),1),'мм; точка края',X.round(4))
