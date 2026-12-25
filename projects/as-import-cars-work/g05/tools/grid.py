# фрагмент снимка с сеткой координат: python grid.py вход выход x0 y0 x1 y1 [масштаб] [шаг]
import sys
from PIL import Image, ImageDraw, ImageFont
i,o,x0,y0,x1,y1=sys.argv[1:7]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); k=float(sys.argv[7]) if len(sys.argv)>7 else 1; st=int(sys.argv[8]) if len(sys.argv)>8 else 100
g=Image.open(i).convert('RGB').crop((x0,y0,x1,y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS); d=ImageDraw.Draw(g,'RGBA'); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
for x in range((x0//st+1)*st,x1,st): X=(x-x0)*k; d.line([(X,0),(X,g.height)],fill=(255,255,0,110)); d.text((X+2,1),str(x),font=f,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
for y in range((y0//st+1)*st,y1,st): Y=(y-y0)*k; d.line([(0,Y),(g.width,Y)],fill=(0,255,255,110)); d.text((1,Y+1),str(y),font=f,fill=(0,255,255),stroke_width=2,stroke_fill=(0,0,0))
g.save(o,quality=92)
