import sys,os,json; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,'.')
import numpy as np, tri3, car, lib as L
from mathutils import Vector
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
c=car.Car(); C1,C2=tri3.cam('x27k'),tri3.cam('x31k')
f27=lambda p:(40+p[0]/1.7442,540+p[1]/1.7442); d27=lambda p:(490+p[0]/4.4,775+p[1]/4.4); f31=lambda p:(60+p[0]/2.2414,380+p[1]/2.2414); d31=lambda p:(285+(p[0]-1110)/5.9375,575+p[1]/5.9375)
def hit(z,ids):
    sk=L.Skin(*[dict(P=c.raw(n)['P'],N=c.raw(n)['N']) for n in ids]); e,d=tri3.ray(C2,*z); H,n,i,_=sk.t.ray_cast(Vector(e),Vector(d)); return np.array(H) if H else None
Q=[('lens inner',(-.8415,-.4915,.8337),f27((683,190)),1),('lens rear',(-.3412,-.9288,.8929),f27((1465,78)),1),('hood corner',(-.6182,-.779,.9313),f27((1117,62)),.6),('roundel',(-.8205,0,.968),(226.4,544.7),1),
 ('hole',hit(d31((1217,196)),[1071]),d27((157,214)),1),('sensor',hit(d31((1740,462)),[1071]),d27((723,459)),1),('strip tip',hit(f31((360,656)),[372]),f27((620,640)),1),('wing',hit(f31((380,740)),[407]),f27((655,712)),.4),('clad',hit(f31((1024,798)),[813,815,812,814]),f27((1343,743)),.7)]
# кромка подкрылка и нижняя кромка капота берутся из старой камеры: там она верна
for z in ((1493,240),(1420,370),(1380,560),(1330,745)): pass
q=[(n,np.array(P),np.array(p),w) for n,P,p,w in Q if P is not None]; print([n for n,*_ in q])
def pr(v,P):
    R=Ro.from_rotvec(v[:3]).as_matrix(); a=(np.atleast_2d(P)-v[3:6])@R.T; return a[:,:2]/a[:,2:]*v[6]+np.array(C1['size'])/2+v[7:9]
x0=np.r_[C1['rvec'],C1['eye'],C1['f'],C1['c0']]
for n,P,p,w in q: print(n,P.round(4),'было',(pr(x0,P)[0]-p).round(1))
A=np.array([P for _,P,_,_ in q]); B=np.array([p for *_,p,_ in q]); W=np.array([w for *_,w in q])
# добавить точки старой камеры на верхней линии фары и капота (там совпадение проверено)
s=np.array([1,1,1,.5,.5,.5,3000,1000,1000.]); r=least_squares(lambda y:np.r_[((pr(x0+y*s,A)-B)*W[:,None]).ravel(),y[7:9]*.4,y[6]*.5],np.zeros(9),loss='soft_l1',f_scale=2.,max_nfev=400); v=x0+r.x*s
print('глаз',v[3:6].round(3),'f',round(v[6]),'c0',v[7:9].round(0))
for n,P,p,w in q: print(n,'стало',(pr(v,P)[0]-p).round(1))
C=dict(C1); C.update(name='x27m',rvec=v[:3].tolist(),eye=v[3:6].tolist(),f=float(v[6]),c0=v[7:9].tolist(),k1=0.,k2=0.); R=Ro.from_rotvec(v[:3]).as_matrix().T; M=np.eye(4); M[:3,0]=R[:,0]; M[:3,1]=-R[:,1]; M[:3,2]=-R[:,2]; M[:3,3]=v[3:6]; C['matrix']=M.tolist(); C['lens']=v[6]*36/1920; json.dump(C,open('cam-x27m.json','w'))
print(np.round(np.array(C1['matrix'])[:3,:3],3).tolist(), np.round(M[:3,:3],3).tolist())
