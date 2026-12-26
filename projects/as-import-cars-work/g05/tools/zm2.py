# монтаж крупных кропов в 2-3 столбца: zm2.py <выход> <ширина плитки> <столбцов> "камера:x0,y0,x1,y1[:гамма[:шаг]]" ...
import sys, json, numpy as np; from PIL import Image, ImageDraw, ImageFont
out,W,nc=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[]; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
for a in sys.argv[4:]:
    q=a.split(':'); C=json.load(open(f'cam-{q[0]}.json')); im=Image.open(C['photo']).convert('RGB'); s=im.width/C['size'][0]; b=[float(v) for v in q[1].split(',')]; g=float(q[2]) if len(q)>2 and q[2] else 1.; st=float(q[3]) if len(q)>3 else 0
    k=W/(b[2]-b[0]); H=int((b[3]-b[1])*k); I=im.crop(tuple(int(round(v*s)) for v in b)).resize((W,H),Image.LANCZOS).point([min(255,int(255*(i/255)**(1/g))) for i in range(256)]*3); D=ImageDraw.Draw(I)
    if st:
        for v in np.arange(np.ceil(b[0]/st)*st,b[2],st): X=(v-b[0])*k; D.line([X,0,X,H],fill=(255,90,60),width=1); D.text((X+2,1),f'{v:g}',font=f,fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0))
        for v in np.arange(np.ceil(b[1]/st)*st,b[3],st): Y=(v-b[1])*k; D.line([0,Y,W,Y],fill=(0,150,190),width=1); D.text((2,Y+1),f'{v:g}',font=f,fill=(0,255,255),stroke_width=1,stroke_fill=(0,0,0))
    D.text((4,H-18),q[0],font=f,fill=(255,60,60)); ims.append(I)
rows=[ims[i:i+nc] for i in range(0,len(ims),nc)]; hs=[max(i.height for i in r) for r in rows]; S=Image.new('RGB',(nc*(W+6)-6,sum(hs)+6*(len(hs)-1)),'white'); y=0
for r,h in zip(rows,hs):
    for j,i in enumerate(r): S.paste(i,(j*(W+6),y))
    y+=h+6
S.save(out,quality=94); print(S.size)
