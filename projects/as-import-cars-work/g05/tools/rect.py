# выпрямить участок фото в плоскость (мм): python rect.py <камера> "(начало)" "(ось u)" "(ось v)" u0,u1,v0,v1 <px/мм> <выход> [сетка мм] [яркость] [сдвиг по нормали мм]
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
sys.path.insert(0,'.'); from tri3 import cam
from scipy.spatial.transform import Rotation as Ro
def rect(name,O,U,V,box,k,out=None,grid=10,gain=1.,dn=0.):
    C=cam(name); O,U,V=[np.array(q,float) for q in (O,U,V)]; U/=np.linalg.norm(U); V=V-U*(U@V); V/=np.linalg.norm(V); N=np.cross(U,V); O=O+N*dn*1e-3
    p=C['photo'].replace('/hi/','/big/'); a=np.asarray(Image.open(p).convert('RGB'),float); s=a.shape[1]/C['size'][0]; u0,u1,v0,v1=box; W,H=int((u1-u0)*k),int((v1-v0)*k)
    u,v=np.meshgrid(u0+(np.arange(W)+.5)/k,v1-(np.arange(H)+.5)/k); P=O+(u[...,None]*U+v[...,None]*V)*1e-3; R=Ro.from_rotvec(C['rvec']).as_matrix(); q=(P-np.array(C['eye']))@R.T; x,y=q[...,0]/q[...,2],q[...,1]/q[...,2]; d=1+C.get('k1',0)*(x*x+y*y); X=x*d*C['f']+C['size'][0]/2; Y=y*d*C['f']+C['size'][1]/2
    im=np.stack([map_coordinates(a[...,c],[Y*s-.5,X*s-.5],order=1,mode='constant') for c in range(3)],-1); im=255*np.clip(im/255,0,1)**(1/gain); g=Image.fromarray(im.astype(np.uint8))
    if grid:
        d_=ImageDraw.Draw(g,'RGBA'); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
        for t in np.arange(np.ceil(u0/grid)*grid,u1,grid): z=(t-u0)*k; d_.line((z,0,z,H),fill=(255,255,0,70)); d_.text((z+2,1),'%g'%t,font=f,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
        for t in np.arange(np.ceil(v0/grid)*grid,v1,grid): z=(v1-t)*k; d_.line((0,z,W,z),fill=(0,255,255,70)); d_.text((1,z+1),'%g'%t,font=f,fill=(0,255,255),stroke_width=2,stroke_fill=(0,0,0))
    if out: g.save(out,quality=92)
    return im,(X.min(),X.max(),Y.min(),Y.max())
if __name__=='__main__':
    A=sys.argv; r=rect(A[1],eval(A[2]),eval(A[3]),eval(A[4]),[float(t) for t in A[5].split(',')],float(A[6]),A[7],float(A[8]) if len(A)>8 else 10,float(A[9]) if len(A)>9 else 1,float(A[10]) if len(A)>10 else 0); print(r[0].shape[:2][::-1],'px фото x %.0f..%.0f y %.0f..%.0f'%r[1])
