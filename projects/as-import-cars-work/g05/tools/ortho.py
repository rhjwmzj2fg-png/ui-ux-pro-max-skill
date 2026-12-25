# вид «в плане» по снимку: python ortho.py <камера> <центр x,y,z> <вправо> <вверх> <ширина мм> <высота мм> <px/мм> <выход> [сетка мм]
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
from scipy.spatial.transform import Rotation as Ro
S='/tmp/claude-0/s/616312895387/scratchpad/x5/'; C=json.load(open(S+f'cam-{sys.argv[1]}.json')); o=np.array(eval(sys.argv[2]),float); u=np.array(eval(sys.argv[3]),float); v=np.array(eval(sys.argv[4]),float); u/=np.linalg.norm(u); v-=u*(u@v); v/=np.linalg.norm(v)
w,h,k=float(sys.argv[5]),float(sys.argv[6]),float(sys.argv[7]); W,H=int(w*k),int(h*k); xx,yy=np.meshgrid((np.arange(W)+.5)/k-w/2,h/2-(np.arange(H)+.5)/k); X=o+(xx[...,None]*u+yy[...,None]*v)/1000
R=Ro.from_rotvec(C['rvec']).as_matrix(); c=(X-np.array(C['eye']))@R.T; x=c[...,0]/c[...,2]; y=c[...,1]/c[...,2]; d=1+C['k1']*(x*x+y*y); W0,H0=C['size']; px=W0/2+C['f']*x*d; py=H0/2+C['f']*y*d
p=C['photo'].replace('/hi/','/big/'); im=Image.open(p) if __import__('os').path.exists(p) else Image.open(C['photo']); s=im.width/W0; A=np.asarray(im.convert('RGB'),np.float32); out=np.stack([map_coordinates(A[...,i],[py*s-.5,px*s-.5],order=1,mode='constant') for i in range(3)],-1).astype(np.uint8)
g=Image.fromarray(out); st=float(sys.argv[9]) if len(sys.argv)>9 else 0
if st:
    q=ImageDraw.Draw(g,'RGBA'); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11)
    a=np.arange(np.ceil(-w/2/st)*st,w/2+.01,st)
    for t in a: X_=(t+w/2)*k; q.line([(X_,0),(X_,H)],fill=(255,255,0,90 if t else 200)); q.text((X_+2,1),f'{t:g}',font=f,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
    for t in np.arange(np.ceil(-h/2/st)*st,h/2+.01,st): Y_=(h/2-t)*k; q.line([(0,Y_),(W,Y_)],fill=(0,255,255,90 if t else 200)); q.text((1,Y_+1),f'{t:g}',font=f,fill=(0,255,255),stroke_width=2,stroke_fill=(0,0,0))
g.save(sys.argv[8],quality=92); print(g.size)
