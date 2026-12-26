import sys,numpy as np, car
from PIL import Image, ImageDraw, ImageFont
# сетка BMW поверх развёртки: ohm.py <развёртка> <плитка 0-3> x0,x1,z0,z1 <мм/px> <номер> <выход> <ширина>
src,t,box,s,num,out,W=sys.argv[1],int(sys.argv[2]),[float(v) for v in sys.argv[3].split(',')],float(sys.argv[4]),int(sys.argv[5]),sys.argv[6],int(sys.argv[7])
x0,x1,z0,z1=box; w,h=int((x1-x0)/s),int((z1-z0)/s); I=Image.open(src).crop(((t%2)*(w+8),(t//2)*(h+8),(t%2)*(w+8)+w,(t//2)*(h+8)+h)); k=W/w; I=I.resize((W,int(h*k)),3); D=ImageDraw.Draw(I); c=car.Car(); P=np.asarray(c.raw(num)['P']); P=np.stack([P[...,0],P[...,2],-P[...,1]],-1)*1e3; f=ImageFont.load_default(15)
q=(P[...,0].max(1)>x0)&(P[...,0].min(1)<x1)&(P[...,1].max(1)>z0)&(P[...,1].min(1)<z1); P=P[q]; px=lambda p:((p[0]-x0)/s*k,(z1-p[1])/s*k)
for T in P: D.polygon([px(p) for p in T],outline=(255,40,40))
V=np.unique(P.reshape(-1,3).round(1),axis=0)
for p in V: D.text(px(p),f'{p[2]:.0f}',fill=(0,255,120),font=f,stroke_width=2,stroke_fill=(0,0,0))
I.save(out,quality=93); print(len(P),I.size)
