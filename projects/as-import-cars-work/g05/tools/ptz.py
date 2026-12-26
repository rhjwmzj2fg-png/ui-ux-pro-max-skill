# лупа для чтения точек: python ptz.py <выход> <полуразмер px> <масштаб> <столбцов> "фото:подпись:x,y" …   (координаты кадра 1920)
import sys
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/616312895387/scratchpad/ref/big/'; N={'mw7':'BMW G05 X5 xDrive40i M Sport Mineral White Metallic (7).jpg','mw8':'BMW G05 X5 xDrive40i M Sport Mineral White Metallic (8).jpg','x28':'BMW X5 (G05) China (28).jpg','x32':'BMW X5 (G05) China (32).jpg','e2':'BMW G05 X5 xDrive 45e xLine Black Sapphire Metallic (2).jpg'}
out,h,s,cols=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); T=[]; C={}
for q in sys.argv[5:]:
    f,t,p=q.split(':'); x,y=map(float,p.split(',')); a=C.setdefault(f,Image.open(B+N[f]).convert('RGB')); k=a.width/1920; w=round(2*h*s); im=a.crop([round((x-h)*k),round((y-h)*k),round((x+h)*k),round((y+h)*k)]).resize((w,w),Image.LANCZOS); d=ImageDraw.Draw(im)
    st=5 if h<=15 else 10
    for v in range(int((x-h)//st*st+st),int(x+h)+1,st): X=(v-x+h)*s; d.line((X,0,X,w),fill=(0,150,255) if v%(2*st) else (255,60,0)); d.text((X+1,1),str(v),fill=(255,0,0))
    for v in range(int((y-h)//st*st+st),int(y+h)+1,st): Y=(v-y+h)*s; d.line((0,Y,w,Y),fill=(0,150,255) if v%(2*st) else (255,60,0)); d.text((1,Y+1),str(v),fill=(255,0,0))
    d.rectangle((0,w-13,90,w),fill=(0,0,0)); d.text((3,w-12),f+' '+t,fill=(255,255,0)); T.append(im)
w=T[0].width; r=-(-len(T)//cols); c=Image.new('RGB',(cols*(w+4),r*(w+4)),(255,255,255)); [c.paste(t,(i%cols*(w+4),i//cols*(w+4))) for i,t in enumerate(T)]; c.save(out,quality=92); print(c.size)
