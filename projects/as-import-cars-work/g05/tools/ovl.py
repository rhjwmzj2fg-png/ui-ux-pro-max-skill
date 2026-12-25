# линии швов модуля bench поверх снимка: python ovl.py <камера> x0,y0,x1,y1 <ширина> <выход> [яркость] имена…
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, bench, tri3, json
from PIL import Image, ImageDraw
cam,box,W,out,br=sys.argv[1],[float(v) for v in sys.argv[2].split(',')],int(sys.argv[3]),sys.argv[4],float(sys.argv[5]); C=tri3.cam(cam)
src={'c10':'../ref/big/BMW_G05_X5_xDrive40i_M_Sport_Merino_Leather_Coffee_(10).jpg','c14':'../ref/big/2019_BMW_X5_30d_M_Sport_3.0_Backseats.jpg'}[cam]; I=Image.open(src).convert('RGB'); k=I.width/1920; s=W/(box[2]-box[0]); I=I.crop([int(v*k) for v in box]).resize((W,int((box[3]-box[1])*s)),3).point(lambda v:min(255,int((v/255)**(1/br)*255))); d=ImageDraw.Draw(I)
import lib as L
for i,n in enumerate(sys.argv[6:]):
    P=np.array(getattr(bench,n),float); q=np.array([tri3.proj(C,p)[:2] for p in P]); q=(q-box[:2])*s; col=['#00e5ff','#ff3df2','#ffe600','#38ff4a','#ff7a00','#ffffff'][i%6]; d.line([tuple(a) for a in q],fill=col,width=2); [d.ellipse([a[0]-3,a[1]-3,a[0]+3,a[1]+3],outline=col) for a in q]; d.text(tuple(q[len(q)//2]+4),n,fill=col)
I.save(out,quality=88); print(I.size)
