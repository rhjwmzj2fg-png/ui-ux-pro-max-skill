# развёртка фото в осях ручки (передняя система): orp.py <выход> <мм/px> x0,x1,z0,z1 <f|r> [гамма] [сетка] [камеры]
import sys,os,json; sys.path.insert(0,os.environ['X5DIR']); sys.path.insert(0,os.environ['PYTHONPATH'])
import numpy as np, car, slz
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, distance_transform_edt as E
from scipy.spatial.transform import Rotation as Ro
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out,s,box,wh=sys.argv[1],float(sys.argv[2]),[float(v) for v in sys.argv[3].split(',')],sys.argv[4]; g=float(sys.argv[5]) if len(sys.argv)>5 else 1.; gr=float(sys.argv[6]) if len(sys.argv)>6 else 10; cams=(sys.argv[7] if len(sys.argv)>7 else 'x31s,x28s,x27s,x32s').split(',')
x0,x1,z0,z1=box; c=car.Car(); loc=lambda P: np.stack([P[...,0],P[...,2],-P[...,1]],-1)*1e3; p=np.load('hicp.npy'); ca,cb=np.array([1530,1007,955.]),np.array([2641,1072,945.]); R=Ro.from_rotvec(p[:3])
to=(lambda X:X) if wh=='f' else (lambda X:R.apply(X.reshape(-1,3)-cb).reshape(X.shape)+ca+p[3:6]); fr=(lambda X:X) if wh=='f' else (lambda X:R.inv().apply(X.reshape(-1,3)-ca-p[3:6]).reshape(X.shape)+cb)
P=np.concatenate([to(loc(np.asarray(c.raw(i)['P']))) for i in ((737,739,740,1143,1144) if wh=='f' else (668,669,670,1017))]); t=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(P.size//3).reshape(-1,3).tolist()); nx,nz=int((x1-x0)/1.5)+1,int((z1-z0)/1.5)+1; H=np.full((nz,nx),np.nan)
for i,z in enumerate(np.linspace(z0,z1,nz)):
    for j,x in enumerate(np.linspace(x0,x1,nx)):
        r=t.ray_cast(Vector((x,z,1200.)),Vector((0,0,-1.)))
        if r[0] is not None: H[i,j]=r[0][2]
m=np.isnan(H); k=E(m,return_indices=True)[1]; H=H[k[0],k[1]] if m.any() else H
w,h=int((x1-x0)/s),int((z1-z0)/s); X,Z=np.meshgrid(x0+(np.arange(w)+.5)*s,z1-(np.arange(h)+.5)*s); Y=map_coordinates(H,[(Z-z0)/(z1-z0)*(nz-1),(X-x0)/(x1-x0)*(nx-1)],order=1,mode='nearest'); Q=fr(np.stack([X,Z,Y],-1)); W=[]
for cam in cams:
    u=slz.U(cam); q=u.px(np.stack([Q[...,0],-Q[...,2],Q[...,1]],-1).reshape(-1,3)); im=Image.open(u.J['photo']).convert('RGB'); k=im.width/u.J['size'][0]; A=np.asarray(im)/255.; a=np.stack([map_coordinates(A[...,b],[q[:,1]*k-.5,q[:,0]*k-.5],order=3,mode='nearest') for b in range(3)],-1).reshape(h,w,3); I=Image.fromarray((np.clip(a,0,1)**(1/g)*255).astype(np.uint8)); D=ImageDraw.Draw(I)
    for t_ in np.arange(np.ceil(x0/gr)*gr,x1,gr): D.line([((t_-x0)/s,0),((t_-x0)/s,h)],fill=(255,220,0) if round(t_)%50 else (255,120,0)); D.text(((t_-x0)/s+2,1),f'{t_:.0f}',fill=(255,0,60))
    for t_ in np.arange(np.ceil(z0/gr)*gr,z1,gr): D.line([(0,(z1-t_)/s),(w,(z1-t_)/s)],fill=(0,200,255)); D.text((1,(z1-t_)/s+1),f'{t_:.0f}',fill=(255,0,60))
    D.text((w-60,h-14),cam+wh,fill=(255,0,60)); W.append(I)
c_=2 if len(W)>1 else 1; r_=(len(W)+c_-1)//c_; C=Image.new('RGB',(c_*w+8*(c_-1),r_*h+8*(r_-1)))
for i,I in enumerate(W): C.paste(I,((i%c_)*(w+8),(i//c_)*(h+8)))
C.save(out,quality=94); print(C.size)
