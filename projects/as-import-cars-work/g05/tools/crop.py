# участок фото с сеткой координат в px кадра 1920: python crop.py <номер кофейного фото|путь> x0,y0,x1,y1 <ширина> <выход> [шаг сетки] [яркость]
import sys
from PIL import Image, ImageDraw, ImageFont
p=sys.argv[1]; p=p if '/' in p else f'../ref/big/BMW_G05_X5_xDrive40i_M_Sport_Merino_Leather_Coffee_({p}).jpg'
a=Image.open(p).convert('RGB'); s=a.width/1920; x0,y0,x1,y1=[float(v) for v in sys.argv[2].split(',')]; W=int(sys.argv[3]); H=int(W*(y1-y0)/(x1-x0)); st=float(sys.argv[5]) if len(sys.argv)>5 else 50; g=float(sys.argv[6]) if len(sys.argv)>6 else 1
b=a.crop([int(v*s) for v in (x0,y0,x1,y1)]).resize((W,H),Image.LANCZOS)
if g!=1: b=b.point(lambda v:min(255,int(255*(v/255)**(1/g))))
d=ImageDraw.Draw(b,'RGBA'); k=W/(x1-x0); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
if st:
    import math
    x=math.ceil(x0/st)*st
    while x<x1: X=(x-x0)*k; d.line((X,0,X,H),fill=(255,255,0,70)); d.text((X+2,1),str(int(x)),font=f,fill=(255,255,0,255),stroke_width=2,stroke_fill=(0,0,0,255)); x+=st
    y=math.ceil(y0/st)*st
    while y<y1: Y=(y-y0)*k; d.line((0,Y,W,Y),fill=(0,255,255,70)); d.text((1,Y+1),str(int(y)),font=f,fill=(0,255,255,255),stroke_width=2,stroke_fill=(0,0,0,255)); y+=st
b.save(sys.argv[4],quality=90); print(b.size)
