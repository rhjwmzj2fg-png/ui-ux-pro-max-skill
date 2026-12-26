import numpy as np, rbf, slz
from scipy.optimize import least_squares
c=rbf.c; P=np.unique((c.raw(949)['P'].reshape(-1,3)*1e3).round(1),axis=0); q=P[P[:,1]<-640]; print('949 конец',len(q)); print(q[np.argsort(q[:,0])][-60:].tolist())
U={k:slz.U(k) for k in ('x32s','x28s')}
R={'x32s':[(1512.4,712.4),(1513.2,716.9),(1511.1,723.3),(1507.9,728.4),(1504.1,732.),(1498.9,735.2),(1491.2,737.4),(1483.8,738.1),(1477.7,737.1)],'x28s':[(1512.4,823.3),(1511.3,829.3),(1507.5,835.7),(1501.5,841.1),(1492.5,845.8),(1485.,847.7),(1477.5,848.3),(1471.5,848.1)]}
W={'x32s':[(1518.5,716.2),(1517.2,722.),(1514.3,729.7),(1511.1,736.1),(1503.4,744.8)],'x28s':[(1507.5,838.3),(1504.5,840.2),(1500.,847.7),(1495.5,851.8),(1487.3,857.4)]}
B={'x32s':[(1505.7,732.3),(1502.1,738.1),(1497.6,742.6)],'x28s':[(1488.,847.3),(1485.,851.4),(1479.8,854.8),(1470.,857.4)]}
def off(k,u=-790.,z=400.,h=-40.,ds=-2.,dz=6.): a=U[k].px(rbf.P3(np.array([u]),np.array([z]),np.array([h])))[0]; b=U[k].px(rbf.P3(np.array([u+ds]),np.array([z+dz]),np.array([h])))[0]; return b-a
OF={k:off(k) for k in U}; print('сдвиг снимков px',OF)
def circ(p,n=240):
    C=p[:3]; a=np.array([np.cos(p[4])*np.cos(p[3]),np.cos(p[4])*np.sin(p[3]),np.sin(p[4])]); e=np.cross(a,[0,0,1.]); e/=np.linalg.norm(e); f=np.cross(e,a); t=np.linspace(0,2*np.pi,n,endpoint=False)[:,None]; return C+p[5]*(np.cos(t)*e+np.sin(t)*f)
def res(p,D,az0=None,el0=None,wa=0.):
    r=[]; X=circ(p)
    for k in D:
        m=U[k].px(X)+OF[k]; s=np.array(D[k]); 
        for x in s:
            d=m-x; i=np.argmin((d**2).sum(1)); t=m[(i+1)%len(m)]-m[i-1]; t/=np.linalg.norm(t); r.append(d[i]@np.array([-t[1],t[0]]))
    return np.r_[r,wa*(p[3]-az0)*57.3,wa*(p[4]-el0)*57.3]
for nm,D in (('кромка трубы',R),('край кожуха',W)):
    for az,el in ((-50,0),(-60,5),(-70,0),(-40,10)):
        for wa in (.02,):
            s=least_squares(res,np.r_[3780.,-760.,410.,np.radians(az),np.radians(el),45.],args=(D,np.radians(az),np.radians(el),wa),loss='soft_l1',f_scale=.5); p=s.x; r=res(p,D,0,0,0)[:-2]
            print(nm,'наклон',az,el,'центр',p[:3].round(1),'uzh',rbf.inv(p[None,:3])[0].round(1),'ось',np.degrees(p[3:5]).round(1),'R %.1f'%p[5],'невязка',np.abs(r).mean().round(2),np.abs(r).max().round(2))
