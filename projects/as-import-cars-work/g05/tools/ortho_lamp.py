# «ортофото» левой фары: снимки, разложенные на поверхность x=f(y): координаты кадра = (y, z) в мм. ortho.py <выход> [мм/px] [сдвиг вглубь мм]
import sys, json, numpy as np; from PIL import Image, ImageDraw, ImageFont; from scipy import ndimage; from tri3 import cam
from scipy.spatial.transform import Rotation as Ro
Y0,Y1,Z0,Z1=[float(v) for v in (sys.argv[4].split(',') if len(sys.argv)>4 else (-900,-490,745,945))]; k=float(sys.argv[2]) if len(sys.argv)>2 else .25; dx=float(sys.argv[3]) if len(sys.argv)>3 else 0
W,H=int((Y1-Y0)/k),int((Z1-Z0)/k); y=Y1-(np.arange(W)+.5)*k; z=Z1-(np.arange(H)+.5)*k; yy,zz=np.meshgrid(y,z)       # слева внутренний угол (к решётке), как на снимке спереди
import os
PL=dict(drl=([490,575,701,720,736,866,935],[-796,-744,-666.5,-655,-641,-541,-487]),mod=([490,560,701,735,866,935],[-760,-722,-636,-612,-512,-459])); SF=os.environ.get('SURF','drl'); xx=(np.interp(-yy,*PL[SF]) if SF in PL else float(SF)+0*yy)+dx; Q=np.stack([xx,yy,zz],-1)*1e-3; ims=[]
V=[v.split(':') for v in (sys.argv[5].split(',') if len(sys.argv)>5 else ['mw4L','mw4R:m','mw3L','mw3R:m','p44L'])]
for v in V:
    C=cam(v[0]); P=Q*([1,-1,1] if len(v)>1 else [1,1,1]); R=Ro.from_rotvec(C['rvec']).as_matrix(); q=(P-np.array(C['eye']))@R.T; a=q[...,:2]/q[...,2:]; r2=(a**2).sum(-1); d=1+C.get('k1',0)*r2+C.get('k2',0)*r2*r2; p=a*d[...,None]*C['f']+np.array(C['size'])/2+np.array(C.get('c0',[0,0]))
    im=np.asarray(Image.open(C['photo']).convert('RGB'),np.float32); s=im.shape[1]/C['size'][0]; o=np.stack([ndimage.map_coordinates(im[...,i],[p[...,1]*s-.5,p[...,0]*s-.5],order=3,mode='constant') for i in range(3)],-1).clip(0,255); o=255*(o/255)**.62
    I=Image.fromarray(o.astype(np.uint8)); D=ImageDraw.Draw(I); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
    for g in range(int(np.ceil(Y0/10)*10),int(Y1),10): X=(Y1-g)/k; D.line([X,0,X,H],fill=(150,120,0) if g%50 else (255,60,60),width=1); (g%50==0 or k<.2) and D.text((X+2,1),str(-g),font=f,fill=(255,255,0))
    for g in range(int(np.ceil(Z0/10)*10),int(Z1),10): X=(Z1-g)/k; D.line([0,X,W,X],fill=(0,110,110) if g%50 else (60,200,255),width=1); D.text((1,X+1),str(g),font=f,fill=(0,255,255))
    D.text((W-120,H-20),v[0],font=f,fill=(255,255,255)); ims.append(I)
S=Image.new('RGB',(W,sum(i.height+4 for i in ims))); t=0
for i in ims: S.paste(i,(0,t)); t+=i.height+4
S.save(sys.argv[1],quality=92); print(S.size)
