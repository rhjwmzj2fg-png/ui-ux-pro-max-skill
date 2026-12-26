# линии (мир, м) поверх участка фото: ovl.py <камера> x0,y0,x1,y1 <ширина> <выход> [яркость]  берёт линии из ovl.json {имя: [[x,y,z]..]}
import sys, json, numpy as np; from PIL import Image, ImageDraw; from tri3 import cam, proj
c=sys.argv[1]; x0,y0,x1,y1=[float(v) for v in sys.argv[2].split(',')]; W=int(sys.argv[3]); g=float(sys.argv[5]) if len(sys.argv)>5 else 1.6; C=cam(c); a=Image.open(f'../ref/big/BMW_G05_X5_xDrive40i_M_Sport_Merino_Leather_Coffee_({c[1:]}).jpg').convert('RGB'); s=a.width/1920; k=W/(x1-x0)
b=a.crop([int(v*s) for v in (x0,y0,x1,y1)]).resize((W,int(W*(y1-y0)/(x1-x0))),Image.LANCZOS).point(lambda v:min(255,int(255*(v/255)**(1/g)))); d=ImageDraw.Draw(b); cols=['#ff3030','#30ff30','#40a0ff','#ffff30','#ff40ff','#30ffff','#ff9020']
from scipy.spatial.transform import Rotation as Ro
R=Ro.from_rotvec(C['rvec']).as_matrix(); e=np.array(C['eye'])
for i,(n,P) in enumerate(json.load(open('ovl.json')).items()):
    P=np.array(P); q=[(None if (R@(p-e))[2]<.05 else proj(C,p)) for p in P]
    for u,v in zip(q[:-1],q[1:]):
        if u is not None and v is not None and np.hypot(*(u-v))<400: d.line([(u[0]-x0)*k,(u[1]-y0)*k,(v[0]-x0)*k,(v[1]-y0)*k],fill=cols[int(n.split('_')[0])%7],width=2)
b.save(sys.argv[4],quality=88); print(b.size)
