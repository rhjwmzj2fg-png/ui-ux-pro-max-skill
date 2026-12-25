# верх коробочки замка по 4 углам снимка: ширина задана, ищем длину, наклон и место
import sys,numpy as np,tri3
from scipy.optimize import least_squares
C=tri3.cam('c10'); px=np.array([(807.6,1028),(856,1014.4),(868,1078),(820,1080)],float)   # дал-лев (зад), дал-прав (перёд), бл-прав, бл-лев
def corners(v,W):
    x,y,z,g,b,Lb,s=v; u=np.array([np.sin(g),np.cos(g)*np.cos(b),-np.cos(g)*0-np.sin(b)]); u/=np.linalg.norm(u); w=np.cross(u,[0,0,1.]); w/=np.linalg.norm(w)   # u: к борту и вниз, w: вбок
    w=w if w[0]<0 else -w; o=np.array([x,y,z]); n=np.cross(w,u); q=lambda a,c:o+w*a+u*c+0*n; return np.array([q(-W/2,-Lb),q(W/2,-Lb),q(W/2,0),q(-W/2,0)])
for W in (.042,.045,.048):
    for b0 in (5,12,20):
        f=lambda v:np.r_[(np.array([tri3.proj(C,p)[:2] for p in corners(np.r_[v,0],W)])-px).ravel(),(v[2]-.698)*0]
        for zf in (.692,.700):
            g=lambda v:np.r_[f(np.r_[v[:2],zf,v[2],np.radians(b0),v[3]])[:8]]
            r=least_squares(g,[2.48,.175,0.,.08]); print('W',W,'наклон',b0,'z',zf,'x,y',r.x[:2].round(4),'поворот',np.degrees(r.x[2]).round(1),'длина',r.x[3].round(4),'ошибка px',np.sqrt((r.fun**2).mean()).round(2))
