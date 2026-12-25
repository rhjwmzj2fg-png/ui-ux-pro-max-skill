# сечения рельефа поперёк линий швов: python secs.py <seam.json> <номера> <выход> [полуширина мм]
import sys, os, json; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, car, lib as L
from PIL import Image, ImageDraw, ImageFont
S=json.load(open(sys.argv[1])); I=[]
for q in sys.argv[2].split(','): a=[int(t) for t in q.split('-')]; I+=range(a[0],a[-1]+1)
w=float(sys.argv[4]) if len(sys.argv)>4 else 20; c=car.Car(); sk=L.Skin(c.smooth(*I,k=5)); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
n=7; CW,CH=230,120; im=Image.new('RGB',(CW*n+90,CH*len(S)),(14,14,16)); d=ImageDraw.Draw(im); k=CW/(2*w)*.95
for r,(nm,P) in enumerate(S.items()):
    C=L.spline(np.array(P),200); T=L.tangents(C); y0=r*CH; d.text((4,y0+50),nm,font=F,fill=(255,255,0))
    for j,t in enumerate(np.linspace(.06,.94,n)):
        i=int(t*199); p=C[i]; q,nn=sk.near(p); nn=nn[0]; 
        # средняя нормаль по обе стороны
        s=L.unit(np.cross(nn,T[i])); 
        for _ in range(2):
            a,na=sk.near(p+s*w*.9e-3); b,nb=sk.near(p-s*w*.9e-3); nn=L.unit(na[0]+nb[0]); s=L.unit(np.cross(nn,T[i])); nn=np.cross(T[i],s)
        X=[]; x0=90+j*CW+CW/2; yb=y0+CH*.6
        for e in np.linspace(-w,w,161):
            h=sk.ray(p+s*e*1e-3+nn*.03,-nn)[0]
            if h is None: X.append(None); continue
            X.append((x0+((h-p)@s)*1e3*k,yb-((h-p)@nn)*1e3*k))
        for a,b in zip(X[:-1],X[1:]):
            if a and b and abs(a[1]-b[1])<60: d.line((a,b),fill=(255,210,150),width=2)
        d.line((x0,yb-30,x0,yb+30),fill=(70,70,90)); 
        for e in (-10,10): d.line((x0+e*k,yb-30,x0+e*k,yb+30),fill=(40,80,60))
    d.line((0,y0,im.size[0],y0),fill=(60,60,60))
im.save(sys.argv[3]); print(im.size)
