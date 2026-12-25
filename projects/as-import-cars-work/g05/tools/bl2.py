# смешение «фото | рендер» из готовой картинки c.sh: python3 bl2.py in.jpg out.jpg [x0,y0,x1,y1 в долях] [ширина] [доля]
import sys
from PIL import Image, ImageChops, ImageFilter, ImageOps
im=Image.open(sys.argv[1]).convert('RGB'); w=(im.width-6)//2; a=im.crop((0,0,w,im.height)); b=im.crop((im.width-w,0,im.width,im.height))
if len(sys.argv)>3 and sys.argv[3]!='-':
    x0,y0,x1,y1=[float(v) for v in sys.argv[3].split(',')]; bx=(int(x0*w),int(y0*im.height),int(x1*w),int(y1*im.height)); a=a.crop(bx); b=b.crop(bx)
W=int(sys.argv[4]) if len(sys.argv)>4 else 1000; k=float(sys.argv[5]) if len(sys.argv)>5 else .5
s=W/a.width; a=a.resize((W,int(a.height*s)),3); b=b.resize(a.size,3)
def ed(i): g=ImageOps.autocontrast(i.convert('L').filter(ImageFilter.GaussianBlur(1.2))); return ImageOps.autocontrast(ImageChops.difference(g,g.filter(ImageFilter.GaussianBlur(7))),cutoff=(0,1))
o=Image.merge('RGB',(ed(a),ed(b),ed(b))); m=Image.blend(a,b,k); r=Image.new('RGB',(W*2+6,a.height),(255,255,255)); r.paste(m,(0,0)); r.paste(o,(W+6,0)); r.save(sys.argv[2],quality=88); print(r.size)
