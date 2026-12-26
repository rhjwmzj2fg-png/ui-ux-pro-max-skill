# «ортофото» бокового воздухозаборника на огибающей поверхности S(y,z): orS.py <выход> мм/px y0,y1,z0,z1 камера[,камера] [гамма] [сдвиг наружу мм]
import sys; sys.argv,av=[sys.argv[0]],sys.argv
exec(open('fr5.py').read().split("T=dict(")[0])
import json, os, car as _c
if os.environ.get("FOG"):
    _V=_c.Car().raw(1233)["P"].reshape(-1,3); _k=np.linalg.lstsq(np.c_[_V[:,1:],np.ones(len(_V)),_V[:,1]**2,_V[:,2]**2,_V[:,1]*_V[:,2]],_V[:,0],rcond=None)[0]; FS=lambda A:np.c_[A,np.ones(len(A)),A[:,0]**2,A[:,1]**2,A[:,0]*A[:,1]]@_k; print("плоскость фары, остаток мм",(np.abs(FS(_V[:,1:])-_V[:,0]).max()*1e3).round(2))
from PIL import Image, ImageDraw, ImageFont; from scipy import ndimage; from scipy.spatial.transform import Rotation as Ro
k=float(av[2]); Y0,Y1,Z0,Z1=[float(v) for v in av[3].split(',')]; G=float(av[5]) if len(av)>5 else 1.4; off=float(av[6])*1e-3 if len(av)>6 else 0.
W,H=int((Y1-Y0)/k),int((Z1-Z0)/k); y=Y1-(np.arange(W)+.5)*k; z=Z1-(np.arange(H)+.5)*k; gy,gz=np.linspace(Y0,Y1,50)*1e-3,np.linspace(Z0,Z1,50)*1e-3
from scipy.interpolate import RectBivariateSpline as RS
A=np.stack(np.meshgrid(gy,gz,indexing='ij'),-1).reshape(-1,2); q=RS(gy,gz,(FS(A) if os.environ.get("FOG") else S(A)).reshape(50,50)); xx=q(np.sort(y)*1e-3,np.sort(z)*1e-3)[::-1][:,::-1].T-off; yy,zz=np.meshgrid(y*1e-3,z*1e-3); Q=np.stack([xx,yy,zz],-1); ims=[]; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
for n in av[4].split(','):
    C=tri3.cam(n); R=Ro.from_rotvec(C['rvec']).as_matrix(); p=(Q-np.array(C['eye']))@R.T; a=p[...,:2]/p[...,2:]; r2=(a**2).sum(-1); d=1+C.get('k1',0)*r2+C.get('k2',0)*r2*r2; p=a*d[...,None]*C['f']+np.array(C['size'])/2+np.array(C.get('c0',[0,0]))
    im=np.asarray(Image.open(C['photo']).convert('RGB'),np.float32); s=im.shape[1]/C['size'][0]; o=np.stack([ndimage.map_coordinates(im[...,i],[p[...,1]*s-.5,p[...,0]*s-.5],order=3,mode='constant') for i in range(3)],-1).clip(0,255); o=255*(o/255)**(1/G)
    I=Image.fromarray(o.astype(np.uint8)); D=ImageDraw.Draw(I)
    for g in range(int(np.ceil(Y0/10)*10),int(Y1),10): X=(Y1-g)/k; D.line([X,0,X,H],fill=(150,120,0) if g%50 else (255,60,60),width=1); D.text((X+2,1),str(-g),font=f,fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0))
    for g in range(int(np.ceil(Z0/10)*10),int(Z1),10): X=(Z1-g)/k; D.line([0,X,W,X],fill=(0,130,130) if g%50 else (60,200,255),width=1); D.text((1,X+1),str(g),font=f,fill=(0,255,255),stroke_width=1,stroke_fill=(0,0,0))
    ims.append(I)
S_=Image.new('RGB',(W,sum(i.height+4 for i in ims))); t=0
for i in ims: S_.paste(i,(0,t)); t+=i.height+4
S_.save(av[1],quality=92); print(S_.size)
