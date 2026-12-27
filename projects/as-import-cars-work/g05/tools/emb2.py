import numpy as np, car, asm, lib as L
c=car.Car(); D=c.smooth(431,432,k=4); S=L.Skin(dict(P=D['P'],N=D['N']))
o=np.array([-.8465,0,0]); r=S.ray((-.8465,0,2.),(0,0,-1.)); p=np.array(r[0],float)*1e3; n=np.array(r[1],float); print('точка',p.round(2),'нормаль',n.round(4)); n[1]=0; n/=np.linalg.norm(n); u=np.cross((0,1.,0),n); u/=np.linalg.norm(u); print('вдоль',u.round(4))
R=np.stack([np.array((0,1.,0)),np.cross(n,(0,1.,0)),n]); 
for rad in (30,41,47.5,55,65):
    h=[]
    for a in np.radians(np.arange(0,360,30)):
        q=p+(R[0]*np.cos(a)+R[1]*np.sin(a))*rad; s=S.ray((q+n*40)*1e-3,-n); h.append((np.array(s[0],float)*1e3-p)@n)
    print('r',rad,'по кругу от +y:',np.round(h,2))
