# сечения деталей плоскостями x=const: sx.py <номера> <x,x,...> y0,y1,z0,z1 <выход>
import sys, numpy as np
sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import car as C, lib as L
from PIL import Image, ImageDraw
ids=[int(i) for i in sys.argv[1].split(',')]; X=[float(v) for v in sys.argv[2].split(',')]; y0,y1,z0,z1=map(float,sys.argv[3].split(',')); car=C.Car(); n=len(X); c=min(n,4); r=(n+c-1)//c; W=460; k=W/(y1-y0); H=int(k*(z1-z0))
im=Image.new('RGB',(W*c,H*r),(20,20,24)); d=ImageDraw.Draw(im); pal=[(255,120,120),(120,220,255),(150,255,120),(255,220,90),(220,130,255),(255,160,60),(180,180,255),(255,255,255),(90,255,200)]
for a,x in enumerate(X):
    ox,oy=(a%c)*W,(a//c)*H; q=lambda p:(ox+(p[1]-y0)*k,oy+(z1-p[2])*k)
    for y in np.arange(np.ceil(y0*50)/50,y1,.02): d.line([q((0,y,z0)),q((0,y,z1))],fill=(50,50,60)); d.text(q((0,y,z1)),'%.0f'%(-y*1e3),fill=(160,160,90))
    for z in np.arange(np.ceil(z0*50)/50,z1,.02): d.line([q((0,y0,z)),q((0,y1,z))],fill=(50,50,60)); d.text(q((0,y0,z)),'%.0f'%(z*1e3),fill=(90,160,160))
    d.text((ox+W-90,oy+16),'x=%.3f'%x,fill=(255,255,255))
    for j,i in enumerate(ids):
        P=np.asarray(car.raw(i)['P']); s=P[:,:,0]-x; m=(s.min(1)<0)&(s.max(1)>0)
        for T,t in zip(P[m],s[m]):
            e=[]
            for u in range(3):
                v=(u+1)%3
                if t[u]*t[v]<0: f=t[u]/(t[u]-t[v]); e.append(T[u]+f*(T[v]-T[u]))
            if len(e)==2: d.line([q(e[0]),q(e[1])],fill=pal[j%9],width=2)
    d.rectangle([ox,oy,ox+W-1,oy+H-1],outline=(120,120,120))
for j,i in enumerate(ids): d.text((8+50*j,H*r-14),str(i),fill=pal[j%9])
im.save(sys.argv[4]); print(im.size)
