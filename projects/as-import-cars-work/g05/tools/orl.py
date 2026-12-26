"""orl.py <выход> <мм/px> y0,y1,z0,z1 "камера[:сдвиг y,z]" … : снимок, развёрнутый на поверхность двери багажника (564,565,1267), y и z в мм; поверх контуры букв BMW (GRID=1: сетка 10 мм, LET=0: без контуров)"""
import sys, os, numpy as np, car, slz, lib as L
from PIL import Image, ImageDraw
from mathutils.bvhtree import BVHTree; from mathutils import Vector
from scipy.ndimage import map_coordinates
c=car.Car(); out,mm=sys.argv[1],float(sys.argv[2]); y0,y1,z0,z1=map(float,sys.argv[3].split(',')); lift=float(os.environ.get('LIFT','2.5'))
P=np.concatenate([np.asarray(c.raw(n)['P']) for n in (564,565,1267,566,563)]); T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(P.size//3).reshape(-1,3).tolist())
ys=np.arange(y0,y1,4.); zs=np.arange(z0,z1+4,4.); X=np.array([[(lambda q: np.nan if q is None else q[0]*1e3)(T.ray_cast(Vector((6.,a*1e-3,b*1e-3)),Vector((-1.,0,0)))[0]) for a in ys] for b in zs]); X=np.where(np.isfinite(X),X,np.nanmedian(X))
W,H=int((y1-y0)/mm),int((z1-z0)/mm); yy=y0+(np.arange(W)+.5)*mm; zz=z1-(np.arange(H)+.5)*mm; Y,Z=np.meshgrid(yy,zz); D=map_coordinates(X,[(Z-z0)/4,(Y-y0)/4],order=1,mode='nearest')+lift
R=[]
for a in sys.argv[4:]:
    cam,*s=a.split(':'); sy,sz=map(float,s[0].split(',')) if s and s[0] else (0,0); U=slz.U(cam); f=os.path.basename(U.J['photo']); b='../ref/big/'+f; im=Image.open(b if os.path.exists(b) else '../ref/hi/'+f).convert('RGB'); k=im.width/1920; q=U.px(np.stack([D.ravel(),(Y+sy).ravel(),(Z+sz).ravel()],-1)); A=np.asarray(im,float); g=float(os.environ.get('GAM','1')); O=np.stack([map_coordinates(A[...,i],[q[:,1]*k,q[:,0]*k],order=3,mode='nearest').reshape(H,W) for i in range(3)],-1); O=255*(np.clip(O,0,255)/255)**(1/g); m=Image.fromarray(O.astype(np.uint8)); d=ImageDraw.Draw(m); px=lambda y,z: ((y-y0)/mm,(z1-z)/mm)
    if os.environ.get('LET','1')!='0':
        for n in range(1201,1214):
            w,V=__import__('geo').weld(np.asarray(c.raw(n)['P']),2e-5) if False else (None,None); E={}; Q=np.round(np.asarray(c.raw(n)['P'])*1e3,1); N=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
            for t,(tr,nn) in enumerate(zip(Q,N)):
                if nn[0]<.25: continue
                for i in range(3): e=tuple(sorted((tuple(tr[i]),tuple(tr[(i+1)%3])))); E.setdefault(e,[]).append(nn)
            for (p,r),ns in E.items():
                if len(ns)==1 or ns[0]@ns[1]<.985: d.line([px(p[1],p[2]),px(r[1],r[2])],fill=(255,40,40) if len(ns)==1 else (40,140,255))
    if os.environ.get('GRID'):
        for v in np.arange(np.ceil(y0/10)*10,y1,10): d.line([px(v,z0),px(v,z1)],fill=(255,210,0)); d.text((px(v,z1)[0]+2,2),str(int(v)),fill=(200,0,200))
        for v in np.arange(np.ceil(z0/10)*10,z1,10): d.line([px(y0,v),px(y1,v)],fill=(0,200,220)); d.text((2,px(0,v)[1]+1),str(int(v)),fill=(200,0,200))
    R.append(m)
m=Image.new('RGB',(W,(H+6)*len(R))); [m.paste(r,(0,i*(H+6))) for i,r in enumerate(R)]; m.save(out,quality=93); print(m.size)
