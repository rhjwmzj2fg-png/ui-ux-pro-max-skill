# сечения деталей вдоль линии: cutv.py "[(x,y,z),...]" число "<номера>" выход мм_вправо мм_вверх "(вверх)" [k сглаживания] -> сетка картинок, оси: наружу от вверх×касательная
import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import numpy as np, car, lib as L
from PIL import Image, ImageDraw, ImageFont
a=sys.argv; P=np.array(eval(a[1]),float); n=int(a[2]); ids=eval('['+a[3]+']'); W,Hh=float(a[5]),float(a[6]); up=np.array(eval(a[7]),float); k=int(a[8]) if len(a)>8 else 0
c=car.Car(); G=L.spline(P,n) if n!=len(P) else P; T=L.unit(np.gradient(G,axis=0)); cols=[(200,30,30),(30,90,200),(20,140,60),(190,110,0),(130,40,170),(0,140,150)]; s=6.; w,h=int(W*s),int(Hh*s); nx=max(1,1900//(w+6)); im=Image.new('RGB',(nx*(w+6),((n-1)//nx+1)*(h+6)),(255,255,255)); d=ImageDraw.Draw(im); F=ImageFont.load_default(12); DD={i:(car.Car.smooth(c,i,k=k) if k else c.raw(i)) for i in ids}
for j,(o,t) in enumerate(zip(G,T)):
    X0,Y0=(j%nx)*(w+6),(j//nx)*(h+6); z=L.unit(up-t*(up@t)); y=np.cross(z,t); y=y if y[1]>0 else -y; X=lambda q:(X0+w/2+((q-o)@y)*1e3*s,Y0+h/2-((q-o)@z)*1e3*s)
    d.rectangle([X0,Y0,X0+w,Y0+h],outline=(120,120,120))
    for g in range(-int(W/2)//10*10,int(W/2)+1,10): d.line([(X0+w/2+g*s,Y0),(X0+w/2+g*s,Y0+h)],fill=(225,225,225)if g else (150,150,150))
    for g in range(-int(Hh/2)//10*10,int(Hh/2)+1,10): d.line([(X0,Y0+h/2-g*s),(X0+w,Y0+h/2-g*s)],fill=(225,225,225)if g else (150,150,150))
    for m,i in enumerate(ids):
        for q in L.cuts(DD[i],o,t):
            p=[X(x) for x in q if abs((x-o)@y)*1e3<W/2 and abs((x-o)@z)*1e3<Hh/2]
            if len(p)>1: d.line(p,fill=cols[m%6],width=2); [d.ellipse([x-2,yy-2,x+2,yy+2],fill=cols[m%6]) for x,yy in p] if not k else None
    d.text((X0+4,Y0+3),f'{j}: {o[0]:.3f} {o[1]:.3f} {o[2]:.3f}',fill=(0,0,0),font=F)
im.save(a[4]); print(im.size)
