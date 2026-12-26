# кромка кармана передней двери: лучи камеры c3 на наружную поверхность карты (без выемки)
import sys, json, numpy as np
sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import lib as L
from tri3 import cam, ray, proj
z=np.load('dm.npz'); xs,zs,Y,I=z['xs'],z['zs'],z['Y'],z['I']
P=[]
for a in range(0,len(zs),5):
    for b in range(0,len(xs),5):
        x,h,y=xs[b],zs[a],Y[a,b]
        if I[a,b]==118 and y>-.779 and h>.50 and x<1.56 and x>.79: P.append((x*1e3,h*1e3,y*1e3))
P=np.array(P); print(len(P)); f=L.tps(P,300.); r=f(P[:,0],P[:,1])-P[:,2]; print('остаток',np.round(np.quantile(np.abs(r),[.5,.9,1]),1))
c=cam('c3')
def hit(p,mir=False,d=0):
    e,q=ray(c,*p); e,q=np.array(e,float),np.array(q,float)
    if q[1]>0: e=e*[1,-1,1]; q=q*[1,-1,1]
    t=0.
    lo,hi=.2,2.2
    for _ in range(50):
        t=(lo+hi)/2; X=e+q/np.linalg.norm(q)*t
        if X[1]*1e3 > float(f(np.array([X[0]*1e3]),np.array([X[2]*1e3]))[0])+d: lo=t
        else: hi=t
    return X
if __name__=='__main__':
    for name,pts,cc in json.load(open(sys.argv[1])):
        for p in pts: print(name,p,np.round(hit(p)*1e3,1))
