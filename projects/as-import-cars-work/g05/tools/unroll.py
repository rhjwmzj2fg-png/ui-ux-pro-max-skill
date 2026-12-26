# развёртка фото на цилиндрическую поверхность консоли: python unroll.py выход яркость px/мм s0,s1
import sys, numpy as np; from tri3 import cam; from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import CubicSpline; from scipy.ndimage import map_coordinates; from scipy.spatial.transform import Rotation as Ro
PR=np.array([(1.758,.8925),(1.776,.8835),(1.791,.872),(1.810,.850),(1.8255,.8264),(1.8372,.795),(1.8445,.765),(1.850,.738),(1.8535,.705),(1.8545,.673),(1.854,.640)])
t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PR,axis=0),axis=1))]*1e3; CS=CubicSpline(t,PR)
if __name__=='__main__':
    print('длина профиля',t.round(0)); C=cam('c10'); a=np.asarray(Image.open(C['photo'].replace('/hi/','/big/')).convert('RGB'),float); k=a.shape[1]/C['size'][0]; s=float(sys.argv[3]); s0,s1=[float(v) for v in sys.argv[4].split(',')]; u0,u1=-100,100
    W,H=int((u1-u0)*s),int((s1-s0)*s); u,v=np.meshgrid(u0+(np.arange(W)+.5)/s,s0+(np.arange(H)+.5)/s); q=CS(v); P=np.stack([q[...,0],u*1e-3,q[...,1]],-1); R=Ro.from_rotvec(C['rvec']).as_matrix(); c=(P-np.array(C['eye']))@R.T; X,Y=c[...,0]/c[...,2],c[...,1]/c[...,2]; d=1+C['k1']*(X*X+Y*Y); x,y=C['size'][0]/2+C['f']*X*d,C['size'][1]/2+C['f']*Y*d
    im=np.stack([map_coordinates(a[...,i],[y*k-.5,x*k-.5],order=1) for i in range(3)],-1); im=255*(im/255)**(1/float(sys.argv[2])); g=Image.fromarray(im.clip(0,255).astype(np.uint8)); z=ImageDraw.Draw(g,'RGBA'); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
    for i in range(int(np.ceil(u0/10))*10,u1,10): X_=(i-u0)*s; z.line((X_,0,X_,H),fill=(255,255,0,60)); z.text((X_+2,1),str(i),font=f,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
    for i in range(int(np.ceil(s0/10))*10,int(s1),10): Y_=(i-s0)*s; z.line((0,Y_,W,Y_),fill=(0,255,255,60)); z.text((1,Y_+1),str(i),font=f,fill=(0,255,255),stroke_width=2,stroke_fill=(0,0,0))
    g.save(sys.argv[1],quality=92); print(g.size)
