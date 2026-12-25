# увеличенный кусок фото с сеткой в координатах кадра 1920: gr.py <камера> x0,y0,x1,y1 шаг ширина выход [яркость]
import sys, json, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
C=json.load(open(f'cam-{sys.argv[1]}.json')); p=C['photo']; q=os.path.join(os.path.dirname(p).replace('/hi','/big'),os.path.basename(p).replace(' ','_')); p=q if os.path.exists(q) else p
im=Image.open(p).convert('RGB'); s=im.width/C['size'][0]; b=[float(t) for t in sys.argv[2].split(',')]; st=float(sys.argv[3]); W=int(sys.argv[4]); k=W/(b[2]-b[0]); H=int((b[3]-b[1])*k)
a=im.crop([int(t*s) for t in b]).resize((W,H),Image.LANCZOS); a=ImageEnhance.Brightness(a).enhance(float(sys.argv[6]) if len(sys.argv)>6 else 1.); d=ImageDraw.Draw(a); f=ImageFont.load_default(13)
import math
x=math.ceil(b[0]/st)*st
while x<b[2]: X=(x-b[0])*k; d.line([(X,0),(X,H)],fill=(255,255,0),width=1); d.text((X+2,1),'%g'%x,fill=(255,255,0),font=f,stroke_width=2,stroke_fill=(0,0,0)); x+=st
y=math.ceil(b[1]/st)*st
while y<b[3]: Y=(y-b[1])*k; d.line([(0,Y),(W,Y)],fill=(0,255,255),width=1); d.text((2,Y+1),'%g'%y,fill=(0,255,255),font=f,stroke_width=2,stroke_fill=(0,0,0)); y+=st
a.save(sys.argv[5],quality=92); print(a.size)
