# крупный план нескольких снимков с сеткой в пикселях кадра 1920: zm.py <выход> <ширина плитки> "камера:x0,y0,x1,y1[:гамма[:шаг]]" ...
import sys, json, numpy as np; from PIL import Image, ImageDraw, ImageFont
out,W=sys.argv[1],int(sys.argv[2]); ims=[]; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
for a in sys.argv[3:]:
    q=a.split(':'); C=json.load(open(f'cam-{q[0]}.json')); im=Image.open(C['photo']).convert('RGB'); s=im.width/C['size'][0]; b=[float(v) for v in q[1].split(',')]; g=float(q[2]) if len(q)>2 and q[2] else 1.; st=float(q[3]) if len(q)>3 else 10
    k=W/(b[2]-b[0]); H=int((b[3]-b[1])*k); I=im.crop([b[0]*s,b[1]*s,b[2]*s,b[3]*s] and tuple(int(round(v*s)) for v in b)).resize((W,H),Image.LANCZOS); I=I.point([min(255,int(255*(i/255)**(1/g))) for i in range(256)]*3); D=ImageDraw.Draw(I)
    if st:
        for v in np.arange(np.ceil(b[0]/st)*st,b[2],st): X=(v-b[0])*k; D.line([X,0,X,H],fill=(255,90,60),width=1); D.text((X+2,1),f'{v:g}',font=f,fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0))
        for v in np.arange(np.ceil(b[1]/st)*st,b[3],st): Y=(v-b[1])*k; D.line([0,Y,W,Y],fill=(0,150,190),width=1); D.text((2,Y+1),f'{v:g}',font=f,fill=(0,255,255),stroke_width=1,stroke_fill=(0,0,0))
    ims.append(I)
S=Image.new('RGB',(W,sum(i.height+6 for i in ims)),'white'); t=0
for i in ims: S.paste(i,(0,t)); t+=i.height+6
S.save(out,quality=92); print(S.size)
