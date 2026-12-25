# фото, спроецированное на НАСТОЯЩУЮ поверхность деталей и снятое прямо: srf.py <камера> "(центр)" "(вправо)" "(вверх)" <мм> <мм> <px/мм> <выход> <шаг сетки> "<номера>" [яркость] [старт лучей, м]
import sys, os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import numpy as np, json, car, lib as L
from scipy.ndimage import map_coordinates, zoom
from scipy.spatial.transform import Rotation as Ro
from PIL import Image, ImageDraw, ImageFont
a=sys.argv; C=json.load(open(f'cam-{a[1]}.json')); f=L.F(eval(a[2]),eval(a[3]),eval(a[4])); W,H,k=float(a[5]),float(a[6]),float(a[7]); st=float(a[9]); ids=eval('['+a[10]+']'); br=float(a[11]) if len(a)>11 else 1.; far=float(a[12]) if len(a)>12 else .06
c=car.Car(); sk=L.Skin(c.smooth(*ids,k=4)); nx,ny=int(W/1.0)+1,int(H/1.0)+1; us=np.linspace(-W/2,W/2,nx); vs=np.linspace(H/2,-H/2,ny); D=np.full((ny,nx),np.nan)
for i,v in enumerate(vs):
    for j,u in enumerate(us):
        h,_=sk.ray(f[0]+(u*f[1][0]+v*f[1][1])*1e-3+f[1][2]*far,-f[1][2]); D[i,j]=np.nan if h is None else (h-f[0])@f[1][2]
m=np.isnan(D); from scipy import ndimage; D[m]=D[tuple(ndimage.distance_transform_edt(m,return_distances=False,return_indices=True))][m]
w,h=int(W*k),int(H*k); Z=np.array(Image.fromarray(D.astype(np.float32)).resize((w,h),Image.BILINEAR)); M=np.array(Image.fromarray(m.astype(np.uint8)*255).resize((w,h)))>127
uu,vv=np.meshgrid(np.linspace(-W/2,W/2,w)*1e-3,np.linspace(H/2,-H/2,h)*1e-3); X=f[0]+uu[...,None]*f[1][0]+vv[...,None]*f[1][1]+Z[...,None]*f[1][2]
R=Ro.from_rotvec(C['rvec']).as_matrix(); q=(X-np.array(C['eye']))@R.T; x=q[...,0]/q[...,2]; y=q[...,1]/q[...,2]; d=1+C['k1']*(x*x+y*y); W0,H0=C['size']; px=W0/2+C['f']*x*d; py=H0/2+C['f']*y*d
p=C['photo'].replace('/hi/','/big/').replace(' ','_'); p=p if os.path.exists(p) else C['photo']; im=Image.open(p).convert('RGB'); s=im.width/W0; A=np.asarray(im,np.float32); o=np.stack([map_coordinates(A[...,i],[py*s-.5,px*s-.5],order=1,mode='constant') for i in range(3)],-1); o=np.clip(o*br,0,255).astype(np.uint8); o[M]=(o[M]*.35).astype(np.uint8); g=Image.fromarray(o); g.save(a[8].replace('.jpg','-raw.png')); dr=ImageDraw.Draw(g); F=ImageFont.load_default(13)
for t in np.arange(np.ceil(-W/2/st)*st,W/2,st): X_=(t+W/2)*k; dr.line([(X_,0),(X_,h)],fill=(160,160,0) if t else (255,255,0)); dr.text((X_+2,1),'%g'%t,fill=(255,255,0),font=F,stroke_width=2,stroke_fill=(0,0,0))
for t in np.arange(np.ceil(-H/2/st)*st,H/2,st): Y=(H/2-t)*k; dr.line([(0,Y),(w,Y)],fill=(0,130,130) if t else (0,255,255)); dr.text((2,Y+1),'%g'%t,fill=(0,255,255),font=F,stroke_width=2,stroke_fill=(0,0,0))
g.save(a[8],quality=93); print(g.size,'разрешение фото: %.2f px/мм'%(s*C['f']/np.median(q[...,2])/1000))
