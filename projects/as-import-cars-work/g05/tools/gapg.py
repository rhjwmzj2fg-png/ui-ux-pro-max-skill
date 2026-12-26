"""gapg.py: положение щели «крыло – дверь багажника» по высоте в четырёх снимках (y по поверхности CAD), слева и справа"""
import numpy as np, car, slz, rear, sys
from PIL import Image
from mathutils.bvhtree import BVHTree; from mathutils import Vector
c=car.Car(); P=np.concatenate([np.asarray(c.raw(n)['P']) for n in (413,414,1267,564,563)]); T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(P.size//3).reshape(-1,3).tolist())
Z=[float(v) for v in sys.argv[1].split(',')]; cams=sys.argv[2].split(',')
def row(z,s):
    y=np.arange(560,760,.5)*s; X=np.full(len(y),np.nan)
    for i,b in enumerate(y):
        q=T.ray_cast(Vector((6.,b*1e-3,z*1e-3)),Vector((-1.,0,0)))[0]
        if q is not None: X[i]=q[0]*1e3
    k=np.isfinite(X); X=np.interp(np.arange(len(y)),np.arange(len(y))[k],X[k]); from scipy.ndimage import median_filter,gaussian_filter1d; X=gaussian_filter1d(median_filter(X,31),8); return y,X
R={}
for cam in cams:
    U=slz.U(cam); im=Image.open('../ref/big/'+U.J['photo'].split('/')[-1]) if False else None
    import os; f=U.J['photo']; f=f if os.path.exists(f) else '../ref/hi/'+os.path.basename(f); b='../ref/big/'+os.path.basename(f); A=Image.open(b if os.path.exists(b) else f).convert('L'); k=A.width/1920; a=np.asarray(A,float)
    from scipy.ndimage import map_coordinates,gaussian_filter; a=gaussian_filter(a,.6*k/2)
    for s in (-1,1):
        if s>0 and cam[0]=='x': continue
        for z in Z:
            y,X=row(z,s); q=np.array([U.px(np.array((x,v,z))) for x,v in zip(X,y)]); g=np.mean([map_coordinates(a,[(q[:,1]+d)*k,q[:,0]*k],order=1,mode='nearest') for d in (-.5,0,.5)],0); R[cam,s,z]=(y,X,g)
np.savez('gapg.npz',**{f'{a}|{b}|{z}':np.array(v) for (a,b,z),v in R.items()})
from scipy.ndimage import gaussian_filter1d as gf
for z in Z:
    o=[]
    for cam in cams:
        for s in (-1,1):
            if (cam,s,z) not in R: continue
            y,X,g=R[cam,s,z]; m=gf(g,60); d=np.abs(y); w=(d>620)&(d<720); h=(m-g)*w; i=int(np.argmax(h)); t=h>h[i]/2; a=i
            while a>0 and t[a-1]: a-=1
            b_=i
            while b_<len(y)-1 and t[b_+1]: b_+=1
            o.append('%s%s %.1f(%.1f..%.1f|%d)'%(cam,'L' if s<0 else 'R',(d[a]+d[b_])/2,d[a],d[b_],h[i]))
    print(int(z),'  '.join(o))
