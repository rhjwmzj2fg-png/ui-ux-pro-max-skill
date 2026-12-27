import numpy as np, car, asm, lib as L
c=car.Car(); D=asm.smooth(c,(409,418),4,True); P=np.asarray(D['P'],float)*1e3; R=np.asarray(c.raw(409)['P'],float)*1e3; g=np.asarray(asm.smooth(c,(1268,),4,True)['P'],float)*1e3
def sec(P,y,xm=1260,w=60):
    out=[]
    for t in P[(P[:,:,1].min(1)<y)&(P[:,:,1].max(1)>y)&(P[:,:,0].min(1)<xm)&(P[:,:,2].min(1)>1540)]:
        s=t[:,1]-y; pts=[]
        for i in range(3):
            j=(i+1)%3
            if s[i]*s[j]<0: pts.append(t[i]+(t[j]-t[i])*s[i]/(s[i]-s[j]))
        if len(pts)==2: out.append(pts)
    return np.array(out)
def at(S,x):   # высота верхней поверхности на x
    z=[]
    for a,b in S:
        if min(a[0],b[0])<=x<=max(a[0],b[0]) and abs(a[0]-b[0])>1e-6: z.append(a[2]+(b[2]-a[2])*(x-a[0])/(b[0]-a[0]))
    return max(z) if z else np.nan
from scipy.interpolate import CubicSpline as CS
V=np.array([(1128.8,0,1607.7),(1129.6,66.5,1607.4),(1131.9,132.4,1606.8),(1135.7,196.9,1605.7),(1140.9,259.6,1604.2),(1147.4,319.8,1602.3),(1155.1,377.3,1600.1)]); Y=np.r_[-V[:0:-1,1],V[:,1]]; cx=CS(Y,np.r_[V[:0:-1,0],V[:,0]]); cz=CS(Y,np.r_[V[:0:-1,2],V[:,2]])
print('  y     гребень x,z | превышение сглаженной над гребнем при dx=0,1,3,6,12  | передняя грань x на z гребня −1.2,-2.5,-6 (минус x гребня)')
for y in range(-150,-236,-5):
    S=sec(P,y+.3); X,Z=float(cx(y)),float(cz(y)); h=[at(S,X+d)-Z for d in (0,1,3,6,12)]; f=[]
    for dz in (-.6,-1.2,-2.5,-6):
        xs=[a[0]+(b[0]-a[0])*(Z+dz-a[2])/(b[2]-a[2]) for a,b in S if min(a[2],b[2])<=Z+dz<=max(a[2],b[2]) and abs(a[2]-b[2])>1e-6]; f.append(min(xs)-X if xs else np.nan)
    print('%5d  %.1f %.1f | '%(y,X,Z)+' '.join('%5.2f'%v for v in h)+' | '+' '.join('%5.2f'%v for v in f))
