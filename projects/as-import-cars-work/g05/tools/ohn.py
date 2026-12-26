import sys,numpy as np, car
from PIL import Image, ImageDraw, ImageFont
# сетка нескольких деталей поверх развёртки: ohn.py <развёртка> <плитка> x0,x1,z0,z1 (развёртки) x0,x1,z0,z1 (окно) <мм/px> <номера> <выход> <ширина> [h мин]
src,t,box,win,s,ids,out,W=sys.argv[1],int(sys.argv[2]),[float(v) for v in sys.argv[3].split(',')],[float(v) for v in sys.argv[4].split(',')],float(sys.argv[5]),[int(v) for v in sys.argv[6].split(',')],sys.argv[7],int(sys.argv[8]); hm=float(sys.argv[9]) if len(sys.argv)>9 else 0
x0,x1,z0,z1=box; w,h=int((x1-x0)/s),int((z1-z0)/s); I=Image.open(src).crop(((t%2)*(w+8),(t//2)*(h+8),(t%2)*(w+8)+w,(t//2)*(h+8)+h)); a,b,e,f_=win; I=I.crop((int((a-x0)/s),int((z1-f_)/s),int((b-x0)/s),int((z1-e)/s))); k=W/((b-a)/s); I=I.resize((W,int(I.height*W/I.width)),3); D=ImageDraw.Draw(I); c=car.Car(); f=ImageFont.load_default(14); px=lambda p:((p[0]-a)/s*k,(f_-p[1])/s*k)
for n,col in zip(ids,((255,40,40),(255,60,255),(255,160,0),(60,255,60),(0,220,255),(200,200,60),(255,255,255))):
    P=np.asarray(c.raw(n)['P']); P=np.stack([P[...,0],P[...,2],-P[...,1]],-1)*1e3; P=P[P[...,2].max(1)>hm]
    for T in P: D.polygon([px(p) for p in T],outline=col)
    for p in np.unique(P.reshape(-1,3).round(1),axis=0):
        if p[2]>hm: D.text(px(p),f'{p[2]:.0f}',fill=(0,255,120),font=f,stroke_width=2,stroke_fill=(0,0,0))
I.save(out,quality=93); print(I.size)
