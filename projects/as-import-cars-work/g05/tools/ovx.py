# линии ovl.json поверх любого снимка с решённой камерой: ovx.py <камера> x0,y0,x1,y1 <ширина> <выход> [яркость] [m = отразить линии на другой борт] [сетка px]
import sys, json, numpy as np; from PIL import Image, ImageDraw, ImageFont; from tri3 import cam, proj
from scipy.spatial.transform import Rotation as Ro
c=sys.argv[1]; x0,y0,x1,y1=[float(v) for v in sys.argv[2].split(',')]; W=int(sys.argv[3]); g=float(sys.argv[5]) if len(sys.argv)>5 else 1.6; mir=len(sys.argv)>6 and 'm' in sys.argv[6]; st=float(sys.argv[7]) if len(sys.argv)>7 else 0
C=cam(c); a=Image.open(C['photo']).convert('RGB'); s=a.width/C['size'][0]; k=W/(x1-x0); b=a.crop([int(v*s) for v in (x0,y0,x1,y1)]).resize((W,int(W*(y1-y0)/(x1-x0))),Image.LANCZOS).point(lambda v:min(255,int(255*(v/255)**(1/g)))); d=ImageDraw.Draw(b); cols=['#ff3030','#30ff30','#40a0ff','#ffff30','#ff40ff','#30ffff','#ff9020']
if st:
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
    for x in np.arange(np.ceil(x0/st)*st,x1,st): d.line([(x-x0)*k,0,(x-x0)*k,b.height],fill='#806000'); d.text(((x-x0)*k+2,1),'%g'%x,font=f,fill='#ffff00')
    for y in np.arange(np.ceil(y0/st)*st,y1,st): d.line([0,(y-y0)*k,W,(y-y0)*k],fill='#006060'); d.text((1,(y-y0)*k+1),'%g'%y,font=f,fill='#00ffff')
R=Ro.from_rotvec(C['rvec']).as_matrix(); e=np.array(C['eye'])
for i,(n,P) in enumerate(json.load(open('ovl.json')).items()):
    P=np.array(P,float)*([1,-1,1] if mir else [1,1,1]); q=[(None if (R@(p-e))[2]<.05 else proj(C,p)) for p in P]
    for u,v in zip(q[:-1],q[1:]):
        if u is not None and v is not None and np.hypot(*(u-v))<400: d.line([(u[0]-x0)*k,(u[1]-y0)*k,(v[0]-x0)*k,(v[1]-y0)*k],fill=cols[int(n.split('_')[0])%7] if n.split('_')[0].isdigit() else cols[hash(n)%7],width=1)
b.save(sys.argv[4],quality=90); print(b.size)
