import sys, json, numpy as np; sys.path.insert(0,'.')
from tri3 import cam, proj; from PIL import Image, ImageDraw, ImageFont
C=cam('c10'); d=json.load(open('seam-rb.json')); x0,y0,x1,y1=[float(v) for v in sys.argv[1].split(',')]; W=int(sys.argv[2]); k=W/(x1-x0)
p=C['photo'].replace('/hi/','/big/'); im=Image.open(p).convert('RGB'); s=im.width/C['size'][0]; g=im.crop([int(v*s) for v in (x0,y0,x1,y1)]).resize((W,int((y1-y0)*k)),Image.LANCZOS); g=g.point(lambda v:min(255,int(255*(v/255)**.77))); dr=ImageDraw.Draw(g); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
cols=['#00ffff','#ffff00','#ff40ff','#40ff40','#ff8000','#80a0ff']
for i,(n,l) in enumerate(d.items()):
    if len(sys.argv)>4 and not any(n.startswith(q) for q in sys.argv[4].split(',')): continue
    for sg in (1,-1):
        P=np.array(l)*[1,sg,1]; q=np.array([proj(C,v) for v in P]); q=(q-[x0,y0])*k; dr.line([tuple(v) for v in q],fill=cols[i%6],width=2); m=q[len(q)//2]
        if 0<m[0]<W and 0<m[1]<g.height: dr.text(tuple(m+3),n+('' if sg>0 else '-'),font=f,fill=cols[i%6],stroke_width=2,stroke_fill='black')
g.save(sys.argv[3],quality=92); print(g.size)
