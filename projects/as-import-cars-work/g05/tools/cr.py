"""cr.py <выход> <масштаб> "камера:x0,y0,x1,y1[:гамма]" … : вырезка фото (координаты кадра 1920) с линейкой в пикселях кадра"""
import sys, json, os
from PIL import Image, ImageDraw
import numpy as np
R=[]
for a in sys.argv[3:]:
    p=a.split(':'); cam=p[0]; x0,y0,x1,y1=map(float,p[1].split(',')); g=float(p[2]) if len(p)>2 else 1.; J=json.load(open(f'cam-{cam}.json')); f='../ref/big/'+J['photo'].split('/')[-1]; f=f if os.path.exists(f) else J['photo']; im=Image.open(f).convert('RGB'); k=im.width/J['size'][0]; s=float(sys.argv[2])
    q=im.crop([int(v*k) for v in (x0,y0,x1,y1)]).resize((int((x1-x0)*s),int((y1-y0)*s)),3); q=Image.fromarray((np.clip(np.asarray(q)/255.,0,1)**g*255).astype('uint8')); d=ImageDraw.Draw(q); st=10 if s>=6 else 50
    for x in range(int(x0//st+1)*st,int(x1),st): d.line([((x-x0)*s,0),((x-x0)*s,7)],fill=(255,0,0)); d.text(((x-x0)*s+2,7),str(x),fill=(255,0,0))
    for y in range(int(y0//st+1)*st,int(y1),st): d.line([(0,(y-y0)*s),(7,(y-y0)*s)],fill=(255,0,0)); d.text((9,(y-y0)*s-6),str(y),fill=(255,0,0))
    d.text((q.width-90,4),a.split(':')[0],fill=(255,0,0)); R.append(q)
W=max(q.width for q in R); m=Image.new('RGB',(W,sum(q.height+6 for q in R)),'white'); y=0
for q in R: m.paste(q,(0,y)); y+=q.height+6
m.save(sys.argv[1],quality=93); print(m.size)
